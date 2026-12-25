#include <chrono>
#include <memory>
#include <thread>

#include "hello_interfaces/action/countdown.hpp"
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp"

using namespace std::chrono_literals;
using Countdown = hello_interfaces::action::Countdown;
using GoalHandle = rclcpp_action::ServerGoalHandle<Countdown>;

class CountdownServer : public rclcpp::Node
{
public:
  CountdownServer()
  : Node("countdown_server")
  {
    server_ = rclcpp_action::create_server<Countdown>(
      this, "countdown",
      [](const rclcpp_action::GoalUUID &, std::shared_ptr<const Countdown::Goal> goal) {
        return goal->from_number > 0 ?
        rclcpp_action::GoalResponse::ACCEPT_AND_EXECUTE :
        rclcpp_action::GoalResponse::REJECT;
      },
      [](const std::shared_ptr<GoalHandle>) {
        return rclcpp_action::CancelResponse::ACCEPT;
      },
      [this](const std::shared_ptr<GoalHandle> handle) {
        // ここで時間をかけると他のコールバックが止まるので、別のスレッドに任せる
        std::thread([this, handle]() {execute(handle);}).detach();
      });
  }

private:
  void execute(const std::shared_ptr<GoalHandle> handle)
  {
    auto feedback = std::make_shared<Countdown::Feedback>();
    auto result = std::make_shared<Countdown::Result>();
    for (int n = handle->get_goal()->from_number; n > 0 && rclcpp::ok(); --n) {
      if (handle->is_canceling()) {
        handle->canceled(result);
        RCLCPP_INFO(get_logger(), "途中でやめました");
        return;
      }
      feedback->current_number = n;
      handle->publish_feedback(feedback);
      result->last_number = n;
      std::this_thread::sleep_for(500ms);
    }
    if (rclcpp::ok()) {
      handle->succeed(result);
      RCLCPP_INFO(get_logger(), "最後まで数えました");
    }
  }

  rclcpp_action::Server<Countdown>::SharedPtr server_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<CountdownServer>());
  rclcpp::shutdown();
  return 0;
}
