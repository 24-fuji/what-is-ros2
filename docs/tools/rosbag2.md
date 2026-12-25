# rosbag2

トピックを**記録して、後で再生する**道具です。

## イメージ

**ドライブレコーダー**です。何か起きたとき、何度でも見直せます。同じ入力を何度も使えるので、改良の前と後を比べられます。

## 使い方

```bash
ros2 bag record -o mybag /tf /tf_static /scan    # 選んで記録
ros2 bag record -a                               # 全部
ros2 bag info mybag
ros2 bag play mybag --clock
```

Ctrl+C で記録を終えます。サンプルのロボットを約 5 秒記録した結果です。

```text
Files:             bag_0.db3
Bag size:          37.7 KiB
Storage id:        sqlite3
Duration:          4.567580037s
Messages:          93
Topic information: Topic: /tf | Type: tf2_msgs/msg/TFMessage | Count: 92 | Serialization Format: cdr
                   Topic: /tf_static | Type: tf2_msgs/msg/TFMessage | Count: 1 | Serialization Format: cdr
```

bag は**フォルダー**です。データ (`.db3`) と説明 (`metadata.yaml`) が入っています。片方だけを移さないでください。

## 再生のオプション

| オプション | 意味 |
|---|---|
| `--clock` | `/clock` を出す。**`use_sim_time` と組で使う** |
| `-r 0.5` | 速さ |
| `-l` | 繰り返す |
| `--topics /scan /tf` | 選んで再生 |
| `--remap /scan:=/scan_old` | 名前を変える |
| `--start-offset 10` | 10 秒目から |
| `-p` | 止めた状態で始める。空白キーで再生 |

## 正しく再生する

```bash
ros2 bag play mybag --clock
ros2 run my_pkg my_node --ros-args -p use_sim_time:=true
```

`use_sim_time` を忘れると、ノードは「今」の時刻を使い、記録の時刻と何日もずれて、tf2 が失敗します。

再生するときは、**同じトピックを出す本物のノードを止めます**。混ざります。

## 保存の形式

| 形式 | Humble | 特徴 |
|---|---|---|
| sqlite3 (`.db3`) | **既定** | 追加なしで使える |
| MCAP (`.mcap`) | `ros-humble-rosbag2-storage-mcap` を入れ、`-s mcap` | Foxglove などの道具で開きやすい |

圧縮は `--compression-mode file --compression-format zstd` です。

## QoS

記録のときは、相手の QoS に合わせて受け取り、その設定も保存します。再生では同じ QoS で送ります。合わない相手に送りたいときは、ファイルで変えられます。

```yaml
# qos.yaml
/scan:
  reliability: reliable
  history: keep_last
  depth: 10
```

```bash
ros2 bag play mybag --qos-profile-overrides-path qos.yaml
```

## 注意点

- 画像や点群は、**1 分で数 GB** になることがあります。ディスクの空きと速さを確かめ、必要なものだけを選びます。
- 書き込みが追いつかないと、データが抜けます。記録の後に `ros2 bag info` で数を確かめます。
- `/tf_static` を忘れずに記録します。ないと、再生しても座標がつながりません。
- 自作の型は、再生する PC にも**同じ定義**が必要です。
- **起動していなかったトピックも、後から見つかれば記録に加わります。** 加えたくないときは `--no-discovery` を付けます。
- 強制終了などで `metadata.yaml` がないときは、`ros2 bag reindex mybag` で作り直せます。
