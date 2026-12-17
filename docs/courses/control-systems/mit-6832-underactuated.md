# MIT 6.832：欠驱动机器人学 (Underactuated Robotics)

> - **开课院校 / 授课教师**：MIT（Russ Tedrake，CSAIL 教授 & 丰田研究院副总裁）
> - **先修要求**：线性代数、常微分方程、状态空间与 LQR（[Steve Brunton Control Bootcamp](brunton-control-bootcamp.md)）、凸优化基础（[Stanford EE 364A](../math-physics/stanford-ee364a.md) 加分）、Python 面向对象编程
> - **实验与仿真工具栈**：Python `Drake`（MIT 开源多体动力学与数学规划引擎，`pydrake` + `Meshcat` 3D 可视化）、交互式 Jupyter / Deepnote 环境
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：95–130 小时（22 讲高清课堂录像 + 在线交互式开源教材 + 10 余个 `Drake` 非线性控制与轨迹优化编程作业）

## 课程定位：从“强行抵消物理动力学”跃迁到“顺应非线性动力学的现代机器人控制”

传统工业串联机械臂入门课（如经典的 DH 参数运动学 + 计算力矩控制 Computed Torque / 反馈线性化）通常默认每个关节都配有一颗减速比很大、扭矩管够的伺服电机——只要用高增益逆动力学控制器把重力、科氏力和离心力全部硬生生抵消掉，任何机械臂都能被强行改造成听话的二阶线性双积分器 $\ddot{\mathbf{q}} = \mathbf{u}$。

然而当你面对真正的现代敏捷机器人——**双足人形机器人动态行走跑跳、四足机器狗腾空落地、四旋翼无人机大倾角穿环、可回收火箭发动机推力受限软着陆、以及体操双摆（Acrobot / Pendubot）甩起**时，控制输入维数严格小于系统自由度（$\operatorname{rank}(\mathbf{B}(\mathbf{q})) < \dim(\mathbf{q})$），或者执行器扭矩上限与脚掌地面单向摩擦锥约束让你**在物理上根本不可能靠暴力抵消自然动力学**！你必须学会顺应并借力系统的非线性势能谷与惯性耦合。

MIT CSAIL 教授 **Russ Tedrake** 历经十余年持续迭代的 **MIT 6.832 Underactuated Robotics**，是现代机器人动力学、非线性规划与形式化稳定性验证领域的标杆研究生课程。更具自学者友好度的是，整门课程以一部**完全开源的在线交互式教材**呈现，并与 MIT 领衔研发的工业级 C++/Python 机器人引擎 **`Drake`** 深度融合——教材里的每一幅相空间流形、每一张平方和（SOS）吸引域漏斗、每一次双摆甩起三维动画，都可以直接在浏览器或本地 WSL2 中一行命令运行验证！

## 核心知识体系与现代控制武器库

| 专题模块 | 标志性物理基准系统 | 核心算法与数学规划引擎 |
| :--- | :--- | :--- |
| **相空间几何与能量塑形** | 扭矩受限单摆、体操双摆（Acrobot / Pendubot） | 机械臂操纵方程 $\mathbf{M}(\mathbf{q})\ddot{\mathbf{q}} + \mathbf{C}(\mathbf{q},\dot{\mathbf{q}})\dot{\mathbf{q}} = \boldsymbol{\tau}_g(\mathbf{q}) + \mathbf{B}\mathbf{u}$、同宿轨道能量泵入（Energy-Shaping Swing-Up）+ 顶端局部 LQR 捕获切换 |
| **吸引域形式化证明（Lyapunov & SOS）** | 多项式与三角代换非线性闭环向量场 | 基于半正定规划（SDP）的**平方和规划（Sum-of-Squares, SOS）**自动搜索多项式李雅普诺夫函数并严格认证最大稳定吸引域（Region of Attraction, RoA） |
| **轨迹优化（Trajectory Optimization）** | 推力受限小车倒立摆甩起、平面四旋翼绕障穿洞 | 单一打靶 vs. **三次样条直接配点法（Hermite-Simpson Direct Collocation）**、微分平坦（Differential Flatness）、非线性规划求解器集成 |
| **漏斗跟踪、足式接触与随机策略** | 无轮缘滚轮（Rimless Wheel）、圆规双足步行器（Compass Gait） | 沿标称轨道的**时变 LQR（TVLQR）**与轨迹漏斗树（LQR-Trees）、庞加莱截面（Poincaré Map）极限环稳定性、接触线性互补约束（LCP） |

## 非线性轨迹优化与 `Drake` 实战避坑指南

!!! warning "写欠驱动甩起与轨迹优化代码最常卡死的三道工程关卡"
    1. **对长时域不稳定系统使用单一打靶法（Single Shooting）必炸梯度**：倒立摆或双足机器人在不稳定鞍点流形上正向积分 3 秒，初始时刻微小的控制扰动就会随时间呈指数级爆炸（$e^{\lambda t}$），致使非线性优化器的雅可比矩阵彻底病态卡死！与上一课 [CMU 16-745](cmu-16745-optimal-control.md) 呼应，**长时域不稳定规划务必优先采用直接配点法（Direct Collocation）或多重打靶（Multiple Shooting）**——把整条轨迹上的节点状态 $\mathbf{x}[0..N]$ 与控制量 $\mathbf{u}[0..N]$ 同时列为优化决策变量，通过局部三次埃尔米特样条等式约束（Defect Constraints）耦联，求解器收敛成功率会提升两个数量级。
    2. **把轨迹优化算出的开环力矩序列 $\mathbf{u}^*(t)$ 直接裸喂给机器人**：哪怕浮点积分步长变了一丁点或存在微弱摩擦误差，纯开环力矩也会在几百毫秒内让甩到顶端的双摆重新掉下来。现代机器人标准闭环架构永远是：**离线或中频重规划生成可行标称轨道 $(\mathbf{x}^*(t), \mathbf{u}^*(t))$ + 沿该时变轨道线性化反向积分微分 Riccati 方程，挂载高频时变状态反馈 $\mathbf{u}(t) = \mathbf{u}^*(t) - \mathbf{K}(t)(\mathbf{x}(t) - \mathbf{x}^*(t))$（TVLQR 或在线 MPC）**！
    3. **把刚体碰撞与库仑静动摩擦硬塞进无事件检测的平滑 ODE 积分器**：足式机器人脚掌撞击地面瞬间伴随广义速度脉冲跳变与单向摩擦锥互补条件（$f_n \ge 0,\ \phi(\mathbf{q}) \ge 0,\ f_n \cdot \phi(\mathbf{q}) = 0$）。在平滑状态上盲目求有限差分梯度会在触地/离地切换边界遭遇无穷大梯度断崖，需借助 `Drake` 提供的混合模态序列配点（Hybrid Trajectory Optimization）或接触隐式松弛（Contact-Implicit）方法。

## Python / `Drake` 实战：用平方和规划（SOS）形式化证明非线性吸引域 + 扭矩受限单摆能量甩起切换控制

在 Linux / macOS 或 Windows WSL2 Ubuntu 中执行 `pip install drake` 即可开箱使用 `pydrake`。下面给出两段互补代码：前半段展示 `Drake` 独树一帜的**符号多项式平方和规划（SOS）形式化吸引域证明**；后半段用纯 `NumPy/SciPy`（任何平台零依赖直接跑通！）完整实现 MIT 6.832 第 2 章最经典的**扭矩严重受限单摆（最大电机力矩仅够举起重力的 $35\%$，根本无法静态硬抬！）借力同宿轨道能量泵入甩起 + 顶端局部 LQR 无缝接管稳摆**：

```python
import numpy as np
from scipy import integrate, linalg

# === 1. 纯 NumPy/SciPy 完整复现 MIT 6.832 第 2 章: 扭矩严重受限单摆 (u_max = 0.35 * m*g*l) 能量塑形甩起 + LQR 捕获 ===
m, l, g, b = 1.0, 1.0, 9.81, 0.05
u_max = 0.35 * m * g * l  # 最大输出扭矩仅 3.43 N*m，而水平位置静态重力矩高达 9.81 N*m -> 绝无可能暴力硬抬!

# 在顶端倒立平衡点 (theta = pi, theta_dot = 0) 处线性化求解局部捕获 LQR 增益 K
A_top = np.array([[0.0, 1.0], [g / l, -b / (m * l**2)]])
B_top = np.array([[0.0], [1.0 / (m * l**2)]])
Q_top, R_top = np.diag([20.0, 4.0]), np.array([[0.5]])
P_top = linalg.solve_continuous_are(A_top, B_top, Q_top, R_top)
K_top = (linalg.inv(R_top) @ B_top.T @ P_top)[0]

E_desired = m * g * l  # 顶端倒立同宿轨道势能目标 (以水平轴为零势能面: E = 0.5*m*l^2*om^2 - m*g*l*cos(th))

def wrap_to_pi(angle: float) -> float:
    return (angle + np.pi) % (2.0 * np.pi) - np.pi

def swingup_controller(x: np.ndarray) -> float:
    th, om = x
    err_top = np.array([wrap_to_pi(th - np.pi), om])
    # 当状态进入顶端 LQR 二次型李雅普诺夫吸引域漏斗 (e^T P e < 1.2) 时，无缝切入局部 LQR 稳死!
    if float(err_top @ P_top @ err_top) < 1.2:
        u = -float(K_top @ err_top)
    else:
        # 能量塑形反馈 (Energy Pumping): E_tilde = E - E_top, 控制律 u = b*om - k_e * om * cos(th) * E_tilde (或 -k_e * om * E_tilde)
        E_cur = 0.5 * m * (l**2) * (om**2) - m * g * l * np.cos(th)
        u = b * om - 1.8 * om * (E_cur - E_desired)
    return float(np.clip(u, -u_max, u_max))

# 从底部微扰静止状态 (theta = 0.05 rad) 出发积分 9 秒，经历 3 次往复借势摆动后精准倒立锁死在 theta = pi!
sol = integrate.solve_ivp(
    lambda _t, x: [x[1], (-m * g * l * np.sin(x[0]) - b * x[1] + swingup_controller(x)) / (m * l**2)],
    (0.0, 9.0),
    [0.05, 0.0],
    max_step=0.02,
)
th_end, om_end = sol.y[:, -1]
print(f"[扭矩上限仅 35% 重力矩甩起成功] 9.0s 终态顶角误差: {abs(wrap_to_pi(th_end - np.pi))*180/np.pi:.3f}° | 终态角速度: {abs(om_end):.4f} rad/s")

# === 2. 若本地已安装 pydrake (Linux / macOS / WSL2)，自动额外运行 SOS 平方和规划形式化吸引域认证 ===
try:
    from pydrake.solvers import MathematicalProgram, Solve

    prog = MathematicalProgram()
    z = prog.NewIndeterminates(1, "z")[0]
    V_dot = 2 * z * (-z + z**3)  # 验证非线性系统 z_dot = -z + z^3 在 |z| <= 0.95 内严格渐近稳定
    lam = prog.NewSosPolynomial({z}, degree=2)[0].ToExpression()
    prog.AddSosConstraint(-V_dot - lam * (0.95**2 - z**2) - 1e-4 * z**2)
    print(f"[Drake SOS 半正定规划验证] 吸引域 |z|<=0.95 形式化安全证书求解成功: {Solve(prog).is_success()}")
except ImportError:
    pass
```

## 高效攻克 MIT 6.832 的自学策略

1. **按“单摆 → 双摆（Acrobot）→ 四旋翼 → 被动行走极限环 → 随机最优控制”逐级通关**：不要被第 1 章展示的人形跑酷机器人吓退——教材前 12 章是整门课含金量最高的核心底座。先把扭矩受限单摆的能量泵入甩起与 SOS 吸引域验证、以及 Acrobot / Cart-Pole 的 Direct Collocation 甩起加 TVLQR 漏斗跟踪在 `Drake` Meshcat 三维浏览器窗口里亲手跑通。
2. **刷透官方开源自动评分题库（Notebook Exercises）**：Russ Tedrake 将历年几乎所有交互式教学示例与附带自动化测试断言（Autograder）的 `Drake` 编程作业全部开源托管在教材官网上，每做完一道带三维可视化的轨迹规划或混合接触步行题，都是极具说服力的机器人控制求职作品集素材。

## 结课通关自检清单

- **欠驱动与全驱动结构边界**：为什么体操机器人 Acrobot（肩关节无电机自由铰接、仅肘关节装有电机）在除了竖直平衡点以外的绝大多数构型下，无法通过任何反馈控制律任意指定两个关节的瞬时角加速度，却依然是局部可达与可镇定的？
- **S-Procedure 与 SOS 吸引域认证**：在利用 `Drake` 半正定规划认证非线性闭环系统 $\dot{\mathbf{x}} = \mathbf{f}(\mathbf{x})$ 的稳定吸引域 $\{ \mathbf{x} \mid V(\mathbf{x}) \le \rho \}$ 时，为什么要引入平方和（SOS）拉格朗日乘子多项式 $\lambda(\mathbf{x})$，它与凸优化中的对偶证书有何异曲同工之妙？

## 精选教材与公开资源链接

- **交互式在线开源教材与全部 Jupyter / Deepnote 实验入口**：[Underactuated Robotics — Algorithms for Walking, Running, Swimming, Flying, and Manipulation (Russ Tedrake, MIT)](https://underactuated.csail.mit.edu/)（亦可经短域名 `https://underactuated.mit.edu/` 直接访问）
- **MIT 6.832 官方全套课堂录像频道**：[Underactuated Robotics — MIT 6.832 Official YouTube Channel](https://www.youtube.com/channel/UChfUOAhz7ynELF-s_1LPpWg)
- **MIT 开源多体动力学与数学规划核心引擎**：[Project Drake (`pydrake` / C++) Official Documentation](https://drake.mit.edu/)
- **配套机械臂三维感知与操作进阶姊妹课（同为 Russ Tedrake 开源交互教材）**：[Robotic Manipulation: Perception, Planning, and Control (MIT 6.4210)](https://manipulation.csail.mit.edu/)
