# 発見と DDS

ROS 2 のノードは、中央の名簿なしに互いを見つけます。このページは、その仕組みと、見つからないときの直し方を説明します。

## イメージ

パーティー会場で、入ってきた人が「田中です。カメラの写真を配ります」と**会場全体に名乗ります**。写真が欲しい人は、田中さんと直接話し始めます。受付はいりません。

ただし、声の届かない別の部屋にいる人とは出会えません。

## 仕組み

1. ノードが起動すると、同じネットワークへ、自分のことを**マルチキャスト**で知らせる。
2. 受け取った側が、自分の情報を返す。
3. 名前、型、QoS が合えば、直接データを送り合う。
4. その後も定期的に知らせ合い、終わるときにも知らせる。

DDS (Data Distribution Service) は、この発見と配達を受け持つ産業用の標準規格です。ROS 2 は `rmw` という窓口を通して使うので、実装を替えられます。

| 実装 | `RMW_IMPLEMENTATION` の値 | 備考 |
|---|---|---|
| Fast DDS | `rmw_fastrtps_cpp` | **Humble の既定** |
| Cyclone DDS | `rmw_cyclonedds_cpp` | `sudo apt install ros-humble-rmw-cyclonedds-cpp` |

違う実装どうしの通信は保証されていません。**全部の端末でそろえます。**

## ROS_DOMAIN_ID

同じネットワークを、番号で区切ります。**番号が違うと、互いに見えません。** 既定は 0 です。

```bash
export ROS_DOMAIN_ID=5
```

ドメイン 7 で talker を動かし、別のドメインから見た実測です。

| 見る側 | `ros2 topic list` |
|---|---|
| `ROS_DOMAIN_ID=8` | `/parameter_events`、`/rosout` だけ |
| `ROS_DOMAIN_ID=7` | `/chatter` も見える |

- **0〜101 から選びます。** それより大きいと、Linux が一時的に使うポートと重なることがあります。
- 研究室や授業では、**1 人 1 つ割り当てます**。そうしないと、隣の人のロボットを動かしてしまいます。
- 安全のための鍵ではありません。番号を合わせれば誰でも入れます。

<details><summary>なぜ 101 までか</summary>

DDS は、番号からポートを計算します。標準の計算では、最初のポートは `7400 + 250 × ドメイン` です。ドメイン 101 では 32650 で、Linux が一時的に使う範囲(32768 から)のすぐ下です。同じ PC でプロセスが増えるほどポートも進むので、101 では 54 プロセスまでが目安だと、公式の文書は説明しています。

</details>

## この PC の中だけにする

```bash
export ROS_LOCALHOST_ONLY=1
```

1 台で開発するときに、外へ流れるのを防げます。次の Iron からは `ROS_AUTOMATIC_DISCOVERY_RANGE` に替わりますが、**Humble では使えません**。

> **WSL2 での注意**: このドキュメントを作った WSL2 の環境では、`ROS_LOCALHOST_ONLY=1` にすると、サービスの相手が見つからないなど、**つながったりつながらなかったり**しました。同じプログラムを専用のネットワーク名前空間で動かすと、`0` でも `1` でも毎回つながりました。WSL2 で起きたら、まず `ROS_LOCALHOST_ONLY=0` にし、`ROS_DOMAIN_ID` で分けてください。

## 見つからないときの調べ方

上から順に確かめます。

| 確かめること | 方法 |
|---|---|
| ドメインが同じか | 両方で `echo $ROS_DOMAIN_ID` |
| 片方だけ `ROS_LOCALHOST_ONLY=1` でないか | `echo $ROS_LOCALHOST_ONLY` |
| 実装が同じか | `echo $RMW_IMPLEMENTATION` |
| IP で届くか | `ping 相手のアドレス` |
| マルチキャストが届くか | 片方で `ros2 multicast receive`、もう片方で `ros2 multicast send` |
| ファイアウォールが止めていないか | `sudo ufw status` |
| コマンドの記憶が古くないか | `ros2 daemon stop` の後、もう一度 |

`ros2` コマンドは、速く答えるために、裏で**デーモン**を動かして様子を覚えています。環境変数を変えた後や、表示がおかしいときは、止めれば作り直されます。

## 複数の PC で使う

1. 同じネットワークにつなぐ。
2. `ROS_DOMAIN_ID` をそろえる。
3. `ROS_LOCALHOST_ONLY` を設定しない(または 0)。
4. **時計を合わせる**(chrony など)。ずれると tf2 が失敗する。

大学や会社の Wi-Fi、クラウド、Docker の標準のネットワークでは、マルチキャストが通らないことがよくあります。次の Discovery Server か、有線の専用のネットワークを使います。

## Discovery Server

あえて**案内所**を置く方法です(Fast DDS の機能)。マルチキャストが要らず、発見の通信も減ります。

```bash
fastdds discovery --server-id 0                    # 案内所。UDP 11811 で待つ
export ROS_DISCOVERY_SERVER=192.168.1.10:11811     # 各ノードの端末で
```

この設定では、`ros2 topic list` などのコマンドに全体が見えないことがあります。公式の手引き [Using Fast DDS Discovery Server](https://docs.ros.org/en/humble/Tutorials/Advanced/Discovery-Server/Discovery-Server.html) に、コマンド用の設定があります。この節は公式の文書をもとに書き、実行していません。

## 発展

- 標準の発見では、互いに知らせ合う組の数が参加者の 2 乗で増えます。[発見の費用](../basics/theory.md#6-発見の費用)
- Humble では、ノードごとではなく、**プロセス(コンテキスト)ごと**に 1 つの DDS の参加者を作ります。1 プロセスにノードをまとめると、発見の負担が減ります。
- 通信を暗号化し、相手を確かめる仕組みに SROS 2 (`ros2 security`) があります。何もしなければ、同じネットワークの誰でも読み書きできます。インターネットに直接つながないでください。
