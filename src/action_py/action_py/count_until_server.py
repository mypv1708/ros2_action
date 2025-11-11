#!/usr/bin/env python3
import rclpy
import time
from rclpy.node import Node
from rclpy.action import ActionServer
from rclpy.action.server import ServerGoalHandle
from my_robot_interfaces.action import CountUntil


class CountUntilServerNode(Node):
    def __init__(self):
        super().__init__('count_until_server')
        self.count_until_server_ = ActionServer(
            self,
            CountUntil,
            'count_until',
            execute_callback=self.execute_callback
        )
        self.get_logger().info('Action Server has been started.')

    def execute_callback(self, goal_handle: ServerGoalHandle):
        # Lấy goal
        target_number = goal_handle.request.target_number
        period = goal_handle.request.period

        # Kiểm tra input hợp lệ
        if target_number <= 0:
            self.get_logger().warn('Invalid target_number, must be > 0')
            goal_handle.canceled()
            result = CountUntil.Result()
            result.reached_number = 0
            return result

        if period < 0:
            self.get_logger().warn('Invalid period, must be >= 0')
            goal_handle.canceled()
            result = CountUntil.Result()
            result.reached_number = 0
            return result

        self.get_logger().info(f'Counting until {target_number} with period {period} seconds.')

        counter = 0
        rate = self.create_rate(1 / period if period > 0 else 10)  # fallback 10Hz nếu period=0

        while counter < target_number:
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info(f'Goal canceled at count {counter}.')
                result = CountUntil.Result()
                result.reached_number = counter
                return result

            counter += 1

            # Gửi feedback
            feedback_msg = CountUntil.Feedback()
            feedback_msg.current_number = counter
            goal_handle.publish_feedback(feedback_msg)
            self.get_logger().info(f'Current number: {counter}')

            # Delay
            time.sleep(period)

        # Hoàn thành goal
        goal_handle.succeed()
        result = CountUntil.Result()
        result.reached_number = counter
        self.get_logger().info(f'Goal completed. Reached number: {counter}')
        return result


def main(args=None):
    rclpy.init(args=args)
    node = CountUntilServerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()