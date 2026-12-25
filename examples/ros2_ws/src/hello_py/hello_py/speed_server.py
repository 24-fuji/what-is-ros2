import rclpy
from hello_interfaces.srv import SetSpeed
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

MAX_SPEED = 1.0


def check_speed(speed):
    """速さが範囲内かを調べ、(成否, 理由) を返す。ROS を使わないので単体で試せる。"""
    if not 0.0 <= speed <= MAX_SPEED:
        return False, f'範囲外です (0.0 から {MAX_SPEED})'
    return True, f'{speed} m/s に設定しました'


class SpeedServer(Node):
    def __init__(self):
        super().__init__('speed_server')
        self.srv = self.create_service(SetSpeed, 'set_speed', self.on_request)

    def on_request(self, request, response):
        response.success, response.message = check_speed(request.speed)
        self.get_logger().info(f'要求 {request.speed}: {response.message}')
        return response


def main():
    rclpy.init()
    node = SpeedServer()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
