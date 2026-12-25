# QoS

QoS (Quality of Service) は、データの**届け方の設定**です。**送る側と受ける側の設定が合わないと、データは 1 つも届きません。** ROS 1 にはなかった失敗で、つまずく人が最も多い所です。

## イメージ

**郵便の種類**です。普通郵便は速くて安いですが、なくなることがあります。書留は確実ですが、手間がかかります。

受け取る人が「書留でないと受け取らない」と言い、送る人が普通郵便しか使わなければ、手紙は届きません。

## 主な 4 つ

| 項目 | 選べる値 | 意味 |
|---|---|---|
| Reliability(信頼性) | `RELIABLE` | 届くまで送り直す |
| | `BEST_EFFORT` | 送りっぱなし |
| Durability(持続性) | `VOLATILE` | 後から来た相手には渡さない |
| | `TRANSIENT_LOCAL` | 後から来た相手にも、前の分を渡す |
| History(履歴) | `KEEP_LAST` | 最新の depth 個をためる |
| | `KEEP_ALL` | 全部ためる(上限は DDS の設定) |
| Depth | 数 | `KEEP_LAST` でためる数 |

## 合う組み合わせ

**受ける側の要求が、送る側の提供より厳しいとつながりません。** 次の表は、実際に 6 個のデータを送って確かめた結果です(先に 0〜2 を送り、購読してから 3〜5 を送った)。

### 信頼性

| 送る側 | 受ける側 | 届いたデータ |
|---|---|---|
| RELIABLE | RELIABLE | 3、4、5 |
| RELIABLE | BEST_EFFORT | 3、4、5 |
| **BEST_EFFORT** | **RELIABLE** | **なし** |
| BEST_EFFORT | BEST_EFFORT | 3、4、5 |

### 持続性

| 送る側 | 受ける側 | 届いたデータ |
|---|---|---|
| VOLATILE | VOLATILE | 3、4、5 |
| **VOLATILE** | **TRANSIENT_LOCAL** | **なし** |
| TRANSIENT_LOCAL | VOLATILE | 3、4、5 |
| TRANSIENT_LOCAL | TRANSIENT_LOCAL | **0、1、2**、3、4、5 |

合わないときは、両方のノードに警告が出ます。

```text
[WARN] [listener]: New publisher discovered on topic '/scan', offering incompatible QoS. No messages will be received from it. Last incompatible policy: RELIABILITY
```

## よくある形

| 用途 | 設定 | Python | C++ |
|---|---|---|---|
| 普通 | RELIABLE、VOLATILE、10 | `10` | `10` |
| センサ | BEST_EFFORT、VOLATILE、5 | `qos_profile_sensor_data` | `rclcpp::SensorDataQoS()` |
| 地図、設定(めったに変わらない) | RELIABLE、TRANSIENT_LOCAL、1 | 下を見る | `rclcpp::QoS(1).transient_local()` |

```python
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data

self.create_subscription(LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
self.create_publisher(OccupancyGrid, 'map', latched)
```

センサのドライバには `BEST_EFFORT` で送るものが多くあります。**センサを受ける側は `qos_profile_sensor_data`** にしておくと、どちらの相手ともつながります。

## 届かないときの調べ方

```bash
ros2 topic info -v /scan
```

送る側 (`PUBLISHER`) と受ける側 (`SUBSCRIPTION`) の `Reliability` と `Durability` を見比べます。`History (Depth)` は、Fast DDS では `UNKNOWN` と出ます。故障ではありません。

> **`ros2 topic echo` で見えるのに、自分のノードに届かない**ことがあります。`echo` は、**相手の QoS を調べて自分を合わせる**からです。`echo` で見えることは、QoS が合っている証拠になりません。

## 後から来た相手にも渡す

`TRANSIENT_LOCAL` で渡る数は、**両側の depth の小さいほう**で決まりました。先に 0〜2 を送ってから購読した実測です。

| 送る側の depth | 受ける側の depth | 渡った過去のデータ |
|---|---|---|
| 10 | 10 | 0、1、2 |
| 1 | 10 | 2 |
| 10 | 1 | 2 |

送る側のノードが**終わっていると、渡せません**。ためているのは送る側だからです。

## ためる数

20 個を続けて送り、受ける側は後からまとめて処理した結果です。

| 受ける側の depth | 処理できたデータ |
|---|---|
| 1 | 19 |
| 5 | 15〜19 |
| 10 | 10〜19 |

`RELIABLE` でも、**処理が追いつかなければ古いものから捨てられます**。「確実」なのは、受ける側の棚に届くところまでです。

## その他の項目

| 項目 | 意味 | 使いどころ |
|---|---|---|
| Deadline | この間隔より短く届くはず、という約束 | センサの停止に気付く |
| Lifespan | データの有効期限。過ぎたら捨てる | 古い命令を実行しない |
| Liveliness | 送る側が生きているかの確認 | ノードの停止に気付く |

これらも、合わないとつながりません。Deadline の実測です。

| 送る側 | 受ける側 | つながるか |
|---|---|---|
| 指定なし | 100 ms | **つながらない** |
| 50 ms | 100 ms | つながる |
| 200 ms | 100 ms | **つながらない** |

「100 ms 以内に欲しい」と言う相手には、100 ms 以内に送ると約束する必要があります。

## 内部コード

読み方は[「内部コード」の読み方](../basics/prerequisites.md#内部コードの読み方)で説明しています。既定とセンサ用の設定です。

出典: [`rmw/include/rmw/qos_profiles.h` L25–L36](https://github.com/ros2/rmw/blob/6.1.2/rmw/include/rmw/qos_profiles.h#L25-L36)

```c
static const rmw_qos_profile_t rmw_qos_profile_sensor_data =
{
  RMW_QOS_POLICY_HISTORY_KEEP_LAST,
  5,
  RMW_QOS_POLICY_RELIABILITY_BEST_EFFORT,
  RMW_QOS_POLICY_DURABILITY_VOLATILE,
  RMW_QOS_DEADLINE_DEFAULT,
  RMW_QOS_LIFESPAN_DEFAULT,
  RMW_QOS_POLICY_LIVELINESS_SYSTEM_DEFAULT,
  RMW_QOS_LIVELINESS_LEASE_DURATION_DEFAULT,
  false
};
```

出典: [`rmw/include/rmw/qos_profiles.h` L51–L62](https://github.com/ros2/rmw/blob/6.1.2/rmw/include/rmw/qos_profiles.h#L51-L62)

```c
static const rmw_qos_profile_t rmw_qos_profile_default =
{
  RMW_QOS_POLICY_HISTORY_KEEP_LAST,
  10,
  RMW_QOS_POLICY_RELIABILITY_RELIABLE,
  RMW_QOS_POLICY_DURABILITY_VOLATILE,
  RMW_QOS_DEADLINE_DEFAULT,
  RMW_QOS_LIFESPAN_DEFAULT,
  RMW_QOS_POLICY_LIVELINESS_SYSTEM_DEFAULT,
  RMW_QOS_LIVELINESS_LEASE_DURATION_DEFAULT,
  false
};
```

`ros2 topic echo` が相手に合わせる部分です。

出典: [`ros2topic/ros2topic/verb/echo.py` L157–L183](https://github.com/ros2/ros2cli/blob/0.18.17/ros2topic/ros2topic/verb/echo.py#L157-L183)

```python
# If all endpoints are reliable, ask for reliable
if reliability_reliable_endpoints_count == publishers_count:
    qos_profile.reliability = QoSReliabilityPolicy.RELIABLE
else:
    if reliability_reliable_endpoints_count > 0:
        print(
            'Some, but not all, publishers are offering '
            'QoSReliabilityPolicy.RELIABLE. Falling back to '
            'QoSReliabilityPolicy.BEST_EFFORT as it will connect '
            'to all publishers'
        )
    qos_profile.reliability = QoSReliabilityPolicy.BEST_EFFORT

# If all endpoints are transient_local, ask for transient_local
if durability_transient_local_endpoints_count == publishers_count:
    qos_profile.durability = QoSDurabilityPolicy.TRANSIENT_LOCAL
else:
    if durability_transient_local_endpoints_count > 0:
        print(
            'Some, but not all, publishers are offering '
            'QoSDurabilityPolicy.TRANSIENT_LOCAL. Falling back to '
            'QoSDurabilityPolicy.VOLATILE as it will connect '
            'to all publishers'
        )
    qos_profile.durability = QoSDurabilityPolicy.VOLATILE

return qos_profile
```

## 注意点

- `ros2 topic pub` の既定は `TRANSIENT_LOCAL` です。ふつうのノードの既定 (`VOLATILE`) とは違います。`pub` で届いたのに自作のノードでは届かないとき、この違いを疑います。
- rosbag2 は、記録したときの QoS も保存します。[rosbag2](../tools/rosbag2.md)
- `SYSTEM_DEFAULT` は DDS の実装の既定に任せる設定で、実装を替えると動きが変わります。

## 発展

- 送り直しは、確実さと引き換えに遅れを生みます。弱い無線で大きな画像を `RELIABLE` にすると、送り直しがさらに回線を混ませます。[確実さと新しさ](../basics/theory.md#確実さと新しさ)
- 一覧は [QoS の設定一覧](../reference/qos-profiles.md)にあります。
