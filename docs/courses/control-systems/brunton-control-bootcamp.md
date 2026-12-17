# UW Steve Brunton Control Bootcamp：现代状态空间控制与 LQR / LQG

> - **开课院校 / 授课教师**：University of Washington（Steve Brunton）
> - **先修要求**：常微分方程（[MIT 18.03](../math-physics/mit-1803.md)）、线性代数与特征值/SVD 分解（[MIT 18.06](../math-physics/mit-1806.md)）、经典频域反馈基础（[Brian Douglas & MIT 6.302](douglas-mit-6302.md)）
> - **实验与仿真工具栈**：Python (`python-control`, `SciPy.integrate`, `SciPy.linalg`, `Matplotlib`), Jupyter Notebook
> - **课程难度**：🌟🌟🌟
> - **预计学时**：50–70 小时（Brunton 33 讲精炼状态空间视频 + 倒立摆小车全状态 LQR、卡尔曼观测器与非线性闭环仿真实验）

## 课程定位：用一辆非线性“小车倒立摆”一口气贯通现代状态空间控制全貌

当你的被控对象从单回路温控箱或单轴直流电机，升级为**一阶/二阶倒立摆小车（Cart-Pole）、四旋翼无人机六自由度姿态-位置耦合动力学、火箭推力矢量控制（TVC）或多输入多输出（MIMO）主动悬架**时，上一课 [Brian Douglas & MIT 6.302](douglas-mit-6302.md) 里的单变量传递函数就遇到了结构性瓶颈：一个推力同时牵动小车水平位移与摆杆倾角两个耦合自由度，且内部隐状态并非每个都装有物理传感器。

然而许多高校研究生《现代控制理论》把 $\dot{\mathbf{x}} = \mathbf{A}\mathbf{x} + \mathbf{B}\mathbf{u}$ 讲成了脱离物理对象的枯燥矩阵定理证明汇编——学生证完了能控标准型变换，却既不会把非线性拉格朗日方程在平衡点做雅可比线性化，也不知道 LQR 里的权重矩阵 $(\mathbf{Q}, \mathbf{R})$ 该按什么物理量纲调参。

华盛顿大学（UW）机械工程教授 **Steve Brunton** 录制的 33 集 **Control Bootcamp**，是全网节奏最洗练、物理几何画面感极强的现代状态空间入门课（每集仅 8–18 分钟，毫无废话）。Brunton 从第 1 集到第 33 集**始终围绕同一套非线性小车倒立摆物理基准系统**层层递进：

$$\text{非线性 ODE 平衡点雅可比线性化} \longrightarrow \text{能控性/能观性秩与 Gramian 奇异值椭球} \longrightarrow \text{极点配置 vs. LQR 最优调节器} \longrightarrow \text{卡尔曼滤波（LQE）与分离原理} \longrightarrow \text{LQG 鲁棒性崩塌警示}$$

## 核心知识架构与现代状态空间武器库

| 核心专题 | 关键矩阵方程与几何直觉 | 工程设计决策价值 |
| :--- | :--- | :--- |
| **平衡点线性化与模态稳定性** | $\dot{\mathbf{x}} = \mathbf{f}(\mathbf{x}, \mathbf{u}) \Rightarrow \mathbf{A} = \left.\frac{\partial \mathbf{f}}{\partial \mathbf{x}}\right\|_{(\mathbf{x}^*, \mathbf{u}^*)}, \mathbf{B} = \left.\frac{\partial \mathbf{f}}{\partial \mathbf{u}}\right\|_{(\mathbf{x}^*, \mathbf{u}^*)}$；连续稳定 $\operatorname{Re}\lambda_i(\mathbf{A}) < 0$，离散 $|\lambda_i(\mathbf{A}_d)| < 1$ | 判断倒立摆向上不稳定鞍点与向下稳定焦点的局部吸引结构 |
| **能控性、能观性与 Gramian SVD** | Kalman 秩判据 $\operatorname{rank}[\mathbf{B}, \mathbf{A}\mathbf{B}, \dots, \mathbf{A}^{n-1}\mathbf{B}] = n$；李雅普诺夫方程求解**能控性 Gramian** $\mathbf{A}\mathbf{W}_c + \mathbf{W}_c\mathbf{A}^T + \mathbf{B}\mathbf{B}^T = \mathbf{0}$ | 用 $\mathbf{W}_c$ 的奇异值椭球定量评估“往哪个状态方向推最省能量”，指导执行器与传感器最优摆放选址 |
| **极点配置 vs. LQR 最优控制** | 极点配置人为硬指派特征值易导致增益爆炸；**LQR** 最小化 $\int_0^\infty (\mathbf{x}^T\mathbf{Q}\mathbf{x} + \mathbf{u}^T\mathbf{R}\mathbf{u})dt$，求解代数 Riccati 方程（CARE / DARE）得 $\mathbf{K} = \mathbf{R}^{-1}\mathbf{B}^T\mathbf{P}$ | Bryson 归一化法则快速整定多状态权重 $(\mathbf{Q}, \mathbf{R})$；全状态连续 LQR 天然自带 $\ge 60^\circ$ 相位裕度！ |
| **Luenberger 观测器、KF 与 LQG** | 观测器极点 $\mathbf{A} - \mathbf{L}\mathbf{C}$；按过程噪声 $\mathbf{V}_d$ 与测量噪声 $\mathbf{V}_n$ 对偶 Riccati 方程求最优卡尔曼增益 $\mathbf{K}_f$；**分离原理**证明 $(\mathbf{A}-\mathbf{B}\mathbf{K})$ 与 $(\mathbf{A}-\mathbf{K}_f\mathbf{C})$ 特征值解耦 | 仅凭小车位置编码器与带噪倾角仪重构不可测角速度，实现输出反馈闭环镇定 |

## 状态空间控制上机三大实战避坑指南

!!! warning "从矩阵仿真走向真实机电硬件必踩的三个深坑"
    1. **把能控性 `rank(ctrb(A, B)) == n` 当成非黑即白的布尔及格线**：如 Steve Brunton 在第 8–10 讲重点剖析的，代数满秩只保证“假如允许输出无穷大电压就能到达任意状态”。当系统阶数稍高或传感器/执行器位置不佳时，能控矩阵条件数可能高达 $10^{10}$，能控性 Gramian 最小奇异值趋近于零——强行用 `place()` 极点配置去推那个弱能控方向，算出的反馈增益 $\mathbf{K}$ 会高达 $10^6$，一上电立刻把驱动桥打进完全饱和并剧烈振荡！**务必检查 Gramian 奇异值谱并用 LQR 显式惩罚控制能量 $\mathbf{R}$。**
    2. **只在线性化矩阵 $\dot{\mathbf{x}} = (\mathbf{A} - \mathbf{B}\mathbf{K})\mathbf{x}$ 上跑仿真就宣布“倒立摆控制成功”**：线性化矩阵对 $170^\circ$ 初始偏角也能“指数收敛”，因为线性矩阵根本不知道 $\sin\theta$ 在超过水平线后重力力矩方向已经彻底反转！**所有在平衡点附近综合出的 LQR / LQG 控制器，验收测试时必须放回原始含 $\sin\theta, \cos\theta, \dot{\theta}^2$ 离心耦合项的真实非线性微分方程（加上执行器力上限）中做大扰动拉偏检验！**
    3. **盲目迷信“LQR 最优 + 卡尔曼滤波最优 = LQG 绝对鲁棒”**：控制史上里程碑式的一页纸论文——John C. Doyle (1978) *《Guaranteed Margins for LQG Regulators》*，其摘要只有震撼的四个英文单词：**"There are none."（没有任何保证！）** 全状态反馈 LQR 自身拥有无限向上增益裕度与至少 $60^\circ$ 相位裕度的优美鲁棒性；但一旦把真实状态 $\mathbf{x}$ 替换成高增益卡尔曼估计值 $\hat{\mathbf{x}}$ 组成动态输出反馈控制器，联合系统的环路相位裕度可能坍缩到不足 $5^\circ$，质量或摩擦稍微偏离标称模型 $10\%$ 就会瞬间发散！拼好 LQG 后，**务必回到上一课的频域视角，断开执行器入口画一次开环 Nyquist / Bode 裕度图（并了解回路传递恢复 LTR 折中）**。

## Python 实战：在真实非线性小车倒立摆动力学上闭环运行离散 LQG（LQR + 卡尔曼滤波）

下面的自包含 Python 脚本拒绝“只在线性矩阵上自嗨”：我们先在向上倒立不稳定平衡点 $(\theta = 0)$ 处导出雅可比矩阵并求解离散时间 **DARE Riccati 方程**获得最优 LQR 增益 $\mathbf{K}$ 与稳态卡尔曼增益 $\mathbf{L}$，随后将控制器接入**完整的强耦合非线性拉格朗日倒立摆微分方程**（含 $20^\circ$ 大初始倾角偏差、$\pm 25\text{ N}$ 推力硬限幅、且传感器仅能观测含高斯白噪声的位置与摆角，完全测不到速度与角速度！），验证 LQG 闭环在 3 秒内平稳扶正并归零：

```python
import numpy as np
from scipy import integrate, linalg

rng = np.random.default_rng(42)
M, m, L, g, b_fric = 1.0, 0.25, 0.6, 9.81, 0.15  # 小车 1kg, 摆锤 0.25kg, 杆长 0.6m, 导轨阻尼 0.15
dt, T_sim = 0.01, 3.5                            # 100 Hz 嵌入式离散控制与卡尔曼估计周期

# 1. 向上不稳定平衡点 x = [p, p_dot, theta (向上为0), theta_dot] 处的连续雅可比线性化矩阵 (A_c, B_c)
A_c = np.array([
    [0.0, 1.0, 0.0, 0.0],
    [0.0, -b_fric / M, -(m * g) / M, 0.0],
    [0.0, 0.0, 0.0, 1.0],
    [0.0, -b_fric / (M * L), ((M + m) * g) / (M * L), 0.0],
])
B_c = np.array([[0.0], [1.0 / M], [0.0], [1.0 / (M * L)]])  # 注意定义 theta 顺时针偏角时推力力矩方向一致!
C_d = np.array([[1.0, 0.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]])  # 仅测量含噪 [小车位移 p, 摆角 theta]

# 精确矩阵指数零阶保持 (ZOH) 离散化: expm([[A, B], [0, 0]] * dt)
M_aug = linalg.expm(np.block([[A_c, B_c], [np.zeros((1, 5))]]) * dt)
A_d, B_d = M_aug[:4, :4], M_aug[:4, 4:5]

# 2. 按 Bryson 法则整定离散 LQR 权重 (Q, R) 与离散稳态卡尔曼滤波器增益 L_kf (求解对偶 DARE!)
Q_lqr = np.diag([15.0, 2.0, 120.0, 12.0])
R_lqr = np.array([[0.2]])
P_lqr = linalg.solve_discrete_are(A_d, B_d, Q_lqr, R_lqr)
K_lqr = linalg.solve(R_lqr + B_d.T @ P_lqr @ B_d, B_d.T @ P_lqr @ A_d)

W_proc = np.diag([1e-5, 2e-3, 1e-5, 5e-3])
V_meas = np.diag([0.015**2, np.deg2rad(1.2) ** 2])  # 编码器噪声 1.5 cm, 倾角仪噪声 1.2 deg
P_kf = linalg.solve_discrete_are(A_d.T, C_d.T, W_proc, V_meas)
L_kf = P_kf @ C_d.T @ linalg.inv(C_d @ P_kf @ C_d.T + V_meas)

# 3. 完整非线性小车倒立摆动力学 (无小角度近似!) + 100 Hz 离散 LQG + +-25N 推力硬限幅闭环测试
def nonlinear_cartpole_ode(_t: float, x: np.ndarray, u_force: float) -> list[float]:
    _, v, th, om = x
    s, c = np.sin(th), np.cos(th)
    denom = M + m * (s**2)
    p_ddot = (u_force - b_fric * v - m * L * (om**2) * s + m * g * s * c) / denom
    th_ddot = ((M + m) * g * s + c * (u_force - b_fric * v - m * L * (om**2) * s)) / (L * denom)
    return [v, p_ddot, om, th_ddot]

x_true = np.array([-0.35, 0.0, np.deg2rad(20.0), 0.0])  # 初始偏置 -0.35 m 且大幅倾斜 +20 度!
x_hat = np.array([-0.35, 0.0, np.deg2rad(20.0), 0.0])
max_u = 0.0

for step in range(int(T_sim / dt)):
    # 传感器含噪采样 + 卡尔曼修正步 + 限幅 LQR 控制律 u = -K @ x_hat
    y_noisy = C_d @ x_true + rng.multivariate_normal([0.0, 0.0], V_meas)
    if step > 0:
        x_hat = x_pred + L_kf @ (y_noisy - C_d @ x_pred)
    u_cmd = float(np.clip(-(K_lqr @ x_hat)[0], -25.0, 25.0))
    max_u = max(max_u, abs(u_cmd))
    # 推进真实连续非线性物理世界 dt 秒 + 卡尔曼预测步 (喂入饱和后的真实执行力 u_cmd!)
    sol = integrate.solve_ivp(nonlinear_cartpole_ode, (0.0, dt), x_true, args=(u_cmd,), rtol=1e-7, atol=1e-9)
    x_true = sol.y[:, -1]
    x_pred = A_d @ x_hat + B_d[:, 0] * u_cmd

print(f"LQR 离散反馈增益 K: {np.round(K_lqr[0], 2)}")
print(f"3.5s 非线性闭环终态 -> 峰值推力: {max_u:.1f} N (限幅 25N) | 残余车位: {x_true[0]*100:.2f} cm | 残余摆角: {np.rad2deg(x_true[2]):.2f}°")
```

!!! tip "抗执行器饱和观测器秘诀：给卡尔曼预测步喂饱和后的真实力 `u_cmd`，而非未限幅期望力！"
    注意看上方脚本最后一行 `x_pred = A_d @ x_hat + B_d[:, 0] * u_cmd`：在真实硬件上，如果推力被驱动器硬限幅在 $\pm 25\text{ N}$，你喂给状态观测器预测步 $\hat{\mathbf{x}}_{k+1|k} = \mathbf{A}_d \hat{\mathbf{x}}_k + \mathbf{B}_d u_k$ 的输入**必须是限幅后的真实输出 `u_cmd`**（或电枢电流实测值），绝不能喂未裁剪的 `-K @ x_hat`！否则观测器会误以为小车受到了 $60\text{ N}$ 大推力，导致速度估计瞬间跑飞失稳。

## 五周紧凑刷课与进阶衔接路线

1. **第 1–2 周（状态空间线性化、矩阵指数与 Gramian 几何）**：刷完 Steve Brunton *Control Bootcamp* 第 1–14 集，自己动手用拉格朗日方程或牛顿-欧拉法推一遍上方倒立摆小车的非线性耦合分母 $M + m\sin^2\theta$，并用 `scipy.linalg.solve_continuous_lyapunov` 计算能控与能观 Gramian 矩阵的特征椭球。若想进一步深挖矩阵指数模态几何与最小能量控制，强烈建议紧接着修读下一课 [Stanford EE 263 线性动力系统](stanford-ee263-lds.md)。
2. **第 3–4 周（LQR 代数 Riccati 方程与卡尔曼滤波分离原理）**：刷完第 15–27 集，重点体会 Bryson 经验选权规则（$Q_{ii} = 1 / x_{i,\max}^2, R_{jj} = 1 / u_{j,\max}^2$）如何把抽象的矩阵调参转化为清晰的物理最大允许偏差预算，并与信号处理章的 [MIT 6.011 统计卡尔曼推断](../signals-dsp/mit-6011-stat-dsp.md) 互相对照。
3. **第 5 周（LQG 鲁棒性退化、$\mathcal{H}_2 / \mathcal{H}_\infty$ 概览与非线性摆起悬念）**：刷完第 28–33 集。做完上方 $20^\circ$ 稳摆实验后，试着把初始摆角改成 $180^\circ$ 自然下垂——你会发现平衡点局部 LQR 完全无能为力！这恰恰为你接下来进军 [CMU 16-745 数值轨迹优化与在线 MPC](cmu-16745-optimal-control.md) 以及 [MIT 6.832 欠驱动机器人甩起控制](mit-6832-underactuated.md) 埋下了最自然的伏笔。

## 精选教材与公开资源链接

- **Steve Brunton 官方 33 讲完整视频列表**：[UW Control Bootcamp — Steve Brunton (YouTube Playlist)](https://www.youtube.com/playlist?list=PLMrJAkhIeNNR20Mz-VpzgfQs5zrYi085m)
- **配套开源教科书与拓展著作**：
    - Karl J. Åström & Richard M. Murray, [*Feedback Systems* (Chapters 6–8: State Feedback & Output Feedback — 官网免费阅读)](https://fbsbook.org/)
    - Steven L. Brunton & J. Nathan Kutz, [*Data-Driven Science and Engineering: Machine Learning, Dynamical Systems, and Control* (2nd Edition, Cambridge University Press — 作者官网免费 PDF 与 Python 代码)](https://databookuw.com/)——Brunton 教授将本课状态空间控制进一步延伸至系统辨识（ERA / OKID / DMD / SINDy）的现代专著。
- **鲁棒控制必读经典一页纸短文**：John C. Doyle, *"Guaranteed Margins for LQG Regulators,"* IEEE Transactions on Automatic Control, 23(4):756–757, 1978.
