# コンポーネント

複数のノードを **1 つのプロセス**に入れる方法です。大きなデータの受け渡しが速くなります。

## イメージ

別の建物にいる人には、書類を**コピーして郵送**します。同じ部屋にいる人には、**そのまま手渡し**できます。

## 基本情報

| 言葉 | 意味 |
|---|---|
| コンポーネント | 後から読み込める形にしたノード(共有ライブラリ) |
| コンテナ | コンポーネントを入れるプロセス |
| プロセス内通信 (intra-process) | 同じプロセスの中で、DDS を通さずに渡すこと |

ノードの書き方はほとんど変わりません。**分けて動かすか、まとめるかを、後から選べます。**

## C++ で書く

普通のノードとの違いは 3 つです。

1. コンストラクタが `const rclcpp::NodeOptions &` を受け取る。
2. `main` を書かず、`RCLCPP_COMPONENTS_REGISTER_NODE` で登録する。
3. CMake で共有ライブラリにする。

サンプル: [`hello_cpp/src/image_components.cpp`](../../examples/ros2_ws/src/hello_cpp/src/image_components.cpp)

```cpp
// 大きなデータを送る Producer と、受け取る Consumer。
// 送ってから受け取るまでの時間を表示し、プロセス内通信の効果を確かめる。
#include <chrono>
#include <cstdint>
#include <cstring>
#include <memory>
#include <utility>

#include "rclcpp/rclcpp.hpp"
#include "rclcpp_components/register_node_macro.hpp"
#include "std_msgs/msg/u_int8_multi_array.hpp"

using namespace std::chrono_literals;
using Data = std_msgs::msg::UInt8MultiArray;

namespace hello_cpp
{

int64_t now_ns()
{
  return std::chrono::steady_clock::now().time_since_epoch().count();
}

class Producer : public rclcpp::Node
{
public:
  explicit Producer(const rclcpp::NodeOptions & options)
  : Node("producer", options)
  {
    pub_ = create_publisher<Data>("image", 10);
    timer_ = create_wall_timer(
      1s, [this]() {
        auto msg = std::make_unique<Data>();
        msg->data.resize(8000000);
        const int64_t sent = now_ns();
        std::memcpy(msg->data.data(), &sent, sizeof(sent));  // 送った時刻を先頭に入れる
        pub_->publish(std::move(msg));  // 所有権を渡す
      });
  }

private:
  rclcpp::Publisher<Data>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
};

class Consumer : public rclcpp::Node
{
public:
  explicit Consumer(const rclcpp::NodeOptions & options)
  : Node("consumer", options)
  {
    sub_ = create_subscription<Data>(
      "image", 10, [this](Data::UniquePtr msg) {
        int64_t sent = 0;
        std::memcpy(&sent, msg->data.data(), sizeof(sent));
        RCLCPP_INFO(get_logger(), "%.3f ms で届きました", (now_ns() - sent) * 1e-6);
      });
  }

private:
  rclcpp::Subscription<Data>::SharedPtr sub_;
};

}  // namespace hello_cpp

RCLCPP_COMPONENTS_REGISTER_NODE(hello_cpp::Producer)
RCLCPP_COMPONENTS_REGISTER_NODE(hello_cpp::Consumer)
```

```cmake
add_library(image_components SHARED src/image_components.cpp)
ament_target_dependencies(image_components rclcpp rclcpp_components std_msgs)
rclcpp_components_register_nodes(image_components
  "hello_cpp::Producer" "hello_cpp::Consumer")
```

**コピーを避けるには、`std::unique_ptr` で作り、`std::move` で渡します。** 受ける側も `UniquePtr` で受け取ります。

## launch でまとめる

サンプル: [`hello_bringup/launch/components.launch.py`](../../examples/ros2_ws/src/hello_bringup/launch/components.launch.py)

```python
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import ComposableNodeContainer
from launch_ros.descriptions import ComposableNode


def generate_launch_description():
    intra = {'use_intra_process_comms': LaunchConfiguration('intra')}
    return LaunchDescription([
        DeclareLaunchArgument('intra', default_value='true', description='プロセス内通信を使うか'),
        ComposableNodeContainer(
            name='container', namespace='',
            package='rclcpp_components', executable='component_container',
            composable_node_descriptions=[
                ComposableNode(
                    package='hello_cpp', plugin='hello_cpp::Producer',
                    extra_arguments=[intra]),
                ComposableNode(
                    package='hello_cpp', plugin='hello_cpp::Consumer',
                    extra_arguments=[intra]),
            ],
            output='screen'),
    ])
```

## 実際の動き

8 MB のデータを 1 秒ごとに送り、届くまでの時間を測った結果です(最初の 8 回)。

```bash
ros2 launch hello_bringup components.launch.py intra:=true
ros2 launch hello_bringup components.launch.py intra:=false
```

| プロセス内通信 | 届くまでの時間 |
|---|---|
| 使う (`true`) | 0.13〜1.1 ms |
| 使わない (`false`) | 3.0〜21 ms |

**同じプロセスに入れただけでは速くなりません。** `use_intra_process_comms` の設定が必要です。

> メッセージのアドレスを表示して「同じだからコピーしていない」と確かめる方法は、当てになりません。試したところ、プロセス内通信を**使わない**場合にも、同じアドレスが出ました。解放された場所が、次の受信で再び使われるためと考えられます。

## コマンドで動かす

```bash
ros2 run rclcpp_components component_container                       # 空のコンテナ
ros2 component load /ComponentManager hello_cpp hello_cpp::Producer  # 入れる
ros2 component list
ros2 component unload /ComponentManager 1                            # 出す
```

| コンテナ | スレッド |
|---|---|
| `component_container` | 1 |
| `component_container_mt` | 複数 |
| `component_container_isolated` | コンポーネントごとに別の Executor |

## 内部コード

読み方は[「内部コード」の読み方](../basics/prerequisites.md#内部コードの読み方)で説明しています。プロセスの外にも相手がいるときだけ、DDS にも送っています。

出典: [`rclcpp/include/rclcpp/publisher.hpp` L254–L276](https://github.com/ros2/rclcpp/blob/16.0.18/rclcpp/include/rclcpp/publisher.hpp#L254-L276)

```cpp
publish(std::unique_ptr<T, ROSMessageTypeDeleter> msg)
{
  if (!intra_process_is_enabled_) {
    this->do_inter_process_publish(*msg);
    return;
  }
  // If an interprocess subscription exist, then the unique_ptr is promoted
  // to a shared_ptr and published.
  // This allows doing the intraprocess publish first and then doing the
  // interprocess publish, resulting in lower publish-to-subscribe latency.
  // It's not possible to do that with an unique_ptr,
  // as do_intra_process_publish takes the ownership of the message.
  bool inter_process_publish_needed =
    get_subscription_count() > get_intra_process_subscription_count();

  if (inter_process_publish_needed) {
    auto shared_msg =
      this->do_intra_process_ros_message_publish_and_return_shared(std::move(msg));
    this->do_inter_process_publish(*shared_msg);
  } else {
    this->do_intra_process_ros_message_publish(std::move(msg));
  }
}
```

## 注意点

- 1 つが異常終了すると、**同じコンテナの全部が止まります**。安全に関わるノードは分けます。
- `component_container` は 1 スレッドです。中の 1 つが重いと、全部が遅れます。
- 受ける側が 2 つ以上で、それぞれが書き換えられる形 (`UniquePtr`) で受けると、コピーが起きます。読むだけなら `ConstSharedPtr` で受けます。
- Humble のプロセス内通信は、`VOLATILE` だけに対応しています。`TRANSIENT_LOCAL` と一緒に有効にすると、例外になります。
- Python のノードは、コンポーネントにできません。

## 発展

- 遅れの内訳は[理論のページ](../basics/theory.md#1-遅れはどこで生まれるか)にあります。まとめると転送と発見の費用が減り、代わりに故障の独立性が失われます。
- カメラのドライバ、補正、認識のように、大きなデータを順に渡す列が、最も効果の出る使い方です。
