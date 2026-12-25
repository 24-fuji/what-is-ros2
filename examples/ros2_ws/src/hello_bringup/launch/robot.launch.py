from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    share = FindPackageShare('hello_bringup')
    urdf = PathJoinSubstitution([share, 'urdf', 'robot.urdf.xacro'])
    description = ParameterValue(Command(['xacro ', urdf]), value_type=str)
    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='true', description='RViz2 を開くか'),
        Node(
            package='robot_state_publisher', executable='robot_state_publisher',
            parameters=[{'robot_description': description}]),
        Node(package='hello_py', executable='tf_broadcaster'),
        Node(
            package='rviz2', executable='rviz2',
            arguments=['-d', PathJoinSubstitution([share, 'rviz', 'robot.rviz'])],
            condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
