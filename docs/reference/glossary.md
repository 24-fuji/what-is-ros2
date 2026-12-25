# 用語集

| 言葉 | 読み | 意味 |
|---|---|---|
| Action | アクション | 時間のかかる依頼の通信。[詳しく](../communication/action.md) |
| ament | アメント | ROS 2 のビルドの仕組み。`ament_cmake`、`ament_python` |
| base_link | | ロボットの本体に固定した座標系 |
| callback | コールバック | 後で呼んでもらう関数 |
| Callback group | コールバックグループ | 同時に実行してよいかの単位。[詳しく](../execution/callback-groups.md) |
| colcon | コルコン | ビルドの道具 |
| Component | コンポーネント | 1 つのプロセスにまとめられるノード。[詳しく](../execution/composition.md) |
| DDS | | 発見と配達を受け持つ、産業用の標準規格 |
| Discovery | ディスカバリ | ノードが互いを見つけること。[詳しく](../communication/discovery.md) |
| Distribution | ディストリビューション | 部品の組み合わせを固定した版。Humble など |
| Domain ID | ドメイン ID | ネットワークを区切る番号 |
| Executor | エグゼキュータ | コールバックを実行する係。[詳しく](../execution/executor.md) |
| frame | フレーム | 座標系 |
| Interface | インターフェース | 通信の型。`.msg`、`.srv`、`.action` |
| launch | ローンチ | まとめて起動する仕組み。[詳しく](../launch/README.md) |
| Lifecycle node | ライフサイクルノード | 状態を持つノード。[詳しく](../execution/lifecycle.md) |
| Message | メッセージ | トピックを流れるデータ |
| namespace | 名前空間 | 名前の前に付ける区切り。`/robot1` |
| Node | ノード | 1 つの役割を持つ部品 |
| odom | オドム | 動き始めた場所に固定した座標系 |
| overlay / underlay | オーバーレイ / アンダーレイ | 上乗せと下敷きのワークスペース |
| Package | パッケージ | コードの配布とビルドの単位 |
| Parameter | パラメータ | ノードの設定。[詳しく](../communication/parameter.md) |
| Publisher / Subscription | | トピックの送る側と受ける側 |
| QoS | | 届け方の設定。[詳しく](../communication/qos.md) |
| rcl / rclcpp / rclpy | | C の共通部分と、C++、Python のライブラリ |
| remap | リマップ | 名前を付け替えること |
| REP | レップ | ROS の約束を書いた文書 |
| rmw | | DDS の違いを隠す窓口 |
| rosbag | ロスバグ | 記録と再生。[詳しく](../tools/rosbag2.md) |
| Service | サービス | 頼んで返事をもらう通信。[詳しく](../communication/service.md) |
| spin | スピン | コールバックを待って、呼び続けること |
| TF、tf2 | | 座標系の関係を管理する仕組み。[詳しく](../tf2/README.md) |
| Topic | トピック | データを流し続ける通信。[詳しく](../communication/topic.md) |
| URDF | | ロボットの形を書く XML。[詳しく](../tf2/urdf.md) |
| Workspace | ワークスペース | 自分のパッケージの置き場 |
| xacro | ザクロ | URDF に変数や部品の使い回しを加えたもの |
