# rqt

小さな GUI の道具の集まりです。`rqt` で開き、**Plugins** のメニューから選びます。よく使うものは、直接開けます。

## rqt_graph: つながりを見る

```bash
rqt_graph
```

![rqt_graph](../images/tools/rqt_graph.png)

丸がノード、矢印がトピックです。turtlesim の 2 匹目が 1 匹目をまねる例で、次のことが読み取れます。

- `/turtlesim` が `/turtle1/pose`(1 匹目の位置)を送る
- `/turtle_mimic` がそれを受け取り、`/turtle2/cmd_vel`(2 匹目への命令)を送る

思った線がなければ、**名前か型か QoS が合っていません**。画面は自動で更新されないので、左上のボタンを押します。

標準では、受け手のいないトピック(Dead sinks、Leaf topics)などが隠れています。見えないときは、`Hide` のチェックを外します。

## その他

| 道具 | 役割 | 開き方 |
|---|---|---|
| rqt_plot | 値の変化をグラフにする | `ros2 run rqt_plot rqt_plot /turtle1/pose/x` |
| rqt_console | ログを集めて絞り込む | `ros2 run rqt_console rqt_console` |
| rqt_reconfigure | パラメータをスライダーで変える | `ros2 run rqt_reconfigure rqt_reconfigure` |
| rqt_image_view | 画像を見る | `ros2 run rqt_image_view rqt_image_view` |
| rqt_topic | 値と頻度の一覧 | `rqt` の Plugins → Topics |

パラメータに[範囲](../communication/parameter.md)を付けておくと、rqt_reconfigure でスライダーになります。PID の調整に便利です。

## 注意点

- 入っていないものは `sudo apt install ros-humble-rqt-*` で入れます。
- 新しく入れたプラグインがメニューに出ないときは、`rqt --force-discover` を 1 回実行します。
- rqt_plot は、速いデータや長い記録には向きません。PlotJuggler (`ros-humble-plotjuggler-ros`) が使いやすいです。
