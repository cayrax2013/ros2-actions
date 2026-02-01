cmake_minimum_required(VERSION 3.8)
project(check_number_actions)

# Находим зависимости
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)

# Генерируем интерфейсы
rosidl_generate_interfaces(${PROJECT_NAME}
  "action/CheckNumber.action"
)

# Устанавливаем
ament_export_dependencies(rosidl_default_runtime)

ament_package()