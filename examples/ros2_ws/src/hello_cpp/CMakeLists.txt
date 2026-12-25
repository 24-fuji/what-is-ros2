cmake_minimum_required(VERSION 3.8)
project(hello_cpp)

if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_action REQUIRED)
find_package(rclcpp_components REQUIRED)
find_package(rclcpp_lifecycle REQUIRED)
find_package(std_msgs REQUIRED)
find_package(hello_interfaces REQUIRED)

# 普通の実行ファイル
add_executable(talker src/talker.cpp)
ament_target_dependencies(talker rclcpp std_msgs)

add_executable(listener src/listener.cpp)
ament_target_dependencies(listener rclcpp std_msgs)

add_executable(speed_server src/speed_server.cpp)
ament_target_dependencies(speed_server rclcpp hello_interfaces)

add_executable(speed_client src/speed_client.cpp)
ament_target_dependencies(speed_client rclcpp hello_interfaces)

add_executable(countdown_server src/countdown_server.cpp)
ament_target_dependencies(countdown_server rclcpp rclcpp_action hello_interfaces)

add_executable(param_node src/param_node.cpp)
ament_target_dependencies(param_node rclcpp)

add_executable(callback_groups src/callback_groups.cpp)
ament_target_dependencies(callback_groups rclcpp)

add_executable(lifecycle_talker src/lifecycle_talker.cpp)
ament_target_dependencies(lifecycle_talker rclcpp rclcpp_lifecycle std_msgs)

# コンポーネント(共有ライブラリ)
add_library(image_components SHARED src/image_components.cpp)
ament_target_dependencies(image_components rclcpp rclcpp_components std_msgs)
rclcpp_components_register_nodes(image_components
  "hello_cpp::Producer" "hello_cpp::Consumer")

install(TARGETS
  talker listener speed_server speed_client countdown_server
  param_node callback_groups lifecycle_talker
  DESTINATION lib/${PROJECT_NAME})
install(TARGETS image_components
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION bin)

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  ament_add_gtest(test_speed test/test_speed.cpp)
  target_include_directories(test_speed PRIVATE src)
endif()

ament_package()
