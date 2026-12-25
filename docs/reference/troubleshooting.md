# 困ったとき

症状から探してください。「確認」に**実**とあるものは、このドキュメントを作る途中で実際に起き、直し方を確かめたものです。

## 見つからない

| 症状 | 原因 | 直し方 | 確認 |
|---|---|---|---|
| `ros2: command not found` | `source` していない | `source /opt/ros/humble/setup.bash` | |
| `Package 'x' not found` | ワークスペースを `source` していない、ビルドの失敗 | `source install/setup.bash` | |
| `No executable found` | `entry_points` や `install(TARGETS ...)` の書き忘れ | 書いてビルドし直す | |
| launch や設定のファイルがない | インストールしていない | [CMake と setup.py](../programming/cmake-and-setup.md) | |
| `ModuleNotFoundError`(自作の型) | `source` していない | `source install/setup.bash` | |

## 届かない

次の順に確かめます。

| 順 | 確かめること | コマンド | 確認 |
|---|---|---|---|
| 1 | `spin` しているか | | |
| 2 | 相手が見えるか | `ros2 node list` | |
| 3 | 名前と型が同じか | `ros2 topic list -t` | |
| 4 | **QoS が合うか** | `ros2 topic info -v /t` | 実 |
| 5 | `ROS_DOMAIN_ID` が同じか | `echo $ROS_DOMAIN_ID` | 実 |
| 6 | `ROS_LOCALHOST_ONLY` が同じか | `echo $ROS_LOCALHOST_ONLY` | |
| 7 | C++ で購読をメンバ変数に入れたか | | |

| 症状 | 原因 | 直し方 | 確認 |
|---|---|---|---|
| `echo` では見えるのに、自分のノードに来ない | `echo` は相手の QoS に合わせる | [QoS](../communication/qos.md#届かないときの調べ方) | 実 |
| WSL2 で、つながったりつながらなかったりする | `ROS_LOCALHOST_ONLY=1` にしている | 0 にして、`ROS_DOMAIN_ID` で分ける。[詳しく](../communication/discovery.md#この-pc-の中だけにする) | 実 |
| 別の PC と話せない | マルチキャスト、ファイアウォール | [見つからないときの調べ方](../communication/discovery.md#見つからないときの調べ方) | |
| `ros2` コマンドが `<Fault 1: ... !rclpy.ok()>` で失敗する | デーモンが壊れた | `ros2 daemon stop` | 実 |

## 止まる、遅れる

| 症状 | 原因 | 直し方 | 確認 |
|---|---|---|---|
| サービスを呼ぶと固まる | コールバックの中で待っている | [サービス](../communication/service.md#コールバックの中で待つと固まる) | 実 |
| 重い処理の間、他が止まる | 1 スレッド、同じグループ | [コールバックグループ](../execution/callback-groups.md) | 実 |
| `MultiThreadedExecutor` にしたのに変わらない | グループを分けていない | 同上 | 実 |
| `use_sim_time` にすると何も起きない | `/clock` が来ていない | `ros2 topic hz /clock` | |
| アクションを取り消せない | サーバーが 1 スレッド、または確かめていない | [アクション](../communication/action.md) | |

## パラメータ

| 症状 | 原因 | 直し方 | 確認 |
|---|---|---|---|
| ファイルの値が使われない | ノード名か名前空間が合わない | `/**` を使う | 実 |
| `Wrong parameter type` | 小数に `1` と書いた | `1.0` と書く | 実 |
| `cannot be set because it was not declared` | 宣言していない | `declare_parameter` | 実 |

## 座標

| 症状 | 原因 | 直し方 | 確認 |
|---|---|---|---|
| `does not exist` | 名前の間違い、起動の直後 | `view_frames` で見る。直後なら次の回で試す | 実 |
| `extrapolation into the future` | 「今」を頼んだ、時計のずれ | `Time()` を使うか、`timeout` を付ける | 実 |
| 位置が 2 か所を行き来する | 同じ変換を 2 つのノードが出している | `ros2 topic info -v /tf` | |

## ビルド

| 症状 | 原因 | 直し方 | 確認 |
|---|---|---|---|
| `canonicalize_version() got an unexpected keyword argument 'strip_trailing_zero'` | `pip install --user` で入れた新しい setuptools と、apt の古い packaging が混ざっている | `PYTHONNOUSERSITE=1 colcon build` で避ける。根本的には `~/.local` の setuptools を整理する | 実 |
| `No module named 'catkin_pkg'`、`'em'` など | conda などの別の Python が使われている | 環境を抜け (`conda deactivate`)、`build` と `install` を消してビルドし直す | |
| `Could not find a package configuration file` | 依存がない | `rosdep install ...`、`package.xml` を確かめる | |
| 途中で固まる、`Killed` | メモリ不足 | `MAKEFLAGS=-j1 colcon build --executor sequential` | |
| 直したのに変わらない | ビルドか `source` を忘れている | ビルドし直す。`--symlink-install` を使う | |

## 終わるとき

| 症状 | 原因 | 直し方 | 確認 |
|---|---|---|---|
| Python のノードが `ExternalShutdownException` を出す | 外からの終了 (SIGTERM) を受け止めていない | `except (KeyboardInterrupt, ExternalShutdownException)` | 実 |
| `rcl_shutdown already called` | 2 回 `shutdown` した | `rclpy.try_shutdown()` を使う | |

## それでも分からないとき

1. `ros2 doctor --report` で環境を集める。
2. **公式のサンプル**(`demo_nodes_cpp` の talker と listener)で同じことが起きるか試す。起きれば環境、起きなければ自分のコードが原因。
3. コードを半分にしても起きるか試し、小さくしていく。
4. [Robotics Stack Exchange](https://robotics.stackexchange.com/) で、エラーの文をそのまま検索する。**Humble の回答か**を確かめる。
