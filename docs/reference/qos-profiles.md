# QoS の設定一覧

説明は [QoS](../communication/qos.md) にあります。値は rmw 6.1.2 の [`qos_profiles.h`](https://github.com/ros2/rmw/blob/6.1.2/rmw/include/rmw/qos_profiles.h) によります。

## 用意された設定

| 名前 | 信頼性 | 持続性 | depth | 用途 |
|---|---|---|---|---|
| default | RELIABLE | VOLATILE | 10 | 普通のトピック |
| sensor_data | **BEST_EFFORT** | VOLATILE | 5 | センサ |
| services_default | RELIABLE | VOLATILE | 10 | サービス |
| parameters | RELIABLE | VOLATILE | 1000 | パラメータのサービス |
| parameter_events | RELIABLE | VOLATILE | 1000 | パラメータの変更の通知 |
| system_default | DDS の実装しだい | 同左 | 同左 | 普通は使わない |

| 設定 | Python | C++ |
|---|---|---|
| default | `10` | `10`、`rclcpp::QoS(10)` |
| sensor_data | `qos_profile_sensor_data` | `rclcpp::SensorDataQoS()` |
| latch の代わり | `QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)` | `rclcpp::QoS(1).transient_local()` |

## 決まった設定を使うトピック

| トピック | 信頼性 | 持続性 | 出典 |
|---|---|---|---|
| `/tf` | RELIABLE | VOLATILE | tf2_ros 0.25.19 のソース |
| `/tf_static` | RELIABLE | **TRANSIENT_LOCAL** | 同上、実測 |
| `ros2 topic pub` | RELIABLE | **TRANSIENT_LOCAL** | ros2cli 0.18.17、実測 |
| `ros2 topic echo` | 相手に合わせる | 相手に合わせる | 同上 |

## 合う組み合わせ

| 項目 | 送る側 | 受ける側 | 結果 |
|---|---|---|---|
| 信頼性 | BEST_EFFORT | RELIABLE | **×** |
| 信頼性 | 他の 3 通り | | ○ |
| 持続性 | VOLATILE | TRANSIENT_LOCAL | **×** |
| 持続性 | 他の 3 通り | | ○ |
| Deadline | 送る側の期間 ≤ 受ける側の期間 | | ○。それ以外は × |
| Liveliness | AUTOMATIC | MANUAL_BY_TOPIC | **×** |
| Lease duration | 送る側の期間 ≤ 受ける側の期間 | | ○。それ以外は × |
| History、Depth、Lifespan | | | つながるかどうかには関係しない |

「指定なし」の期間は、無限に長いものとして比べます。信頼性、持続性、Deadline は実測で、Liveliness と Lease duration は公式の文書で確かめました。
