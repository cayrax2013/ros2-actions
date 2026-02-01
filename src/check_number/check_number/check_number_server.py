import time
import rclpy
from rclpy.action import ActionServer, CancelResponse
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node

from check_number_actions.action import CheckNumber


class CheckNumberServer(Node):

    def __init__(self):
        super().__init__('check_number_action_server')
        
        self._action_server = ActionServer(
            self,
            CheckNumber,
            'check_number',
            self.execute_callback,
            cancel_callback=self.cancel_callback,
        )

    def cancel_callback(self, goal_handle):
        self.get_logger().info('Получен запрос на отмену задачи')
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):
        self.get_logger().info(f'Выполненяю цель с number={goal_handle.request.number}')

        # Получаем начальное число
        current_number = goal_handle.request.number
        
        # Пока число не станет 0 или 1
        while current_number not in [0, 1]:
            # Проверка отмены в цикле
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                result = CheckNumber.Result()
                result.type_number = "Отменено"
                return result
            
            # Вычитаем число на 2
            current_number = current_number - 2
            
            # Создаём feedback сообщение
            feedback_msg = CheckNumber.Feedback()
            feedback_msg.number_now = current_number
            
            self.get_logger().info(f'Текущее число: {current_number}')
            goal_handle.publish_feedback(feedback_msg)
            
            # Задержка
            time.sleep(1)
        
        # Завершаем успешно
        goal_handle.succeed()
        
        # Определяем результат
        result = CheckNumber.Result()
        if current_number == 1:
            result.type_number = 'Нечётное число'
        else:
            result.type_number = 'Чётное число'
        
        self.get_logger().info(f'Задача успешно завершена! Результат: {result.type_number}')
        return result


def main(args=None):
    rclpy.init(args=args)
    server = CheckNumberServer()
    executor = MultiThreadedExecutor()
    executor.add_node(server)
    
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        server.destroy_node()