# tf2

**座標系どうしの位置関係**を、時刻と一緒に管理する仕組みです。

## イメージ

「駅から見て北に 200 m の店」と「店の入口から見て右に 3 m の机」が分かれば、「駅から見た机」が分かります。tf2 は、この**たどる計算**を代わりにしてくれます。

しかも「**3 秒前**には、どこにあったか」にも答えます。

## はじめての人へ

距離センサが「前方 2 m に壁」と言っても、それは**センサから見た**位置です。地図に描くには、センサがロボットのどこに付いていて、ロボットが今どこにいるかが必要です。tf2 があれば、「この点を地図の座標にして」と頼むだけで済みます。

## 座標系の木

![座標系の木](../images/tf2/tree.png)

| 名前 | 意味 ([REP 105](https://reps.openrobotics.org/rep-0105/)) |
|---|---|
| `map` | 地図に固定。長い時間でもずれないが、**値が急に飛ぶ**ことがある |
| `odom` | 動き始めた場所に固定。**なめらかに変わる**が、だんだんずれる |
| `base_link` | ロボットの本体に固定 |
| `laser` など | センサや車輪 |

- 滑らかさが必要な制御には `odom`、目的地の指定には `map` を使います。
- **親は 1 つだけ**です。2 つのノードが同じ子の変換を出すと、位置が行ったり来たりします。

## 変換の種類

| 種類 | トピック | 例 |
|---|---|---|
| 動く | `/tf` | `odom` → `base_link` |
| 固定 | `/tf_static` | `base_link` → `laser` |

固定の変換は、値が変わらないので 1 回だけ送られます。後から来たノードにも渡るよう、QoS は `TRANSIENT_LOCAL` です。

## 調べる

```bash
ros2 run tf2_ros tf2_echo odom laser     # odom から見た laser
ros2 run tf2_tools view_frames           # 木を PDF にする
```

```text
At time 1798239367.154987931
- Translation: [0.102, 1.002, 0.210]
- Rotation: in Quaternion (xyzw) [0.000, 0.000, 0.994, 0.110]
- Rotation: in RPY (degree) [0.000, -0.000, 167.370]
```

[RViz2](../tools/rviz2.md) の TF 表示を使うと、目で確かめられます。

## 固定の変換を手で出す

```bash
ros2 run tf2_ros static_transform_publisher \
  --x 0.12 --z 0.21 --yaw 0 --frame-id base_link --child-frame-id laser
```

ロボットの形が決まっているなら、[URDF](urdf.md) から自動で出すほうが確実です。

## この章のページ

| ページ | 内容 |
|---|---|
| [変換を出す、使う](broadcaster-and-listener.md) | コードの書き方、時刻、よくあるエラー |
| [URDF とロボットのモデル](urdf.md) | ロボットの形を書き、変換を自動で出す |

## 注意点

- 位置は m、角度は **rad**、回転は**クォータニオン** (x, y, z, w) です。
- `w` を 0 のままにした回転は、正しくありません。回転なしは `w = 1` です。
- **「A から見た B」と「A の座標を B の座標に直す」は逆向き**です。迷ったら `tf2_echo` で、知っている位置と比べます。

## 発展

座標系 $B$ で表した点 $p_B$ を、$A$ で表すには、次のように計算します。

```math
p_A = R_{AB}\, p_B + t_{AB}
```

$t_{AB}$ は $A$ から見た $B$ の原点、$R_{AB}$ は $B$ の向きです。これを 4×4 の行列 $T_{AB}$ にまとめると、たどる計算は積になります。

```math
T_{\text{map},\text{laser}} = T_{\text{map},\text{odom}}\; T_{\text{odom},\text{base}}\; T_{\text{base},\text{laser}}
```

自己位置推定は `map` から見た `base_link` を求めますが、`base_link` の親は既に `odom` です。そこで、差の分 $T_{\text{map},\text{odom}} = T_{\text{map},\text{base}}\, T_{\text{odom},\text{base}}^{-1}$ を出します。これで、なめらかな `odom` を壊さずに、ずれだけを直せます。
