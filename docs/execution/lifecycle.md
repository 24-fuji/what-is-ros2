# ライフサイクルノード

**状態を持つノード**です。「準備」と「動作」を分け、外から進めたり止めたりできます。マネージドノードとも呼びます。

## イメージ

**舞台の役者**です。楽屋で衣装を着て(configure)、出番が来たら舞台に立ち(activate)、終われば舞台袖に下がります(deactivate)。監督が、全員の準備がそろってから幕を開けます。

## 状態

![ライフサイクルの状態](../images/execution/lifecycle.png)

| 遷移 | 呼ばれる関数 | することの例 |
|---|---|---|
| configure | `on_configure` | パラメータを読む、機器につなぐ、Publisher を作る |
| activate | `on_activate` | タイマーを始める、モーターの電源を入れる |
| deactivate | `on_deactivate` | 止める。準備したものは残す |
| cleanup | `on_cleanup` | 片付けて、最初に戻す |
| shutdown | `on_shutdown` | 終わる |

| 関数の戻り値 | 意味 |
|---|---|
| `SUCCESS` | 次の状態へ進む |
| `FAILURE` | 進まず、元の状態に戻る |
| `ERROR` | `on_error` を呼ぶ。そこで直せれば Unconfigured、だめなら Finalized |

## C++ で書く

サンプル: [`hello_cpp/src/lifecycle_talker.cpp`](../../examples/ros2_ws/src/hello_cpp/src/lifecycle_talker.cpp)

```cpp
#include <chrono>
#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "rclcpp_lifecycle/lifecycle_node.hpp"
#include "std_msgs/msg/string.hpp"

using namespace std::chrono_literals;
using CallbackReturn =
  rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn;

class LifecycleTalker : public rclcpp_lifecycle::LifecycleNode
{
public:
  LifecycleTalker()
  : LifecycleNode("lifecycle_talker") {}

  // 準備する。まだ送らない
  CallbackReturn on_configure(const rclcpp_lifecycle::State &) override
  {
    pub_ = create_publisher<std_msgs::msg::String>("chatter", 10);
    RCLCPP_INFO(get_logger(), "on_configure: 準備しました");
    return CallbackReturn::SUCCESS;
  }

  // 動かす
  CallbackReturn on_activate(const rclcpp_lifecycle::State & state) override
  {
    LifecycleNode::on_activate(state);  // Publisher を有効にする
    timer_ = create_wall_timer(1s, [this]() {on_timer();});
    RCLCPP_INFO(get_logger(), "on_activate: 動かします");
    return CallbackReturn::SUCCESS;
  }

  // 止める。準備したものは残す
  CallbackReturn on_deactivate(const rclcpp_lifecycle::State & state) override
  {
    timer_.reset();
    LifecycleNode::on_deactivate(state);
    RCLCPP_INFO(get_logger(), "on_deactivate: 止めました");
    return CallbackReturn::SUCCESS;
  }

  // 片付ける
  CallbackReturn on_cleanup(const rclcpp_lifecycle::State &) override
  {
    pub_.reset();
    RCLCPP_INFO(get_logger(), "on_cleanup: 片付けました");
    return CallbackReturn::SUCCESS;
  }

  CallbackReturn on_shutdown(const rclcpp_lifecycle::State &) override
  {
    timer_.reset();
    pub_.reset();
    return CallbackReturn::SUCCESS;
  }

private:
  void on_timer()
  {
    std_msgs::msg::String msg;
    msg.data = "動作中 " + std::to_string(count_++);
    pub_->publish(msg);
  }

  rclcpp_lifecycle::LifecyclePublisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  int count_ = 0;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<LifecycleTalker>();
  rclcpp::spin(node->get_node_base_interface());
  rclcpp::shutdown();
  return 0;
}
```

`rclcpp::Node` の代わりに `rclcpp_lifecycle::LifecycleNode` を継承します。

## 実際の動き

```bash
ros2 run hello_cpp lifecycle_talker              # 端末 1
ros2 lifecycle get /lifecycle_talker             # 端末 2
ros2 lifecycle set /lifecycle_talker configure
ros2 lifecycle set /lifecycle_talker activate
```

| 操作 | 結果の状態 |
|---|---|
| 起動した直後 | `unconfigured [1]` |
| いきなり `activate` | `Unknown transition requested`(進まない) |
| `configure` | `inactive [2]` |
| `activate` | `active [3]` |
| `deactivate` | `inactive [2]` |
| `cleanup` | `unconfigured [1]` |
| `shutdown` | `finalized [4]` |

起動しただけでは**何も送りません**。進める係が必要です。Nav2 には、複数のノードを順に進める `lifecycle_manager` があります。

## いつ使うか

| 状況 | 使うか |
|---|---|
| 起動の順番が大事(地図 → 自己位置 → 経路計画) | 使う |
| 機器の初期化に失敗したら、やり直したい | 使う |
| 普通のセンサ処理、試作 | 使わなくてよい |

## 内部コード

読み方は[「内部コード」の読み方](../basics/prerequisites.md#内部コードの読み方)で説明しています。ライフサイクル用の Publisher は、active でなければ**送らずに戻ります**。

出典: [`rclcpp_lifecycle/include/rclcpp_lifecycle/lifecycle_publisher.hpp` L81–L89](https://github.com/ros2/rclcpp/blob/16.0.18/rclcpp_lifecycle/include/rclcpp_lifecycle/lifecycle_publisher.hpp#L81-L89)

```cpp
virtual void
publish(const MessageT & msg)
{
  if (!this->is_activated()) {
    log_publisher_not_enabled();
    return;
  }
  rclcpp::Publisher<MessageT, Alloc>::publish(msg);
}
```

## 注意点

- `on_activate` を自分で書くときは、**親の `LifecycleNode::on_activate(state)` を呼びます**。忘れると Publisher が有効にならず、何も送られません。
- 止まるのは Publisher だけです。**購読とタイマーのコールバックは、inactive でも呼ばれます。** 自分で止めるか、状態を確かめます。
- `spin` には `node->get_node_base_interface()` を渡します。
- Humble の rclpy にもライフサイクルノード (`rclpy.lifecycle`) がありますが、このドキュメントでは試していません。

## 発展

- ライフサイクルは**有限状態機械**です。遷移が決まっているので、「電源が入っていないのに動かす」といった順番の誤りを防げます。
- 全体の「何をするか」の切り替えには、状態機械や Behavior Tree を使います。[what-is-BT](https://github.com/24-fuji/what-is-BT) で説明しています。
