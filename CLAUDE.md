# CLAUDE.md

ROS 2 Humble の**日本語ドキュメント**。構成と方針は [what-is-BT](https://github.com/24-fuji/what-is-BT) にそろえている。このファイルは、次回以降の更新のための決まりと手順。

## 依頼者の方針

- **Humble を主に扱う。Jazzy は別に扱う**ので、ここには書かない。
- **ROS 2 の基本概念**と **ROS 1 との違い**を必ず扱う。
- what-is-BT と同様の構成にする。以下は what-is-BT の方針を引き継いだもの。
  - 読むのは**エンジニアリングをする学生**。初心者も読むので基礎から導入し、理解を深めたい人のために理論も入れる。
  - root の `README.md` に、AI が生成したこと(モデル名)と最終更新日を書く。内容を変えたら更新する。
  - 目次の表では、ページ名を必ずリンクにする。

## 対象の版

rclcpp 16.0.18、rclpy 3.3.20、rcl 5.3.12、rmw 6.1.2、ros2cli 0.18.17、geometry2 0.25.19(Humble、Ubuntu 22.04)。

## 構成

| 場所 | 内容 |
|---|---|
| `docs/basics/` | 前提知識、基本、導入、考え方、ワークスペース、理論 |
| `docs/ros1/` | ROS 1 との違い、コマンドとコードの対応、bridge |
| `docs/communication/` | トピック、サービス、アクション、パラメータ、型、QoS、発見 |
| `docs/programming/` | 最初のプログラム、ビルドの設定、ログ、時刻、テスト |
| `docs/execution/` | Executor、コールバックグループ、ライフサイクル、コンポーネント |
| `docs/launch/`、`docs/tf2/`、`docs/tools/` | launch、座標変換と URDF、道具 |
| `docs/reference/` | 早見表、困ったとき、QoS、用語集、版、公式文書との違い、引用元のライセンス |
| `docs/images/` | 画像。フォルダー名は分類に合わせる |
| `examples/ros2_ws/` | ビルドできるサンプル。`examples/COLCON_IGNORE` で、外のワークスペースからは無視される |
| `tools/check_docs.py` | 点検ツール |
| `.github/` | CODEOWNERS と、仮のチェック `check`(今は何も点検しない) |

## 機能のページの形

当てはまらない見出しは省く。

1. `# 名前` と 1〜2 文の要約
2. `## イメージ` — 身近なたとえ
3. `## 基本情報`
4. `## Python で書く`、`## C++ で書く`
5. `## 実際の動き` — **実行して記録したものだけ**
6. `## 内部コード` — 冒頭で `prerequisites.md#内部コードの読み方` へリンクする
7. `## 注意点`
8. `## 発展` — 理論と設計。`docs/basics/theory.md` へリンクする

分類の入口(`README.md`)には「はじめての人へ」と「選び方」を置く。

## 文章の決まり

- です・ます調。短い文で、専門用語は最初に説明するか `prerequisites.md` へリンクする。
- 太字の `**` を全角の括弧の隣で閉じると崩れる(点検ツールが見つける)。
- 引用とサンプルは次の形を崩さない(点検ツールが照合する)。

  ```text
  出典: [`パス` L10–L20](https://github.com/ros2/リポジトリ/blob/タグ/パス#L10-L20)
  サンプル: [`hello_py/...`](相対パス)     ← 次のコードは、ファイルの全体と同じにする
  ```

## 正確さの決まり

- **公式の文書より、ソースと実測を優先する。** 食い違いは `docs/reference/doc-vs-implementation.md` に記録する。
- 「実行した」「ソースを読んだ」「公式の文書による」「推測」を書き分ける。
- 理論の主張には出典を付ける。読んでいない論文を引用しない。
- Humble にない機能(`ros2 service echo`、`ROS_AUTOMATIC_DISCOVERY_RANGE`、C++ のノードの `create_timer` メンバ関数など)を、使えるように書かない。

### 間違えやすい点(確認済み)

- `MultiThreadedExecutor` だけでは並列にならない。グループも分ける。
- 実行の順番は、タイマー → 購読 → サービス。公式の文書の「タイマーの優先は廃止」とは違う。
- `ros2 topic echo` は相手の QoS に合わせる。`ros2 topic pub` の既定は `TRANSIENT_LOCAL`。
- パラメータのファイルは、ノード名や名前空間が合わないと黙って無視される。
- プロセス内通信の確認に、メッセージのアドレスの比較を使わない(切っていても同じ値になる)。時間で比べる。

## 実行して確かめるとき

- `ROS_DOMAIN_ID` を普段と違う値にし、動いているロボットに影響しないようにする。
- **WSL2 では `ROS_LOCALHOST_ONLY=1` だと、つながらないことがある。** 専用のネットワーク名前空間を使うと安定し、LAN にも流れない。

  ```bash
  unshare -rmn bash -c 'ip link set lo up multicast on; ip route add 224.0.0.0/4 dev lo; mount -t tmpfs tmpfs /dev/shm; コマンド'
  ```

- `timeout` で `ros2` コマンドを止めると、一緒に起動したデーモンが壊れることがある。先に `ros2 daemon start` しておく。
- ビルドで `canonicalize_version()` のエラーが出たら、`PYTHONNOUSERSITE=1` を付ける。
- 画面の撮影は、依頼者の画面を写さないよう、仮想ディスプレイ (Xvfb) で行う。
- 図は PNG。色は青 `#257de0` とオレンジ `#f47230`、背景は白。

## 更新の手順

1. `dpkg -l | grep ros-humble-rclcpp` などで版を確かめ、同じタグのソースを、このリポジトリの外に取得する。
2. 引用を照合し、違うページは本文も見直す。
3. 版の表記(README、引用の URL、このファイル)と、最終更新日を直す。
4. ページを足したら、分類の `README.md` と root の `README.md` の目次に加える。

### 点検

```bash
python3 tools/check_docs.py                    # リンク、見出し、画像、太字、サンプルとの一致
python3 tools/check_docs.py --src <取得先の親>   # 引用とソースの一致
cd examples/ros2_ws && colcon build && colcon test && colcon test-result --verbose
```

## Git

- コミットと push は、依頼されたときだけ行う。`main` に直接コミットせず、ブランチを作る。
- `main` はルールセット protect-main で保護されている。変更は PR で出し、`24-fuji` の承認とチェック `check` の合格が必要。
- ワークフローのジョブ名 `check` は、ルールセットと合わせるため変えない。
- 個人情報、ホームディレクトリのパス、一時ファイルを入れない。
- `docs/reference/` のライセンスの文書を消さない。

## 残っている課題

- 複数の PC と実機、ros1_bridge、Discovery Server、シミュレータは試していない。
- SROS 2 のページがない。
