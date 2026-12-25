from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    params = PathJoinSubstitution([FindPackageShare('hello_bringup'), 'config', 'params.yaml'])
    return LaunchDescription([
        DeclareLaunchArgument('ns', default_value='robot1', description='名前空間'),
        DeclareLaunchArgument('listen', default_value='true', description='listener も動かすか'),
        Node(package='hello_py', executable='talker', namespace=LaunchConfiguration('ns')),
        Node(
            package='hello_cpp', executable='listener', namespace=LaunchConfiguration('ns'),
            condition=IfCondition(LaunchConfiguration('listen'))),
        Node(package='hello_py', executable='param_node', parameters=[params], output='screen'),
    ])
