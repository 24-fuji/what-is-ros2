# what-is-ros2

**ROS 2 Humble の日本語ドキュメント**です。

> 🤖 このドキュメントは AI(Claude Opus 5.6)が生成したものです。
>
> 最終更新日: 2026-12-26

ROS 2 の基本概念、ROS 1 との違い、通信、実行の仕組み、道具までを、日本語で 1 つずつ説明します。ページには**身近なたとえ**、**Python と C++ の書き方**、**実際に動かした結果**、**実装のソースコード**があります。

![ノードがトピックでつながる](docs/images/basics/graph.png)

## 対象のバージョン

| ソフトウェア | 版 |
|---|---|
| ROS 2 | **Humble Hawksbill**(サポートは 2027 年 5 月まで) |
| OS | Ubuntu 22.04 |
| rclcpp / rclpy | 16.0.18 / 3.3.20 |
| DDS | Fast DDS 2.6.11(Humble の既定) |

**Jazzy は、このドキュメントでは扱いません。** 別に扱います。

## 読む人と読み方

エンジニアリングを学ぶ学生を主な読者に想定しています。各ページを次の順で書いています。

| 部分 | 対象 |
|---|---|
| **イメージ**、**はじめての人へ** | はじめての人。身近な例で役割をつかむ |
| 基本情報、書き方、実際の動き | 使う人 |
| 内部コード、注意点 | 正確な動作を知りたい人 |
| **発展** | 理論や設計まで理解を深めたい人 |

### ROS が初めての人

1. [前提知識](docs/basics/prerequisites.md) → [ROS 2 の基本](docs/basics/README.md) → [導入と最初の体験](docs/basics/install.md)
2. [最初のプログラム](docs/programming/README.md) → [トピック](docs/communication/topic.md)
3. [考え方と設計の基本](docs/basics/concepts.md) → [通信の選び方](docs/communication/README.md)

### ROS 1 を使っていた人

1. [ROS 1 との違い](docs/ros1/README.md) → [コマンドの対応表](docs/ros1/commands.md) → [コードの移行](docs/ros1/code-migration.md)
2. [QoS](docs/communication/qos.md) と[コールバックグループ](docs/execution/callback-groups.md)(ROS 1 になかった、つまずきやすい所)

### 理論や仕組みを知りたい人

1. [理論から見た ROS 2](docs/basics/theory.md)(遅延と安定性、標本化、応答時間、分散システム)
2. [Executor](docs/execution/executor.md) → [発見と DDS](docs/communication/discovery.md) → [tf2](docs/tf2/README.md)

## 目次

### 基本

- [前提知識](docs/basics/prerequisites.md) / [ROS 2 の基本](docs/basics/README.md) / [導入と最初の体験](docs/basics/install.md)
- [**考え方と設計の基本**](docs/basics/concepts.md) / [ワークスペースとパッケージ](docs/basics/workspace-and-packages.md)
- [理論から見た ROS 2](docs/basics/theory.md)(発展)

### ROS 1 との違い

- [違いの一覧](docs/ros1/README.md) / [仕組みの違い](docs/ros1/architecture.md)
- [コマンドの対応表](docs/ros1/commands.md) / [コードの移行](docs/ros1/code-migration.md) / [ros1_bridge](docs/ros1/bridge.md)

### 機能

| 分類 | ページ |
|---|---|
| [通信](docs/communication/README.md) | [トピック](docs/communication/topic.md) ・ [サービス](docs/communication/service.md) ・ [アクション](docs/communication/action.md) ・ [パラメータ](docs/communication/parameter.md) ・ [メッセージの作り方](docs/communication/interfaces.md) ・ [QoS](docs/communication/qos.md) ・ [発見と DDS](docs/communication/discovery.md) |
| [プログラミング](docs/programming/README.md) | [最初のプログラム](docs/programming/README.md) ・ [CMake と setup.py](docs/programming/cmake-and-setup.md) ・ [ログ](docs/programming/logging.md) ・ [時刻とタイマー](docs/programming/time-and-timer.md) ・ [テスト](docs/programming/testing.md) |
| [実行](docs/execution/README.md) | [Executor](docs/execution/executor.md) ・ [コールバックグループ](docs/execution/callback-groups.md) ・ [ライフサイクルノード](docs/execution/lifecycle.md) ・ [コンポーネント](docs/execution/composition.md) |
| [launch](docs/launch/README.md) | [引数、条件、組み合わせ](docs/launch/composing.md) ・ [名前空間とリマップ](docs/launch/namespace-and-remap.md) |
| [tf2](docs/tf2/README.md) | [変換を出す、使う](docs/tf2/broadcaster-and-listener.md) ・ [URDF とロボットのモデル](docs/tf2/urdf.md) |
| [道具](docs/tools/README.md) | [ros2 コマンド](docs/tools/ros2cli.md) ・ [rqt](docs/tools/rqt.md) ・ [RViz2](docs/tools/rviz2.md) ・ [rosbag2](docs/tools/rosbag2.md) ・ [colcon と rosdep](docs/tools/colcon-and-rosdep.md) ・ [シミュレーション](docs/tools/simulation.md) |

### リファレンス

- [早見表](docs/reference/cheatsheet.md) / [**困ったとき**](docs/reference/troubleshooting.md) / [QoS の設定一覧](docs/reference/qos-profiles.md)
- [用語集](docs/reference/glossary.md) / [ディストリビューション](docs/reference/distributions.md) / [公式ドキュメントと実装の違い](docs/reference/doc-vs-implementation.md)

## サンプル

[`examples/ros2_ws/`](examples/ros2_ws/) は、そのままビルドできるワークスペースです。

| パッケージ | 内容 |
|---|---|
| [`hello_interfaces`](examples/ros2_ws/src/hello_interfaces/) | メッセージ、サービス、アクションの定義 |
| [`hello_py`](examples/ros2_ws/src/hello_py/) | Python のノード |
| [`hello_cpp`](examples/ros2_ws/src/hello_cpp/) | C++ のノード |
| [`hello_bringup`](examples/ros2_ws/src/hello_bringup/) | launch、設定、ロボットのモデル |

```bash
cd examples/ros2_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch hello_bringup robot.launch.py
```

## 内容の確かめ方

- サンプルは Humble でビルドし、動かして確かめました。「実際の動き」の表と出力は、その結果です。
- 測定は、WSL2 上の Ubuntu 22.04 の 1 台で行いました。複数の PC、無線、実機では試していません。
- 「内部コード」は、入っていた版と同じタグのソースからの引用です。各引用に元の場所へのリンクがあります。
- 本文の短いコードには、全体として実行していないものがあります。サンプルのファイル名が付いたものは、実行したファイルと同じです。
- **実行していないもの**: 導入の手順、ROS 1 のコードとコマンド、ros1_bridge、Discovery Server、シミュレータ。公式の文書などをもとに書き、各ページにもそう書いています。

## 出典とライセンス

- [ROS 2 Documentation (Humble)](https://docs.ros.org/en/humble/)(文書は CC BY 4.0)
- [rclcpp](https://github.com/ros2/rclcpp)、[rclpy](https://github.com/ros2/rclpy)、[rcl](https://github.com/ros2/rcl)、[rmw](https://github.com/ros2/rmw)、[ros2cli](https://github.com/ros2/ros2cli)([Apache License 2.0](docs/reference/ROS2-Apache-2.0-LICENSE.txt))
- [geometry2](https://github.com/ros2/geometry2)([BSD License](docs/reference/geometry2-BSD-LICENSE.txt))
- 論文は、[理論のページ](docs/basics/theory.md#参考文献)にまとめています。

「内部コード」の引用は、それぞれのライセンスに従います。このリポジトリは非公式のもので、開発元とは関係ありません。
