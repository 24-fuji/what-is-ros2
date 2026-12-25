# ros1_bridge

ROS 1 と ROS 2 の間で、トピックとサービスを中継するパッケージです。

> このページは、[ros1_bridge の README](https://github.com/ros2/ros1_bridge) と公式の文書をもとに書きました。**実行していません。**

## イメージ

**通訳**です。両方の言葉が分かる人が間に立ち、片方の話をもう片方へ伝えます。

## Humble で使えるか

| Ubuntu | 使える組み合わせ | 状況(README による) |
|---|---|---|
| 20.04 | Noetic と Foxy / Galactic / Humble | 対応 |
| **22.04** | Ubuntu 付属の ROS 1 と Humble | **ソースからのビルドが必要** |
| 24.04 | なし | 非対応 |

22.04 には公式の ROS 1 がありません。公式の文書は、次の制限を挙げています。

- ROS 2 の apt リポジトリと、Ubuntu 付属の ROS 1 のパッケージは**衝突**し、同時に入れられない。
- そのため、**ROS 2 もソースからビルド**する必要がある。

apt で Humble を入れた環境に、後から加えるのは難しい、ということです。

## 現実的な選び方

| 状況 | 方法 |
|---|---|
| 全部を移せる | **移行する**。[コードの移行](code-migration.md) |
| 記録したデータだけ使いたい | bag を変換する。[`rosbags`](https://gitlab.com/ternaris/rosbags) のような、ROS がなくても動く道具がある |
| ROS 1 のロボットを当面使う | Ubuntu 20.04 の PC かコンテナで bridge を動かし、Humble とはネットワークでつなぐ |

## 使い方のあらまし

```bash
# 端末 1: ROS 1 の環境で
roscore

# 端末 2: ROS 1 と ROS 2 の両方を source して
export ROS_MASTER_URI=http://localhost:11311
ros2 run ros1_bridge dynamic_bridge
```

## 注意点

- 中継できる型は、**ビルドしたときに**両方にあったものだけです。自作の型には、ビルドのやり直しが必要です。
- 送る側と受ける側の両方がそろうまで、中継は始まりません。`ros2 topic echo` は型を付けて呼びます。
- 中継の分だけ遅れます。制御の輪の中に入れないでください。
- ROS 1 (Noetic) は 2025 年 5 月にサポートが終わっています。橋渡しは移行の間だけにします。
