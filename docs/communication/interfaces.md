# メッセージの作り方

トピック、サービス、アクションの型を、まとめて**インターフェース**と呼びます。まず既製の型を探し、なければ自分で作ります。

## イメージ

**申込用紙のひな型**です。欄の名前と種類を決めておけば、誰が書いても、誰が読んでも同じ意味になります。

## 既製の型を探す

```bash
ros2 interface list | grep -i battery
ros2 interface show sensor_msgs/msg/BatteryState
```

| パッケージ | 中身 |
|---|---|
| `std_msgs` | 文字列、数など。意味を持たないので、試すとき向け |
| `geometry_msgs` | 位置、姿勢、速度、力 |
| `sensor_msgs` | センサ |
| `nav_msgs` | 地図、経路、オドメトリ |
| `std_srvs` | `Trigger`(実行するだけ)、`SetBool`(オンとオフ) |

## 書き方

サンプル: [`hello_interfaces/msg/Battery.msg`](../../examples/ros2_ws/src/hello_interfaces/msg/Battery.msg)

```text
# 電池の状態
std_msgs/Header header
float32 percentage   # 残量。0.0 から 100.0
bool charging        # 充電中なら true
```

| 書き方 | 意味 |
|---|---|
| `float32 x` | 小数。整数は `int32` など、真偽は `bool`、文字は `string` |
| `int32 x 5` | 既定値が 5 |
| `int32 MAX=10` | 定数。大文字 |
| `float64[] a` | 長さの変わる配列 |
| `float64[3] a` | 長さ 3 の配列 |
| `float64[<=10] a` | 最大 10 個の配列 |
| `geometry_msgs/Point p` | 他のパッケージの型 |

- 項目の名前は**小文字、数字、`_`** です。`myValue` は使えません。
- ファイル名は `Battery.msg` のように大文字で始めます。
- 単位を必ずコメントに書きます。

## パッケージを作る

**C++ (`ament_cmake`) のパッケージ**にします。Python だけのパッケージでは作れません。型だけのパッケージを分けておくと、使う側は余計な依存を持たずに済みます。

サンプル: [`hello_interfaces/CMakeLists.txt`](../../examples/ros2_ws/src/hello_interfaces/CMakeLists.txt)

```cmake
cmake_minimum_required(VERSION 3.8)
project(hello_interfaces)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/Battery.msg"
  "srv/SetSpeed.srv"
  "action/Countdown.action"
  DEPENDENCIES std_msgs
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()
```

サンプル: [`hello_interfaces/package.xml`](../../examples/ros2_ws/src/hello_interfaces/package.xml)

```xml
<?xml version="1.0"?>
<package format="3">
  <name>hello_interfaces</name>
  <version>0.1.0</version>
  <description>サンプルで使うメッセージ、サービス、アクションの定義</description>
  <maintainer email="user@example.com">user</maintainer>
  <license>Apache-2.0</license>

  <buildtool_depend>ament_cmake</buildtool_depend>
  <buildtool_depend>rosidl_default_generators</buildtool_depend>
  <depend>std_msgs</depend>
  <exec_depend>rosidl_default_runtime</exec_depend>
  <member_of_group>rosidl_interface_packages</member_of_group>

  <export>
    <build_type>ament_cmake</build_type>
  </export>
</package>
```

`<member_of_group>` を忘れると、型として認識されません。

## 使う

```python
from hello_interfaces.msg import Battery
from hello_interfaces.srv import SetSpeed
from hello_interfaces.action import Countdown
```

```cpp
#include "hello_interfaces/msg/battery.hpp"
#include "hello_interfaces/srv/set_speed.hpp"      // SetSpeed は set_speed になる
#include "hello_interfaces/action/countdown.hpp"
```

ビルドして `source` した後、確かめます。

```bash
ros2 interface show hello_interfaces/msg/Battery
```

## 注意点

- 型を変えたら、**使う側も全部ビルドし直します**。古い型のノードとは通信できません。
- 作った型を Python で使うには、`source install/setup.bash` が必要です。
- 記録した rosbag は、型を変えると読めなくなることがあります。
- 同じパッケージの中の型を C++ で使うときは、`rosidl_get_typesupport_target` が必要です。分けておけば不要です。

## 発展

- 型は、ノードどうしの**契約**です。項目を消したり意味を変えたりすると、全員に影響します。Humble には版の違う型をつなぐ仕組みがないので、最初に時刻(`header`)と単位を考えておくと、後で困りにくくなります。
