# 机器人运动学、SLAM 感知与电机 FOC 导览

控制理论在纸面上往往把被控对象简化成线性状态空间 $\dot{x} = Ax + Bu$，并且默认状态向量 $x$ 可以被传感器无延迟、无漂移地直接读出，同时默认执行器能够瞬时输出任意期望力矩 $\tau$。一旦你亲手组装一台六自由度机械臂、轮式移动机器人或四旋翼无人机，就会发现真实机器人系统恰好卡在**“刚体几何非线性、未知环境状态估计与底层电磁执行器驱动”**这三道物理关口上：三维刚体旋转群 $SO(3)$ 不是欧氏向量空间，直接对欧拉角求导或线性插值会在奇异姿态下锁死；室内或地下走廊没有 GPS，轮速计与 IMU 积分在十几秒内就会漂移发散，必须靠激光雷达（LiDAR）或相机在线构建地图并消除累积误差（SLAM）；而在最底层的关节处，单片机发出的 PWM 占空比并不能直接变成恒定转矩，必须通过高速三相电流采样与磁场定向控制（FOC）才能驯服无刷电机的强耦合电磁场。

本章精选 **5 门层层咬合的核心课程与开源实战体系**，打通从**旋量运动学与动力学 → ROS 2 移动机器人全栈导航 → 激光/视觉里程计与图优化 SLAM → 四旋翼微分平坦轨迹与 $SO(3)$ 几何飞控 → PMSM/BLDC 电机底层 FOC 矢量控制**的完整机器人工程链路。

---

## 本章课程横向对比与选课矩阵

| 课程 / 体系 | 核心解决的工程问题 | 核心数学工具 | 实验与开源代码栈 | 建议先修与难度 |
| :--- | :--- | :--- | :--- | :--- |
| **[Northwestern ME 449 · 现代机器人学](lynch-modern-robotics.md)** | 多关节串联/并联机械臂的正逆运动学、速度雅可比奇异性、牛顿-欧拉逆动力学与阻抗力控 | 李群/李代数 $SO(3)$ / $SE(3)$、旋量（Screw）指数积（PoE）、空间/物体雅可比 | Python `modernrobotics` 库 + `MuJoCo` 关节力矩闭环仿真 | 线性代数、常微分方程（🌟🌟🌟🌟） |
| **[ETHZ AMR & ROS 2 · 自主移动机器人](ethz-amr-ros2.md)** | 轮式底盘非完整运动学、多传感器融合定位、栅格代价地图构建与动态避障全栈协同 | 差速/阿克曼运动学、EKF / 粒子滤波（AMCL）、A\* / Hybrid A\* 与 MPPI 局部规划 | Ubuntu / WSL2 + `ROS 2` (Humble/Jazzy) + `Nav2` + `slam_toolbox` + `Gazebo` | 概率论、反馈控制、Linux 编程（🌟🌟🌟🌟） |
| **[Uni Bonn Stachniss · 摄影测量与图优化 SLAM](stachniss-slam.md)** | 未知环境下激光点云/视觉特征配准、大尺度回环检测与全局一致性位姿图非线性最小二乘求解 | EKF-SLAM 协方差结构、Rao-Blackwellized FastSLAM、ICP 配准、高斯-牛顿 / LM 稀疏信息矩阵 $H\Delta x = -b$ | Python / C++ 手写 ICP 与 2D Pose-Graph 优化器、数据集（KITTI / Intel Lab） | 线性代数（稀疏矩阵分解）、概率推断（🌟🌟🌟🌟🌟） |
| **[UPenn MEAM 620 · 四旋翼动力学与几何飞控](upenn-quadrotor-autonomy.md)** | 欠驱动四旋翼高速机动规划（穿框/急转）与大倾角无奇异三维姿态/位置级联跟踪控制 | 微分平坦性（Differential Flatness）、Minimum-Snap 二次规划（QP）、Lee $SO(3)$ 流形几何控制 | Python `CVXPY` / `SciPy` 轨迹优化 + 三维 $SE(3)$ 刚体飞控仿真器 | 多变量微积分、凸优化与非线性控制（🌟🌟🌟🌟🌟） |
| **[PMSM/BLDC FOC · 电机磁场定向控制实战](foc-motor-control.md)** | 三相永磁同步/无刷直流电机的低纹波高带宽转矩闭环、空间矢量调制与无感转子位置观测 | Clarke ($abc \to \alpha\beta$) 与 Park ($\alpha\beta \to dq$) 坐标变换、SVPWM 马鞍波调制、滑模/磁链观测器 | Python 离散时域电机+逆变器仿真 + 开源 `SimpleFOC` + STM32 / 低压开发板 | 电路理论、经典 PI 频域补偿、基础磁路（🌟🌟🌟🌟） |

---

## 为什么这套组合优于“东拼西凑调包”的学习路线？

1. **彻底告别繁琐易错的传统 D-H 参数表，直接建立现代 $SE(3)$ 几何直觉**：国内许多传统《机器人学导论》课程会花三周时间让学生背诵标准 D-H 与改进 D-H 建系口诀，一旦遇到平行轴微小装配误差还会出现参数跳变。Northwestern 的 [ME 449 (Modern Robotics)](lynch-modern-robotics.md) 直接采用李群指数积（Product of Exponentials, PoE），只需在零位姿态标出各关节旋转轴的空间旋量，运动学、雅可比矩阵与刚体动力学便全部统一在清爽的 $4\times 4$ 矩阵指数映射之下，并且与后续 [Stachniss 图优化 SLAM](stachniss-slam.md) 和 [UPenn 四旋翼 $SO(3)$ 飞控](upenn-quadrotor-autonomy.md) 的流形扰动语言完全一致。
2. **先拆掉算法黑盒手写 150 行核心求解器，再进 ROS 2 联调系统工程**：只跑 `ROS 2` 现成启动脚本的学生遇到建图错位或路径震荡往往束手无策；反过来只推 SLAM 公式不碰 `tf2` 坐标树与传感器时间戳对齐的同学上真机必翻车。建议先在 [Northwestern ME 449](lynch-modern-robotics.md) 与 [Stachniss SLAM](stachniss-slam.md) 中用纯 Python 写通旋量逆运动学、ICP 点云配准和稀疏高斯-牛顿位姿图优化，再进入 [ETHZ AMR & ROS 2](ethz-amr-ros2.md) 完成多传感器融合与多机器人自主导航联调。
3. **补齐高校机器人课最常缺失的“最后一厘米”——关节电机 FOC 力矩内环**：无论你在 [MIT 6.832 欠驱动机器人](../control-systems/mit-6832-underactuated.md) 或 `MuJoCo` 里算出了多么优雅的全身力矩指令 $\tau_{\text{cmd}}$，落到真实足式机器人、协作机械臂或云台电机上，都必须依赖带宽高达 $1\text{–}3\text{ kHz}$ 的 $dq$ 轴电流内环把指令线性转化为电磁转矩。[PMSM/BLDC FOC 专章](foc-motor-control.md)把坐标解耦、SVPWM 母线利用率提升、下桥臂采样窗口约束与无位置传感器观测器一次讲透。

---

## 推荐按方向裁剪的自学路径

- **机械臂与具身智能操作方向**：[Northwestern ME 449 现代机器人学](lynch-modern-robotics.md) $\rightarrow$ [PMSM/BLDC 电机 FOC 矢量控制](foc-motor-control.md)（理解准直驱关节模组 QDD 的电流-力矩带宽边界） $\rightarrow$ 结合 [控制专章 CMU 16-745 轨迹优化与 MPC](../control-systems/cmu-16745-optimal-control.md) 在 `MuJoCo` 中完成接触力控实验。
- **无人车、AMR 仓储移动机器人与空间感知方向**：[ETHZ AMR & ROS 2 自主移动机器人](ethz-amr-ros2.md) $\rightarrow$ [Uni Bonn Stachniss 激光/视觉里程计与图优化 SLAM](stachniss-slam.md) $\rightarrow$ 进阶阅读开源 `slam_toolbox`、`LIO-SAM` 或 `ORB-SLAM3` 工程源码。
- **无人机飞控与空中自主系统方向**：[Northwestern ME 449](lynch-modern-robotics.md)（重点掌握第 3 章 $SO(3)$ 刚体旋转与角速度反对称矩阵） $\rightarrow$ [UPenn MEAM 620 四旋翼几何飞控与 Minimum-Snap 规划](upenn-quadrotor-autonomy.md) $\rightarrow$ [Uni Bonn Stachniss SLAM](stachniss-slam.md)（构建视觉惯性里程计 VIO 空间定位底座）。
