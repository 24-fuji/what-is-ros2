// 100 ms ごとの速いタイマーと、500 ms かかる遅いタイマーを同時に動かす。
//   ros2 run hello_cpp callback_groups single      1 スレッド
//   ros2 run hello_cpp callback_groups same        複数スレッド、同じグループ
//   ros2 run hello_cpp callback_groups separate    複数スレッド、別のグループ
#include <algorithm>
#include <chrono>
#include <memory>
#include <string>
#include <thread>

#include "rclcpp/rclcpp.hpp"

using namespace std::chrono_literals;
using Clock = std::chrono::steady_clock;

class TwoTimers : public rclcpp::Node
{
public:
  explicit TwoTimers(bool separate)
  : Node("two_timers")
  {
    group_ = separate ?
      create_callback_group(rclcpp::CallbackGroupType::MutuallyExclusive) : nullptr;
    fast_ = create_wall_timer(
      100ms, [this]() {
        const auto now = Clock::now();
        if (count_++ > 0) {
          worst_ = std::max(worst_, std::chrono::duration<double, std::milli>(now - last_).count());
        }
        last_ = now;
      });
    slow_ = create_wall_timer(1s, []() {std::this_thread::sleep_for(500ms);}, group_);
  }

  int count_ = 0;
  double worst_ = 0.0;

private:
  rclcpp::CallbackGroup::SharedPtr group_;
  rclcpp::TimerBase::SharedPtr fast_, slow_;
  Clock::time_point last_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  const std::string mode = argc > 1 ? argv[1] : "single";
  auto node = std::make_shared<TwoTimers>(mode == "separate");

  std::shared_ptr<rclcpp::Executor> executor;
  if (mode == "single") {
    executor = std::make_shared<rclcpp::executors::SingleThreadedExecutor>();
  } else {
    executor = std::make_shared<rclcpp::executors::MultiThreadedExecutor>(
      rclcpp::ExecutorOptions(), 4);
  }
  executor->add_node(node);
  std::thread stopper([&]() {std::this_thread::sleep_for(5050ms); executor->cancel();});
  executor->spin();
  stopper.join();
  RCLCPP_INFO(
    node->get_logger(), "%s: 5 秒間に %d 回、最大の間隔 %.0f ms",
    mode.c_str(), node->count_, node->worst_);
  rclcpp::shutdown();
  return 0;
}
