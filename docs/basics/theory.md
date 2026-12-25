# 理論から見た ROS 2

ROS 2 のシステムは、**通信でつながった分散システム**であり、多くの場合、その上に**制御の輪**が乗っています。このページは、遅れと周期がロボットの動きにどう響くかを扱います。先に[考え方と設計の基本](concepts.md)と [Executor](../execution/executor.md) を読んでください。

> 測定値は、このドキュメントを作った PC(WSL2 上の Ubuntu 22.04、負荷なし、rclcpp 16.0.18、Fast DDS)のものです。環境で大きく変わるので、傾向だけを見てください。「数値例」は説明用の計算です。

## 1. 遅れはどこで生まれるか

センサの測定から動作までの遅れは、次の和です。

```math
T_{\text{total}} = \sum_{i} \left( T_{\text{comm},i} + T_{\text{wait},i} + T_{\text{exec},i} \right)
```

| 項 | 意味 | 減らし方 |
|---|---|---|
| $T_{\text{comm}}$ | 変換と転送 | データを小さくする、[同じプロセスに入れる](../execution/composition.md) |
| $T_{\text{wait}}$ | 他のコールバックが終わるのを待つ | [グループを分ける](../execution/callback-groups.md) |
| $T_{\text{exec}}$ | 自分の処理 | 計算を軽くする |

![遅延とジッタの実測](../images/basics/latency-jitter.png)

左は、同じ PC の別プロセスに送ったときの片道の遅れです(大きさごとに 200 回、20 ms 間隔)。

| 大きさ | 中央値 | 99 パーセンタイル |
|---|---|---|
| 100 B | 0.47 ms | 1.2 ms |
| 100 kB | 0.83 ms | 1.7 ms |
| 1 MB | 13.2 ms | 15.6 ms |
| 4 MB | 14.9 ms | 31.8 ms |

100 kB と 1 MB の間で大きく増えています。この PC では、画像や点群のような大きなデータは、送るだけで制御周期を超えることがあります。

## 2. 遅れは安定性を損なう

位置のずれ $x$ を速度の命令で直す、簡単な比例制御を考えます。遅れを $T$ とすると、次の式になります。

```math
\dot{x}(t) = -K\,x(t - T)
```

この系が安定な条件は $0 < KT < \pi/2$ です(特性方程式 $s + K e^{-sT} = 0$ が、$s = j\omega$ を根に持つ境目を求めると得られます)。振動せずに収まる条件は、さらに厳しい $KT \le 1/e$ です。

**数値例**: 遅れが 0.2 s なら、安定の限界は $K < 7.85$、振動しない限界は $K \le 1.84$ です。遅れが 2 倍になると、許されるゲインは半分になります。

つまり、**通信と待ちの遅れは、使えるゲインの上限を下げます**。速く正確に動かすには、制御の式だけでなく、ノードの分け方も効いてきます。

## 3. 周期は標本化である

タイマーで動く制御は、連続な世界を周期 $h$ ごとに切り取っています(標本化)。

- 周波数 $f$ の動きをとらえるには、少なくとも $2f$ より速く測る必要があります(標本化定理)。制御では余裕を見て、狙う帯域の 10 倍以上を目安にすることが多いです。
- 出した命令を次の周期まで保つと、平均で $h/2$ の遅れが加わります。2 節の $T$ に足して考えます。

### ジッタ

周期のばらつきを**ジッタ**と呼びます。上の図の右は、10 ms のタイマーを 2000 回動かした間隔です。平均 10.000 ms、標準偏差 0.16 ms、最小 9.05 ms、最大 10.92 ms でした。

平均は正確ですが、1 回ごとにはばらつきます。微分や積分には、設計上の周期ではなく**実際に測った経過時間**を使います。

### 遅れたタイマーは、まとめて呼ばれない

Humble の rcl のタイマーは、逃した回数を**飛ばします**。100 ms のタイマーで、2 回目の処理に 350 ms かけたときの実測です。

| 呼び出し | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 時刻 [ms] | 100 | 200 | 550 | 600 | 700 |

300、400、500 ms の分は、550 ms の 1 回にまとまりました。その後は元の刻み(600、700…)に戻ります。**回数を数えて時間を求めると、ずれます。**

出典: [`rcl/src/rcl/timer.c` L266–L285](https://github.com/ros2/rcl/blob/5.3.12/rcl/src/rcl/timer.c#L266-L285)

```c
int64_t next_call_time = rcutils_atomic_load_int64_t(&timer->impl->next_call_time);
int64_t period = rcutils_atomic_load_uint64_t(&timer->impl->period);
// always move the next call time by exactly period forward
// don't use now as the base to avoid extending each cycle by the time
// between the timer being ready and the callback being triggered
next_call_time += period;
// in case the timer has missed at least once cycle
if (next_call_time < now) {
  if (0 == period) {
    // a timer with a period of zero is considered always ready
    next_call_time = now;
  } else {
    // move the next call time forward by as many periods as necessary
    int64_t now_ahead = now - next_call_time;
    // rounding up without overflow
    int64_t periods_ahead = 1 + (now_ahead - 1) / period;
    next_call_time += periods_ahead * period;
  }
}
rcutils_atomic_store(&timer->impl->next_call_time, next_call_time);
```

## 4. 応答時間は何で決まるか

rclcpp の `SingleThreadedExecutor` は、実行中のコールバックを**中断しません**(ノンプリエンプティブ)。さらに、準備ができたものの一覧 (ready set) を作り、それを使い切ってから作り直します。Casini らは、この振る舞いを初めて詳しく調べ、最悪の応答時間を解析しました [1]。

論文は、種類の順(タイマー、購読、サービス、クライアント)と、登録した順で優先度が決まると述べています。Humble でも同じ傾向を確かめました。[実測と注意](../execution/executor.md#実行される順番)

目安として、同じスレッドに載せたコールバック $j$ の最悪の実行時間を $C_j$ とすると、一覧の 1 周で、あるコールバックはおよそ $\sum_{j} C_j$ だけ待つことがあります。タイマーは一覧と関係なく割り込むので、さらに延びます。

- **急ぐものと重いものを、同じスレッドに載せない**のが基本です。
- 厳しい期限がある制御(モーターの電流制御など)は、ROS 2 のコールバックに載せず、マイコンや ros2_control の専用スレッドに任せます。

## 5. 分散システムとしての限界

- **届いたかどうかは、完全には分からない。** 返事がないとき、「依頼が届かなかった」のか「返事が消えた」のかを、送った側は区別できません。だから、やり直しても困らない依頼(冪等な依頼)にします。
- **全員が同じ「今」を持たない。** PC ごとに時計はずれます。複数台で使うなら、NTP (chrony) や PTP で合わせます。ずれは tf2 の変換の失敗として表れます。
- **止まったのか、遅いだけなのかは区別できない。** タイムアウトは推定です。短いと誤報が増え、長いと気付くのが遅れます。QoS の [deadline と liveliness](../communication/qos.md#その他の項目) はこの道具です。

### 確実さと新しさ

`RELIABLE` は、失われたデータを送り直します。その間、後のデータが待たされることがあります。古い値に意味がないセンサでは、送り直すより次を待つほうがよく、`BEST_EFFORT` が向いています。

これは一般の「再送による信頼性」と「遅れ」の交換関係で、通信の設定で消すことはできません。

## 6. 発見の費用

標準の発見の方法では、参加者が互いに知らせ合います。参加者(おおよそプロセスの数)を $N$ とすると、組の数は $N(N-1)/2$ で、$N^2$ の速さで増えます。公式の文書も、この方法は規模が大きいと効率が落ちると述べています。

**数値例**: 10 プロセスなら 45 組、100 プロセスなら 4950 組です。大きなシステムでは、ドメインを分ける、プロセスをまとめる、[Discovery Server](../communication/discovery.md#discovery-server) を使う、といった方法があります。

## 参考文献

1. D. Casini, T. Blaß, I. Lütkebohle, B. Brandenburg, "Response-Time Analysis of ROS 2 Processing Chains Under Reservation-Based Scheduling," ECRTS 2019. [PDF](https://drops.dagstuhl.de/opus/volltexte/2019/10743/pdf/LIPIcs-ECRTS-2019-6.pdf)
2. S. Macenski, T. Foote, B. Gerkey, C. Lalancette, W. Woodall, "Robot Operating System 2: Design, Architecture, and Uses In The Wild," Science Robotics, 2022. [arXiv:2211.07752](https://arxiv.org/abs/2211.07752)

2 節と 3 節の式は、制御工学の教科書にある標準的な結果です。4 節の $\sum C_j$ は、このドキュメントで加えた大まかな目安で、論文の解析結果ではありません。
