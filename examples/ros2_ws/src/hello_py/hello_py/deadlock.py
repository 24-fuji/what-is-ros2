"""コールバックの中でサービスの応答を待つと固まることを試す。

ros2 run hello_py deadlock bad    1 スレッド。応答を受け取れない
ros2 run hello_py deadlock good   別のグループと複数スレッド。受け取れる
"""
import sys
import threading

import rclpy
from hello_interfaces.srv import SetSpeed
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.executors import MultiThreadedExecutor, SingleThreadedExecutor
from rclpy.node import Node


class Caller(Node):
    def __init__(self, separate_group):
        super().__init__('caller')
        group = MutuallyExclusiveCallbackGroup() if separate_group else None
        self.client = self.create_client(SetSpeed, 'set_speed', callback_group=group)
        self.timer = self.create_timer(0.5, self.on_timer)

    def on_timer(self):
        self.timer.cancel()
        done = threading.Event()
        future = self.client.call_async(SetSpeed.Request(speed=0.3))
        future.add_done_callback(lambda _: done.set())
        self.get_logger().info('応答を待ちます')
        # client.call() は時間切れなしで同じことをするので、永久に固まる
        if done.wait(timeout=3.0):
            self.get_logger().info(f'受信: {future.result().message}')
        else:
            self.get_logger().error('3 秒待っても応答を受け取れません')
        raise SystemExit


def main():
    rclpy.init()
    good = len(sys.argv) > 1 and sys.argv[1] == 'good'
    node = Caller(separate_group=good)
    node.client.wait_for_service()
    executor = MultiThreadedExecutor() if good else SingleThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
