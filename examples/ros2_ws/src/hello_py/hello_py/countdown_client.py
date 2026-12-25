import sys

import rclpy
from action_msgs.msg import GoalStatus
from hello_interfaces.action import Countdown
from rclpy.action import ActionClient
from rclpy.node import Node

STATUS = {
    GoalStatus.STATUS_SUCCEEDED: 'SUCCEEDED',
    GoalStatus.STATUS_CANCELED: 'CANCELED',
    GoalStatus.STATUS_ABORTED: 'ABORTED',
}


class CountdownClient(Node):
    """cancel_at の数まで来たら取り消す。0 なら取り消さない。"""

    def __init__(self, from_number, cancel_at):
        super().__init__('countdown_client')
        self.cancel_at = cancel_at
        self.goal_handle = None
        self.finished = False
        self.client = ActionClient(self, Countdown, 'countdown')
        self.client.wait_for_server()
        goal = Countdown.Goal()
        goal.from_number = from_number
        future = self.client.send_goal_async(goal, feedback_callback=self.on_feedback)
        future.add_done_callback(self.on_goal_response)

    def on_goal_response(self, future):
        self.goal_handle = future.result()
        if not self.goal_handle.accepted:
            self.get_logger().info('断られました')
            self.finished = True
            return
        self.get_logger().info('受け付けられました')
        self.goal_handle.get_result_async().add_done_callback(self.on_result)

    def on_feedback(self, message):
        n = message.feedback.current_number
        self.get_logger().info(f'途中経過: {n}')
        if n == self.cancel_at and self.goal_handle is not None:
            self.get_logger().info('取り消しを頼みます')
            self.goal_handle.cancel_goal_async()

    def on_result(self, future):
        response = future.result()
        status = STATUS.get(response.status, response.status)
        self.get_logger().info(f'結果: {status}, last_number={response.result.last_number}')
        self.finished = True


def main():
    rclpy.init()
    from_number = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    cancel_at = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    node = CountdownClient(from_number, cancel_at)
    while rclpy.ok() and not node.finished:
        rclpy.spin_once(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
