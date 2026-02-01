import rclpy
import threading
from rclpy.action import ActionClient
from rclpy.node import Node

from check_number_actions.action import CheckNumber


class CheckNumberClient(Node):
    def __init__(self):
        super().__init__('check_number_action_client')
        self._action_client = ActionClient(self, CheckNumber, 'check_number')
        self._goal_handle = None
        self._input_thread = None

    def send_goal(self, number):
        goal_msg = CheckNumber.Goal()
        goal_msg.number = number

        self._action_client.wait_for_server()
        
        self.get_logger().info(f'Отправка числа {number} на проверку...')

        self._send_goal_future = self._action_client.send_goal_async(
            goal_msg, 
            feedback_callback=self.feedback_callback
        )
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        self._goal_handle = future.result()
        
        if not self._goal_handle.accepted:
            self.get_logger().info('Цель отклонена сервером')
            rclpy.shutdown()
            return
        
        self.get_logger().info('Цель принята сервером')
        
        # Запускаем поток для ожидания Enter (отмены)
        threading.Thread(target=self.wait_for_enter, daemon=True).start()

        # Ждём результат
        self._get_result_future = self._goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def wait_for_enter(self):
        try:
            input()
            self.cancel_goal()
        except (EOFError, KeyboardInterrupt):
            pass

    def cancel_goal(self):
        if self._goal_handle:
            self.get_logger().info('Отправка запроса на отмену')
            self._goal_handle.cancel_goal_async()

    def get_result_callback(self, future):
        result_wrapper = future.result()
        result = result_wrapper.result
        status = result_wrapper.status
        
        # Статусы: 4=SUCCEEDED, 5=CANCELED, 6=ABORTED
        if status == 4:  # Успешно завершено
            self.get_logger().info(f'Результат: {result.type_number}')
        elif status == 5:  # Отменено
            self.get_logger().info('Задача была отменена')
        elif status == 6:  # Прервано
            self.get_logger().info('Задача была прервана (aborted)')
        else:
            self.get_logger().info(f'Задача завершена со статусом: {status}')
        
        rclpy.shutdown()

    def feedback_callback(self, feedback_msg):
        feedback = feedback_msg.feedback
        self.get_logger().info(f'Получен feedback: текущее число = {feedback.number_now}')


def main(args=None):
    rclpy.init(args=args)
    client = CheckNumberClient()
    client.send_goal(10)
    rclpy.spin(client)