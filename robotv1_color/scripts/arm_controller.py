#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
from sensor_msgs.msg import JointState

# 机械臂控制节点
class ArmControllerNode(Node):
    def __init__(self):
        super().__init__('arm_controller_node')

        # 订阅手部坐标话题
        self.subscription = self.create_subscription(
            Float32MultiArray,
            'hand_position',
            self.hand_callback,
            10
        )

        # 发布机械臂关节状态，给RViz用
        self.joint_pub = self.create_publisher(
            JointState,
            'joint_states',
            10
        )

        self.timer = self.create_timer(0.1, self.publish_joint_state)

        # 初始化关节角度（当前角度/真实角度，要发给rviz的）
        self.joint1_angle = 0.0
        self.joint2_angle = 0.0

        # 关节平滑变量，避免抖动闪烁（目标角度，手的位置计算出来的）
        self.target_j1 = 0.0
        self.target_j2 = 0.0

        self.get_logger().info('✅ 机械臂控制节点启动，等待手坐标...')


    # 订阅回调函数：收到坐标自动执行
    def hand_callback(self, msg):
        # 取出 x y 坐标
        hand_x = msg.data[0]
        hand_y = msg.data[1]

        # 打印观察
        self.get_logger().info(f"收到手部坐标：x={hand_x:.1f}, y={hand_y:.1f}")

        # 关节移动：注意：为了平滑，把计算出的目标角度赋值给target变量，而不是当前角度
        self.target_j1 = (hand_x - 320) / 320 * 1.57  # 关节1目标角度
        self.target_j2 = (hand_y - 240) / 240 * 1.57  # 关节2目标角度

    
    def publish_joint_state(self):

        # 平滑处理：机械臂缓慢跟随，让当前角度缓慢向目标角度靠近，消除抖动，且不会被拉回0「一阶滞后滤波/低通滤波」
        # 当前角度 = 0.8*当前角度 + 0.2*目标角度
        self.joint1_angle = self.joint1_angle * 0.8 + self.target_j1 * 0.2  
        self.joint2_angle = self.joint2_angle * 0.8 + self.target_j2 * 0.2  

        # 给RViz发关节状态
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = ['joint1', 'joint2']
        msg.position = [self.joint1_angle, self.joint2_angle]
        self.joint_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = ArmControllerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()