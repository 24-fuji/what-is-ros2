#include <memory>

#include "hello_interfaces/srv/set_speed.hpp"
#include "rclcpp/rclcpp.hpp"
#include "speed.hpp"

using SetSpeed = hello_interfaces::srv::SetSpeed;

class SpeedServer : public rclcpp::Node
{
public:
  SpeedServer()
  : Node("speed_server")
  {
    srv_ = create_service<SetSpeed>(
      "set_speed",
      [this](
        const std::shared_ptr<SetSpeed::Request> request,
        std::shared_ptr<SetSpeed::Response> response) {
        response->success = is_valid_speed(request->speed);
        response->message = response->success ? "設定しました" : "範囲外です";
        RCLCPP_INFO(
          get_logger(), "要求 %.2f: %s", request->speed, response->message.c_str());
      });
  }

private:
  rclcpp::Service<SetSpeed>::SharedPtr srv_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<SpeedServer>());
  rclcpp::shutdown();
  return 0;
}
