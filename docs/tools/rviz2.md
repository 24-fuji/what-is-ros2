# RViz2

ロボットが**見ているもの、考えていること**を 3D で表示します。

## 開く

```bash
rviz2
ros2 launch hello_bringup robot.launch.py    # サンプル。設定を読み込んで開く
```

![RViz2](../images/tools/rviz2.png)

## 使い方

1. 左上の **Global Options → Fixed Frame** を、存在する座標系(`map`、`odom`、`base_link`)にする。
2. 左下の **Add** で、見たいものを加える。**By topic** のタブから選ぶと、型を間違えない。
3. **File → Save Config As** で保存する。次は `rviz2 -d ファイル` で開ける。

**最初にすることは、いつも Fixed Frame の設定です。** ここが間違っていると、何も出ません。

## よく使う表示

| 表示 | 型 |
|---|---|
| RobotModel | `robot_description` |
| TF | 座標系 |
| LaserScan、PointCloud2 | 距離センサ、点群 |
| Map | `nav_msgs/msg/OccupancyGrid` |
| Path、Odometry | 経路、位置 |
| Marker、MarkerArray | 自分で描く矢印や箱。**考えを見せる**のに便利 |

## 出ないとき

左の一覧で、赤や黄色の項目を開くと理由が書いてあります。

| 表示 | 原因 |
|---|---|
| `Fixed Frame [map] does not exist` | その座標系を誰も出していない。`odom` などに変える |
| `No messages received` | トピック名か **QoS** が違う |
| RobotModel が出ない | Description Topic の Durability を **Transient Local** にする |
| 地図が出ない | Map の Durability を **Transient Local** にする |
| LaserScan が出ない | Reliability を **Best Effort** にする |
| データはあるのに一瞬で消える、出ない | 時刻のずれ。`use_sim_time` をそろえる |

QoS は、各表示の **Topic** を開いた中で変えられます。

## 注意点

- 記録やシミュレーションの時刻を使うときは `rviz2 --ros-args -p use_sim_time:=true` で開きます。
- 仮想マシンや WSL2 で画面が崩れたり落ちたりするときは、`LIBGL_ALWAYS_SOFTWARE=1 rviz2` を試します。遅くなりますが、GPU の問題を避けられます。
- RViz2 自身も通信をします。無線で点群を見ると、ロボットの回線を圧迫します。
