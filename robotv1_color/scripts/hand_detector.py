#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
import cv2
import numpy as np

class HandDetectorNode(Node):
    def __init__(self):
        super().__init__('hand_detector_node')
        
        # 创建话题发布者
        self.publisher = self.create_publisher(
            Float32MultiArray,
            'hand_position',
            10
        )
        
        # 创建定时器
        self.timer = self.create_timer(0.1, self.timer_callback)
        self.cap = cv2.VideoCapture(0)
        self.get_logger().info("✅ 手部识别启动")

    # 定义回调函数
    def timer_callback(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        frame = cv2.flip(frame, 1)                      # 图像镜像（1：水平翻转； 0：垂直翻转）
        frame = cv2.GaussianBlur(frame, (3,3), 0)       # 高斯模糊
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)    # 颜色空间转换

        # 皮肤颜色识别
        lower_skin = np.array([0, 50, 140])
        upper_skin = np.array([12, 150, 210])

        # 二值化，扣出皮肤
        mask = cv2.inRange(hsv, lower_skin, upper_skin)

        # 形态学去噪
        kernel = np.ones((2,2), np.uint8)                       # 2*2 小方块核
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)   # 开运算 腐蚀+膨胀 去小白点
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)  # 闭运算 膨胀+腐蚀 补小黑洞

        # 找最大轮廓
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if contours:
            max_cnt = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(max_cnt)

            # 面积过滤
            if 4000 < area < 35000:
                x, y, w, h = cv2.boundingRect(max_cnt)  # 获取外接矩形 x，y 矩形左上角角标
                cx = x + w // 2                         # 计算中心点
                cy = y + h // 2

                cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)
                cv2.circle(frame, (cx,cy), 8, (255,0,0), -1)

                # 创建ros消息
                msg = Float32MultiArray()
                msg.data = [float(cx), float(cy)]
                self.publisher.publish(msg)             # 发布坐标

        # 显示画面
        cv2.imshow("Hand Detection", frame)
        cv2.waitKey(1)                                  # 等待 1 毫秒，让画面刷新，防止窗口卡死

def main(args=None):
    rclpy.init(args=args)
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