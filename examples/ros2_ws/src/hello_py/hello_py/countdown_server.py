import time

import rclpy
from hello_interfaces.action import Countdown
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node


class CountdownServer(Node):
    def __init__(self):
        super().__init__('countdown_server')
        self.server = ActionServer(
            self, Countdown, 'countdown',
            execute_callback=self.execute,
            goal_callback=self.on_goal,
            cancel_callback=self.on_cancel,
            callback_group=ReentrantCallbackGroup())

    def on_goal(self, goal_request):
        if goal_request.from_number <= 0:
            self.get_logger().info('ゴールを断りました')
            return GoalResponse.REJECT
        return GoalResponse.ACCEPT

    def on_cancel(self, goal_handle):
        self.get_logger().info('取り消しを受け付けました')
        return CancelResponse.ACCEPT

    def execute(self, goal_handle):
        feedback = Countdown.Feedback()
        result = Countdown.Result()
        for n in range(goal_handle.request.from_number, 0, -1):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('途中でやめました')
                return result
            feedback.current_number = n
            goal_handle.publish_feedback(feedback)
            result.last_number = n
            time.sleep(0.5)
        goal_handle.succeed()
        self.get_logger().info('最後まで数えました')
        return result


def main():
    rclpy.init()
    node = CountdownServer()
    try:
        rclpy.spin(node, executor=MultiThreadedExecutor())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
