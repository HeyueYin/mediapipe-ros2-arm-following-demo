#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
# 强制优先使用系统 OpenCV（ROS2 安全路径）
sys.path.insert(0, '/usr/lib/python3/dist-packages')    # Ubuntu 20.04 路径

import os   # 用于路径处理
import cv2  # 确保加载的是 /usr 下的 cv2
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
import mediapipe as mp
from mediapipe import Image
from mediapipe import ImageFormat

class HandDetectorNode(Node):
    def __init__(self):
        super().__init__('hand_detector_node')
        
        # 创建话题发布者
        self.publisher = self.create_publisher(
            Float32MultiArray,
            'hand_position',
            10
        )
        
         # 展开模型路径
        model_path = os.path.expanduser(
            "~/ros2_ws/src/robotv1_shape/models/hand_detection/hand_landmarker.task"
        )
        # 初始化MediaPipe Tasks API，给基础配置
        base_options = mp.tasks.BaseOptions(
            model_asset_path = model_path               # 传递模型的绝对路径
        )
        
        # 手部检测模型的参数配置，给识别规则
        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options = base_options,                # 绑定模型路径基础配置
            num_hands = 1,                              # 单手模式
            min_hand_detection_confidence = 0.7,        # 最小检测置信度70%
            min_tracking_confidence = 0.5               # 最小跟踪置信度50%
        )
        # 创建检测器实例对象，自动处理模型加载
        self.detector = mp.tasks.vision.HandLandmarker.create_from_options(options)

        # 创建定时器
        self.timer = self.create_timer(0.033, self.timer_callback)
        self.cap = cv2.VideoCapture(0)                  # 0：默认主摄像头编号
        self.get_logger().info("✅ 手部识别启动")

    # 定义回调函数
    def timer_callback(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        frame = cv2.flip(frame, 1)                      # 图像镜像（1：水平翻转； 0：垂直翻转）
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  # 颜色空间转换，MediaPipe 需 RGB

        # 使用MediaPipe Tasks API处理图像
        mp_frame = Image(image_format=ImageFormat.SRGB, data=frame) # 格式转换，OpenCV 画面 → MediaPipe AI 能识别的专用画面
        results = self.detector.detect(mp_frame)        # 核心检测

        hand_detected = False                           # 标记是否检测到手
        show_frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)  # 提前创建BGR帧

        # 解析检测结果，results.hand_landmarks：存放所有识别到的手的21个关节点集合，有值 = 检测到手
        if results.hand_landmarks:
            hand_landmarks = results.hand_landmarks[0]  # 从所有手里，拿出【第1只手】[0]是手的编号
            index_finger_tip = hand_landmarks[8]        # 从这只手的21个点里，拿出【8号：食指尖】
            
            # 转换为像素坐标
            h, w, _ = frame.shape
            pixel_x = int(index_finger_tip.x * w)
            pixel_y = int(index_finger_tip.y * h)
            
            # 实现关键点连线
            self.draw_hand_connections(show_frame, hand_landmarks, w, h)    
            cv2.circle(show_frame, (pixel_x, pixel_y), 8, (0, 0, 255), -1) # 画食指尖红点
            
            # 发布像素坐标
            msg = Float32MultiArray()
            msg.data = [float(pixel_x), float(pixel_y)]
            self.publisher.publish(msg)                 # 发布坐标
            hand_detected = True


        # 画面显示
        cv2.imshow("Hand Detection", show_frame)        # 把画面塞进窗口缓存
        key = cv2.waitKey(1)                            # 等待 1 毫秒，刷新 + 计时 + 键盘监听
        if key & 0xFF == 27:                            # ESC 退出
            self.cap.release()
            cv2.destroyAllWindows()
        # 无手时显示提示
        if not hand_detected:
            self.get_logger().debug("🔍 未检测到手部")

    # 自己实现手部关键点连线
    def draw_hand_connections(self, image, landmarks, img_width, img_height):
        """根据HAND_CONNECTIONS手动绘制手部连线"""
        # MediaPipe官方手部关键点连接关系
        HAND_CONNECTIONS = [
            (0,1), (1,2), (2,3), (3,4),                 # 拇指
            (0,5), (5,6), (6,7), (7,8),                 # 食指
            (0,9), (9,10), (10,11), (11,12),            # 中指
            (0,13), (13,14), (14,15), (15,16),          # 无名指
            (0,17), (17,18), (18,19), (19,20),          # 小指
            (5,9), (9,13), (13,17), (0,17)              # 手掌
        ]
        
        # 转换归一化坐标为像素坐标
        points = []
        for lm in landmarks:
            px = int(lm.x * img_width)
            py = int(lm.y * img_height)
            points.append((px, py))                     # 循环结束后：points盒子里装好了21个关节的像素坐标
        
        # 绘制所有连线
        for connection in HAND_CONNECTIONS:
            start_idx, end_idx = connection
            cv2.line(image, points[start_idx], points[end_idx], (0, 255, 0), 2)

                                             

def main(args=None):
    rclpy.init(args=args)  # 初始化ROS2 Python客户端，运行ROS2程序的第一步
    node = HandDetectorNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.cap.release()
    cv2.destroyAllWindows()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()