# RobotV1｜视觉手部检测驱动的 ROS2 机械臂仿真

RobotV1 是一个双关节机械臂可视化项目：摄像头检测手部位置，ROS2 节点将位置映射为关节角度，并通过 RViz 展示机械臂运动。项目提供颜色分割和手部关键点检测两个版本。**当前代码控制的是仿真模型的关节状态，不包含真实机械臂驱动。**

[观看运行演示视频](https://www.bilibili.com/video/BV1qd8J6hEuq/)

## 功能特点

- 摄像头实时获取画面，检测手部并发布像素坐标。
- 使用 ROS2 Topic（话题）在检测节点与关节控制节点之间传递坐标。
- 将坐标映射为两个关节的目标角度，并平滑更新 `joint_states`。
- 使用 URDF 描述机械臂，在 RViz 中可视化运动。

## 技术栈与版本对比

| 版本 | 手部检测方法 | 主要依赖 | 检测输出 |
| --- | --- | --- | --- |
| `robotv1_color` | OpenCV 的 HSV 颜色分割与轮廓筛选 | ROS2、Python、OpenCV、NumPy | 候选轮廓外接矩形的中心 |
| `robotv1_shape` | MediaPipe Hand Landmarker 手部关键点检测 | ROS2、Python、OpenCV、MediaPipe、模型文件 | 食指指尖位置 |

两个版本共用相同的关节控制思路和双关节 URDF 模型。颜色版更便于理解基础图像处理流程；关键点版展示了基于模型的手部定位。

## 系统架构

```text
摄像头
  ↓
hand_detector.py
  ↓  hand_position（Float32MultiArray：x、y 像素坐标）
arm_controller.py
  ↓  joint_states（JointState：两个关节的角度）
robot_state_publisher + URDF
  ↓
RViz 机械臂可视化
```

每个包的 `launch/display_arm.launch.py` 配置了检测节点、控制节点、`robot_state_publisher` 和 RViz。

## 运行方法

运行环境需要 ROS2、`colcon`、可用摄像头，以及对应版本的 Python 依赖。ROS2 包依赖见各包的 `package.xml`；此外，启动过程使用 `robot_state_publisher`、`rviz2`、`launch_ros` 和 `ament_index_python`。本项目尚未提供经过验证的一键安装说明。

### 克隆仓库

由于 shape 版当前使用固定模型路径，**仓库根目录需要直接作为 `~/ros2_ws/src/`**，使两个 ROS2 包直接位于该目录下。执行以下命令前，`~/ros2_ws/src` **必须不存在**；实际执行前，请将 `YOUR_GITHUB_USERNAME` 和 `YOUR_REPOSITORY` 替换为真实的 GitHub 用户名和仓库名：

```bash
mkdir -p ~/ros2_ws
git clone https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPOSITORY.git ~/ros2_ws/src
```

克隆后的布局应为：

```text
~/ros2_ws/
└── src/
    ├── robotv1_color/
    └── robotv1_shape/
```

### 下载 shape 版模型

`hand_landmarker.task` 是第三方模型文件，不包含在 GitHub 仓库中。使用以下链接下载模型：

[下载 Hand Landmarker 模型](https://huggingface.co/litert-community/MediaPipe-HandLandmarker-Full/resolve/main/hand_landmarker.task)

如目标目录不存在，先创建目录，再将下载的文件放在：

```text
~/ros2_ws/src/robotv1_shape/models/hand_detection/hand_landmarker.task
```

这对应仓库内的 `robotv1_shape/models/hand_detection/hand_landmarker.task`。当前 shape 版 `hand_detector.py` 从上述固定路径读取模型；`CMakeLists.txt` 未将 `models/` 纳入安装目录。

### 构建和启动

在已配置 ROS2 环境的终端中：

```bash
cd ~/ros2_ws
colcon build --packages-select robotv1_color robotv1_shape
source install/setup.bash

# 选择一个版本启动
ros2 launch robotv1_color display_arm.launch.py
# 或
ros2 launch robotv1_shape display_arm.launch.py
```

摄像头目前使用 OpenCV 的设备编号 `0`。关节角度映射按 640×480 画面编写；其他分辨率下的效果尚未验证。

## 目录概览

```text
robotv1_color/          # HSV 颜色分割版本
robotv1_shape/          # MediaPipe 关键点版本；模型需单独下载
```

每个 ROS2 包内，`scripts/` 是节点源码，`launch/` 是启动文件，`urdf/` 是机械臂描述，`rviz/` 是可视化配置。

> 说明：本项目曾完成本地运行演示，视频见上方。README 根据现有源码整理，当前发布版本未重新执行构建验证。shape 版模型需单独下载，并遵循模型来源的使用许可。
