# ros2 コマンド

端末から ROS 2 の様子を調べ、動かす道具です。

## 覚え方

```text
ros2 <種類> <動作> <名前>
     topic   echo   /chatter
```

`Tab` キーで候補が出ます。分からなければ `ros2 topic --help` です。

## 一覧 (Humble)

| 種類 | 主な動作 |
|---|---|
| `run`、`launch` | 動かす |
| `node` | `list`、`info` |
| `topic` | `list`、`echo`、`info`、`hz`、`bw`、`delay`、`pub`、`type`、`find` |
| `service` | `list`、`call`、`type`、`find` |
| `action` | `list`、`info`、`send_goal` |
| `param` | `list`、`get`、`set`、`describe`、`dump`、`load`、`delete` |
| `interface` | `list`、`show`、`package`、`packages`、`proto` |
| `pkg` | `create`、`list`、`executables`、`prefix`、`xml` |
| `bag` | `record`、`play`、`info`、`convert`、`reindex` |
| `lifecycle` | `nodes`、`get`、`set`、`list` |
| `component` | `list`、`load`、`unload`、`types`、`standalone` |
| `doctor` | 環境の点検。`--report` で詳しく |
| `daemon` | `start`、`stop`、`status` |
| `multicast` | `send`、`receive` |

`ros2 service echo` のような、後の版で加わった動作は、Humble にはありません。

## 値の書き方

YAML で書きます。

```bash
ros2 topic pub -1 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}, angular: {z: 0.0}}"
```

- 書かなかった項目は 0 や空になります。
- `:` の後ろに**空白**が必要です。
- ひな型は `ros2 interface proto geometry_msgs/msg/Twist` で出せます。

## echo の便利な使い方

```bash
ros2 topic echo /odom --field pose.pose.position     # 一部だけ
ros2 topic echo /scan --no-arr                       # 配列の中身を省く
ros2 topic echo /odom --csv > odom.csv               # CSV で保存
ros2 topic echo /scan --once
```

## 届かないときの手順

1. `ros2 node list` — 両方のノードが見えるか
2. `ros2 topic list -t` — 名前と型が合っているか
3. `ros2 topic info -v /名前` — 送り手と受け手の数、QoS
4. `ros2 topic hz /名前` — 流れているか

それぞれの直し方は[困ったとき](../reference/troubleshooting.md#届かない)にあります。

## 注意点

- 端末ごとに `source` が必要です。自作の型を `echo` するにも、自分のワークスペースの `source` が必要です。
- `echo` は**相手の QoS に合わせる**ので、見えても QoS が合っているとは限りません。[QoS](../communication/qos.md#届かないときの調べ方)
- 表示が古いときは `ros2 daemon stop` を試します。`<Fault 1: "<class 'RuntimeError'>:!rclpy.ok()">` と出たときも、これで直ります。
- `ros2 topic pub` は、実際のロボットにも命令を送ります。`/cmd_vel` に送る前に、周りの安全と `ROS_DOMAIN_ID` を確かめます。
