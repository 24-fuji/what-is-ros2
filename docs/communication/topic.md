# トピック

データを**流し続ける**通信です。送る側は、誰が受け取るかを知りません。

## イメージ

**ラジオ放送**です。局は番組を流すだけで、聞いている人の数を知りません。聞く人は、周波数(名前)を合わせれば、いつでも聞き始められます。

## 基本情報

| 役 | 呼び名 | 作り方 (Python) | 作り方 (C++) |
|---|---|---|---|
| 送る側 | Publisher | `create_publisher(型, 名前, QoS)` | `create_publisher<型>(名前, QoS)` |
| 受ける側 | Subscription | `create_subscription(型, 名前, 関数, QoS)` | `create_subscription<型>(名前, QoS, 関数)` |

QoS に数を書くと、「確実に届ける、後から来た相手には渡さない、最新の N 個をためる」という設定になります。

## Python で書く

サンプル: [`hello_py/hello_py/talker.py`](../../examples/ros2_ws/src/hello_py/hello_py/talker.py)

```python
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


class Talker(Node):
    def __init__(self):
        super().__init__('talker')
        self.pub = self.create_publisher(String, 'chatter', 10)
        self.timer = self.create_timer(0.5, self.on_timer)
        self.count = 0

    def on_timer(self):
        msg = String()
        msg.data = f'こんにちは {self.count}'
        self.pub.publish(msg)
        self.get_logger().info(f'送信: {msg.data}')
        self.count += 1


def main():
    rclpy.init()
    node = Talker()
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

サンプル: [`hello_py/hello_py/listener.py`](../../examples/ros2_ws/src/hello_py/hello_py/listener.py)

```python
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


class Listener(Node):
    def __init__(self):
        super().__init__('listener')
        self.sub = self.create_subscription(String, 'chatter', self.on_message, 10)

    def on_message(self, msg):
        self.get_logger().info(f'受信: {msg.data}')


def main():
    rclpy.init()
    node = Listener()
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

## C++ で書く

サンプル: [`hello_cpp/src/talker.cpp`](../../examples/ros2_ws/src/hello_cpp/src/talker.cpp)

```cpp
#include <chrono>
#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

using namespace std::chrono_literals;

class Talker : public rclcpp::Node
{
public:
  Talker()
  : Node("talker")
  {
    pub_ = create_publisher<std_msgs::msg::String>("chatter", 10);
    timer_ = create_wall_timer(500ms, [this]() {on_timer();});
  }

private:
  void on_timer()
  {
    std_msgs::msg::String msg;
    msg.data = "こんにちは " + std::to_string(count_++);
    pub_->publish(msg);
    RCLCPP_INFO(get_logger(), "送信: %s", msg.data.c_str());
  }

  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  int count_ = 0;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<Talker>());
  rclcpp::shutdown();
  return 0;
}
```

サンプル: [`hello_cpp/src/listener.cpp`](../../examples/ros2_ws/src/hello_cpp/src/listener.cpp)

```cpp
#include <memory>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

class Listener : public rclcpp::Node
{
public:
  Listener()
  : Node("listener")
  {
    sub_ = create_subscription<std_msgs::msg::String>(
      "chatter", 10,
      [this](const std_msgs::msg::String & msg) {
        RCLCPP_INFO(get_logger(), "受信: %s", msg.data.c_str());
      });
  }

private:
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<Listener>());
  rclcpp::shutdown();
  return 0;
}
```

## 動かす

```bash
ros2 run hello_py talker       # 端末 1
ros2 run hello_cpp listener    # 端末 2
```

```text
[INFO] [1798239099.850135776] [listener]: 受信: こんにちは 6
[INFO] [1798239100.349878556] [listener]: 受信: こんにちは 7
```

途中の番号から始まっているのは、互いに見つけて購読がつながる前に送られた分が、届かないからです。[発見](discovery.md)

## コマンドで調べる

```bash
ros2 topic list -t              # 名前と型
ros2 topic echo /chatter        # 中身
ros2 topic hz /chatter          # 頻度
ros2 topic bw /image            # 通信量
ros2 topic info -v /chatter     # つながっている相手と QoS
ros2 topic pub -1 /chatter std_msgs/msg/String "{data: 'テスト'}"
```

`hz` の実行結果です。0.5 秒ごとに送っているので、2 Hz になっています。

```text
average rate: 2.000
	min: 0.500s max: 0.500s std dev: 0.00024s window: 4
```

## よく使う型

| 型 | 中身 |
|---|---|
| `geometry_msgs/msg/Twist` | 速度。`linear.x` が前進 [m/s]、`angular.z` が左回り [rad/s] |
| `sensor_msgs/msg/LaserScan` | 2D の距離センサ |
| `sensor_msgs/msg/PointCloud2` | 点群 |
| `sensor_msgs/msg/Image` | 画像 |
| `sensor_msgs/msg/Imu` | 加速度と角速度 |
| `nav_msgs/msg/Odometry` | 位置と速度の見積もり |

中身は `ros2 interface show geometry_msgs/msg/Twist` で見られます。既にある型を使うと、RViz2 などの道具がそのまま使えます。

## 注意点

- **購読を始める前のデータは届きません。** 必要なら [`TRANSIENT_LOCAL`](qos.md#後から来た相手にも渡す) を使います。
- 処理が追いつかないと、**古いものから捨てられます**。たまる数は depth です。[実測](qos.md#ためる数)
- C++ では、`create_subscription` の戻り値をメンバ変数に入れます。捨てると、購読がすぐ消えます。
- 同じトピックに 2 つのノードが送ると、混ざって届きます。`/cmd_vel` で起きると、ロボットがふらつきます。`ros2 topic info -v` で送り手の数を確かめます。
- 名前の打ち間違いは、エラーになりません。

## 発展

- depth を大きくすると取りこぼしは減りますが、**古いデータを処理し続ける**ことになります。制御には「最新の 1 個だけ」(depth 1)が向く場面が多くあります。
- 大きなデータの遅れの実測は[理論のページ](../basics/theory.md#1-遅れはどこで生まれるか)にあります。
