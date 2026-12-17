# MIT 2.152 & Slotine：应用非线性控制、李雅普诺夫与滑模/自适应控制

> - **开课院校 / 授课教师**：MIT（Jean-Jacques E. Slotine，Nonlinear Systems Laboratory 主任）
> - **先修要求**：常微分方程（[MIT 18.03](../math-physics/mit-1803.md)）、经典频域反馈（[Brian Douglas & MIT 6.302](douglas-mit-6302.md)）、现代状态空间（[Steve Brunton Control Bootcamp](brunton-control-bootcamp.md)）
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy.integrate`, `Matplotlib`), Jupyter Notebook
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：65–85 小时（Slotine 公开 MIT 课堂录像 +《Applied Nonlinear Control》核心 8 章精读 + 4 个相图极限环、无抖振滑模与李雅普诺夫自适应机械臂仿真项目）

## 课程定位：当物理模型存在未知的 40% 负载突变与强非线性摩擦时，如何给出严格的闭环稳定保证？

在前几门课里，无论是 [Steve Brunton](brunton-control-bootcamp.md) 的 LQR 还是 [CMU 16-745](cmu-16745-optimal-control.md) 的轨迹优化，很大程度上都依赖一套写得相当准确的标称动力学模型 $\dot{\mathbf{x}} = \mathbf{f}(\mathbf{x}, \mathbf{u})$。但在真实的工业与特种装备现场——**机械臂末端突然抓起一件未知重量的 15 kg 铸件、水下自主潜器（ROV）遭遇平方律流体涡旋阻力 $c|\dot{x}|\dot{x}$、永磁同步电机绕组温升引起电感电阻漂移与死区库仑干摩擦**——不仅系统本质高度非线性（叠加原理彻底失效，甚至能自发产生与初值无关的**极限环振荡 Limit Cycles**），而且控制器事先根本不知道精确的质量、转动惯量和摩擦系数！

MIT 机械与脑科学双聘教授 **Jean-Jacques Slotine** 与 Weiping Li 合著的《Applied Nonlinear Control》及其 MIT 公开课堂录像（对应 MIT 研究生非线性控制核心课 **2.152**），是全球机器人学与机电控制工程师阅读最广、工程实用性最强的非线性控制经典。相比充满抽象流形微分几何符号的纯理论专著，Slotine 全程围绕物理能量与硬件带宽约束，把现代非线性鲁棒与自适应控制的三大看家利器讲得异常透彻：

1. **李雅普诺夫直接法（Lyapunov's Direct Method）与 LaSalle 不变集原理 / Barbalat 引理**：不求解非线性微分方程，直接通过构造类能量正定函数 $V(\mathbf{x}) > 0$ 并证明能量耗散率 $\dot{V}(\mathbf{x}) \le 0$，一锤定音判定全局渐近稳定性！
2. **精确反馈线性化的致命隐患 vs. 边界层无抖振滑模鲁棒控制（Sliding Mode Control, SMC）**：把 $n$ 阶高维轨迹跟踪压缩为一阶稳定滑模误差面 $s = \left(\frac{d}{dt} + \lambda\right)^{n-1}\tilde{x} = 0$，并用连续饱和边界层 $\operatorname{sat}(s / \Phi)$ 彻底消除高频开关打坏执行器齿轮的“抖振（Chattering）”。
3. **基于李雅普诺夫综合的在线自适应控制（Adaptive Control）**：在运行过程中实时在线辨识未知的负载质量与摩擦参数 $\dot{\hat{\mathbf{a}}} = -\mathbf{\Gamma}\mathbf{Y}^T s$，从数学上严格保证跟踪误差收敛归零（这就是著名的 **Slotine-Li 机械臂自适应控制器**的诞生地！）。

## 应用非线性控制四大核心技术支柱

| 专题板块 | 核心定理与控制律结构 | 解决的真实工程难题 |
| :--- | :--- | :--- |
| **相平面几何与极限环** | 鞍点/焦点/中心奇点分类、**Van der Pol 振子** $\ddot{x} - \mu(1-x^2)\dot{x} + x = 0$、Bendixson-Poincaré 极限环判据与描述函数法 | 解释继电器死区、齿隙（Backlash）与干摩擦黏滑（Stick-Slip）引发的持续自激振荡幅度与频率 |
| **李雅普诺夫稳定性与 LaSalle / Barbalat** | 自治系统 $\dot{V}(\mathbf{x}) \le 0 \Rightarrow$ **LaSalle 最大不变集原理**；非自治时变轨迹跟踪 $\ddot{V}$ 有界 $\Rightarrow$ **Barbalat 引理**证渐近收敛 | 无需凑出严格的负定 $\dot{V} < 0$，仅凭物理阻尼半负定功率耗散即可严格证明带重力补偿 PD 控制全局渐近稳定 |
| **反馈线性化 vs. 滑模鲁棒控制（SMC）** | 相对阶（Relative Degree）与**内部零动态（Zero Dynamics）**稳定性；滑模面 $s = \dot{\tilde{x}} + \lambda\tilde{x}$，等效控制 + 边界层切换项 $-K(\mathbf{x})\operatorname{sat}(s/\Phi)$ | 在高达 $\pm 50\%$ 有界模型不确定性与强外部阵风扰动下，定量锁定稳态跟踪误差上界 $|\tilde{x}| \le \Phi / \lambda$ |
| **李雅普诺夫在线自适应控制** | 动力学线性参数化 $\mathbf{M}\ddot{\mathbf{q}} + \mathbf{C}\dot{\mathbf{q}} + \mathbf{g} = \mathbf{Y}(\mathbf{q},\dot{\mathbf{q}},\dot{\mathbf{q}}_r,\ddot{\mathbf{q}}_r)\mathbf{a}$，增广能量 $V = \frac{1}{2}s^T M s + \frac{1}{2}\tilde{\mathbf{a}}^T\mathbf{\Gamma}^{-1}\tilde{\mathbf{a}}$ 导出自适应律 | 机械臂抓取未知重物、飞行器载荷投放后无需离线重新标定，几百毫秒内自动补偿未知惯量与阻力 |

## 非线性控制器上机三大实战避坑指南

!!! warning "非线性控制走出论文公式、烧毁真实电机的三大重灾区"
    1. **裸用不连续符号函数 $-K \operatorname{sgn}(s)$ 实现教科书滑模控制（引发毁灭性抖振 Chattering！）**：纸面证明里 $\operatorname{sgn}(s)$ 能在有限时间内把状态死死钉在 $s = 0$ 上；但在真实带微秒采样延迟与寄生电感/轴系弹性的硬件上，符号函数会在零点两侧以极高频率在 $+U_{\max}$ 和 $-U_{\max}$ 之间疯狂正负满幅砸开关——电机发出刺耳啸叫、IGBT 开关损耗暴增烧管、还会直接把机械结构的高频未建模弹性模态激振起来！**上机滑模必须按照 Slotine 第 7 章引入厚度为 $\Phi$ 的平滑边界层（用饱和函数 $\operatorname{sat}(s/\Phi)$ 或 $\tanh(s/\Phi)$ 替代 $\operatorname{sgn}(s)$），使有效带宽 $\lambda$ 严格低于硬件最低未建模结构谐振频率！**
    2. **在非最小相位（不稳定零动态）对象上强行套用精确输入-输出反馈线性化**：如果一个非线性系统的相对阶 $r$ 小于状态维数 $n$，强行用逆代数令输出 $y^{(r)} = v$ 会把剩余 $n - r$ 个内部状态隐藏起来（变成外部看不见的**零动态 Zero Dynamics**）。若零动态本身不稳定（如飞机升降舵直接控制高度时的俯仰内部模态、或小车倒立摆直接反馈线性化小车位置），表面上输出 $y(t)$ 完美贴着参考线走，内部状态和电机扭矩却在几秒内指数爆炸！
    3. **在存在有界测量噪声且激励不足（缺乏持续激励 Persistent Excitation）时跑无泄漏纯积分自适应律 $\dot{\hat{\mathbf{a}}} = -\mathbf{\Gamma}\mathbf{Y}^T s$**：当轨迹静止停在定点但传感器存在微小零偏噪声时，参数估计值 $\hat{\mathbf{a}}(t)$ 可能沿着回归矩阵 $\mathbf{Y}$ 的零空间缓慢无界漂移（**Parameter Drift**），最终炸掉增益！工业级自适应控制务必加上**死区（Dead-Zone）**、**参数投影限幅（Projection Operator）**或 $\sigma$-修正泄漏阻尼项（$-\sigma\mathbf{\Gamma}\hat{\mathbf{a}}$）。

## Python 实战：存在 2.5 倍未知负载突变与平方律流体阻力下，普通计算力矩 vs. 无抖振滑模（SMC） vs. Slotine 自适应控制正面对决

下面的自包含 Python 脚本模拟了一条单自由度水下重型摆臂 $\text{J}\ddot{q} + c|\dot{q}|\dot{q} + mgl\sin q = u$ 跟踪快速正弦轨迹 $q_d(t) = \sin(2t)$ 的苛刻工况：**控制器名义模型以为转动惯量 $J_0 = 1.0$，而真实物理臂抓上重物后真实惯量高达 $J_{\text{true}} = 2.5$（$+150\%$ 巨大未知失配！），同时叠加未建模平方律流体阻力与正弦洋流阵风扰动**。脚本同时对比三种控制器的跟踪 RMSE 与控制力矩平滑度（无高频抖振！）：

```python
import numpy as np

dt, T_end = 0.001, 6.0
t_vec = np.arange(0.0, T_end, dt)

# 真实未知物理参数 (控制器事先完全不知道! 名义模型仅知道 J_nom=1.0, c_nom=0.2, G_nom=4.0)
J_true, c_true, G_true = 2.5, 1.4, 9.5
J_nom, c_nom, G_nom = 1.0, 0.2, 4.0

# 参考轨迹 q_d(t) = sin(2t) 及其解析一阶/二阶导数
qd = np.sin(2.0 * t_vec)
qd_dot = 2.0 * np.cos(2.0 * t_vec)
qd_ddot = -4.0 * np.sin(2.0 * t_vec)

def run_trial(mode: str) -> tuple[float, float]:
    q, q_dot = 0.4, 0.0  # 含 +0.4 rad 初始位置偏差
    lam, kd_s, phi = 6.0, 10.0, 0.08
    # Slotine 自适应控制在线估计参数向量 a_hat = [J_hat, c_hat, G_hat]^T, 初值设为严重偏小的名义值
    a_hat = np.array([J_nom, c_nom, G_nom], dtype=np.float64)
    Gamma = np.diag([4.5, 3.0, 12.0])

    errs, du_list = [], []
    u_prev = 0.0
    for k, t in enumerate(t_vec):
        q_tilde = q - qd[k]
        qd_tilde = q_dot - qd_dot[k]
        s = qd_tilde + lam * q_tilde          # Slotine 一阶复合滑模误差变量 s
        qr_dot = qd_dot[k] - lam * q_tilde    # 参考速度 qr_dot (使 q_dot - qr_dot == s)
        qr_ddot = qd_ddot[k] - lam * qd_tilde

        if mode == "Nominal_PD_CTC":
            # 1. 依赖错误名义模型的普通反馈线性化计算力矩控制
            u = J_nom * (qd_ddot[k] - 12.0 * qd_tilde - 36.0 * q_tilde) + c_nom * abs(q_dot) * q_dot + G_nom * np.sin(q)
        elif mode == "Boundary_SMC":
            # 2. 边界层无抖振滑模控制: 名义等效控制 + 覆盖最大不确定度上界的平滑饱和鲁棒项 -K_rob * clip(s/phi, -1, 1)
            u_eq = J_nom * qr_ddot + c_nom * abs(q_dot) * q_dot + G_nom * np.sin(q)
            k_rob = 1.6 * abs(qr_ddot) + 1.5 * (q_dot**2) + 6.5 * abs(np.sin(q)) + 2.5
            u = u_eq - kd_s * s - k_rob * float(np.clip(s / phi, -1.0, 1.0))
        else:
            # 3. Slotine-Li 李雅普诺夫自适应控制 + 边界死区防漂移: u = Y @ a_hat - K_d * s
            Y = np.array([qr_ddot, abs(q_dot) * qr_dot, np.sin(q)])
            if abs(s) > 1e-3:
                a_hat += (-Gamma @ Y * s) * dt
            u = float(Y @ a_hat) - 14.0 * s

        # 推进含 +150% 惯量失配 + 强流体阻力 + 外部交变洋流扰动 d(t)=1.2*cos(5t) 的真实非线性动力学
        disturb = 1.2 * np.cos(5.0 * t)
        q_ddot = (u + disturb - c_true * abs(q_dot) * q_dot - G_true * np.sin(q)) / J_true
        q_dot += q_ddot * dt
        q += q_dot * dt
        errs.append(q_tilde)
        if k > 0:
            du_list.append(abs(u - u_prev) / dt)  # 监测力矩变化率 |du/dt| 检验是否无高频抖振!
        u_prev = u

    steady_rmse = float(np.sqrt(np.mean(np.square(errs[int(2.0 / dt) :]))))
    mean_slew = float(np.mean(du_list[int(2.0 / dt) :]))
    return steady_rmse, mean_slew

for label, key in [
    ("普通名义模型计算力矩 (失配大误差)", "Nominal_PD_CTC"),
    ("边界层无抖振滑模控制 (SMC)", "Boundary_SMC"),
    ("Slotine 李雅普诺夫在线自适应控制", "Slotine_Adaptive"),
]:
    rmse, slew = run_trial(key)
    print(f"[{label:30s}] 稳态轨迹跟踪 RMSE: {rmse*1000:6.2f} mrad | 平均力矩平滑变化率 |du/dt|: {slew:6.1f} N·m/s")
```

## 七周系统自学路线规划

1. **第 1–2 周（非线性相平面、极限环与李雅普诺夫直接法）**：观看 Slotine 教授 MIT 非线性控制公开录像第 1–6 讲，精读《Applied Nonlinear Control》第 2、3、4 章。亲手在 Python 中画出 Van der Pol 振子与带死区继电反馈系统的二维相轨迹流场（`matplotlib.pyplot.streamplot`），并用 LaSalle 不变集原理严格证明带非线性重力补偿的机械臂关节 PD 控制为何无需积分项也能全局渐近归零。
2. **第 3–5 周（反馈线性化边界与边界层滑模控制 SMC）**：观看第 7–13 讲并精读教材第 6、7 章。重点推导滑模边界层厚度 $\Phi$ 的时变动态方程（为什么在轨迹高速变化段自动加宽边界层、低速段收窄边界层能把硬件有限带宽发挥到极致！）。
3. **第 6–7 周（李雅普诺夫自适应控制与收缩理论 Contraction Theory 拓展）**：精读教材第 8、9 章（单输入与多关节机械臂 **Slotine-Li 自适应控制**），并在最后欣赏 Slotine 教授在录像后半段讲授的**非线性收缩理论（Contraction Analysis）**——它摆脱了寻找特定平衡点李雅普诺夫函数的痛点，直接用黎曼度量分析任意两条相邻轨迹以指数速率彼此靠拢遗忘初值的优美几何性质。学完本课后，你便拥有了衔接下一章 [四旋翼 $SO(3)$ 几何飞控与永磁同步电机无感 FOC](../robotics-perception/index.md) 的全部非线性理论功底。

## 精选教材与公开资源链接

- **Jean-Jacques Slotine 教授 MIT 非线性控制完整课堂录像**：[MIT Nonlinear Control Lectures — Prof. Jean-Jacques Slotine (YouTube 21-Lecture Playlist)](https://www.youtube.com/playlist?list=PL6AD832BD22833D07)
- **MIT OpenCourseWare 课程归档**：[MIT OCW 2.152 Nonlinear Control System Design](https://ocw.mit.edu/courses/2-152-nonlinear-control-system-design-spring-2003/)（含课程大纲、讲义提纲与非线性机械系统综合设计题）
- **核心权威教科书与拓展参考**：
    - **工程可读性首选教材**：Jean-Jacques E. Slotine & Weiping Li, *Applied Nonlinear Control* (Prentice Hall, 1991)——全书物理洞察力极深，从不为了炫技堆砌数学符号，每一章都紧扣硬件带宽与建模不确定性。
    - **严格数学定理证明对照手册**：Hassan K. Khalil, *Nonlinear Systems* (3rd Edition, Prentice Hall)——如果你在撰写控制理论科研论文时需要查阅输入-状态稳定（ISS）、奇异摄动双时间尺度分析（Singular Perturbations）或逆李雅普诺夫定理的完整严格证明，用 Khalil 与 Slotine 互相对照非常扎实。
