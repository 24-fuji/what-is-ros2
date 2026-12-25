# 最初のプログラム

自分のパッケージを作り、talker を動かすところまで進みます。

## はじめての人へ

ノードを書く手順は、いつも同じ 4 つです。

1. `Node` を**継承**したクラスを作る。
2. `__init__`(C++ ではコンストラクタ)で、Publisher、Subscription、タイマーなどを**作る**。
3. それぞれの**コールバック**を書く。
4. `main` で `init` → `spin` → `shutdown` を呼ぶ。

## Python と C++ のどちらを使うか

| | Python (rclpy) | C++ (rclcpp) |
|---|---|---|
| 書きやすさ | ◎ | △ |
| 速さ | △ | ◎ |
| 向いている仕事 | 試作、全体の段取り、機械学習 | 制御、画像や点群、ドライバ |
| ビルド | ほぼ不要 | 必要 |

迷ったら Python で始め、遅い部分だけを C++ にします。混ぜて使えます。

## Python で作る

```bash
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python my_py_pkg --dependencies rclpy std_msgs
```

`my_py_pkg/my_py_pkg/talker.py` を作ります。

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

`setup.py` の `entry_points` に 1 行加えます。

```python
'console_scripts': [
    'talker = my_py_pkg.talker:main',
],
```

ビルドして動かします。

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select my_py_pkg
source install/setup.bash
ros2 run my_py_pkg talker
```

```text
[INFO] [1798239096.870964013] [talker]: 送信: こんにちは 0
[INFO] [1798239097.350538499] [talker]: 送信: こんにちは 1
```

角括弧の中は、重要度、時刻(1970 年からの秒)、ノード名です。

## C++ で作る

```bash
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_cmake my_cpp_pkg --dependencies rclcpp std_msgs
```

`my_cpp_pkg/src/talker.cpp` を作ります。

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

`CMakeLists.txt` の `ament_package()` より前に加えます。

```cmake
add_executable(talker src/talker.cpp)
ament_target_dependencies(talker rclcpp std_msgs)
install(TARGETS talker DESTINATION lib/${PROJECT_NAME})
```

```bash
cd ~/ros2_ws
colcon build --packages-select my_cpp_pkg
source install/setup.bash
ros2 run my_cpp_pkg talker
```

## 1 行ずつ

| Python | 意味 |
|---|---|
| `super().__init__('talker')` | ノードの名前を決める |
| `create_publisher(String, 'chatter', 10)` | 型、トピック名、ためる数 |
| `create_timer(0.5, self.on_timer)` | 0.5 秒ごとに呼んでもらう |
| `rclpy.init()` | ROS 2 を使い始める |
| `rclpy.spin(node)` | コールバックを待って、呼び続ける |
| `except (KeyboardInterrupt, ExternalShutdownException)` | `Ctrl+C` や、外からの終了で静かに終わる |
| `rclpy.try_shutdown()` | 後片付け。既に終わっていても失敗しない |

## この章のページ

| ページ | 内容 |
|---|---|
| [CMake と setup.py](cmake-and-setup.md) | ビルドの設定、ファイルのインストール |
| [ログ](logging.md) | 表示と重要度 |
| [時刻とタイマー](time-and-timer.md) | 時計の種類、シミュレーションの時刻 |
| [テスト](testing.md) | 単体の試験、ノードの試験 |

トピック以外の書き方は[通信](../communication/README.md)の各ページにあります。

## 注意点

- ファイルに `test.py`、`string.py` のような、標準のライブラリと同じ名前を付けないでください。
- コンストラクタの中で `spin` したり、長く待ったりしないでください。
- C++ のコンストラクタの中で `shared_from_this()` は使えません。
