# CMakeLists.txt 管【编译依赖】

# CMake 最低版本要求，ROS2 Humble 必须用 3.8
cmake_minimum_required(VERSION 3.8)

# 项目名称，必须和 package.xml 里的 <name> 一样
project(robotv1_shape)

# 编译器检查，如果是 GCC 或者 Clang 就打开严格的检查警告
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# 寻找 ROS2 依赖包，每一行对应 package.xml 里的 <depend>（写编译时需要用到的库，测试类工具类不写）
find_package(ament_cmake REQUIRED)
find_package(rclpy REQUIRED)
find_package(std_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(cv_bridge REQUIRED)

# 安装文件夹：把 launch scripts urdf 和 rviz 安装到 ROS2 系统里（share 放启动文件、配置）
install(
  DIRECTORY launch scripts urdf rviz
  DESTINATION share/${PROJECT_NAME}
)

# 安装 Python 可执行文件（lib 放可执行程序）
install(PROGRAMS
  scripts/hand_detector.py
  scripts/arm_controller.py
  DESTINATION lib/${PROJECT_NAME}
)

# 测试模块，代码格式检查
if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependencies()
endif()

# 标记 ROS2 包结束（告诉ROS2这是一个合法的功能包）
ament_package()