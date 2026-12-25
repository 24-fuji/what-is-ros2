# コールバックグループ

**同時に実行してよいコールバック**を決めます。`MultiThreadedExecutor` と組み合わせて使います。

## イメージ

**作業机**です。1 つの机 (MutuallyExclusive) では、一度に 1 つの作業しかできません。店員が 4 人いても、机が 1 つなら 1 人しか働けません。机を分ければ、同時に進みます。

## 種類

| 種類 | 同じグループの中 | 使いどころ |
|---|---|---|
| `MutuallyExclusive` | 同時に**実行しない** | 既定。共有する変数を守れる |
| `Reentrant` | 同時に**実行してよい**(自分自身とも) | 複数の依頼を並行して処理する |

違うグループのコールバックは、いつでも同時に実行できます。**何も指定しないと、全部が同じ MutuallyExclusive グループに入ります。**

## 実際の動き

100 ms ごとの速いタイマーと、1 秒ごとに 500 ms かかる遅いタイマーを、5 秒間動かした結果です。

| 実行 | スレッド | グループ | 速いタイマーの回数 | 最大の間隔 |
|---|---|---|---|---|
| `callback_groups single` | 1 | 同じ | 34 | 501 ms |
| `callback_groups same` | 4 | 同じ | **34** | **501 ms** |
| `callback_groups separate` | 4 | 別 | 50 | 100 ms |

**スレッドを増やしただけの `same` は、`single` と変わりません。** スレッドとグループの両方が必要です。

![コールバックグループの違い](../images/execution/callback-groups.png)

(図は説明用に描いたものです)

サンプル: [`hello_cpp/src/callback_groups.cpp`](../../examples/ros2_ws/src/hello_cpp/src/callback_groups.cpp)

```cpp
// 100 ms ごとの速いタイマーと、500 ms かかる遅いタイマーを同時に動かす。
//   ros2 run hello_cpp callback_groups single      1 スレッド
//   ros2 run hello_cpp callback_groups same        複数スレッド、同じグループ
//   ros2 run hello_cpp callback_groups separate    複数スレッド、別のグループ
#include <algorithm>
#include <chrono>
#include <memory>
#include <string>
#include <thread>

#include "rclcpp/rclcpp.hpp"

using namespace std::chrono_literals;
using Clock = std::chrono::steady_clock;

class TwoTimers : public rclcpp::Node
{
public:
  explicit TwoTimers(bool separate)
  : Node("two_timers")
  {
    group_ = separate ?
      create_callback_group(rclcpp::CallbackGroupType::MutuallyExclusive) : nullptr;
    fast_ = create_wall_timer(
      100ms, [this]() {
        const auto now = Clock::now();
        if (count_++ > 0) {
          worst_ = std::max(worst_, std::chrono::duration<double, std::milli>(now - last_).count());
        }
        last_ = now;
      });
    slow_ = create_wall_timer(1s, []() {std::this_thread::sleep_for(500ms);}, group_);
  }

  int count_ = 0;
  double worst_ = 0.0;

private:
  rclcpp::CallbackGroup::SharedPtr group_;
  rclcpp::TimerBase::SharedPtr fast_, slow_;
  Clock::time_point last_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  const std::string mode = argc > 1 ? argv[1] : "single";
  auto node = std::make_shared<TwoTimers>(mode == "separate");

  std::shared_ptr<rclcpp::Executor> executor;
  if (mode == "single") {
    executor = std::make_shared<rclcpp::executors::SingleThreadedExecutor>();
  } else {
    executor = std::make_shared<rclcpp::executors::MultiThreadedExecutor>(
      rclcpp::ExecutorOptions(), 4);
  }
  executor->add_node(node);
  std::thread stopper([&]() {std::this_thread::sleep_for(5050ms); executor->cancel();});
  executor->spin();
  stopper.join();
  RCLCPP_INFO(
    node->get_logger(), "%s: 5 秒間に %d 回、最大の間隔 %.0f ms",
    mode.c_str(), node->count_, node->worst_);
  rclcpp::shutdown();
  return 0;
}
```

## Python で書く

```python
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup, ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor

class MyNode(Node):
    def __init__(self):
        super().__init__('my_node')
        self.slow_group = MutuallyExclusiveCallbackGroup()
        self.create_timer(0.1, self.fast)                                   # 既定のグループ
        self.create_timer(1.0, self.slow, callback_group=self.slow_group)   # 別のグループ

rclpy.spin(node, executor=MultiThreadedExecutor())
```

購読では、C++ だけ渡し方が違います。

```cpp
rclcpp::SubscriptionOptions options;
options.callback_group = group_;
sub_ = create_subscription<Msg>("topic", 10, callback, options);
```

## 分け方の目安

| 状況 | 分け方 |
|---|---|
| 同じ変数を読み書きする | 同じ MutuallyExclusive |
| 重い処理と、遅れて困る処理 | 別々の MutuallyExclusive |
| コールバックの中で、サービスの返事を待つ | **クライアントを**別のグループに |
| アクションのサーバー(取り消しを受け付ける) | Reentrant |

## 内部コード

読み方は[「内部コード」の読み方](../basics/prerequisites.md#内部コードの読み方)で説明しています。rclpy の 2 つのグループです。違いは「今、誰かが実行中か」を確かめるかどうかだけです。

出典: [`rclpy/rclpy/callback_groups.py` L80–L117](https://github.com/ros2/rclpy/blob/3.3.20/rclpy/rclpy/callback_groups.py#L80-L117)

```python
class ReentrantCallbackGroup(CallbackGroup):
    """Allow callbacks to be executed in parallel without restriction."""

    def can_execute(self, entity):
        return True

    def beginning_execution(self, entity):
        return True

    def ending_execution(self, entity):
        pass


class MutuallyExclusiveCallbackGroup(CallbackGroup):
    """Allow only one callback to be executing at a time."""

    def __init__(self):
        super().__init__()
        self._active_entity = None
        self._lock = Lock()

    def can_execute(self, entity):
        with self._lock:
            assert weakref.ref(entity) in self.entities
            return self._active_entity is None

    def beginning_execution(self, entity):
        with self._lock:
            assert weakref.ref(entity) in self.entities
            if self._active_entity is None:
                self._active_entity = entity
                return True
        return False

    def ending_execution(self, entity):
        with self._lock:
            assert self._active_entity == entity
            self._active_entity = None
```

## 注意点

- **グループはメンバ変数に入れて持ち続けます。** 捨てると、そのコールバックは呼ばれなくなります。
- `Reentrant` では、前の回が終わる前に、同じコールバックがもう一度始まることがあります。変数をロックで守ります。
- 別のグループどうしで同じ変数を使うときも、ロックが必要です。
- 1 スレッドの Executor では、グループを分けても並列になりません。

## 発展

- グループは「順番」や「優先度」を決めるものではありません。急ぐものを確実に先に動かすには、Executor とスレッドを分けます。[Executor の発展](executor.md#発展)
