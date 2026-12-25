# Executor

コールバックを**実行する係**です。`spin` の中身は Executor です。

## イメージ

**1 人の店員**です。注文、電話、宅配を見て回り、用事があれば 1 つずつ片付けます。1 つの用事が終わるまで、次には移りません。

店員を増やすのが `MultiThreadedExecutor` です。

## 種類

| 種類 | スレッド | 使いどころ |
|---|---|---|
| `SingleThreadedExecutor` | 1 | **既定**。順番に実行するので、考えることが少ない |
| `MultiThreadedExecutor` | 複数 | 重い処理と軽い処理を同時に進める |
| `StaticSingleThreadedExecutor` | 1 | rclcpp だけ。購読などを後から増やさないノードで、負担を減らす |

次の 2 つは同じ意味です。

```python
rclpy.spin(node)
```

```python
executor = SingleThreadedExecutor()
executor.add_node(node)
executor.spin()
```

複数のノードを 1 つで動かすこともできます。

```cpp
rclcpp::executors::MultiThreadedExecutor executor(rclcpp::ExecutorOptions(), 4);  // 4 スレッド
executor.add_node(node1);
executor.add_node(node2);
executor.spin();
```

> **`MultiThreadedExecutor` に替えるだけでは、並列になりません。** 何もしなければ、ノードの全コールバックが同じグループに入り、1 つずつ実行されます。[コールバックグループ](callback-groups.md)

## spin の仲間

| 関数 | 動き |
|---|---|
| `spin()` | 終わるまで続ける |
| `spin_once()` | 1 つだけ実行する(なければ待つ) |
| `spin_some()`(rclcpp) | 今あるものを実行して戻る |
| `spin_until_future_complete()` | future が完了するまで続ける |

## 実行される順番

**届いた順とは限りません。** 1 スレッドで、タイマー、2 つの購読、サービスを同時に準備しておいたときの実測です(rclcpp 16.0.18、3 回とも同じ)。`sub` と `SUB` は別のトピックで、どちらにも 0、1、2 の順に送りました。サービスの要求は、それより**先に**送っています。

```text
timer sub0 SUB0 service sub1 SUB1 sub2 SUB2
```

ここから、次のことが分かります。

1. **タイマーが最初**。その後は購読、サービスの順。
2. 一度調べて「準備ができている」と分かったものを、種類ごとに **1 回ずつ**実行し、それから調べ直す。だから `sub0 sub1 sub2` とは続かない。

> **公式の文書との違い**: 公式の [Executors](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Executors.html) のページには、タイマーを優先する動きは Eloquent でなくなった、とあります。Humble の 16.0.18 では、下のソースのとおりタイマーを最初に調べ、実測でも先に実行されました。

この順番は**仕様として約束されたものではありません**。版や Executor の種類で変わります。順番に頼るコードを書かないでください。

## 内部コード

読み方は[「内部コード」の読み方](../basics/prerequisites.md#内部コードの読み方)で説明しています。1 スレッドの `spin()` です。「次を取り出し、実行する」を繰り返すだけです。

出典: [`rclcpp/src/rclcpp/executors/single_threaded_executor.cpp` L27–L40](https://github.com/ros2/rclcpp/blob/16.0.18/rclcpp/src/rclcpp/executors/single_threaded_executor.cpp#L27-L40)

```cpp
void
SingleThreadedExecutor::spin()
{
  if (spinning.exchange(true)) {
    throw std::runtime_error("spin() called while already spinning");
  }
  RCPPUTILS_SCOPE_EXIT(this->spinning.store(false); );
  while (rclcpp::ok(this->context_) && spinning.load()) {
    rclcpp::AnyExecutable any_executable;
    if (get_next_executable(any_executable)) {
      execute_any_executable(any_executable);
    }
  }
}
```

次に何を実行するかを選ぶ部分です。タイマー、購読、サービス、クライアント、その他の順に調べています。

出典: [`rclcpp/src/rclcpp/executor.cpp` L836–L878](https://github.com/ros2/rclcpp/blob/16.0.18/rclcpp/src/rclcpp/executor.cpp#L836-L878)

```cpp
bool
Executor::get_next_ready_executable_from_map(
  AnyExecutable & any_executable,
  const rclcpp::memory_strategy::MemoryStrategy::WeakCallbackGroupsToNodesMap &
  weak_groups_to_nodes)
{
  TRACEPOINT(rclcpp_executor_get_next_ready);
  bool success = false;
  std::lock_guard<std::mutex> guard{mutex_};
  // Check the timers to see if there are any that are ready
  memory_strategy_->get_next_timer(any_executable, weak_groups_to_nodes);
  if (any_executable.timer) {
    success = true;
  }
  if (!success) {
    // Check the subscriptions to see if there are any that are ready
    memory_strategy_->get_next_subscription(any_executable, weak_groups_to_nodes);
    if (any_executable.subscription) {
      success = true;
    }
  }
  if (!success) {
    // Check the services to see if there are any that are ready
    memory_strategy_->get_next_service(any_executable, weak_groups_to_nodes);
    if (any_executable.service) {
      success = true;
    }
  }
  if (!success) {
    // Check the clients to see if there are any that are ready
    memory_strategy_->get_next_client(any_executable, weak_groups_to_nodes);
    if (any_executable.client) {
      success = true;
    }
  }
  if (!success) {
    // Check the waitables to see if there are any that are ready
    memory_strategy_->get_next_waitable(any_executable, weak_groups_to_nodes);
    if (any_executable.waitable) {
      any_executable.data = any_executable.waitable->take_data();
      success = true;
    }
  }
```

複数スレッドの場合です。「選ぶ」のは 1 人ずつ(`wait_mutex_`)、「実行する」のは同時です。

出典: [`rclcpp/src/rclcpp/executors/multi_threaded_executor.cpp` L74–L99](https://github.com/ros2/rclcpp/blob/16.0.18/rclcpp/src/rclcpp/executors/multi_threaded_executor.cpp#L74-L99)

```cpp
void
MultiThreadedExecutor::run(size_t this_thread_number)
{
  (void)this_thread_number;
  while (rclcpp::ok(this->context_) && spinning.load()) {
    rclcpp::AnyExecutable any_exec;
    {
      std::lock_guard wait_lock{wait_mutex_};
      if (!rclcpp::ok(this->context_) || !spinning.load()) {
        return;
      }
      if (!get_next_executable(any_exec, next_exec_timeout_)) {
        continue;
      }
    }
    if (yield_before_execute_) {
      std::this_thread::yield();
    }

    execute_any_executable(any_exec);

    // Clear the callback_group to prevent the AnyExecutable destructor from
    // resetting the callback group `can_be_taken_from`
    any_exec.callback_group.reset();
  }
}
```

## 注意点

- 1 つのノードを、2 つの Executor に同時に入れることはできません。
- コールバックの中で、同じ Executor をもう一度 `spin` しないでください。rclcpp では例外になります。
- rclpy の `MultiThreadedExecutor` は、Python の GIL のため、**計算**は速くなりません。通信や待ち時間が重なるときに効きます。
- スレッドを増やしたら、共有する変数を守る必要があります(`std::mutex`、`threading.Lock`)。

## 発展

- Executor は、実行中のコールバックを中断しません。最悪の待ち時間は、他のコールバックの長さで決まります。[応答時間は何で決まるか](../basics/theory.md#4-応答時間は何で決まるか)
- 急ぐ処理だけを別の Executor に入れ、そのスレッドの優先度を OS の機能で上げる方法があります。rclcpp の `add_callback_group()` を使います。公式のサンプルは `examples_rclcpp_cbg_executor` です。
