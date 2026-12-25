from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import ComposableNodeContainer
from launch_ros.descriptions import ComposableNode


def generate_launch_description():
    intra = {'use_intra_process_comms': LaunchConfiguration('intra')}
    return LaunchDescription([
        DeclareLaunchArgument('intra', default_value='true', description='プロセス内通信を使うか'),
        ComposableNodeContainer(
            name='container', namespace='',
            package='rclcpp_components', executable='component_container',
            composable_node_descriptions=[
                ComposableNode(
                    package='hello_cpp', plugin='hello_cpp::Producer',
                    extra_arguments=[intra]),
                ComposableNode(
                    package='hello_cpp', plugin='hello_cpp::Consumer',
                    extra_arguments=[intra]),
            ],
            output='screen'),
    ])
