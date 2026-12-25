# アクション

**時間のかかる依頼**のための通信です。途中経過を受け取り、途中で取り消せます。

## イメージ

**出前の注文**です。注文が受け付けられ(ゴール)、「今、配達中です」と連絡があり(フィードバック)、届いたら終わりです(結果)。途中で「やめます」とも言えます。

## 基本情報

| 部分 | 向き | 中身 |
|---|---|---|
| ゴール | クライアント → サーバー | 何をしてほしいか |
| フィードバック | サーバー → クライアント | 途中経過。何度でも |
| 結果 | サーバー → クライアント | 最後に 1 回 |

サンプル: [`hello_interfaces/action/Countdown.action`](../../examples/ros2_ws/src/hello_interfaces/action/Countdown.action)

```text
# ゴール: いくつから数えるか
int32 from_number
---
# 結果: 最後に数えた数
int32 last_number
---
# フィードバック: 今の数
int32 current_number
```

## 動作

![アクションの状態](../images/communication/action-states.png)

| 状態 | 意味 |
|---|---|
| `ACCEPTED` | 受け付けた |
| `EXECUTING` | 実行中 |
| `CANCELING` | 取り消しを受け付け、止めている途中 |
| `SUCCEEDED` | 成功した |
| `ABORTED` | サーバーの都合で失敗した |
| `CANCELED` | 頼まれて、途中でやめた |

- サーバーは、ゴールを**断る**こともできます。断ると、上の状態には入りません。
- 取り消しは**お願い**です。サーバーが受け入れ、実際に止まって初めて `CANCELED` になります。

## Python で書く

サンプル: [`hello_py/hello_py/countdown_server.py`](../../examples/ros2_ws/src/hello_py/hello_py/countdown_server.py)

```python
import time

import rclpy
from hello_interfaces.action import Countdown
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node


class CountdownServer(Node):
    def __init__(self):
        super().__init__('countdown_server')
        self.server = ActionServer(
            self, Countdown, 'countdown',
            execute_callback=self.execute,
            goal_callback=self.on_goal,
            cancel_callback=self.on_cancel,
            callback_group=ReentrantCallbackGroup())

    def on_goal(self, goal_request):
        if goal_request.from_number <= 0:
            self.get_logger().info('ゴールを断りました')
            return GoalResponse.REJECT
        return GoalResponse.ACCEPT

    def on_cancel(self, goal_handle):
        self.get_logger().info('取り消しを受け付けました')
        return CancelResponse.ACCEPT

    def execute(self, goal_handle):
        feedback = Countdown.Feedback()
        result = Countdown.Result()
        for n in range(goal_handle.request.from_number, 0, -1):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('途中でやめました')
                return result
            feedback.current_number = n
            goal_handle.publish_feedback(feedback)
            result.last_number = n
            time.sleep(0.5)
        goal_handle.succeed()
        self.get_logger().info('最後まで数えました')
        return result


def main():
    rclpy.init()
    node = CountdownServer()
    try:
        rclpy.spin(node, executor=MultiThreadedExecutor())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
```

サーバーは `ReentrantCallbackGroup` と `MultiThreadedExecutor` で動かしています。**1 スレッドのままだと、実行中に取り消しの依頼を受け取れません。**

クライアントは [`countdown_client.py`](../../examples/ros2_ws/src/hello_py/hello_py/countdown_client.py) にあります。流れは次のとおりです。

1. `send_goal_async()` で頼む → 受け付けられたかが返る
2. `get_result_async()` で結果を待つ
3. やめるときは `cancel_goal_async()`

## C++ で書く

サンプル: [`hello_cpp/src/countdown_server.cpp`](../../examples/ros2_ws/src/hello_cpp/src/countdown_server.cpp)

```cpp
#include <chrono>
#include <memory>
#include <thread>

#include "hello_interfaces/action/countdown.hpp"
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp"

using namespace std::chrono_literals;
using Countdown = hello_interfaces::action::Countdown;
using GoalHandle = rclcpp_action::ServerGoalHandle<Countdown>;

class CountdownServer : public rclcpp::Node
{
public:
  CountdownServer()
  : Node("countdown_server")
  {
    server_ = rclcpp_action::create_server<Countdown>(
      this, "countdown",
      [](const rclcpp_action::GoalUUID &, std::shared_ptr<const Countdown::Goal> goal) {
        return goal->from_number > 0 ?
        rclcpp_action::GoalResponse::ACCEPT_AND_EXECUTE :
        rclcpp_action::GoalResponse::REJECT;
      },
      [](const std::shared_ptr<GoalHandle>) {
        return rclcpp_action::CancelResponse::ACCEPT;
      },
      [this](const std::shared_ptr<GoalHandle> handle) {
        // ここで時間をかけると他のコールバックが止まるので、別のスレッドに任せる
        std::thread([this, handle]() {execute(handle);}).detach();
      });
  }

private:
  void execute(const std::shared_ptr<GoalHandle> handle)
  {
    auto feedback = std::make_shared<Countdown::Feedback>();
    auto result = std::make_shared<Countdown::Result>();
    for (int n = handle->get_goal()->from_number; n > 0 && rclcpp::ok(); --n) {
      if (handle->is_canceling()) {
        handle->canceled(result);
        RCLCPP_INFO(get_logger(), "途中でやめました");
        return;
      }
      feedback->current_number = n;
      handle->publish_feedback(feedback);
      result->last_number = n;
      std::this_thread::sleep_for(500ms);
    }
    if (rclcpp::ok()) {
      handle->succeed(result);
      RCLCPP_INFO(get_logger(), "最後まで数えました");
    }
  }

  rclcpp_action::Server<Countdown>::SharedPtr server_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<CountdownServer>());
  rclcpp::shutdown();
  return 0;
}
```

## 実際の動き

```bash
ros2 run hello_py countdown_server
ros2 run hello_py countdown_client 5 3    # 5 から数え、3 で取り消す
```

```text
[countdown_client]: 受け付けられました
[countdown_client]: 途中経過: 5
[countdown_client]: 途中経過: 4
[countdown_client]: 途中経過: 3
[countdown_client]: 取り消しを頼みます
[countdown_client]: 結果: CANCELED, last_number=3
```

取り消しを頼んでから結果が届くまで、約 0.5 秒かかりました。サーバーが 0.5 秒ごとにしか確かめないからです。**確かめる間隔が、止まるまでの遅れになります。**

コマンドからも頼めます。

```bash
ros2 action list -t
ros2 action info /countdown
ros2 action send_goal --feedback /countdown hello_interfaces/action/Countdown "{from_number: 3}"
```

## 中の仕組み

アクションは、3 つのサービスと 2 つのトピックでできています。隠れているので、普段の一覧には出ません。

```bash
ros2 service list --include-hidden-services
ros2 topic list --include-hidden-topics
```

| 名前 | 種類 | 役割 |
|---|---|---|
| `/countdown/_action/send_goal` | サービス | ゴールを送る |
| `/countdown/_action/cancel_goal` | サービス | 取り消しを頼む |
| `/countdown/_action/get_result` | サービス | 結果を受け取る |
| `/countdown/_action/feedback` | トピック | 途中経過 |
| `/countdown/_action/status` | トピック | 状態 |

## 注意点

- 取り消しを受け付けたら、**サーバーのコードが自分で確かめて止まる**必要があります。受け付けただけでは止まりません。
- クライアントが倒れても、サーバーは動き続けます。ロボットを動かすサーバーには、別に安全の仕組みが必要です。
- 前のゴールの実行中に次のゴールが来たとき、どうするか(断る、並べる、乗り換える)は、自分で決めて書きます。サンプルは同時に実行します。
- 終わったゴールの結果は、rcl の既定では 15 分間残ります。

## 発展

- 取り消しと完了がほぼ同時に起きると、取り消しを頼んでも `SUCCEEDED` が返ることがあります。クライアントは、頼んだ内容ではなく**結果の状態**を見て判断します。
- 「止まるまでの遅れ」は、確認の間隔、通信の遅れ、減速の時間の和です。非常停止には使わず、機械側の停止回路を使います。
