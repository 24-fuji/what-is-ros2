import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from tf2_ros import Buffer, TransformException, TransformListener


class TfListener(Node):
    def __init__(self):
        super().__init__('tf_listener')
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.create_timer(1.0, self.on_timer)

    def on_timer(self):
        try:
            t = self.buffer.lookup_transform('odom', 'laser', Time())
        except TransformException as e:
            self.get_logger().warn(f'変換を得られません: {e}')
            return
        p = t.transform.translation
        self.get_logger().info(f'odom から見た laser: x={p.x:.2f} y={p.y:.2f} z={p.z:.2f}')


def main():
    rclpy.init()
    node = TfListener()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
