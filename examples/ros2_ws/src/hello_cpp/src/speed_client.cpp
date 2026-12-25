#include <chrono>
#include <cstdlib>
#include <memory>

#include "hello_interfaces/srv/set_speed.hpp"
#include "rclcpp/rclcpp.hpp"

using namespace std::chrono_literals;
using SetSpeed = hello_interfaces::srv::SetSpeed;

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<rclcpp::Node>("speed_client");
  auto client = node->create_client<SetSpeed>("set_speed");

  while (!client->wait_for_service(1s)) {
    if (!rclcpp::ok()) {
      return 1;
    }
    RCLCPP_INFO(node->get_logger(), "サービスを待っています");
  }

  auto request = std::make_shared<SetSpeed::Request>();
  request->speed = argc > 1 ? std::atof(argv[1]) : 0.5;
  auto future = client->async_send_request(request);

  if (rclcpp::spin_until_future_complete(node, future, 5s) ==
    rclcpp::FutureReturnCode::SUCCESS)
  {
    auto response = future.get();
    RCLCPP_INFO(
      node->get_logger(), "success=%s message=%s",
      response->success ? "true" : "false", response->message.c_str());
  } else {
    client->remove_pending_request(future);
    RCLCPP_ERROR(node->get_logger(), "5 秒以内に応答がありません");
  }
  rclcpp::shutdown();
  return 0;
}
