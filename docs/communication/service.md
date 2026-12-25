# サービス

頼んで、**1 回だけ返事をもらう**通信です。

## イメージ

**窓口での質問**です。聞くと答えが返ります。途中経過はなく、「やっぱりやめます」とも言えません。

## 基本情報

| 役 | Python | C++ |
|---|---|---|
| サーバー(答える側) | `create_service(型, 名前, 関数)` | `create_service<型>(名前, 関数)` |
| クライアント(頼む側) | `create_client(型, 名前)` | `create_client<型>(名前)` |

型は `.srv` で決めます。`---` の上が要求、下が応答です。

サンプル: [`hello_interfaces/srv/SetSpeed.srv`](../../examples/ros2_ws/src/hello_interfaces/srv/SetSpeed.srv)

```text
# 速さを設定する
float64 speed        # 設定したい速さ [m/s]
---
bool success         # 受け付けたら true
string message       # 理由
```

## Python で書く

サンプル: [`hello_py/hello_py/speed_server.py`](../../examples/ros2_ws/src/hello_py/hello_py/speed_server.py)

```python
import rclpy
from hello_interfaces.srv import SetSpeed
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

MAX_SPEED = 1.0


def check_speed(speed):
    """速さが範囲内かを調べ、(成否, 理由) を返す。ROS を使わないので単体で試せる。"""
    if not 0.0 <= speed <= MAX_SPEED:
        return False, f'範囲外です (0.0 から {MAX_SPEED})'
    return True, f'{speed} m/s に設定しました'


class SpeedServer(Node):
    def __init__(self):
        super().__init__('speed_server')
        self.srv = self.create_service(SetSpeed, 'set_speed', self.on_request)

    def on_request(self, request, response):
        response.success, response.message = check_speed(request.speed)
        self.get_logger().info(f'要求 {request.speed}: {response.message}')
        return response


def main():
    rclpy.init()
    node = SpeedServer()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
```

サンプル: [`hello_py/hello_py/speed_client.py`](../../examples/ros2_ws/src/hello_py/hello_py/speed_client.py)

```python
import sys

import rclpy
from hello_interfaces.srv import SetSpeed
from rclpy.node import Node


class SpeedClient(Node):
    def __init__(self):
        super().__init__('speed_client')
        self.client = self.create_client(SetSpeed, 'set_speed')

    def send(self, speed):
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('サービスを待っています')
        request = SetSpeed.Request()
        request.speed = speed
        return self.client.call_async(request)


def main():
    rclpy.init()
    node = SpeedClient()
    speed = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
    future = node.send(speed)
    rclpy.spin_until_future_complete(node, future, timeout_sec=5.0)
    if future.done():
        response = future.result()
        node.get_logger().info(f'success={response.success} message={response.message}')
    else:
        node.get_logger().error('5 秒以内に応答がありません')
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
```

`call_async()` は、応答を待たずに **future**(引換券)を返します。`spin` している間に応答が届くと、future が完了します。

## C++ で書く

サンプル: [`hello_cpp/src/speed_server.cpp`](../../examples/ros2_ws/src/hello_cpp/src/speed_server.cpp)

```cpp
#include <memory>

#include "hello_interfaces/srv/set_speed.hpp"
#include "rclcpp/rclcpp.hpp"
#include "speed.hpp"

using SetSpeed = hello_interfaces::srv::SetSpeed;

class SpeedServer : public rclcpp::Node
{
public:
  SpeedServer()
  : Node("speed_server")
  {
    srv_ = create_service<SetSpeed>(
      "set_speed",
      [this](
        const std::shared_ptr<SetSpeed::Request> request,
        std::shared_ptr<SetSpeed::Response> response) {
        response->success = is_valid_speed(request->speed);
        response->message = response->success ? "設定しました" : "範囲外です";
        RCLCPP_INFO(
          get_logger(), "要求 %.2f: %s", request->speed, response->message.c_str());
      });
  }

private:
  rclcpp::Service<SetSpeed>::SharedPtr srv_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<SpeedServer>());
  rclcpp::shutdown();
  return 0;
}
```

クライアントは [`speed_client.cpp`](../../examples/ros2_ws/src/hello_cpp/src/speed_client.cpp) にあります。C++ には、待つ版の呼び出しはなく、`async_send_request()` だけです。

## 動かす

```bash
ros2 run hello_cpp speed_server
ros2 service call /set_speed hello_interfaces/srv/SetSpeed "{speed: 1.5}"
```

```text
requester: making request: hello_interfaces.srv.SetSpeed_Request(speed=1.5)

response:
hello_interfaces.srv.SetSpeed_Response(success=False, message='範囲外です')
```

「返事が届いた」ことと「頼みが成功した」ことは別です。**応答の `success` を必ず確かめます。**

## コールバックの中で待つと固まる

rclpy で最も多い失敗です。

```python
def on_timer(self):
    response = self.client.call(request)   # ここで永久に固まる
```

1. `spin` のスレッドが `on_timer` を実行し、返事を待つ。
2. 返事が届く。
3. 返事を受け取るコールバックを実行できるのは、`spin` のスレッドだけ。
4. そのスレッドは 1 で待っている。**互いに待ち続ける。**

自分で受け取るべき荷物を、玄関から離れられない用事をしながら待っているようなものです。これを**デッドロック**と呼びます。エラーも警告も出ません。

### 実際の動き

[`deadlock.py`](../../examples/ros2_ws/src/hello_py/hello_py/deadlock.py) で試した結果です(永久に固まらないよう、3 秒で打ち切っています)。サーバーはどちらの場合も、すぐに応答していました。

| 実行 | 結果 |
|---|---|
| `ros2 run hello_py deadlock bad`(1 スレッド) | `3 秒待っても応答を受け取れません` |
| `ros2 run hello_py deadlock good`(別のグループと `MultiThreadedExecutor`) | 約 1 ms で `受信: 設定しました` |

### 直し方

**おすすめは、待たないことです。** 続きを別の関数に書きます。

```python
def on_timer(self):
    future = self.client.call_async(request)
    future.add_done_callback(self.on_response)

def on_response(self, future):
    self.get_logger().info(future.result().message)
```

どうしても待つなら、クライアントを**別のコールバックグループ**に入れ、`MultiThreadedExecutor` で動かします。片方だけでは直りません。[コールバックグループ](../execution/callback-groups.md)

コールバックの中で `rclpy.spin_until_future_complete()` を呼ぶのも、同じ種類の問題を起こすので避けます。

## 内部コード

読み方は[「内部コード」の読み方](../basics/prerequisites.md#内部コードの読み方)で説明しています。`call()` は、時間の制限なしで待っています。注意書きにもデッドロックが書かれています。

出典: [`rclpy/rclpy/client.py` L69–L100](https://github.com/ros2/rclpy/blob/3.3.20/rclpy/rclpy/client.py#L69-L100)

```python
def call(self, request: SrvTypeRequest) -> SrvTypeResponse:
    """
    Make a service request and wait for the result.

    .. warning:: Do not call this method in a callback or a deadlock may occur.

    :param request: The service request.
    :return: The service response.
    :raises: TypeError if the type of the passed request isn't an instance
      of the Request type of the provided service when the client was
      constructed.
    """
    if not isinstance(request, self.srv_type.Request):
        raise TypeError()

    event = threading.Event()

    def unblock(future):
        nonlocal event
        event.set()

    future = self.call_async(request)
    future.add_done_callback(unblock)

    # Check future.done() before waiting on the event.
    # The callback might have been added after the future is completed,
    # resulting in the event never being set.
    if not future.done():
        event.wait()
    if future.exception() is not None:
        raise future.exception()
    return future.result()
```

## 注意点

- 要求を送る前に、`wait_for_service()` でサーバーを待ちます。
- **応答が来ない場合に備え、必ず時間の制限を付けます。** 途中でサーバーが止まると、返事は永久に来ません。
- 同じ名前のサーバーを 2 つ立てないでください。どちらが答えるか決められません。
- 時間のかかる処理には使いません。[アクション](action.md)を使います。
- C++ で時間切れになったら、`remove_pending_request()` で覚えている要求を消します。消さないとたまり続けます。

## 発展

- 時間切れは「実行されなかった」という意味ではありません。応答だけが失われた可能性があります。何度実行しても同じ結果になる要求(冪等)にしておくと、安心してやり直せます。[分散システムとしての限界](../basics/theory.md#5-分散システムとしての限界)
