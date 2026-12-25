import math

import rclpy
from geometry_msgs.msg import TransformStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from tf2_ros import TransformBroadcaster


class TfBroadcaster(Node):
    """odom から見た base_link を、半径 1 m の円に沿って動かす。"""

    def __init__(self):
        super().__init__('tf_broadcaster')
        self.broadcaster = TransformBroadcaster(self)
        self.start = self.get_clock().now()
        self.create_timer(0.05, self.on_timer)

    def on_timer(self):
        now = self.get_clock().now()
        angle = 0.5 * (now - self.start).nanoseconds * 1e-9
        t = TransformStamped()
        t.header.stamp = now.to_msg()
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_link'
        t.transform.translation.x = math.cos(angle)
        t.transform.translation.y = math.sin(angle)
        yaw = angle + math.pi / 2
        t.transform.rotation.z = math.sin(yaw / 2)
        t.transform.rotation.w = math.cos(yaw / 2)
        self.broadcaster.sendTransform(t)


def main():
    rclpy.init()
    node = TfBroadcaster()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
