import rclpy
from rcl_interfaces.msg import FloatingPointRange, ParameterDescriptor, SetParametersResult
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class ParamNode(Node):
    def __init__(self):
        super().__init__('param_node')
        self.declare_parameter('robot_name', 'taro')
        self.declare_parameter(
            'speed', 0.5,
            ParameterDescriptor(
                description='速さ [m/s]',
                floating_point_range=[FloatingPointRange(from_value=0.0, to_value=1.0)]))
        self.add_on_set_parameters_callback(self.on_set)
        self.create_timer(1.0, self.on_timer)

    def on_set(self, params):
        for p in params:
            if p.name == 'robot_name' and p.value == '':
                return SetParametersResult(successful=False, reason='名前が空です')
        return SetParametersResult(successful=True)

    def on_timer(self):
        name = self.get_parameter('robot_name').value
        speed = self.get_parameter('speed').value
        self.get_logger().info(f'{name}: {speed} m/s')


def main():
    rclpy.init()
    node = ParamNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
