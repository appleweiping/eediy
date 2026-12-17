# Northwestern ME 449：现代机器人学——力学、规划与控制 (Modern Robotics)

> - **开课院校 / 授课教师**：Northwestern University（Kevin M. Lynch）& Seoul National University（Frank C. Park）
> - **先修要求**：线性代数（矩阵特征值、奇异值分解 SVD 与伪逆，参考 [MIT 18.06](../math-physics/mit-1806.md)）、常微分方程与经典反馈控制基础
> - **实验与仿真工具栈**：Python (`modernrobotics` 官方开源计算库, `NumPy`, `SciPy`), `MuJoCo` 高精度接触物理引擎（或 `CoppeliaSim`）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：75–100 小时（80+ 节精炼微课视频 + 开源教材前 11 章推导 + 6 个 Python 旋量运动学/逆动力学与 `MuJoCo` 关节力矩仿真实验）

## 课程定位：用旋量（Screw Theory）与李群 $SE(3)$ 彻底取代死记硬背的 D-H 参数表

翻开许多沿用三十年前体系的传统《机器人学》教材，第一章做完旋转矩阵铺垫后，紧接着就是让人头皮发麻的 **Denavit-Hartenberg (D-H) 参数建系法则**：你必须为每个连杆强行规定局部 $z_i$ 与 $x_i$ 轴的公垂线交点，还得时刻提防“作者用的是标准 D-H 还是 Craig 改进版 Modified D-H（两者连矩阵相乘顺序和参数下标都不一样！）”。更糟糕的是，当两根相邻关节轴接近平行但存在 $0.1^\circ$ 机械加工误差时，公垂线交点会瞬间跳变到几十米外，导致 D-H 参数发生病态奇异，做标定辨识时苦不堪言。

美国西北大学 **Kevin M. Lynch** 与首尔大学 **Frank C. Park** 合著并完全免费开放的 **ME 449: Modern Robotics — Mechanics, Planning, and Control**，把过去通常留到研究生几何力学课才讲的**李群/李代数（$SO(3)$ / $SE(3)$）与查尔斯旋量定理（Chasles-Mozzi Theorem）**，降维成了本科大三就能轻松上手的直观工程工具。在指数积（Product of Exponentials, **PoE**）框架下：

1. **无需为中间每个连杆建立任何局部坐标系**！你只需要选定一个全局基坐标系 $\{s\}$ 和一个末端工具坐标系 $\{b\}$；
2. 把机械臂摆在零位构型（Home Configuration, $\theta = 0$），直接量出末端零位矩阵 $M \in SE(3)$，并写出每一根关节旋转轴在空间中的方向单位向量 $\hat{\omega}_i$ 与轴上任一点坐标 $q_i$（由此合成 6 维运动旋量 $\mathcal{S}_i = (\hat{\omega}_i,\; -\hat{\omega}_i \times q_i)$）；
3. 任意关节角 $\theta = (\theta_1, \dots, \theta_n)$ 下的正运动学就是一串极其规整的矩阵指数连乘：

$$T(\theta) = e^{[\mathcal{S}_1]\theta_1} e^{[\mathcal{S}_2]\theta_2} \cdots e^{[\mathcal{S}_n]\theta_n} M$$

更妙的是，空间雅可比矩阵 $J_s(\theta)$ 的每一列，不过就是对应关节旋量经过前序关节刚体伴随变换（Adjoint Map $\text{Ad}_T$）后的即时几何位置——没有一处需要强行背诵公式，物理图像清澈见底。

## 核心知识体系与机械臂算法全链路

| 章节模块 | 核心数学与力学工具 | 真实机器人工程落地场景 |
| :--- | :--- | :--- |
| **刚体位姿与运动旋量（第 3 章）** | 特殊正交群 $SO(3)$ 与罗德里格斯旋转公式（Rodrigues' Formula）、刚体变换群 $SE(3)$、6 维旋量（Twist $\mathcal{V}$）与力旋量（Wrench $\mathcal{F}$）功率对偶 $\mathcal{V}^T \mathcal{F}$ | 机械臂手眼标定（$AX = XB$）、SLAM 三维位姿插值、六维腕部力/力矩传感器坐标折算 |
| **指数积正/逆运动学与雅可比（第 4–6 章）** | 空间/物体形式 PoE 正运动学、空间与物体雅可比 $J_s(\theta) / J_b(\theta)$、可操作度椭球（Manipulability Ellipsoid）、阻尼最小二乘（DLS）数值逆运动学 | 6/7 轴协作臂奇异位形规避、冗余自由度零空间（Null-Space）姿态避障 |
| **多体刚体动力学（第 8 章）** | 拉格朗日能量法质量矩阵 $M(\theta)$ 对称正定性、科里奥利/离心项 $C(\theta,\dot{\theta})$、**递归牛顿-欧拉逆动力学算法（RNEA，$O(n)$ 线性复杂度）** | 高速工业机械臂前馈力矩计算（Computed-Torque Control）、重力与摩擦前馈补偿 |
| **轨迹生成、运动规划与力控（第 9–11 章）** | 三次/五次多项式与梯形速度曲线时间缩放、C-Space 采样规划（PRM / RRT）、非线性前馈+PD 计算力矩控制、**混合力/位置控制与阻抗控制（Impedance Control）** | 轴孔精密柔顺装配（Peg-in-Hole）、抛光打磨恒力跟踪、人机物理交互安全柔顺拖动 |

## 机械臂运动学与力矩控制实战避坑指南

!!! warning "写机械臂运动学与力控代码最容易踩的三个硬核陷阱"
    1. **混用“空间速度旋量 $\mathcal{V}_s$”与“习惯上的基座线速度”**：在现代旋量理论中，空间旋量 $\mathcal{V}_s = (\omega_s, v_s)$ 里的线速度分量 $v_s$ **并不是末端执行器原点在基坐标系下的移动速度**，而是“假想刚体无限延伸后，此刻恰好经过基坐标系原点 $\{s\}$ 的那个刚体点的瞬时线速度”！如果你要把末端工具中心点（TCP）的真实笛卡尔速度输入控制器，要么使用物体雅可比 $J_b(\theta)$（定义在末端自身坐标系），要么用混合参考系（Space-frame orientation, TCP-origin position）做一次刚体速度平移换算。
    2. **在奇异构型附近直接用雅可比矩阵求逆 $J^{-1}$ 或普通伪逆 $J^\dagger$**：当六轴机械臂手腕第 4、6 轴共线（腕部奇异）或肘部完全伸直（边界奇异）时，$J_b(\theta)$ 的最小奇异值 $\sigma_{\min} \to 0$。直接计算 $\dot{\theta} = J_b^\dagger \mathcal{V}_b$ 会算出每秒几百弧度的爆炸关节角速度，瞬间触发真机伺服过流急停！工程上必须采用**阻尼最小二乘（Damped Least Squares / Levenberg-Marquardt）**：$J_{\text{DLS}} = J^T (J J^T + \lambda^2 I)^{-1}$，在接近奇异区时用微小阻尼因子 $\lambda$ 平滑限制关节速度峰值。
    3. **只调关节独立高增益 PID，不加重力与动力学前馈**：在低减速比准直驱（Quasi-Direct Drive, QDD）机械臂或四足机器人腿部上，各连杆之间的重力矩 $g(\theta)$ 与科里奥利耦合力矩极其显著。如果不调用递归牛顿-欧拉逆动力学 `InverseDynamics` 把 $g(\theta)$ 作为前馈力矩直接喂给电机电流环，仅靠增大关节 PID 的积分项 $K_i$ 硬抗重力，机械臂不仅静态下垂，运动起来还会产生严重的极限环低频抖动。

下面这段纯 `NumPy` 脚本无需依赖任何外部黑盒，从零实现了 **$SE(3)$ 矩阵指数映射（广义罗德里格斯公式）、物体雅可比矩阵 $J_b(\theta)$ 以及带阻尼最小二乘（DLS）的李群流形数值逆运动学求解器**，并在 8 次迭代内将一台平面/空间三自由度机械臂收敛至毫米级目标位姿：

```python
import numpy as np

def skew(w: np.ndarray) -> np.ndarray:
    return np.array([[0.0, -w[2], w[1]], [w[2], 0.0, -w[0]], [-w[1], w[0], 0.0]])

def exp_se3(S: np.ndarray, theta: float) -> np.ndarray:
    """将 6 维单位旋量 S = [w(3), v(3)] 与关节角 theta 映射为 4x4 SE(3) 齐次变换矩阵。"""
    w, v = S[:3], S[3:]
    T = np.eye(4)
    if np.linalg.norm(w) < 1e-9:  # 移动副 (Prismatic joint)
        T[:3, 3] = v * theta
        return T
    W = skew(w)
    R = np.eye(3) + np.sin(theta) * W + (1.0 - np.cos(theta)) * (W @ W)
    G = np.eye(3) * theta + (1.0 - np.cos(theta)) * W + (theta - np.sin(theta)) * (W @ W)
    T[:3, :3], T[:3, 3] = R, G @ v
    return T

def log_se3_twist(T: np.ndarray) -> np.ndarray:
    """小误差近似/精确李代数对数映射，提取物体坐标系 6D 位姿误差旋量 V_b = [w_err, v_err]。"""
    R, p = T[:3, :3], T[:3, 3]
    cos_th = np.clip((np.trace(R) - 1.0) * 0.5, -1.0, 1.0)
    th = np.arccos(cos_th)
    if th < 1e-7:
        return np.hstack([0.5 * np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]), p])
    W = (th / (2.0 * np.sin(th))) * (R - R.T)
    w = np.array([W[2, 1], W[0, 2], W[1, 0]])
    G_inv = np.eye(3) / th - 0.5 * (W / th) + (1.0 / th - 0.5 / np.tan(0.5 * th)) * ((W / th) @ (W / th))
    return np.hstack([w, (G_inv @ p) * th])

def adjoint(T: np.ndarray) -> np.ndarray:
    R, p = T[:3, :3], T[:3, 3]
    Ad = np.zeros((6, 6))
    Ad[:3, :3], Ad[3:, 3:], Ad[3:, :3] = R, R, skew(p) @ R
    return Ad

# 定义 3-DOF 空间拟人肩肘机械臂 (L1=0.35m, L2=0.30m): 腰部绕 Z, 肩部绕 Y, 肘部绕 Y
M = np.array([[1, 0, 0, 0.65], [0, 1, 0, 0.0], [0, 0, 1, 0.20], [0, 0, 0, 1.0]])
B_list = np.array([
    [0, 0, 1,  0.0,   0.65, 0.0],   # Joint 1 物体旋量 (相对于零位末端 M)
    [0, 1, 0,  0.0,   0.0, -0.65],  # Joint 2 物体旋量
    [0, 1, 0,  0.0,   0.0, -0.30],  # Joint 3 物体旋量
]).T  # shape (6, 3)

def fk_and_body_jacobian(thetas: np.ndarray):
    T = M.copy()
    for i in range(len(thetas)):
        T = T @ exp_se3(B_list[:, i], thetas[i])
    Jb = np.zeros((6, len(thetas)))
    T_acc = np.eye(4)
    for i in range(len(thetas) - 1, -1, -1):
        Jb[:, i] = adjoint(T_acc) @ B_list[:, i]
        T_acc = exp_se3(B_list[:, i], -thetas[i]) @ T_acc
    return T, Jb

# 目标关节真值产生测试位姿 T_sd，从初始猜测 [0.1, 0.1, 0.1] 运行 DLS 逆运动学
T_sd, _ = fk_and_body_jacobian(np.array([0.55, -0.45, 0.80]))
theta_est = np.array([0.1, 0.1, 0.1])
for it in range(12):
    T_sb, Jb = fk_and_body_jacobian(theta_est)
    Vb_err = log_se3_twist(np.linalg.inv(T_sb) @ T_sd)
    if np.linalg.norm(Vb_err) < 1e-6:
        break
    # 阻尼最小二乘更新 (lambda = 0.02 防奇异爆炸)
    lam = 0.02
    theta_est += Jb.T @ np.linalg.solve(Jb @ Jb.T + (lam**2) * np.eye(6), Vb_err)

print(f"迭代 {it} 次收敛 | 求得关节角 (rad): {np.round(theta_est, 4)} | 残差范数: {np.linalg.norm(Vb_err):.2e}")
```

## 高效自学与 `MuJoCo` 力控仿真进阶路线

1. **阶段一（第 1–3 周，旋量运动学与雅可比几何直觉）**：研读官方免费 PDF 教材第 1–6 章（可跳过第 7 章闭链并联机构留作选读），配合 YouTube / Coursera 上 Kevin Lynch 每节仅 6–10 分钟的板书动画微课。**切忌只调 `modernrobotics.FKinSpace` 现成函数**——自己亲手用 `NumPy` 把 `VecToso3`、`MatrixExp6`、`MatrixLog6`、`Adjoint` 和 `JacobianBody` 重写一遍并与官方库做单元测试比对，这 150 行代码会让你终身受用。
2. **阶段二（第 4–6 周，牛顿-欧拉逆动力学与轨迹规划）**：攻克第 8、9、10 章。亲手推导并实现两步递归的 **RNEA 逆动力学算法**（前向递推各连杆空间速度与加速度，反向递推关节内力旋量并投影至旋量轴求出力矩 $\tau$），再用五次多项式生成平滑关节轨迹，算出轨迹全程所需的电机峰值力矩与峰值转速——这正是真实机械臂选型减速比与电机功率的核心依据！
3. **阶段三（第 7–8 周，`MuJoCo` 计算力矩控制与笛卡尔阻抗控制实战）**：学完第 11 章机器人控制后，不要停留在纯运动学可视化软件上。安装轻量极速的开源物理引擎 **`MuJoCo`**（`pip install mujoco`），加载官方 `mujoco_menagerie` 里的 **Franka Emika Panda** 或 **Universal Robots UR5e** 模型，将关节执行器设为直接力矩模式（Torque Actuator）：
    - 先实现**计算力矩控制（Computed-Torque Control）**：$\tau = M(\theta)(\ddot{\theta}_d + K_p e + K_d \dot{e}) + h(\theta, \dot{\theta})$，对比无前馈纯 PD 控制在高速挥臂时的轨迹滞后误差；
    - 再实现**笛卡尔空间阻抗控制（Task-Space Impedance Control）**：$\tau = J^T (K_x \Delta x + D_x \Delta \dot{x}) + g(\theta)$，在仿真中给机械臂末端施加外力推拉或让末端接触桌面，体验工业协作机器人“顺滑柔顺抗冲击”的底层控制手感！

!!! tip "与本指南上下游课程的衔接建议"
    - 如果你想进一步处理带关节力矩上下限约束、障碍物碰撞约束或欠驱动腿足跳跃控制，学完本课第 8、11 章后可无缝衔接控制专章的 **[MIT 6.832 欠驱动机器人学](../control-systems/mit-6832-underactuated.md)** 与 **[CMU 16-745 最优控制与 MPC](../control-systems/cmu-16745-optimal-control.md)**；
    - 如果你想自己动手打造一颗像 MIT Mini Cheetah 一样支持高透明力控的准直驱（QDD）行星关节电机模组，请接着学习本章最后一节 **[PMSM/BLDC 电机 FOC 磁场定向矢量控制](foc-motor-control.md)**。

## 精选教材与公开资源链接

- **Modern Robotics 官方网站（免费开放完整高清教材 PDF、全套微课视频列表与勘误）**：[Modern Robotics: Mechanics, Planning, and Control (`modernrobotics.org`)](https://modernrobotics.northwestern.edu/)
- **官方配套开源算法代码库（含 Python / MATLAB / Mathematica 三语言完整实现）**：[NxRLab/ModernRobotics GitHub Repository](https://github.com/NxRLab/ModernRobotics)
- **进阶几何力学理论读物（供想深挖李群微分几何严谨证明的读者参考）**：Richard M. Murray, Zexiang Li, & S. Shankar Sastry, *A Mathematical Introduction to Robotic Manipulation*（加州理工免费公开电子版：[MLS Book Archive](https://www.cds.caltech.edu/~murray/books/MLS/pdf/mls94-complete.pdf)）
- **现代机器人动力学物理仿真器与工业机械臂模型库**：
    - [MuJoCo Multi-Joint Dynamics with Contact Documentation](https://mujoco.readthedocs.io/)
    - [Google DeepMind `mujoco_menagerie` Curated Robot Models (Franka, UR5e, Unitree)](https://github.com/google-deepmind/mujoco_menagerie)
