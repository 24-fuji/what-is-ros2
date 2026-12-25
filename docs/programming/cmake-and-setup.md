# CMake と setup.py

ビルドの設定で、よく使う形をまとめます。

## 大原則: インストールしたものだけが見つかる

ROS 2 の道具は、`src` ではなく **`install`** を見ます。launch、設定、URDF などのファイルは、インストールの設定を書かないと「見つからない」と言われます。

## Python: ファイルを加える

```python
import os
from glob import glob
from setuptools import setup

data_files=[
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
    (os.path.join('share', package_name, 'launch'), glob('launch/*')),
    (os.path.join('share', package_name, 'config'), glob('config/*')),
],
```

## C++: ファイルを加える

```cmake
install(DIRECTORY launch config urdf rviz
  DESTINATION share/${PROJECT_NAME})
```

## C++: ライブラリを作り、他のパッケージに使わせる

```cmake
add_library(my_lib src/my_lib.cpp)
target_include_directories(my_lib PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include/${PROJECT_NAME}>)
ament_target_dependencies(my_lib PUBLIC rclcpp)

install(DIRECTORY include/ DESTINATION include/${PROJECT_NAME})
install(TARGETS my_lib EXPORT export_${PROJECT_NAME}
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION bin)

ament_export_targets(export_${PROJECT_NAME} HAS_LIBRARY_TARGET)
ament_export_dependencies(rclcpp)
```

使う側は `find_package(my_pkg REQUIRED)` と `ament_target_dependencies(node my_pkg)` です。

## サンプルの全体

サンプル: [`hello_cpp/CMakeLists.txt`](../../examples/ros2_ws/src/hello_cpp/CMakeLists.txt)

```cmake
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
```

サンプル: [`hello_py/setup.py`](../../examples/ros2_ws/src/hello_py/setup.py)

```python
from setuptools import setup

package_name = 'hello_py'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='user',
    maintainer_email='user@example.com',
    description='rclpy のサンプル',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'talker = hello_py.talker:main',
            'listener = hello_py.listener:main',
            'speed_server = hello_py.speed_server:main',
            'speed_client = hello_py.speed_client:main',
            'countdown_server = hello_py.countdown_server:main',
            'countdown_client = hello_py.countdown_client:main',
            'param_node = hello_py.param_node:main',
            'deadlock = hello_py.deadlock:main',
            'tf_broadcaster = hello_py.tf_broadcaster:main',
            'tf_listener = hello_py.tf_listener:main',
        ],
    },
)
```

## どこにインストールされるか

| もの | 場所 | 見つける方法 |
|---|---|---|
| 実行ファイル | `install/pkg/lib/pkg/` | `ros2 run` |
| launch、設定 | `install/pkg/share/pkg/` | `ros2 launch`、`get_package_share_directory('pkg')` |
| ライブラリ | `install/pkg/lib/` | リンカ |

## 速くする

```bash
colcon build --cmake-args -DCMAKE_BUILD_TYPE=Release
```

何も指定しないと、C++ は**最適化なし**でビルドされます。画像処理や制御の速さを測る前に、`Release` にしたか確かめてください。

## 注意点

- 実行ファイルは `lib/${PROJECT_NAME}` に入れます。`bin` に入れると `ros2 run` で見つかりません。
- `ament_package()` は最後に 1 回だけ書きます。
- `ament_target_dependencies` と、`PUBLIC` や `PRIVATE` を付けない `target_link_libraries` を、同じターゲットで混ぜると CMake のエラーになることがあります。どちらかにそろえます。
- Python のパッケージの `setup.cfg` は、消したり変えたりしないでください。`ros2 run` で見つからなくなります。
