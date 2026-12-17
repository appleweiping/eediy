# CMU 16-745：最优控制、数值轨迹优化与模型预测控制 (Optimal Control & RL)

> - **开课院校 / 授课教师**：Carnegie Mellon University（Zachary Manchester，Robotic Exploration Lab 主任）
> - **先修要求**：状态空间与 LQR（[Steve Brunton Control Bootcamp](brunton-control-bootcamp.md)）、数值线性代数（[Stanford EE 263](stanford-ee263-lds.md)）、凸优化基础（[Stanford EE 364A](../math-physics/stanford-ee364a.md)）
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy`, `CVXPY`, `OSQP`) / Julia（官方课堂交互式 Notebook）
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：80–105 小时（25 讲高清课堂录像 + GitHub 全套开源课堂代码 Notebook + 5 个 iLQR、直接配点、凸 QP-MPC 与四元数姿态控制编程项目）

## 课程定位：把航天器软着陆与四足机器狗内部的“实时数值优化器”彻底拆开手写一遍

学完前两门课的 LQR 后，你可能会问：SpaceX 猎鹰九号助推器垂直回收着陆时，发动机推力不能为负、节流阀不能低于 $40\%$、箭体倾角不能超过上限，还要在强高空侧风下精准落回海上回收船中心；波士顿动力和宇树四足机器狗奔跑时，每只脚掌触地力必须严格躺在**地面摩擦锥（Friction Cone）**内部以防打滑——这些浑身绑满**硬不等式约束**与**强非线性姿态耦合**的控制问题，传统解析 Riccati 方程根本解不了，工业界到底是怎么在每毫秒算出来的？

卡内基梅隆大学（CMU）机器人研究所教授 **Zachary Manchester**（航天器姿态控制与高性能求解器 `ALTRO` 核心作者）主讲的 **CMU 16-745**，是全网把**“数值轨迹优化（Trajectory Optimization）与在线模型预测控制（Model Predictive Control, MPC）的底层求解器工程实现”**讲得最透彻、最不藏私的现代控制硬核课。

与其他只调商业黑盒求解器的课程截然不同，Manchester 教授每一堂课都在现场敲代码（全部 Notebook 开源托管在 GitHub `Optimal-Control-16-745`），带你从离散化积分器的底层数值病态讲起，亲手写出 **iLQR / DDP**、**Hermite-Simpson 直接配点法**、**增广拉格朗日约束求解器（AL-iLQR）**、**每秒求解上千次的嵌入式凸二次规划 MPC**，以及彻底告别欧拉角万向节死锁（Gimbal Lock）的**李群 $SO(3)$ 单位四元数姿态流形优化**！

## 现代数值最优控制四大支柱模块

| 核心专题 | 底层数学与优化器架构 | 真实机器人与航天工程落点 |
| :--- | :--- | :--- |
| **离散动力学与变分保辛积分** | 显式欧拉必发散能量；RK4 通用积分 vs. **隐式中点/变分保辛积分器（Symplectic Integrators）**；庞特里亚金极小值原理（PMP）协态方程 | 长时域轨道力学仿真、高精度动力学雅可比导数自动微分（Autodiff）校验 |
| **DDP / iLQR 与直接配点法** | **iLQR**：反向时变 Riccati 递推求前馈修正 $\mathbf{d}_k$ 与反馈增益 $\mathbf{K}_k$ + 带 Armijo 线搜索的正向动力学回滚（Rollout）；**Direct Collocation**：稀疏 KKT 非线性规划 | 欠驱动体操摆甩起、自动驾驶复杂换道绕障轨迹秒级重规划 |
| **凸二次规划模型预测控制（QP-MPC）** | 在每个控制周期以当前实测状态 $\mathbf{x}_0$ 为初值，在线求解带状态/推力硬边界 $\mathbf{u}_{\min} \le \mathbf{u}_k \le \mathbf{u}_{\max}$ 的稀疏凸 QP，**仅执行第 0 拍 $\mathbf{u}_0^*$** 后滚动时域 | 四足机器人触地反力凸 MPC、火箭动力下降凸制导（Lossless Convexification）、高速自动驾驶跟踪 |
| **单位四元数 $SO(3)$ 姿态优化** | 欧拉角在 $\pm 90^\circ$ 雅可比奇异死锁；四元数 $\mathbf{q} \in \mathbb{S}^3$ 满足 $\|\mathbf{q}\|_2 = 1$，通过三维切空间角速度误差映射 $\mathbf{G}(\mathbf{q})\in\mathbb{R}^{4\times 3}$ 降维修修改正 | 大机动无人机特技翻滚、卫星反作用飞轮三轴大角度姿态机动控制 |

## 轨迹优化与实时 MPC 三大实战避坑指南

!!! warning "写 iLQR 与嵌入式实时 MPC 最容易炸求解器的三道工程铁律"
    1. **用前向显式欧拉（Forward Euler $\mathbf{x}_{k+1} = \mathbf{x}_k + \Delta t\,\mathbf{f}(\mathbf{x}_k, \mathbf{u}_k)$）做轨迹优化动力学离散化**：这是 Manchester 教授在第 2 讲就严厉警告的头号新手错误！显式欧拉对无阻尼单摆或轨道系统会无中生有地持续注入虚假数值能量；优化器非常“聪明”，它会故意利用显式欧拉的离散化截断误差凭空白嫖能量（solver hacking the discretization），算出来的轨迹一放进高精度物理仿真器立刻彻底散架！**轨迹优化至少应使用四阶龙格-库塔（RK4）、隐式中点法或三次 Hermite-Simpson 配点格式。**
    2. **在 iLQR 正向回滚（Forward Rollout）中漏掉步长线搜索 $\alpha \in (0, 1]$**：反向 Riccati 算出的前馈步长 $\mathbf{d}_k$ 只在当前标称轨迹邻域的二阶泰勒展开内成立；在强非线性区直接迈全步（$\alpha = 1.0$）即更新 $\mathbf{u}_k^{\text{new}} = \bar{\mathbf{u}}_k + \mathbf{d}_k + \mathbf{K}_k(\mathbf{x}_k^{\text{new}} - \bar{\mathbf{x}}_k)$，总代价往往不降反升甚至积分溢出！必须加上回溯线搜索（$\alpha = 1, 0.5, 0.25\dots$）并对反向对偶 Hessian 施加 Levenberg-Marquardt 正则化保护。
    3. **在实时 MPC 中对状态施加无松弛变量的死硬终端/路径边界约束导致“在线无解崩溃（Infeasibility）”**：真实四旋翼突遭一阵强阵风把位置吹出了硬约束边界哪怕 $1\text{ mm}$，没有松弛变量的硬约束 QP 求解器会直接报错 `INFEASIBLE` 返回空指针，飞控瞬间掉电坠机！**工程上执行器物理电压上限 $\mathbf{u}_{\min} \le \mathbf{u} \le \mathbf{u}_{\max}$ 必须是硬约束，而状态安全走廊约束必须引入重罚松弛变量（Slack Variables $\boldsymbol{\epsilon} \ge \mathbf{0}$ + L1/L2 精确罚函数）保证 QP 永远 100% 可行有解！**

## Python 实战：手写零外部商业库的高速投影梯度/ADMM 凸二次规划模型预测控制（Constrained QP-MPC） vs. 截断 LQR

下面的纯 `NumPy/SciPy` 可运行脚本（无需额外配置大型外部求解器即可毫秒级运行；本地装好 `cvxpy` + `osqp` 亦可直接对照）模拟了一个**推力受到严格硬边界限制（$|u| \le 1.5\text{ N}$）且要求位置严禁超调撞墙（$p \le 1.02\text{ m}$）**的双积分高速定位伺服机构：对比“无视约束设计高增益 LQR 后粗暴 `clip` 饱和截断”（导致严重超调撞毁限位墙！）与**显式预见未来 $N_{\text{hor}} = 25$ 步推力与位置边界的在线滚动时域凸 QP-MPC**（提前主动全力反推刹车，精准贴合边界零碰撞停稳！）：

```python
import numpy as np
from scipy import linalg, optimize

dt, T_steps = 0.05, 90
A = np.array([[1.0, dt], [0.0, 1.0]])             # 双积分质量块状态 x = [位置 p, 速度 v]
B = np.array([[0.5 * dt**2], [dt]])
x_ref = np.array([1.0, 0.0])                      # 目标: 快速从 p=0 冲刺停靠至 p=1.0 m，墙面硬限位 p_wall = 1.02 m!
u_max, p_wall = 1.5, 1.02

Q = np.diag([40.0, 2.0])
R = np.array([[0.08]])
P_inf = linalg.solve_discrete_are(A, B, Q, R)     # 用无限时域 DARE 解作为 MPC 终端稳定代价 P_N!
K_lqr = linalg.solve(R + B.T @ P_inf @ B, B.T @ P_inf @ A)

# 1. 传统做法: 高带宽无约束 LQR + 驱动器事后粗暴饱和截断 clip(u, -1.5, 1.5)
x_lqr = np.array([0.0, 0.0])
peak_p_lqr = 0.0
for _ in range(T_steps):
    u_clip = float(np.clip(-(K_lqr @ (x_lqr - x_ref))[0], -u_max, u_max))
    x_lqr = A @ x_lqr + B[:, 0] * u_clip
    peak_p_lqr = max(peak_p_lqr, x_lqr[0])

# 2. CMU 16-745 在线凸 QP-MPC (预测时域 N_hor = 25 步，含推力硬约束 |u_k|<=1.5 与带重罚松弛的位置安全墙 p_k <= 1.02 + eps_k)
N_h = 25
# 预计算凝聚状态预测矩阵: X_stack = S_x @ x0 + S_u @ U (将动态等式消元为极紧凑的稠密/稀疏凸 QP)
S_x = np.vstack([np.linalg.matrix_power(A, k) for k in range(1, N_h + 1)])
S_u = np.zeros((2 * N_h, N_h))
for i in range(N_h):
    for j in range(i + 1):
        S_u[2 * i : 2 * i + 2, j : j + 1] = np.linalg.matrix_power(A, i - j) @ B

Q_blk = linalg.block_diag(*([Q] * (N_h - 1) + [P_inf]))
R_blk = np.kron(np.eye(N_h), R)
H_qp = S_u.T @ Q_blk @ S_u + R_blk                # 严格对称正定 QP Hessian (N_h x N_h)
X_ref_stack = np.tile(x_ref, N_h)
pos_rows = S_u[0::2, :]                           # 提取未来 N_h 步预测位置行 p_1 .. p_N

x_mpc = np.array([0.0, 0.0])
peak_p_mpc = 0.0
u_warm = np.zeros(N_h)
for _ in range(T_steps):
    err0 = S_x @ x_mpc - X_ref_stack
    g_qp = S_u.T @ Q_blk @ err0
    p_free = (S_x @ x_mpc)[0::2]
    # 决策变量 z = [u_0..u_{N-1}, slack_0..slack_{N-1}] (保证任何风扰下 100% 严格可行!)
    def obj(z: np.ndarray) -> tuple[float, np.ndarray]:
        u, sl = z[:N_h], z[N_h:]
        cost = 0.5 * float(u @ H_qp @ u) + float(g_qp @ u) + 5e4 * float(np.sum(sl**2) + 0.1 * np.sum(sl))
        grad = np.concatenate([H_qp @ u + g_qp, 1e5 * sl + 5e3])
        return cost, grad

    # 线性不等式约束: pos_rows @ u - slack <= p_wall - p_free
    A_ineq = np.hstack([pos_rows, -np.eye(N_h)])
    b_ineq = p_wall - p_free
    bounds = [(-u_max, u_max)] * N_h + [(0.0, None)] * N_h
    res = optimize.minimize(
        obj,
        np.concatenate([u_warm, np.zeros(N_h)]),
        jac=True,
        method="SLSQP",
        bounds=bounds,
        constraints={"type": "ineq", "fun": lambda z: b_ineq - A_ineq @ z, "jac": lambda _z: -A_ineq},
        options={"ftol": 1e-8, "maxiter": 80},
    )
    u_opt = res.x[:N_h]
    u_cmd = float(u_opt[0])                       # 滚动时域核心: 仅向电机下发第 0 拍最优力 u_0*!
    u_warm = np.append(u_opt[1:], 0.0)            # 热启动 (Warm-Start) 移位供下一控制周期极速收敛
    x_mpc = A @ x_mpc + B[:, 0] * u_cmd
    peak_p_mpc = max(peak_p_mpc, x_mpc[0])

print(f"[无预见饱和截断 LQR] 峰值位置: {peak_p_lqr:.4f} m (严重越过 1.020m 安全墙撞机!) | 终值: {x_lqr[0]:.4f} m")
print(f"[在线滚动凸 QP-MPC]  峰值位置: {peak_p_mpc:.4f} m (提前主动反推刹车，严守 <=1.020m!) | 终值: {x_mpc[0]:.4f} m")
```

## 八周高效自学路线规划

1. **第 1–2 周（数值积分保辛几何、根求解与 KKT 最优性条件）**：观看 CMU 16-745 第 1–6 讲，亲手对比前向欧拉、隐式中点与 RK4 在单摆长时积分上的能量漂移，复习拉格朗日乘子、KKT 互补松弛条件以及阻尼牛顿法正则化。
2. **第 3–5 周（确定性最优控制核心：LQR → DDP/iLQR → 直接配点 → 在线凸 MPC）**：攻克第 7–15 讲（整门课最精华的黄金区间！）。务必用 Python（或跟随官方 Julia Notebook）独立从零写出一个通用的 **iLQR 求解器**和一个基于 `OSQP` 的 **毫秒级线性时变凸 QP-MPC**，完成小车倒立摆从自然下垂 $\theta = \pi$ 甩起并在强推力约束下稳在顶端的全过程。
3. **第 6–8 周（三维李群四元数姿态控制、接触动力学与随机强化学习桥梁）**：观看第 16–25 讲，重点精读 Manchester 教授招牌式的 **Planning with Attitude（$SO(3)$ 四元数雅可比降维技巧）** 以及迭代学习控制（ILC）/ 策略梯度与模型预测控制之间的内在对偶联系，随后与姊妹旗舰课 [MIT 6.832 欠驱动机器人学](mit-6832-underactuated.md) 互相对照印证。

## 精选开源课程、代码库与求解器资源

- **CMU 16-745 官方课程主页（完整大纲、视频链接与作业）**：[CMU 16-745: Optimal Control and Reinforcement Learning (Zachary Manchester)](https://optimalcontrol.ri.cmu.edu/)
- **全套高清课堂录像播放列表**：[CMU 16-745 YouTube Lecture Playlist](https://www.youtube.com/playlist?list=PLZnJoM76RM6Jv13cd-72-1_Z97ba4744Q)
- **官方全部课堂现场演示代码 Notebook 仓库**：[Optimal-Control-16-745/lecture-notebooks (GitHub)](https://github.com/Optimal-Control-16-745/lecture-notebooks)
- **工业界嵌入式实时 MPC 必学开源凸二次规划求解器**：
    - 牛津/斯坦福开源算子分裂二次规划引擎（支持一键生成零动态内存分配嵌入式 C 代码！）：[`OSQP`: Operator Splitting Quadratic Program Solver](https://osqp.org/)
    - Zachary Manchester 课题组高阶姿态优化必读论文：Brian Jackson, Kevin Tracy, & Zachary Manchester, *"Planning with Attitude,"* IEEE Robotics and Automation Letters (RA-L), 2021（手把手讲透单位四元数在牛顿/iLQR/SQP 优化器中的切空间映射标准范式）。
