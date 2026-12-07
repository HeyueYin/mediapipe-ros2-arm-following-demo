import os
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_name = 'robotv1_color'
    pkg_path = get_package_share_directory(pkg_name)
    urdf_path = os.path.join(pkg_path, 'urdf', 'simple_arm.urdf')

    # 读取URDF文件内容
    with open(urdf_path, 'r') as f:
        robot_desc = f.read()

    return LaunchDescription([
        # 发布URDF模型
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_desc}]
        ),
        # 启动rviz2，并自动加载配置
        Node(
            package='rviz2',
            executable='rviz2',
            output='screen',
            arguments=['-d',os.path.join(pkg_path,'rviz','arm_config.rviz')]
        ),
        # 启动手识别节点
        Node(
            package=pkg_name,
            executable='hand_detector.py',
            output='screen'
        ),
        # 启动机械臂控制节点
        Node(
            package=pkg_name,
            executable='arm_controller.py',
            output='screen'
        )

    ])