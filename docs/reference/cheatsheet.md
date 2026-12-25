# 早見表

ROS 2 Humble 用です。

## 準備

```bash
source /opt/ros/humble/setup.bash       # 端末ごとに
source ~/ros2_ws/install/setup.bash     # 自分のワークスペース
export ROS_DOMAIN_ID=5                  # 0〜101。人と分ける
```

## 作る、ビルドする

```bash
ros2 pkg create --build-type ament_python my_pkg --dependencies rclpy std_msgs
ros2 pkg create --build-type ament_cmake  my_pkg --dependencies rclcpp std_msgs
rosdep install --from-paths src --ignore-src -y
colcon build --symlink-install
colcon build --packages-select my_pkg --cmake-args -DCMAKE_BUILD_TYPE=Release
colcon test && colcon test-result --verbose
```

## 動かす

```bash
ros2 run pkg exe --ros-args -r __node:=name -r __ns:=/ns -r old:=new -p x:=1.0 --params-file f.yaml
ros2 launch pkg file.launch.py arg:=value
```

## 調べる

```bash
ros2 node list
ros2 topic list -t
ros2 topic info -v /t
ros2 topic echo /t
ros2 topic hz /t
ros2 interface show 型
ros2 param list /node
ros2 doctor
rqt_graph
ros2 run tf2_ros tf2_echo map base_link
```

## 送る

```bash
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}}"
ros2 service call /s std_srvs/srv/Trigger "{}"
ros2 action send_goal --feedback /a pkg/action/A "{x: 1}"
ros2 param set /node x 1.0
```

## 記録

```bash
ros2 bag record -o name /t1 /t2
ros2 bag play name --clock
```

## Python

```python
self.create_publisher(Msg, 'topic', 10)
self.create_subscription(Msg, 'topic', self.cb, qos_profile_sensor_data)
self.create_timer(0.1, self.cb)
self.create_service(Srv, 'name', self.cb)              # cb(request, response) -> response
self.create_client(Srv, 'name').call_async(request)    # コールバックの中で待たない
self.declare_parameter('x', 1.0)
self.get_parameter('x').value
self.get_clock().now().to_msg()
self.get_logger().info('...')
```

## C++

```cpp
create_publisher<Msg>("topic", 10);
create_subscription<Msg>("topic", rclcpp::SensorDataQoS(), callback);   // 戻り値はメンバに入れる
create_wall_timer(100ms, callback);
create_service<Srv>("name", callback);
create_client<Srv>("name")->async_send_request(request);
declare_parameter("x", 1.0);
get_parameter("x").as_double();
now();
RCLCPP_INFO(get_logger(), "%.2f", x);
```

## 環境変数

| 変数 | 意味 |
|---|---|
| `ROS_DOMAIN_ID` | グループの番号 |
| `ROS_LOCALHOST_ONLY` | 1 で、この PC の中だけ |
| `RMW_IMPLEMENTATION` | DDS の実装 |
| `ROS_LOG_DIR` | ログの置き場所 |
| `RCUTILS_COLORIZED_OUTPUT` | ログの色 |
| `ROS_DISCOVERY_SERVER` | Discovery Server の場所 |
