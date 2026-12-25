# ROS 1 との違い

ROS 2 は、ROS 1 の改良版ではなく、**考え方を受け継いで作り直したもの**です。ノード、トピック、サービスといった言葉は同じですが、コードはそのままでは動きません。

> この章の ROS 1 についての内容は、公式の移行の手引き、論文 [1] と、ROS 1 の一般的な知識をもとに書きました。ROS 1 は実行していません。ROS 2 の側は Humble で確かめています。

## ひと言でいうと

| | ROS 1 | ROS 2 |
|---|---|---|
| たとえ | 受付が 1 人いる会社。受付が休むと、新しい人とつながれない | 受付のない会社。互いに名乗り合う |
| 目的 | 研究で素早く試す | 研究に加え、製品でも使う |

![構造の違い](../images/ros1/architecture.png)

## サポートの状況

ROS 1 の最後の版 **Noetic は、2025 年 5 月にサポートが終わりました**。Ubuntu 22.04 以降には、公式の ROS 1 はありません。これから始めるなら ROS 2 を使います。

## 違いの一覧

| 項目 | ROS 1 | ROS 2 (Humble) | 詳しく |
|---|---|---|---|
| 中央の管理 | `roscore` が必要 | **不要** | [仕組みの違い](architecture.md) |
| 通信 | 独自 (TCPROS / UDPROS) | DDS(標準規格) | [発見と DDS](../communication/discovery.md) |
| 通信の品質 | 主に queue_size | **QoS** で細かく選ぶ | [QoS](../communication/qos.md) |
| パラメータ | 全体で共有する 1 つのサーバー | **ノードごと**。宣言が必要 | [パラメータ](../communication/parameter.md) |
| 動的な設定 | dynamic_reconfigure | パラメータの機能に含まれる | 同上 |
| アクション | 追加のライブラリ (actionlib) | 標準の機能 | [アクション](../communication/action.md) |
| ノードとプロセス | 原則 1 対 1 (nodelet は別) | 1 プロセスに複数を置ける | [コンポーネント](../execution/composition.md) |
| 実行の管理 | spin / AsyncSpinner | Executor とコールバックグループ | [実行](../execution/README.md) |
| 状態の管理 | なし | ライフサイクルノード | [ライフサイクル](../execution/lifecycle.md) |
| ライブラリ | roscpp と rospy が別々の実装 | 共通の rcl の上に rclcpp と rclpy | [中の構造](../basics/README.md#中の構造) |
| ビルド | catkin | ament + colcon | [ワークスペース](../basics/workspace-and-packages.md) |
| launch | XML | Python、XML、YAML | [launch](../launch/README.md) |
| 言語 | C++11/14、Python 3 (Noetic) | C++17、Python 3 | |
| 対応 OS | 主に Linux | Linux、Windows など | |
| 暗号化と認証 | 標準ではなし | SROS 2 (DDS Security) | |

## 慣れた人がつまずく所

1. **`roscore` を探してしまう。** 要りません。そのままノードを動かします。
2. **センサのデータが届かない。** 名前と型が合っていても、[QoS](../communication/qos.md) が合わないと届きません。ROS 1 にはなかった失敗です。
3. **隣の人のロボットが動く。** 同じネットワークの同じドメインは、自動でつながります。[`ROS_DOMAIN_ID`](../communication/discovery.md#ros_domain_id) を分けます。
4. **`rosparam` のつもりで、全体の設定を置こうとする。** パラメータはノードの持ち物です。
5. **コールバックの中のサービス呼び出しで固まる。** rospy では動いた書き方が、rclpy では[デッドロック](../communication/service.md#コールバックの中で待つと固まる)になります。
6. **引数が効かない。** `--ros-args` を付けないと、名前の変更もパラメータも渡りません。[引数の付け方](commands.md#引数の付け方)
7. **`package://` や `$(find pkg)` が見つからない。** ROS 2 はインストールしたものを使います。`CMakeLists.txt` や `setup.py` でインストールし忘れると、見つかりません。

## 読む順番

| ページ | 内容 |
|---|---|
| [仕組みの違い](architecture.md) | Master と DDS、パラメータ、スレッド。なぜ変わったか |
| [コマンドの対応表](commands.md) | `rostopic` → `ros2 topic` など |
| [コードの移行](code-migration.md) | Python、C++、メッセージ、launch、CMake を並べて比べる |
| [ros1_bridge](bridge.md) | 両方を同時に使う方法と、Humble での制限 |

## 参考文献

1. S. Macenski ほか, "Robot Operating System 2: Design, Architecture, and Uses In The Wild," 2022. [arXiv:2211.07752](https://arxiv.org/abs/2211.07752)(表 1 に、開発者自身による比較があります)
2. [Migrating from ROS 1 to ROS 2](https://docs.ros.org/en/humble/How-To-Guides/Migrating-from-ROS1.html)(公式の移行の手引き)
