# コードの移行

ROS 1 と ROS 2 の書き方を並べます。ROS 2 の側は、[サンプル](../basics/workspace-and-packages.md#このドキュメントのサンプル)でビルドして動かしたものと同じ書き方です。ROS 1 の側は実行していません。

## 進め方

1. **ROS に触れない計算を、関数やクラスに切り出す**(ROS 1 のうちに行う)。
2. メッセージのパッケージを移す。
3. 依存の少ないノードから移す。
4. launch とパラメータのファイルを移す。
5. QoS、時刻、スレッドを見直す。

1 番をしておくと、残りは通信の部分だけになります。

## Python

```python
# ROS 1
import rospy
from std_msgs.msg import String

def callback(msg):
    rospy.loginfo(msg.data)

rospy.init_node('talker')
pub = rospy.Publisher('chatter', String, queue_size=10)
rospy.Subscriber('other', String, callback)
speed = rospy.get_param('~speed', 0.5)
rate = rospy.Rate(2)
while not rospy.is_shutdown():
    pub.publish('こんにちは')
    rate.sleep()
```

```python
# ROS 2
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class Talker(Node):
    def __init__(self):
        super().__init__('talker')
        self.pub = self.create_publisher(String, 'chatter', 10)
        self.create_subscription(String, 'other', self.callback, 10)
        self.declare_parameter('speed', 0.5)
        self.speed = self.get_parameter('speed').value
        self.create_timer(0.5, self.on_timer)

    def callback(self, msg):
        self.get_logger().info(msg.data)

    def on_timer(self):
        self.pub.publish(String(data='こんにちは'))

rclpy.init()
rclpy.spin(Talker())
```

| ROS 1 | ROS 2 |
|---|---|
| どこからでも `rospy.` で呼ぶ | **ノードのメソッド**で呼ぶ |
| `while` と `rate.sleep()` | **タイマー** |
| rospy は `spin` しなくても受信する | `spin` しないと何も起きない |
| `pub.publish('文字')` | メッセージを作って渡す |

## C++

| ROS 1 | ROS 2 |
|---|---|
| `#include <std_msgs/String.h>` | `#include "std_msgs/msg/string.hpp"` |
| `std_msgs::String` | `std_msgs::msg::String` |
| `ros::NodeHandle nh;` | `rclcpp::Node` を継承する |
| `nh.advertise<T>("t", 10)` | `create_publisher<T>("t", 10)` |
| `nh.subscribe("t", 10, cb)` | `create_subscription<T>("t", 10, cb)` |
| `nh.createTimer(ros::Duration(0.5), cb)` | `create_wall_timer(500ms, cb)` |
| `ROS_INFO("...")` | `RCLCPP_INFO(get_logger(), "...")` |
| `ros::Time::now()` | `now()` |
| `ros::ok()` | `rclcpp::ok()` |
| `boost::shared_ptr` | `std::shared_ptr` |

戻り値の `SharedPtr` は、**メンバ変数に入れて持ち続けます**。捨てると、その場で購読やタイマーが消えます。

全体は[最初のプログラム](../programming/README.md)にあります。

## サービス

| | ROS 1 | ROS 2 |
|---|---|---|
| Python のサーバー | `def cb(req): return Res(...)` | `def cb(self, request, response): return response` |
| C++ のサーバー | `bool cb(Req &, Res &)` | 戻り値なし。成否は応答の中身で表す |
| 呼び出し | 応答まで待つ | **非同期**が基本。`call_async()` / `async_send_request()` |

## メッセージの定義

| ROS 1 | ROS 2 |
|---|---|
| `Header header` | `std_msgs/Header header`(パッケージ名が必要) |
| `time stamp` | `builtin_interfaces/Time stamp` |
| `duration d` | `builtin_interfaces/Duration d` |
| 項目名は自由 | **小文字と `_`**。`myValue` は使えない |
| 定数は自由 | **大文字と `_`** |
| `secs`、`nsecs` | `sec`、`nanosec` |
| `header.seq` | なくなった |

項目に既定値を書けるようになりました (`int32 x 5`)。[メッセージの作り方](../communication/interfaces.md)

## launch

```xml
<!-- ROS 1 -->
<launch>
  <arg name="ns" default="robot1"/>
  <node pkg="hello" type="talker" name="talker" ns="$(arg ns)" output="screen">
    <param name="speed" value="0.5"/>
    <remap from="chatter" to="talk"/>
  </node>
</launch>
```

```xml
<!-- ROS 2 (XML) -->
<launch>
  <arg name="ns" default="robot1"/>
  <node pkg="hello" exec="talker" name="talker" namespace="$(var ns)" output="screen">
    <param name="speed" value="0.5"/>
    <remap from="chatter" to="talk"/>
  </node>
</launch>
```

| ROS 1 | ROS 2 (XML) |
|---|---|
| `type=` | `exec=` |
| `ns=` | `namespace=` |
| `$(arg x)` | `$(var x)` |
| `$(find pkg)` | `$(find-pkg-share pkg)` |
| `<rosparam file="...">` | `<param from="..."/>` |

`$(find-pkg-share)` は**インストールした場所**を指します。Python で書く方法は [launch](../launch/README.md) にあります。

## パラメータのファイル

```yaml
# ROS 1
speed: 0.5
```

```yaml
# ROS 2
param_node:              # ノード名
  ros__parameters:       # 決まり文句。下線は 2 つ
    speed: 0.5
```

全ノードに渡すなら、ノード名を `/**` にします。

## CMakeLists.txt

| catkin | ament_cmake |
|---|---|
| `find_package(catkin REQUIRED COMPONENTS roscpp std_msgs)` | `find_package(rclcpp REQUIRED)` と、1 つずつ |
| `target_link_libraries(x ${catkin_LIBRARIES})` | `ament_target_dependencies(x rclcpp std_msgs)` |
| `catkin_package(...)` | `ament_export_dependencies(...)` など |
| `add_message_files` + `generate_messages` | `rosidl_generate_interfaces` |
| なし | 最後に `ament_package()` |
| 開発中は install しなくても動く (devel) | **install しないと動かない** |

`package.xml` は format 3 にし、`<export><build_type>ament_cmake</build_type></export>` を加えます。

## 移した後に確かめること

- [ ] センサの購読を `qos_profile_sensor_data` / `rclcpp::SensorDataQoS()` にしたか
- [ ] latch していたトピックは、**両側**を `TRANSIENT_LOCAL` にしたか
- [ ] コールバックの中で待っていないか
- [ ] 使うパラメータを全部宣言したか。`0.5` を `1` と書いていないか([型の違い](../communication/parameter.md#型に厳しい))
- [ ] `use_sim_time` を全ノードに渡したか
- [ ] launch、URDF、設定のファイルをインストールしたか
