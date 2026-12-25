#include <chrono>
#include <memory>
#include <string>
#include <vector>

#include "rclcpp/rclcpp.hpp"

using namespace std::chrono_literals;

class ParamNode : public rclcpp::Node
{
public:
  ParamNode()
  : Node("param_node")
  {
    declare_parameter("robot_name", "taro");

    rcl_interfaces::msg::ParameterDescriptor desc;
    desc.description = "速さ [m/s]";
    desc.floating_point_range.resize(1);
    desc.floating_point_range[0].from_value = 0.0;
    desc.floating_point_range[0].to_value = 1.0;
    declare_parameter("speed", 0.5, desc);

    on_set_ = add_on_set_parameters_callback(
      [](const std::vector<rclcpp::Parameter> & params) {
        rcl_interfaces::msg::SetParametersResult result;
        result.successful = true;
        for (const auto & p : params) {
          if (p.get_name() == "robot_name" && p.as_string().empty()) {
            result.successful = false;
            result.reason = "名前が空です";
          }
        }
        return result;
      });
    timer_ = create_wall_timer(
      1s, [this]() {
        RCLCPP_INFO(
          get_logger(), "%s: %.2f m/s",
          get_parameter("robot_name").as_string().c_str(),
          get_parameter("speed").as_double());
      });
  }

private:
  OnSetParametersCallbackHandle::SharedPtr on_set_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<ParamNode>());
  rclcpp::shutdown();
  return 0;
}
