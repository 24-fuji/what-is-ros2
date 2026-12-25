import sys

import rclpy
from hello_interfaces.srv import SetSpeed
from rclpy.node import Node


class SpeedClient(Node):
    def __init__(self):
        super().__init__('speed_client')
        self.client = self.create_client(SetSpeed, 'set_speed')

    def send(self, speed):
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('サービスを待っています')
        request = SetSpeed.Request()
        request.speed = speed
        return self.client.call_async(request)


def main():
    rclpy.init()
    node = SpeedClient()
    speed = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
    future = node.send(speed)
    rclpy.spin_until_future_complete(node, future, timeout_sec=5.0)
    if future.done():
        response = future.result()
        node.get_logger().info(f'success={response.success} message={response.message}')
    else:
        node.get_logger().error('5 秒以内に応答がありません')
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
