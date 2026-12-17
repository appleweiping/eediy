# UPenn MEAM 620：空中机器人、微分平坦轨迹与 $SO(3)$ 几何飞控 (Aerial Robotics)

> - **开课院校 / 授课教师**：University of Pennsylvania GRASP Lab（Vijay Kumar, Mark Yim, Camillo J. Taylor, Nikolai Matni）
> - **先修要求**：三维刚体运动学与李群旋转矩阵 $SO(3)$（参考 [Northwestern ME 449](lynch-modern-robotics.md)）、凸优化与二次规划 QP（参考 [Stanford EE 364A](../math-physics/stanford-ee364a.md)）、非线性李雅普诺夫稳定性理论（参考 [MIT 2.152](../control-systems/mit-2152-nonlinear-control.md)）
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy`, `CVXPY` / `OSQP` 二次规划求解器)、UPenn 开源四旋翼三维仿真生态 `RotorPy`、可选 `PX4 Autopilot` 软件在环（SITL）与 `Crazyflie 2.1` 微型开源无人机
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：80–110 小时（Coursera Aerial Robotics 先导与 MEAM 620 核心论文/讲义研读 + 手写 $SO(3)$ 几何控制器 + 三维障碍走廊 Minimum-Snap QP 轨迹规划器闭环项目）

## 课程定位：从“小倾角悬停 PID”迈向高速穿框机动的现代无人机数学内核

打开网上大多数入门四旋翼 DIY 教程，控制算法几乎清一色是把滚转（Roll $\phi$）、俯仰（Pitch $\theta$）、偏航（Yaw $\psi$）在小角度悬停点附近强行解耦成三个互不相干的单回路串级 PID（$\sin\theta \approx \theta$）。这套近似在机头平稳慢速挪动时看似够用，但一旦要求无人机在树林或室内狭缝中**以 $45^\circ\text{–}80^\circ$ 大倾角高速侧倾穿框、急停甩尾甚至倒扣翻滚**，小角度线性假设与欧拉角表示法会当场崩溃——当俯仰角接近 $\pm 90^\circ$ 时，欧拉角雅可比矩阵撞上万向节死锁（Gimbal Lock）奇异，而基于单位四元数的朴素误差反馈如果不处理双重覆盖（$q$ 与 $-q$ 代表同一物理姿态），还会引发致命的“退绕反转（Unwinding Phenomenon，原本只需微调 $2^\circ$ 的飞机突然原地翻转 $358^\circ$ 坠毁）”。

宾夕法尼亚大学（UPenn）著名的 **GRASP 实验室 Vijay Kumar 教授团队**（曾以四旋翼编队高速穿窗、抛接倒立摆与自主穿梭坍塌建筑享誉全球机器人界）开设的研究生核心课 **MEAM 620: Advanced Robotics (Aerial Robotics)**，奠定了过去十五年全球学术界与高性能穿越无人机（如苏黎世大学 RPG、浙大 FAST-Lab 自主集群）的标准数学框架。整门课围绕两篇里程碑式的工程支柱展开：

1. **控制支柱——Lee, Leok & McClamroch (2010) 的 $SO(3)$ 流形几何跟踪控制器**：完全抛弃任何欧拉角或四元数参数化！直接在 $3\times 3$ 旋转矩阵流形 $SO(3)$ 上定义无奇异的姿态误差函数 $\Psi(R, R_d) = \frac{1}{2}\text{tr}(I - R_d^T R)$ 与李代数姿态误差向量 $e_R = \frac{1}{2}(R_d^T R - R^T R_d)^\vee$。无论无人机处于悬停、垂直刀锋侧飞还是倒飞状态，控制律全局无奇异点，并有严格的李雅普诺夫几乎全局指数稳定证明！
2. **规划支柱——Mellinger & Kumar (2011) 微分平坦性（Differential Flatness）与 Minimum-Snap 轨迹生成**：四旋翼是一个具有 6 个自由度（位置 $x,y,z$ + 三维姿态 $R$，共 12 维状态）却只有 4 个电机旋翼推力输入的强耦合**欠驱动系统（Underactuated System）**。如果直接在 12 维非线性动力学上做三维轨迹优化，计算耗时根本无法机载实时运行。Mellinger 与 Kumar 巧妙证明了：**四旋翼的全部 12 维状态与 4 个控制输入（总升力 $f$ + 三轴力矩 $M$），都可以表示为四个“平坦输出” $\sigma = [x(t), y(t), z(t), \psi(t)]^T$ 及其最高四阶时间导数（位置四阶导即为加加速度的导数 Snap $\dddot{v} = p^{(4)}$）的闭式代数函数！** 于是，原本棘手的非凸动力学轨迹规划，瞬间化简为一个毫秒级即可求解出全局最优解的**凸二次规划（Quadratic Program, QP）**——最小化分段七次多项式的四阶导平方积分 $\int \|p^{(4)}(t)\|^2 dt$！

## 核心知识体系：刚体空气动力学 → $SO(3)$ 几何控制 → 微分平坦 QP → 安全走廊

| 专题模块 | 核心物理方程与数学推导 | 机载飞控与自主规划落地效果 |
| :--- | :--- | :--- |
| **四旋翼刚体动力学与混控矩阵** | 牛顿-欧拉方程 $m\ddot{p} = -mg e_3 + f R e_3$、$J\dot{\omega} + \omega \times J\omega = M$；桨叶升力 $k_F \omega_i^2$ 与反扭力矩 $k_M \omega_i^2$ 的 $4\times 4$ 电机混控求逆与推力饱和裁剪 | 精确建模对角正反转旋翼偏航反扭矩耦合与电机一阶转速响应延迟 |
| **$SO(3)$ 流形几何姿态与位置级联控制** | 期望总推力方向对齐机体 $b_{3d} = \frac{F_{\text{des}}}{\|F_{\text{des}}\|}$、叉乘正交化构造 $R_d = [b_{1d}, b_{2d}, b_{3d}] \in SO(3)$、流形姿态误差 $e_R$ 与角速度误差 $e_\omega = \omega - R^T R_d \omega_d$ | 大倾角高速机动无万向节锁死、无四元数符号翻转坠机隐患 |
| **微分平坦性与 Minimum-Snap 多项式规划** | 平坦映射：加速度 $\ddot{p} + g e_3 \mapsto (f, R_d)$、Jerk $\dddot{p} \mapsto \omega_d$、Snap $p^{(4)} \mapsto \dot{\omega}_d \mapsto M_d$；分段 7 次多项式连续性约束与凸 QP 矩阵构造 | 给定多航点与走廊边界框，1–3 毫秒内生成高阶平滑且带全套前馈角速度/力矩的可飞轨迹 |
| **三维栅格/点云规划与视觉惯性状态估计** | ESDF / 安全飞行走廊（Safe Flight Corridor 多面体不等式约束 $Ax \le b$）、A\* / JPS 前端路径搜索 + 后端 QP 时间分配、IMU + 单/双目相机 EKF 状态融合 | 室内无 GPS 杂乱障碍物场景下“感知建图—安全走廊生成—毫秒重规划—前馈跟踪”闭环 |

## 四旋翼飞控编写与实机调试三大深坑

!!! warning "写三维飞控与 Minimum-Snap 规划器最常引发炸机的三个细节"
    1. **位置环总推力投影用错成 `norm(F_des)` 而非 `dot(F_des, R @ e3)`！** 四旋翼的所有螺旋桨只能沿着**当前真实机体坐标系**的 $+Z$ 轴（即世界系方向 $b_3 = R e_3$）产生升力。当飞机还没来得及翻转对齐期望姿态 $R_d$（甚至瞬间倒扣）时，如果直接令总油门 $f = \|F_{\text{des}}\|$，推力就会朝着完全错误的方向猛喷导致掉高撞地！Lee 几何控制器的标准写法永远是投影点积：**$f = \max(0,\; F_{\text{des}}^T (R e_3))$**——当当前姿态偏离较大时自动缩减错向推力，等高带宽内环姿态控制器（带宽通常比外环位置环高 $5\text{–}8$ 倍）在几十毫秒内把 $b_3$ 转到位后再全力输出。
    2. **直接对高阶时间幂基 $[1, t, t^2, \dots, t^7]$ 组装长时段 QP 海森矩阵导致数值病态崩溃**：如果某段轨迹持续时间 $T = 4\text{ s}$，7 次多项式海森矩阵里同时存在 $T^1 = 4$ 与 $T^{14} \approx 2.68 \times 10^8$，矩阵条件数飙破 $10^{12}$，QP 求解器直接报 `Inaccurate / Numerical Error`！工程标准做法有两种：① 把每一段多项式的时间归一化到无量纲参数 $\tau = t / T_k \in [0, 1]$ 并配合链式法则缩放；或者 ② 采用 Charles Richter 等人提出的**端点高阶导数映射变换（Unconstrained QP / Closed-Form Minimum Snap）**，通过分块置换矩阵直接消去等式约束，数值稳健性提升数个数量级。
    3. **只喂位置设定点 $p_d(t)$，丢掉了微分平坦白送的前馈加速度 $\ddot{p}_d$ 与前馈角速度 $\omega_d$**：许多同学辛辛苦苦算出了 7 次光滑 Minimum-Snap 多项式，最后却只把采样位置点 $p_d(t)$ 发给一个普通悬停 PID 控制器，结果高速过弯时轨迹滞后半米撞上障碍框！微分平坦性的精髓就在于：多项式求二次导直接给出期望推力倾角前馈 $\ddot{p}_d$，求三次导（Jerk）直接给出期望机体角速度前馈 $\omega_d$，实现接近零稳态滞后的高速敏捷跟踪。

下面这段纯 `NumPy` + `SciPy` 脚本（约 70 行，可直接运行）一次性贯通了 MEAM 620 的两大核心算法：**① 闭式端点导数消元法生成三维穿越航点 Minimum-Snap 7 次多项式轨迹**，以及 **② 完整非线性三维四旋翼刚体动力学 + Lee $SO(3)$ 几何姿态/位置控制器仿真闭环**，验证大机动下厘米级的三维跟踪精度：

```python
import numpy as np

def vee(S: np.ndarray) -> np.ndarray:
    return np.array([S[2, 1], S[0, 2], S[1, 0]])

def hat(w: np.ndarray) -> np.ndarray:
    return np.array([[0.0, -w[2], w[1]], [w[2], 0.0, -w[0]], [-w[1], w[0], 0.0]])

def min_snap_segment_7th(p0: np.ndarray, p1: np.ndarray, v0: np.ndarray, v1: np.ndarray, T: float):
    """在归一化时间 tau = t/T in [0, 1] 上求解满足两端位置/速度且两端加速度/Jerk=0 的 Minimum-Snap 7 次多项式系数。"""
    # p(tau) = sum_{k=0}^7 c_k * tau^k; 边界条件: [p(0), v(0)*T, a(0)*T^2, j(0)*T^3, p(1), v(1)*T, a(1)*T^2, j(1)*T^3]
    A = np.array([
        [1, 0, 0, 0,  0,   0,   0,   0],
        [0, 1, 0, 0,  0,   0,   0,   0],
        [0, 0, 2, 0,  0,   0,   0,   0],
        [0, 0, 0, 6,  0,   0,   0,   0],
        [1, 1, 1, 1,  1,   1,   1,   1],
        [0, 1, 2, 3,  4,   5,   6,   7],
        [0, 0, 2, 6, 12,  20,  30,  42],
        [0, 0, 0, 6, 24,  60, 120, 210],
    ], dtype=float)
    rhs = np.vstack([p0, v0 * T, np.zeros(3), np.zeros(3), p1, v1 * T, np.zeros(3), np.zeros(3)])
    return np.linalg.solve(A, rhs)  # shape (8, 3)

def eval_poly(C: np.ndarray, t: float, T: float):
    tau = np.clip(t / T, 0.0, 1.0)
    p = sum(C[k] * (tau**k) for k in range(8))
    v = sum(k * C[k] * (tau**(k - 1)) for k in range(1, 8)) / T
    a = sum(k * (k - 1) * C[k] * (tau**(k - 2)) for k in range(2, 8)) / (T**2)
    j = sum(k * (k - 1) * (k - 2) * C[k] * (tau**(k - 3)) for k in range(3, 8)) / (T**3)
    return p, v, a, j

# 规划一段 1.6 秒内快速斜向攀升穿框的敏捷轨迹: (0,0,0) -> (2.5, 1.8, 1.5) m
T_seg = 1.6
coeffs = min_snap_segment_7th(np.zeros(3), np.array([2.5, 1.8, 1.5]), np.zeros(3), np.zeros(3), T_seg)

# 四旋翼物理参数与初始大姿态偏差 (初始横滚偏转 25 度测试 SO(3) 非线性恢复)
m, g = 0.85, 9.81
J = np.diag([0.0045, 0.0045, 0.0080])
p, v = np.zeros(3), np.zeros(3)
phi0 = np.deg2rad(25.0)
R = np.array([[1, 0, 0], [0, np.cos(phi0), -np.sin(phi0)], [0, np.sin(phi0), np.cos(phi0)]])
omega = np.zeros(3)
e3 = np.array([0.0, 0.0, 1.0])

kp, kv, kR, kw = 18.0, 7.5, 1.4, 0.22
dt = 0.002
max_tilt_deg, pos_errors = 0.0, []

for step in range(int(T_seg / dt)):
    t = step * dt
    pd, vd, ad, jd = eval_poly(coeffs, t, T_seg)
    # 1. 外环期望合力矢量 + 微分平坦前馈加速度 ad
    F_des = -kp * (p - pd) - kv * (v - vd) + m * g * e3 + m * ad
    f_cmd = max(0.0, float(F_des @ (R @ e3)))

    # 2. 构造无奇异期望姿态矩阵 R_d in SO(3) (期望偏航角 psi_d = 0 -> b1_ref = [1, 0, 0])
    b3d = F_des / np.linalg.norm(F_des)
    b2d = np.cross(b3d, np.array([1.0, 0.0, 0.0]))
    b2d /= np.linalg.norm(b2d)
    b1d = np.cross(b2d, b3d)
    Rd = np.column_stack([b1d, b2d, b3d])

    # 3. 由微分平坦 Jerk 前馈解算期望角速度 omega_d
    h_omega = (m / max(f_cmd, 1e-3)) * (jd - (b3d @ jd) * b3d)
    omega_d = np.array([-b2d @ h_omega, b1d @ h_omega, 0.0])

    # 4. Lee SO(3) 流形几何姿态控制律
    e_R = 0.5 * vee(Rd.T @ R - R.T @ Rd)
    e_w = omega - R.T @ Rd @ omega_d
    M_cmd = -kR * e_R - kw * e_w + np.cross(omega, J @ omega)

    # 5. SE(3) 刚体欧拉/指数积分保持 R 严格正交
    acc = -g * e3 + (f_cmd / m) * (R @ e3)
    domega = np.linalg.solve(J, M_cmd - np.cross(omega, J @ omega))
    p += v * dt
    v += acc * dt
    omega += domega * dt
    w_norm = np.linalg.norm(omega) * dt
    if w_norm > 1e-9:
        W = hat(omega * dt / w_norm)
        R = R @ (np.eye(3) + np.sin(w_norm) * W + (1.0 - np.cos(w_norm)) * (W @ W))
    max_tilt_deg = max(max_tilt_deg, np.rad2deg(np.arccos(np.clip(R[2, 2], -1.0, 1.0))))
    pos_errors.append(np.linalg.norm(p - pd))

print(f"飞行全程最大机体倾角: {max_tilt_deg:.1f}° | 终点三维跟踪误差: {pos_errors[-1]*100:.2f} cm | 全程 RMSE: {np.sqrt(np.mean(np.square(pos_errors)))*100:.2f} cm")
```

## 高效自学与项目进阶路线

1. **阶段一（第 1–3 周，动力学建模与 $SO(3)$ 几何控制器手写）**：如果此前没有接触过多旋翼，可先用 1 周快速刷完 Vijay Kumar 在 Coursera 开设的先导课 *Robotics: Aerial Robotics* 建立一维/二维/三维四旋翼力学与电机混控直觉；随后直接精读 Taeyoung Lee 等人的经典短篇论文 *"Geometric Tracking Control of a Quadrotor UAV on SE(3)"*（CDC 2010，仅 6 页，公式极其干净），安装 UPenn 实验室开源的纯 Python 四旋翼仿真平台 **[`RotorPy`](https://github.com/spencerfolk/rotorpy)**，替换其中的 `SE3Control` 模块完成大姿态翻转与圆形螺旋轨迹跟踪测试。
2. **阶段二（第 4–6 周，多段走廊 Minimum-Snap QP 规划器）**：精读 Daniel Mellinger & Vijay Kumar 的奠基论文 *"Minimum Snap Trajectory Generation and Control for Quadrotors"*（ICRA 2011）。使用 `CVXPY` 或高速嵌入式 QP 求解器 `OSQP`，实现“三维占据栅格 A\* 搜路 $\rightarrow$ 轴对齐安全飞行走廊（Safe Flight Corridor）提取 $\rightarrow$ 带走廊不等式边界约束的多段 7 次多项式 Minimum-Snap QP 生成”，在 `RotorPy` 杂乱森林/室内环境中跑通高速避障飞行。
3. **阶段三（第 7–9 周，视觉惯性状态估计与真机/PX4 SITL 迁移）**：补齐 MEAM 620 后半程的状态估计（误差状态扩展卡尔曼滤波 **Error-State EKF / ESKF**：高频 IMU 动力学积分预测 + 低频相机 PnP / 视觉里程计修正）。若想衔接真实开源飞控硬件，可在 Ubuntu 下启动 **`PX4 Autopilot`** 软件在环仿真（或购入一台巴掌大小、全开源支持 Python API 的 **`Bitcraze Crazyflie 2.1`** 纳米四旋翼——其内置的 `controller_mellinger.c` 固件源码正是本课算法的一比一工业 C 语言实现！）。

## 精选论文、课程与开源飞控资源链接

- **Vijay Kumar 教授在线先导课程**：[UPenn Robotics: Aerial Robotics on Coursera (Free Audit Available)](https://www.coursera.org/learn/robotics-flight)
- **UPenn GRASP Lab 官方开源教学级 Python 四旋翼全栈仿真器（MEAM 620 实验底座）**：[`spencerfolk/rotorpy` — A Python-Based Multirotor Simulator with Aerodynamics, SE(3) Control, Min-Snap & VIO](https://github.com/spencerfolk/rotorpy)
- **两篇必读核心奠基论文（短小精悍，建议逐行手推一遍）**：
    - Taeyoung Lee, Melvin Leok, & N. Harris McClamroch, *"Geometric Tracking Control of a Quadrotor UAV on SE(3)"*, *IEEE CDC*, 2010（arXiv 公开版：[arXiv:1003.2005](https://arxiv.org/abs/1003.2005)）
    - Daniel Mellinger & Vijay Kumar, *"Minimum Snap Trajectory Generation and Control for Quadrotors"*, *IEEE ICRA*, 2011（UPenn 官方归档及后续闭式高效算法参考：Charles Richter et al., *"Polynomial Trajectory Planning for Aggressive Quadrotor Flight in Dense Indoor Environments"*）
- **进阶开源空中机器人集群与嵌入式飞控代码库**：
    - 浙江大学 FAST-Lab 开源自主避障规划标杆：[ZJU-FAST-Lab/ego-planner](https://github.com/ZJU-FAST-Lab/ego-planner)
    - 内置 Mellinger 几何飞控固件的微型开源无人机生态：[Bitcraze Crazyflie Firmware (`controller_mellinger.c`)](https://github.com/bitcraze/crazyflie-firmware) 与 [PX4 Open-Source Autopilot](https://px4.io/)
