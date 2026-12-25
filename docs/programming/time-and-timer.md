# 時刻とタイマー

## 時計の種類

| 時計 | 意味 | 使いどころ |
|---|---|---|
| ROS 時刻 | 普段は実際の時刻。`use_sim_time` なら**シミュレーションの時刻** | センサの時刻、tf2 |
| System 時刻 | PC の時計。時計合わせで**飛ぶ**ことがある | 日時の表示 |
| Steady 時刻 | 止まらず、戻らない時計 | 経過時間を測る |

```python
now = self.get_clock().now()          # ROS 時刻
msg.header.stamp = now.to_msg()
elapsed = (self.get_clock().now() - now).nanoseconds * 1e-9   # 秒
```

```cpp
const rclcpp::Time t = now();
msg.header.stamp = t;
const double elapsed = (now() - t).seconds();
```

## タイマー

```python
self.timer = self.create_timer(0.1, self.on_timer)   # 秒
self.timer.cancel()    # 止める
self.timer.reset()     # 動かし直す
```

```cpp
timer_ = create_wall_timer(100ms, [this]() {on_timer();});                       // 実時間
timer_ = rclcpp::create_timer(this, get_clock(), 100ms, [this]() {on_timer();}); // ROS 時刻
```

| | 使う時計 |
|---|---|
| Python の `create_timer` | ROS 時刻 |
| C++ の `create_wall_timer` | **実時間**(シミュレーションの時刻に従わない) |
| C++ の `rclcpp::create_timer` | 渡した時計 |

Humble の C++ のノードには、メンバ関数の `create_timer` は**ありません**。

シミュレーションが実際の半分の速さで動くとき、`create_wall_timer` の制御は、ロボットから見て 2 倍の頻度で動いてしまいます。シミュレーションでも使う制御には、ROS 時刻のタイマーを使います。

## シミュレーションの時刻

`use_sim_time` を `true` にすると、`/clock` トピックの時刻を使います。

```bash
ros2 run hello_py talker --ros-args -p use_sim_time:=true
ros2 bag play mybag --clock          # rosbag2 が /clock を出す
```

- **全ノードにそろえます。** 1 つだけ忘れると、そのノードの時刻だけが大きくずれ、tf2 が失敗します。
- `/clock` が届くまで、時刻は **0** で、ROS 時刻のタイマーは動きません。「何も起きない」ときは `ros2 topic hz /clock` を確かめます。

## 待ち方

| やりたいこと | 方法 |
|---|---|
| 一定の間隔で処理する | タイマー |
| 1 回だけ後で処理する | タイマーを作り、コールバックの中で `cancel()` |
| 少し待つ | コールバックの中では**待たない**。状態を覚えて、次の呼び出しで続ける |

## 実際の動き

処理が周期より長くかかると、逃した回数は**飛ばされます**。10 ms のタイマーのばらつきと合わせて、[理論のページ](../basics/theory.md#3-周期は標本化である)に実測があります。

## 注意点

- 時計の種類が違う時刻どうしは、引き算できません。C++ では例外になります。
- `header.stamp` には、**測った時刻**を入れます。処理が終わった時刻ではありません。
- 微分や積分には、設定した周期ではなく、実際の経過時間を使います。
