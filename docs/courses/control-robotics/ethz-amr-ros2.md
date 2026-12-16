# ETH Zurich AMR & ROS 2：自主移动机器人与导航栈 (Autonomous Mobile Robots)

> - **开课院校 / 授课教师**：ETH Zurich Autonomous Systems Lab（Roland Siegwart, Marco Hutter, Margarita Chli, Davide Scaramuzza）
> - **先修要求**：线性代数与刚体三维旋转（`SO(3)` / `SE(3)`）、概率论与贝叶斯滤波、反馈控制基础、Linux C++ / Python 编程
> - **实验与仿真工具栈**：Ubuntu / WSL2 + `ROS 2` (Jazzy / Humble), `Nav2`, `slam_toolbox`, `Gazebo` / `MuJoCo`, `RViz2`
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：85–115 小时（ETHZ 完整公开讲义与视频 + Python 概率定位/建图手写实现 + ROS 2 Gazebo 自主导航全栈项目）

## 课程定位：把概率机器人学（SLAM 与规划）真正跑在 ROS 2 轮式与移动底盘上

很多做嵌入式小车的同学能熟练写出 STM32 编码器测速 PID 和红外巡线，但一旦拿掉地面黑胶带，要求机器人在未知办公楼走廊里依靠激光雷达（2D/3D LiDAR）、轮式里程计（Wheel Odometry）与 IMU 实现**自主建图、重定位、动态避障与全局路径点巡航**，往往立刻掉进“调包调不通、看论文又接不上代码”的断层里。

苏黎世联邦理工学院（ETH Zurich）自主系统实验室（ASL）掌门人 **Roland Siegwart** 等人打造的 **Autonomous Mobile Robots (AMR)**，是全球移动机器人领域体系最严整的标杆课程。本指南建议采用**“ETHZ AMR 数学内核 + 现代 ROS 2 (`Nav2` + `slam_toolbox` + `Gazebo`) 全栈仿真落地”**的双环学习法：先用纯 Python/NumPy 手写一遍差速运动学积分、EKF 扩展卡尔曼定位与粒子滤波（AMCL），彻底拆掉黑盒；再进入工业界标准中间件 **ROS 2**，理解坐标变换树（`tf2`）、传感器消息时间戳对齐、占据栅格代价地图（Costmap 2D）以及全局/局部规划器插件协同。

## 核心技术全链路：运动学 → 多传感器融合定位 → SLAM → 全局/局部规划

| 自主导航子系统 | 核心算法与数学模型 | ROS 2 工业生态对应组件 |
| :--- | :--- | :--- |
| **底盘运动学与里程计** | 差速驱动（Differential）、阿克曼转向（Ackermann）与麦克纳姆全向轮正逆运动学、非完整约束（Non-holonomic） | `ros2_control` (`diff_drive_controller` / `ackermann_steering_controller`) |
| **外感受感知与特征提取** | 激光雷达飞行时间（ToF）点云去畸变、RANSAC 直线/平面提取、针孔相机投影与视觉里程计（VO）特征匹配 | `sensor_msgs/LaserScan`, `PointCloud2`, `image_pipeline` |
| **概率定位与 SLAM** | 里程计运动噪声模型、**EKF / UKF 传感器融合**、蒙特卡洛粒子滤波（MCL / AMCL）、位姿图优化（Pose-Graph SLAM） | `robot_localization` (EKF), `nav2_amcl`, `slam_toolbox` |
| **全局路径与局部轨迹规划** | 配置空间（C-Space）膨胀、Dijkstra / **A\* / Hybrid A\*** 全局搜索、**DWA（动态窗口法）/ MPPI（模型预测路径积分）**局部避障 | `Nav2` (`SmacPlannerHybrid`, `DWBLocalPlanner`, `MPPIController`) |

## ROS 2 移动机器人实车与仿真高频踩坑实录

!!! danger "90% 移动机器人‘原地画圈、建图重影、撞墙’的三大幕后真凶"
    1. **`tf2` 坐标树断裂、左右手系搞反或时间戳不同步（Extrapolation Error）**：ROS 2 严格遵循 **REP-103 / REP-105 右手坐标系标准**（车体 `base_link`：`+X` 朝前，`+Y` 朝左，`+Z` 朝上；标准变换链为 `map -> odom -> base_link -> laser_frame`）。新手最常犯的错误是把雷达装反了 `180°` 却没在 URDF 里改 `yaw = π`，或者在仿真里混用系统墙钟时间与仿真时间（忘了全局开启 `use_sim_time: true`），导致转弯时激光点云在 `RViz2` 里跟着车头一起旋转，建出的地图全是鬼影！
    2. **盲目相信轮式编码器里程计协方差**：地砖打滑或原地旋转时，轮式编码器航向角误差在几秒内就会漂出十几度！在 `robot_localization` 配置 EKF 融合轮速计与 IMU 时，**不要融合差速轮推算出的偏航角速度 `vyaw` 的绝对积分，而应赋予 IMU 陀螺仪角速度更高的权重，并在静止时做好陀螺零偏校准**。
    3. **局部代价地图（Costmap）膨胀半径（Inflation Radius）设得比机器人外接圆还小**：许多同学以为“膨胀半径 = 机器人半径”，结果 A* 全局路径紧贴墙角擦边规划，局部控制器稍微一点跟踪超调就直接卡死在门框上！正确做法是：`robot_radius`（或多边形 `footprint`）设为真实物理轮廓，而 `inflation_radius` 必须**显著大于**外接半径，靠指数衰减代价值把路径自然推向走廊中央。

在动手配置复杂的 `ROS 2 Nav2` 参数文件前，先用 20 行纯 `NumPy` 跑通差速底盘中点积分与 **EKF 状态预测协方差传播**，亲眼看看“为什么没有外部观测修正时，航向角 `θ` 的不确定度会把横向位置误差椭球迅速撑爆成香蕉形”：

```python
import numpy as np

def diff_drive_ekf_predict(x: np.ndarray, P: np.ndarray, v: float, omega: float, dt: float, Q: np.ndarray):
    """差速移动机器人位姿 [px, py, theta] 的 EKF 运动学预测与雅可比协方差更新。"""
    theta_mid = x[2] + 0.5 * omega * dt
    x_pred = x + np.array([v * np.cos(theta_mid) * dt, v * np.sin(theta_mid) * dt, omega * dt])
    # 状态转移关于 [px, py, theta] 的雅可比矩阵 F_x
    F_x = np.array([
        [1.0, 0.0, -v * np.sin(theta_mid) * dt],
        [0.0, 1.0,  v * np.cos(theta_mid) * dt],
        [0.0, 0.0,  1.0],
    ])
    P_pred = F_x @ P @ F_x.T + Q
    return x_pred, P_pred

pose, cov = np.zeros(3), np.diag([1e-4, 1e-4, 1e-4])
for _ in range(50):
    pose, cov = diff_drive_ekf_predict(pose, cov, v=0.6, omega=0.15, dt=0.1, Q=np.diag([1e-4, 1e-4, 5e-4]))
print("5秒盲走后位姿:", np.round(pose, 3), "| 位置标准差(m):", np.round(np.sqrt(np.diag(cov)[:2]), 3))
```

## 分阶段实战通关路线

1. **阶段一（算法脱敏手写期，3 周）**：学习 ETHZ AMR 讲义（运动学、感知特征、马尔可夫定位、EKF SLAM 与图搜索规划），配合开源项目 `PythonRobotics` 用纯 Python 独立实现：A* / Hybrid A* 栅格规划、Dynamic Window Approach (DWA) 局部避障，以及基于地标观测的 2D EKF-SLAM。
2. **阶段二（ROS 2 核心机制与 TF 树，2 周）**：在 Ubuntu 24.04（ROS 2 Jazzy）或 Ubuntu 22.04（ROS 2 Humble）下，彻底跑通 Topic / Service / Action 通信、自定义差速机器人 `URDF` 建模，并在 `Gazebo` 中接入虚拟 2D 激光雷达与 IMU，用 `ros2 run tf2_tools view_frames` 校验整棵 `tf2` 变换树零告警。
3. **阶段三（SLAM 建图与 Nav2 全栈闭环，3 周）**：启动 `slam_toolbox` 异步位姿图建图跑出室内地图并保存，随后切换至 `Nav2` 导航模式，分别对比差速底盘下 `DWB` 与现代采样优化控制器 **`MPPIController`** 在狭窄门口及动态障碍物面前的平顺度差异。

## 精选教材与公开资源链接

- **ETH Zurich 官方公开课程主页（含完整课件、习题与在线课程入口）**：[ETHZ ASL — Autonomous Mobile Robots (Roland Siegwart et al.)](https://asl.ethz.ch/education/lectures/autonomous_mobile_robots.html)
- **两本必读镇山教材**：
    - **课程同名配套教材**：Roland Siegwart, Illah R. Nourbakhsh, & Davide Scaramuzza, *Introduction to Autonomous Mobile Robots* (2nd Edition, MIT Press)
    - **概率定位与 SLAM 圣经**：Sebastian Thrun, Wolfram Burgard, & Dieter Fox, *Probabilistic Robotics* (MIT Press)
- **现代机器人开源中间件与仿真栈官方文档**：
    - [ROS 2 Official Documentation](https://docs.ros.org/) 与 [Nav2 Navigation Stack Documentation](https://docs.nav2.org/)
    - [Gazebo Robotics Simulator](https://gazebosim.org/) 与 [MuJoCo Physics Engine](https://mujoco.org/)
    - 算法可视化纯 Python 参考库：[AtsushiSakai/PythonRobotics](https://github.com/AtsushiSakai/PythonRobotics)
