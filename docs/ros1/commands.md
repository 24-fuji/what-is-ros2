# コマンドの対応表

ROS 2 では、`ros2` の後に種類を付ける形にそろいました。右側は Humble の `ros2 --help` で確かめています。

## 動かす、調べる

| やりたいこと | ROS 1 | ROS 2 |
|---|---|---|
| 中央を起動する | `roscore` | 不要 |
| ノードを動かす | `rosrun pkg node` | `ros2 run pkg node` |
| まとめて動かす | `roslaunch pkg file.launch` | `ros2 launch pkg file.launch.py` |
| ノードの一覧 | `rosnode list` | `ros2 node list` |
| ノードの詳細 | `rosnode info /n` | `ros2 node info /n` |
| ノードを止める | `rosnode kill /n` | **なし**。`Ctrl+C` などで止める |
| 問題を探す | `roswtf` | `ros2 doctor`(`ros2 wtf` でも同じ) |

## トピック、サービス、アクション

| やりたいこと | ROS 1 | ROS 2 |
|---|---|---|
| 一覧 | `rostopic list` | `ros2 topic list` |
| 中身を見る | `rostopic echo /t` | `ros2 topic echo /t` |
| 1 回だけ見る | `rostopic echo -n1 /t` | `ros2 topic echo --once /t` |
| 頻度 | `rostopic hz /t` | `ros2 topic hz /t` |
| 詳細 | `rostopic info /t` | `ros2 topic info -v /t`(`-v` で QoS も出る) |
| 送る | `rostopic pub -r 10 /t 型 値` | `ros2 topic pub -r 10 /t 型 値` |
| サービスを呼ぶ | `rosservice call /s 値` | `ros2 service call /s 型 値`(**型が必要**) |
| アクションを頼む | (axclient などの GUI) | `ros2 action send_goal /a 型 値` |

## パラメータと型

| やりたいこと | ROS 1 | ROS 2 |
|---|---|---|
| 一覧 | `rosparam list` | `ros2 param list` |
| 読む | `rosparam get /p` | `ros2 param get /node p` |
| 変える | `rosparam set /p 値` | `ros2 param set /node p 値` |
| 書き出す | `rosparam dump f.yaml` | `ros2 param dump /node > f.yaml` |
| 読み込む | `rosparam load f.yaml` | `ros2 param load /node f.yaml` |
| 型の中身 | `rosmsg show`、`rossrv show` | `ros2 interface show` |

## 記録、ビルド、GUI

| やりたいこと | ROS 1 | ROS 2 |
|---|---|---|
| 記録 | `rosbag record -a` | `ros2 bag record -a` |
| 再生 | `rosbag play f.bag` | `ros2 bag play フォルダー` |
| ビルド | `catkin_make`、`catkin build` | `colcon build` |
| 依存を入れる | `rosdep install ...` | 同じ |
| パッケージを作る | `catkin_create_pkg` | `ros2 pkg create` |
| パッケージの場所 | `rospack find pkg` | `ros2 pkg prefix pkg` |
| パッケージへ移動 | `roscd pkg` | `colcon_cd pkg`(設定が必要) |
| 可視化 | `rviz` | `rviz2` |
| 座標の確認 | `rosrun tf tf_echo a b` | `ros2 run tf2_ros tf2_echo a b` |
| 座標の木 | `rosrun tf view_frames` | `ros2 run tf2_tools view_frames` |
| グラフ | `rqt_graph` | `rqt_graph` |

## 引数の付け方

| | ROS 1 | ROS 2 |
|---|---|---|
| 名前を変える | `chatter:=/new` | `--ros-args -r chatter:=/new` |
| パラメータ | `_speed:=0.5` | `--ros-args -p speed:=0.5` |
| ノード名 | `__name:=foo` | `--ros-args -r __node:=foo` |
| 名前空間 | `__ns:=/robot1` | `--ros-args -r __ns:=/robot1` |

ROS 2 では **`--ros-args` を忘れると、ただの引数として扱われ、効きません**。

## 型の名前

`std_msgs/String` は `std_msgs/msg/String` になりました。間に `msg`、`srv`、`action` が入ります。

よく使うコマンドは[早見表](../reference/cheatsheet.md)にまとめてあります。
