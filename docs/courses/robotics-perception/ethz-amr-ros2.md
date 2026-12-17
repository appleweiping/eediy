# ETH Zurich AMR & ROS 2：自主移动机器人与导航栈 (Autonomous Mobile Robots)

> - **开课院校 / 授课教师**：ETH Zurich Autonomous Systems Lab（Roland Siegwart, Marco Hutter, Margarita Chli, Davide Scaramuzza）
> - **先修要求**：线性代数与刚体三维旋转（$SO(3)$ / $SE(3)$，参考 [Northwestern ME 449](lynch-modern-robotics.md)）、概率论与贝叶斯滤波（参考 [MIT 6.041](../math-physics/mit-6041.md)）、反馈控制基础、Linux C++ / Python 编程
> - **实验与仿真工具栈**：Ubuntu 22.04 / 24.04（或 WSL2）+ `ROS 2` (Humble / Jazzy), `Nav2`, `slam_toolbox`, `Gazebo` / `MuJoCo`, `RViz2`
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：85–115 小时（ETHZ 完整公开讲义与视频 + Python 概率定位/建图手写实现 + ROS 2 Gazebo 单机与多机器人自主导航全栈项目）

## 课程定位：把概率机器人学（定位、建图与规划）真正跑在 ROS 2 移动底盘上

很多做嵌入式小车的同学能熟练写出 STM32 编码器测速 PID 和红外巡线，但一旦拿掉地面黑胶带，要求机器人在未知办公楼走廊里依靠激光雷达（2D/3D LiDAR）、轮式里程计（Wheel Odometry）与 IMU 实现**自主建图、全局重定位、动态行人避障与多目标点巡航**，往往立刻掉进“调 `ROS 2` 参数调不通、看 SLAM 论文又接不上工程代码”的断层里。把 `Nav2` 的几百行 YAML 配置当成玄学黑盒去试错，遇到坐标变换报错就一筹莫展；反过来只看纯理论推导不碰中间件消息队列与实时控制周期，写出来的算法永远停留在静态数据集上。

苏黎世联邦理工学院（ETH Zurich）自主系统实验室（ASL）**Roland Siegwart、Marco Hutter、Margarita Chli 与 Davide Scaramuzza** 联合讲授的 **Autonomous Mobile Robots (AMR)**，是全球移动机器人领域工程体系非常严整的核心课程。本指南建议采用**“ETHZ AMR 数学内核 + 现代 ROS 2 (`Nav2` + `slam_toolbox` + `Gazebo`) 单/多机全栈仿真落地”**的双环学习法：

- **内环（纯 Python 算法白盒化）**：不用任何通信中间件，直接用 150 行 `NumPy` 手写差速/阿克曼运动学中点积分、扩展卡尔曼滤波（EKF）多传感器融合、蒙特卡洛粒子滤波（AMCL）以及 A\* / 动态窗口法（DWA），彻底看清协方差椭球如何随转向打滑演化；
- **外环（工业级 `ROS 2` 系统协同）**：深入 DDS 实时发布/订阅通信服务质量（QoS）、三维刚体坐标变换树（`tf2`）、硬件抽象层（`ros2_control`）、分层占据栅格代价地图（Layered Costmap 2D），以及行为树（Behavior Tree）驱动的全局/局部规划器恢复机制与多机命名空间（Namespace）协同调度。

## 核心技术全链路：运动学 → 多传感器融合 → 建图定位 → 全局/局部规划

| 自主导航子系统 | 核心算法与数学模型 | ROS 2 工业生态对应组件 |
| :--- | :--- | :--- |
| **底盘运动学与里程计抽象** | 差速驱动（Differential）、阿克曼转向（Ackermann）与全向麦克纳姆轮正逆运动学、非完整横滑约束（Non-holonomic Constraint $\dot{y}_{\text{body}} = 0$） | `ros2_control` (`diff_drive_controller` / `ackermann_steering_controller`) |
| **外感受感知与特征几何** | 激光雷达运动畸变补偿（Deskewing）、RANSAC 直线/平面提取、针孔相机透视投影、对极几何与视觉里程计（VO）特征匹配 | `sensor_msgs/LaserScan`, `PointCloud2`, `image_pipeline`, `pointcloud_to_laserscan` |
| **概率定位与增量建图** | 里程计运动噪声模型、**EKF / UKF 异步传感器融合**、自适应蒙特卡洛粒子滤波（KLD-Sampling AMCL）、位姿图优化（Pose-Graph SLAM） | `robot_localization` (`ekf_node`), `nav2_amcl`, `slam_toolbox` |
| **全局路径与局部轨迹控制** | 配置空间（C-Space）障碍膨胀、**A\* / Hybrid A\*（兼顾最小转弯半径）**全局搜索、**DWA / MPPI（模型预测路径积分采样控制）**局部避障 | `Nav2` (`SmacPlannerHybrid`, `DWBLocalPlanner`, `MPPIController`, `BehaviorTree.CPP`) |

## ROS 2 移动机器人实车与多机仿真高频踩坑实录

!!! warning "90% 移动机器人‘原地画圈、建图重影、门框卡死’的四大幕后根因"
    1. **`tf2` 坐标树断裂、左右手系搞反或仿真时钟不同步（Extrapolation into the Future/Past）**：`ROS 2` 严格执行 **REP-103 / REP-105 右手坐标系规范**（车体 `base_link`：`+X` 朝前、`+Y` 朝左、`+Z` 朝上；标准父子变换链为 `map -> odom -> base_link -> laser_frame`）。新手最常犯的错误是实物激光雷达倒装或反装了 $180^\circ$ 却没在 URDF 的 `<origin rpy="0 0 3.14159"/>` 里修正，或者在 `Gazebo` 仿真中漏配某个节点的 `use_sim_time: true`（导致系统墙钟 `1700000000s` 与仿真时钟 `12.4s` 混杂），结果车一转弯激光点云就在 `RViz2` 里跟着车头一起旋转，建出的墙壁全是重影！
    2. **在 `robot_localization` 中重复积分轮速计偏航角与 IMU 数据**：光滑环氧地坪打滑或原地旋转时，左右轮编码器差速推算的航向角在几个弯道后就会漂出十几度。配置 EKF 融合轮式里程计（`/odom`）与 IMU（`/imu/data`）时，**应当只取轮速计的纵向线速度 $v_x$，而将偏航角速度 $\omega_z$（或相对航向角）交给已完成静止零偏校准的 IMU 陀螺仪主导**，切忌把同一物理自由度的积分位置和微分速度同时开启导致协方差过度自信（Overconfidence）。
    3. **把代价地图膨胀半径 `inflation_radius` 设成等于机器人外接半径 `robot_radius`**：很多同学误以为“膨胀半径就是防撞体积”，把它设成和车宽一样大，结果全局 A\* 规划出的最短折线紧紧贴着走廊墙角与门框内侧擦边走；局部控制器只要有一点点速度跟踪超调，激光点云立刻落入致命障碍区（Lethal Obstacle），触发恢复行为原地疯狂自转！正确工程规范是：`footprint` 或 `robot_radius` 严格填写物理轮廓，而 **`inflation_radius` 必须显著大于车体半径（例如 $0.25\text{ m}$ 车体配 $0.55\text{–}0.80\text{ m}$ 膨胀半径）**，调节指数衰减系数 `cost_scaling_factor` 让走廊中心自然形成平滑的低代价势谷。
    4. **多机器人（Multi-Robot）ROS 2 联调时的全局 `/tf` 踩踏与 DDS 域串扰**：当你在同一局域网或同一 `Gazebo` 世界启动多台机器人协同探索时，如果两台车都向全局 `/tf` 发布 `odom -> base_link`，整棵坐标树会瞬间高频闪断撕裂！多机架构必须通过 `PushRosNamespace` 将每台机器人的话题、Action 服务以及 `frame_prefix`（如 `robot1/odom -> robot1/base_link`）彻底隔离，或者为独立测试机配置不同的 `ROS_DOMAIN_ID`。

在动手修改几百行 `Nav2` 参数之前，先用下面这段纯 `NumPy` 脚本跑通**差速底盘中点运动学预测 + 距离方位角地标观测的完整 2D EKF 定位闭环**，直观对比“纯里程计盲走香蕉形不确定度发散”与“单颗已知信标卡尔曼更新瞬间收敛”的协方差迹变化：

```python
import numpy as np

def wrap_angle(a: float) -> float:
    return (a + np.pi) % (2.0 * np.pi) - np.pi

def ekf_step(x: np.ndarray, P: np.ndarray, v: float, omega: float, dt: float,
             Q: np.ndarray, landmark: np.ndarray | None = None, z: np.ndarray | None = None, R: np.ndarray | None = None):
    """差速机器人 [px, py, theta] 的 EKF 运动学预测 + (距离, 相对方位角) 地标观测更新。"""
    th_mid = x[2] + 0.5 * omega * dt
    x_pred = np.array([
        x[0] + v * np.cos(th_mid) * dt,
        x[1] + v * np.sin(th_mid) * dt,
        wrap_angle(x[2] + omega * dt),
    ])
    F_x = np.array([
        [1.0, 0.0, -v * np.sin(th_mid) * dt],
        [0.0, 1.0,  v * np.cos(th_mid) * dt],
        [0.0, 0.0,  1.0],
    ])
    P_pred = F_x @ P @ F_x.T + Q
    if landmark is None or z is None or R is None:
        return x_pred, P_pred

    # 观测模型 h(x) = [sqrt(dx^2 + dy^2), atan2(dy, dx) - theta]
    dx, dy = landmark[0] - x_pred[0], landmark[1] - x_pred[1]
    q = dx**2 + dy**2
    dist = np.sqrt(q)
    z_hat = np.array([dist, wrap_angle(np.arctan2(dy, dx) - x_pred[2])])
    H = np.array([
        [-dx / dist, -dy / dist,  0.0],
        [ dy / q,    -dx / q,    -1.0],
    ])
    innov = np.array([z[0] - z_hat[0], wrap_angle(z[1] - z_hat[1])])
    S = H @ P_pred @ H.T + R
    K = P_pred @ H.T @ np.linalg.inv(S)
    x_upd = x_pred + K @ innov
    x_upd[2] = wrap_angle(x_upd[2])
    P_upd = (np.eye(3) - K @ H) @ P_pred
    return x_upd, P_upd

rng = np.random.default_rng(42)
x_true = np.zeros(3)
x_est, P_est = np.zeros(3), np.diag([1e-4, 1e-4, 1e-4])
Q_cov, R_cov = np.diag([4e-4, 4e-4, 8e-4]), np.diag([0.05**2, np.deg2rad(2.0)**2])
beacon = np.array([4.0, 2.5])

for step in range(1, 61):
    v_cmd, w_cmd, dt = 0.5, 0.12, 0.1
    # 真实底盘演化 + 带滑移噪声的编码器读数
    x_true = np.array([x_true[0] + v_cmd * np.cos(x_true[2] + 0.5 * w_cmd * dt) * dt,
                       x_true[1] + v_cmd * np.sin(x_true[2] + 0.5 * w_cmd * dt) * dt,
                       wrap_angle(x_true[2] + w_cmd * dt)])
    v_enc, w_enc = v_cmd + rng.normal(0, 0.04), w_cmd + rng.normal(0, 0.05)
    # 每 20 步 (2.0 秒) 触发一次激光反光柱地标观测修正
    if step % 20 == 0:
        dx, dy = beacon[0] - x_true[0], beacon[1] - x_true[1]
        z_meas = np.array([np.hypot(dx, dy) + rng.normal(0, 0.05),
                           wrap_angle(np.arctan2(dy, dx) - x_true[2] + rng.normal(0, np.deg2rad(2.0)))])
        x_est, P_est = ekf_step(x_est, P_est, v_enc, w_enc, dt, Q_cov, beacon, z_meas, R_cov)
        tag = "OBS_UPDATE"
    else:
        x_est, P_est = ekf_step(x_est, P_est, v_enc, w_enc, dt, Q_cov)
        tag = "PRED_ONLY "
    if step in (19, 20, 59, 60):
        err = np.linalg.norm(x_est[:2] - x_true[:2])
        sig = np.sqrt(P_est[0, 0] + P_est[1, 1])
        print(f"Step {step:02d} [{tag}] | XY 真实误差: {err:.3f} m | 协方差 1-sigma 半径: {sig:.3f} m")
```

## 分阶段实战通关路线

1. **阶段一（算法白盒手写期，3 周）**：系统学习 ETHZ AMR 公开课件（轮式运动学约束、激光与视觉传感器物理模型、马尔可夫/EKF 定位、SLAM 与图搜索规划）。不用任何现成包，用纯 Python 独立写出：粒子滤波重定位（MCL）、A\* / Hybrid A\* 栅格搜索以及动态窗口法（DWA）局部避障，最后与开源库 `PythonRobotics` 对照边界处理细节。若希望进一步深挖大规模回环图优化矩阵求解，可直接衔接下一节 **[Uni Bonn Stachniss 激光/视觉里程计与图优化 SLAM](stachniss-slam.md)**。
2. **阶段二（ROS 2 架构、传感器 QoS 与 `tf2` 树校验，2 周）**：在 Ubuntu 24.04（`ROS 2 Jazzy`）或 Ubuntu 22.04（`ROS 2 Humble`）下，弄懂实时传感器流的 `SensorDataQoS`（Best Effort vs. Reliable 混配静默丢包是新手头号杀手！），编写带差速控制器、2D/3D 激光雷达与 IMU 插件的自定义机器人 `Xacro/URDF` 模型，在 `Gazebo` 中启动并用 `ros2 run tf2_tools view_frames` 验收整棵 `tf2` 变换树零告警。
3. **阶段三（`slam_toolbox` 建图、`Nav2` MPPI 导航与多机器人扩展，3 周）**：
    - 单机闭环：运行 `slam_toolbox` 异步位姿图建图跑出室内地图并序列化保存，切换至 `Nav2` 定位导航模式，实测对比传统 `DWB` 局部规划器与现代基于采样滚动优化的 **`MPPIController`** 在狭窄门框与突然横穿障碍物面前的速度平顺度；
    - 多机协同进阶：参考开源项目 **[appleweiping/Autonomous-Robotics-Project](https://github.com/appleweiping/Autonomous-Robotics-Project)** 的工程组织方式，演练完整自主移动机器人导航与感知定位协同模块集成，掌握复杂场景下状态机调度、代价地图图层定制与自主探索任务闭环。

!!! tip "硬件低成本验证贴士"
    即使暂时不买实车底盘，也可以花百元用一块 [嵌入式专章](../embedded/index.md) 中的 **ESP32-S3 / STM32 开发板** 跑 `micro-ROS`，通过 Wi-Fi UDP 或串口把真实 MPU6050/BMI088 陀螺仪数据实时喂进 WSL2 / Ubuntu 里的 `ROS 2` `ekf_node`，零成本打通“物理微控制器固件 $\leftrightarrow$ ROS 2 主机导航栈”的软硬联调链路！

## 精选教材与公开资源链接

- **ETH Zurich 官方公开课程主页（含全套精编讲义 PDF、习题与在线课程入口）**：[ETHZ ASL — Autonomous Mobile Robots (Roland Siegwart et al.)](https://asl.ethz.ch/education/lectures/autonomous_mobile_robots.html)
- **两本核心配套教材**：
    - **课程同名教材**：Roland Siegwart, Illah R. Nourbakhsh, & Davide Scaramuzza, *Introduction to Autonomous Mobile Robots* (2nd Edition, MIT Press)——把移动底盘机械构型、传感器物理、概率定位与路径规划串成有机整体的标准教材。
    - **概率机器人理论基石**：Sebastian Thrun, Wolfram Burgard, & Dieter Fox, *Probabilistic Robotics* (MIT Press)——系统推导贝叶斯滤波、里程计/光束传感器概率模型、EKF-SLAM、FastSLAM 与蒙特卡洛定位的经典专著。
- **现代 ROS 2 导航栈与完整工程参考仓库**：
    - [ROS 2 Official Documentation](https://docs.ros.org/) 与 [Nav2 Navigation Stack Official Docs](https://docs.nav2.org/)
    - [`slam_toolbox` Lifelong Mapping & Pose-Graph Localization](https://github.com/SteveMacenski/slam_toolbox)
    - 自主移动机器人全栈项目工程参考：[appleweiping/Autonomous-Robotics-Project](https://github.com/appleweiping/Autonomous-Robotics-Project)
    - [Gazebo Robotics Simulator](https://gazebosim.org/) 与算法可视化纯 Python 库 [AtsushiSakai/PythonRobotics](https://github.com/AtsushiSakai/PythonRobotics)
