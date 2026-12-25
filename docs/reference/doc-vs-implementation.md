# 公式ドキュメントと実装の違い

このドキュメントを作る途中で見つけた、公式の説明 (Humble 版、2026-12-22 時点) と実装の食い違いです。**本文では実装の動作を採用しています。**

「確認」の欄の意味:

- **実行**: Humble で実行し、ソースも読んで確かめた
- **ソース**: ソースを読んで確かめた

| 対象 | 公式の説明 | 実装 | 確認 |
|---|---|---|---|
| [タイマーの優先](../execution/executor.md#実行される順番) | [Executors](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Executors.html) のページに、タイマーを優先する動きは Eloquent でなくなった、とある | rclcpp 16.0.18 は、実行するものを選ぶとき、タイマーを最初に調べる。同時に準備ができていれば、先に実行される | 実行 |
| [パラメータのファイル](../ros1/code-migration.md#パラメータのファイル) | [Migrating Parameters](https://docs.ros.org/en/humble/How-To-Guides/Migrating-from-ROS1/Migrating-Parameters.html) の例で、移す前の `lidar_id` が、移した後では `id` になり、`ports` の値も違う | 名前と値は、移しても変える必要がない。例の書き間違いと思われる | 文書どうしの比較 |

将来の版で直ることもあります。お使いの版で試すか、各ページの「内部コード」のリンクからソースを確かめてください。

## 間違えやすいが、文書どおりのもの

| 対象 | 動き |
|---|---|
| `MultiThreadedExecutor` | 替えただけでは並列にならない。既定のグループが MutuallyExclusive のため |
| `ros2 topic echo` | 相手の QoS に合わせる |
| `ros2 topic pub` | 既定の持続性は `TRANSIENT_LOCAL`(`--help` に書いてある) |
