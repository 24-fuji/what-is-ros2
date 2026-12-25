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
