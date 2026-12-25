# 変換を出す、使う

## 出す側

サンプル: [`hello_py/hello_py/tf_broadcaster.py`](../../examples/ros2_ws/src/hello_py/hello_py/tf_broadcaster.py)

```python
import math

import rclpy
from geometry_msgs.msg import TransformStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from tf2_ros import TransformBroadcaster


class TfBroadcaster(Node):
    """odom から見た base_link を、半径 1 m の円に沿って動かす。"""

    def __init__(self):
        super().__init__('tf_broadcaster')
        self.broadcaster = TransformBroadcaster(self)
        self.start = self.get_clock().now()
        self.create_timer(0.05, self.on_timer)

    def on_timer(self):
        now = self.get_clock().now()
        angle = 0.5 * (now - self.start).nanoseconds * 1e-9
        t = TransformStamped()
        t.header.stamp = now.to_msg()
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_link'
        t.transform.translation.x = math.cos(angle)
        t.transform.translation.y = math.sin(angle)
        yaw = angle + math.pi / 2
        t.transform.rotation.z = math.sin(yaw / 2)
        t.transform.rotation.w = math.cos(yaw / 2)
        self.broadcaster.sendTransform(t)


def main():
    rclpy.init()
    node = TfBroadcaster()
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

- `header.frame_id` が親、`child_frame_id` が子です。
- `stamp` に時刻を入れ忘れると、0 になり、使えません。
- 固定の変換には `StaticTransformBroadcaster` を使います。

## 使う側

サンプル: [`hello_py/hello_py/tf_listener.py`](../../examples/ros2_ws/src/hello_py/hello_py/tf_listener.py)

```python
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from tf2_ros import Buffer, TransformException, TransformListener


class TfListener(Node):
    def __init__(self):
        super().__init__('tf_listener')
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.create_timer(1.0, self.on_timer)

    def on_timer(self):
        try:
            t = self.buffer.lookup_transform('odom', 'laser', Time())
        except TransformException as e:
            self.get_logger().warn(f'変換を得られません: {e}')
            return
        p = t.transform.translation
        self.get_logger().info(f'odom から見た laser: x={p.x:.2f} y={p.y:.2f} z={p.z:.2f}')


def main():
    rclpy.init()
    node = TfListener()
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

`lookup_transform(target, source, time)` は、**source の座標を target の座標に直す変換**を返します。これは「target から見た source の位置と向き」と同じです。

動かしてみます。

```bash
ros2 launch hello_bringup robot.launch.py rviz:=false
ros2 run hello_py tf_listener
```

```text
[WARN] [tf_listener]: 変換を得られません: "laser" passed to lookupTransform argument source_frame does not exist.
[INFO] [tf_listener]: odom から見た laser: x=0.18 y=0.99 z=0.21
[INFO] [tf_listener]: odom から見た laser: x=-0.32 y=0.95 z=0.21
```

**最初の失敗は正常です。** まだ変換が届いていないからです。例外を受け止め、次の回で試します。

## 点を変換する

```python
import tf2_geometry_msgs   # これを import すると、PointStamped などを変換できる
from geometry_msgs.msg import PointStamped
from rclpy.duration import Duration

p = PointStamped()
p.header = scan.header          # 測ったときの座標系と時刻
p.point.x = 2.0
p_map = self.buffer.transform(p, 'map', timeout=Duration(seconds=0.1))
```

## どの時刻を頼むか

| 頼み方 | 意味 | 使いどころ |
|---|---|---|
| `Time()`(0) | **ある中で最も新しい** | 今の位置をだいたい知りたい |
| `msg.header.stamp` | **測ったとき** | センサのデータを変換する |
| `now()` | ちょうど今 | **たいてい失敗する** |

### 実際の動き

50 ms ごとに変換を出しながら、時刻を変えて頼んだ結果です。

| 頼んだ時刻 | 結果 |
|---|---|
| 購読を始めた直後 | `LookupException`(まだ何も届いていない) |
| `Time()` | 成功 |
| 今 | `ExtrapolationException` ... into the **future** |
| 0.2 秒前 | 成功 |
| 60 秒前 | `ExtrapolationException` ... into the **past** |
| 名前を `lazer` と間違えた | `LookupException` ... does not exist |

「今」が失敗するのは、変換が届くまでに少し時間がかかり、**まだ今の分がない**からです。tf2 は、先の値を予想しません。間の値は補間します。

## エラーの読み方

| エラー | 原因 | 直し方 |
|---|---|---|
| `... does not exist` | 名前の間違い、まだ届いていない | `view_frames` で木を見る |
| `extrapolation into the future` | 今すぎる時刻を頼んだ、PC の時計のずれ | `timeout` を付ける、時計を合わせる |
| `extrapolation into the past` | 古すぎる(標準では 10 秒分だけ覚えている) | 処理を速くする |
| `not part of the same tree` | 木が 2 つに分かれている | 間をつなぐ変換を出す |

## 内部コード

読み方は[「内部コード」の読み方](../basics/prerequisites.md#内部コードの読み方)で説明しています。固定の変換だけ `transient_local()` になっています。

出典: [`tf2_ros/include/tf2_ros/qos.hpp` L39–L71](https://github.com/ros2/geometry2/blob/0.25.19/tf2_ros/include/tf2_ros/qos.hpp#L39-L71)

```cpp
class TF2_ROS_PUBLIC DynamicListenerQoS : public rclcpp::QoS
{
public:
  explicit DynamicListenerQoS(size_t depth = 100)
  : rclcpp::QoS(depth) {}
};

class TF2_ROS_PUBLIC DynamicBroadcasterQoS : public rclcpp::QoS
{
public:
  explicit DynamicBroadcasterQoS(size_t depth = 100)
  : rclcpp::QoS(depth) {}
};

class TF2_ROS_PUBLIC StaticListenerQoS : public rclcpp::QoS
{
public:
  explicit StaticListenerQoS(size_t depth = 100)
  : rclcpp::QoS(depth)
  {
    transient_local();
  }
};

class TF2_ROS_PUBLIC StaticBroadcasterQoS : public rclcpp::QoS
{
public:
  explicit StaticBroadcasterQoS(size_t depth = 1)
  : rclcpp::QoS(depth)
  {
    transient_local();
  }
};
```

## 注意点

- `TransformListener` は、**作ってすぐ捨てない**でメンバ変数に入れます。
- rclpy で `timeout` を付けて待つと、その間 `spin` が止まります。待っている間に変換を受け取れるよう、`TransformListener(buffer, node, spin_thread=True)` を使うか、待たずに次の回で試します。
- シミュレーションでは `use_sim_time` を全ノードでそろえます。混ざると、時刻が大きく離れて必ず失敗します。

## 発展

- 移動しながら測ったデータでは、時刻のずれがそのまま位置の誤差になります。角速度 1 rad/s で回っているとき、50 ms のずれは 0.05 rad、10 m 先では約 0.5 m です(数値例)。`header.stamp` を正しく入れることが、精度に直結します。
