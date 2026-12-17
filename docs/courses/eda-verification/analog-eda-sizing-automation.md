# 模拟与混合信号电路自动化综合：从凸几何规划到多保真度贝叶斯寻优（Analog Circuit Sizing Automation）

> - **核心学术脉络与开源参考**：Stanford Stephen Boyd & Mark Horowitz 团队（*Optimizing CMOS Op-Amp Design via Geometric Programming*） + 现代 SPICE-in-the-Loop 多保真度贝叶斯定参研究栈（开源参考框架 [`appleweiping/SPECTRA`](https://github.com/appleweiping/SPECTRA)）
> - **先修要求**：扎实掌握《模拟集成电路核心》中的两级/折叠共源共栅运放极零点分析、**`Stanford EE 214B`（$g_m/I_D$ 设计方法学）**，以及 **`Stanford EE 364A`（凸优化与高斯过程基础）**
> - **实验与仿真工具栈**：`Python 3`、`CVXPY` (`gp=True` 几何规划求解器)、`ngspice 42`（批处理 `-b` 网表仿真）、`SkyWater SKY130` 开源 PDK、`PyTorch` / `BoTorch`（约束多目标/多保真度高斯过程代理模型）
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：70–95 小时（Boyd 几何规划经典论文复现 25 小时 + $g_m/I_D$ 物理空间构建与 `ngspice` 自动化接口 25 小时 + 多保真度 PVT 约束贝叶斯寻优实验 30 小时）

## 专题定位：为什么数字芯片早已全自动综合出千万门，模拟电路却还在人工拧管子宽长比？

在数字 IC 世界里，早已没有人手工调整每一颗与非门里 NMOS 和 PMOS 的沟道宽度 $W$ 和长度 $L$；然而走进模拟与混合信号设计团队，资深工程师依然要花费数周时间坐在仿真器前，对着直流增益 $A_0$、单位增益带宽（GBW）、相位裕度（Phase Margin, PM）、输入等效热噪声/闪烁噪声、电源抑制比（PSRR）、压摆率（Slew Rate）以及 45 个 **PVT（工艺-电压-温度）极端角**反复试凑几十个晶体管尺寸与偏置电流。

原因在于模拟电路的性能指标高度耦合且强非线性：加大尾电流能推高带宽与压摆率，却会恶化过驱动电压 $V_{\text{ov}}$、压缩输出摆幅并拉低小信号增益；调大密勒补偿电容 $C_c$ 能稳住相位裕度，却直接砍半转换速率。更棘手的是，深亚微米器件在弱反型/中反型区的真实物理特性由包含数百个经验参数的 **BSIM4 / PSP 紧致模型**刻画，根本没有简单的手算闭式解。

本专题串联起过去二十余年 **Analog EDA（模拟电路自动化定参 Sizing Automation）** 最核心的两代技术跃迁——从斯坦福 **Stephen Boyd** 与 **Mark Horowitz** 开创的**解析凸几何规划（Geometric Programming, GP）**，一路演进到融合 **$g_m/I_D$ 器件物理先验**与 **`ngspice` 真实仿真器闭环的多保真度约束贝叶斯优化（Multi-Fidelity Constrained Bayesian Optimization）**，带你掌握当前工业界与顶会（DAC / ICCAD / TCAD）最前沿的开源模拟自动化研究范式。

---

## 三代技术演进脉络：从白盒凸松弛到灰盒多保真度代理寻优

### 1. 第一代里程碑：正项式几何规划（Posynomial Geometric Programming）

1998–2001 年，Stephen Boyd、Maria Hershenson 与 Mark Horowitz 发表了轰动电路与优化界的经典论文 *GPCAD: Optimizing CMOS Op-Amp Design via Geometric Programming*。他们敏锐地发现：在长沟道平方律或分段幂律拟合下，运放的晶体管面积、静态功耗、跨导倒数、主次极点频率比、过驱动电压裕度以及输入热噪声，几乎全部可以写成设计变量 $\mathbf{x} = (W_1, \dots, W_n, L_1, \dots, L_n, I_{\text{bias}}, C_c) > 0$ 的**单项式（Monomial）**或**正项式（Posynomial，正系数单项式之和）**：
$$f(\mathbf{x}) = \sum_{k=1}^K c_k \prod_{i=1}^m x_i^{a_{ik}}, \quad c_k > 0, \; a_{ik} \in \mathbb{R}$$

虽然正项式约束 $f(\mathbf{x}) \le 1$ 在原始 $(W, L)$ 坐标系下高度非凸，但只需做一次精妙的**对数变量代换 $y_i = \ln x_i$ 并对函数取对数**，所有单项式等式瞬间变成仿射线性等式，所有正项式不等式全部化为严格凸的 Log-Sum-Exp 函数：
$$\tilde{f}(\mathbf{y}) = \ln \sum_{k=1}^K \exp\Big(\ln c_k + \mathbf{a}_k^\top \mathbf{y}\Big) \le 0$$

- **工程威力与时代局限**：内点法可以在 **几十毫秒内求得数学保证的全局最优解**（如果无解，还能严格证明该拓扑在给定功耗下物理上绝对达不到目标带宽！），迅速勾勒出功耗-带宽帕累托前沿（Pareto Front）。但它的软肋同样致命：**解析方程误差（Model-to-Silicon Gap）**——在 130 nm 以下工艺特别是低电压中/弱反型区，无论怎样拟合正项式，一旦把 GP 求出的 $(W, L)$ 代回真实 `ngspice` / `Spectre` BSIM4 网表，增益与相位裕度往往会出现 20%–50% 的偏移甚至工作区脱饱。

### 2. 物理空间降维：用 $(g_m/I_D, L, I_D)$ 取代盲目的原始 $(W, L)$ 搜索

很多纯机器学习背景的研究者做 AI4EDA 时最常犯的错误，是直接把几十个管子的原始物理几何尺寸 $(W_i \in [0.5\,\mu\text{m}, 200\,\mu\text{m}], L_i, V_{\text{bias}})$ 丢进强化学习或遗传算法做黑盒暴力采样。结果前 90% 的 SPICE 仿真预算全部浪费在了差分对进入线性区或电流镜截止的垃圾废点上！

真正的软硬融合正道，是将你在 **`Stanford EE 214B`** 学到的 **$g_m/I_D$ 反型系数空间**直接作为优化器的原生坐标系：

- 以每个独立支路的电流分配比例、沟道长度 $L_i$ 以及核心管跨导效率 $(g_m/I_D)_i \in [5, 22]\,\text{V}^{-1}$（从强反型高速度平滑过渡到弱反型高效率）为决策变量；
- 利用离线预表征的真实工艺器件查表（LUT）或自洽偏置子电路直接反演出保证直流工作点天然落在饱和区的管宽 $W_i = \frac{I_{D,i}}{J_D\big((g_m/I_D)_i, L_i\big)}$。这一步**直接把搜索空间的合法工作率从不足 10% 拉升到 85% 以上**！

### 3. 现代工业与科研前沿：SPICE-in-the-Loop 多保真度约束贝叶斯优化与 `SPECTRA`

为了让最终解 100% 通过真实晶圆厂 PDK 签核，现代自动定参系统把 `ngspice` 直接嵌入优化闭环（Simulation-in-the-Loop），但必须攻克**高维样本效率**与**多角 PVT 仿真耗时爆炸**两大难题：

- **约束高斯过程代理模型（Constrained Gaussian Process BO）**：对目标函数（如最小化静态电流 $I_{\text{total}}$ 或综合 FoM）以及每一项硬约束（$\text{DC Gain} \ge 70\,\text{dB}$、$\text{GBW} \ge 50\,\text{MHz}$、$\text{PM} \ge 60^\circ$、所有管子饱和裕度 $V_{DS} - V_{DS,\text{sat}} \ge 80\,\text{mV}$）分别拟合独立高斯过程后验分布 $\mathcal{N}(\mu(\mathbf{x}), \sigma^2(\mathbf{x}))$，通过**约束期望改进（cEI / LogCEI）**或**约束多目标超体积期望改进（qNEHVI）**精准平衡对未知高潜力区域的探索与局部精细收敛。
- **多保真度级联评估（Multi-Fidelity Cost-Aware Evaluation）**：跑一次标称角（`TT, 1.8V, 27°C`）的 `.op` + `.ac` 小信号分析仅需 0.05 秒（低保真度 $s=0$）；而跑全套 **45 个极端 PVT 工艺角 + 大信号瞬态阶跃建立时间 + 蒙特卡洛失配扫描**则要耗时数秒乃至数十秒（高保真度 $s=1$）。通过多保真度核函数（Multi-Fidelity GP）建模高低保真度间的系统残差偏移，用海量廉价标称仿真筛除劣质区域，仅在最有希望满足全约束的候选点上触发昂贵的多角 PVT 签核！
- **开源科研参考实现**：想深入研读一套结合真实开源工艺与现代代理寻优的模拟电路定参研究代码库，可直接参考开源项目 **[`appleweiping/SPECTRA`](https://github.com/appleweiping/SPECTRA)**，观摩如何将电路拓扑参数化网表生成、批量并行 SPICE 指标提取与样本高效寻优算法模块化耦合在一起。

---

## 动手迷你实验：25 行 `CVXPY` 几何规划毫秒级求解两级 CMOS 运放全局帕累托最优

安装 `pip install cvxpy`，运行下方开启 `gp=True` 的凸几何规划脚本，体验 Boyd 经典论文如何在 **30 毫秒**内为给定负载电容 $C_L = 2\,\text{pF}$、目标带宽 $\ge 80\,\text{MHz}$、增益 $\ge 66\,\text{dB}$ 的两级运放同时锁定最优管宽、偏置电流与密勒补偿电容：

```python
#!/usr/bin/env python3
"""Convex Geometric Programming (GP) CMOS Two-Stage Op-Amp Sizing via CVXPY."""
import cvxpy as cp
import numpy as np

# Decision variables (strictly positive GP variables):
# W1: input diff-pair width (m), W6: 2nd-stage driver width (m),
# I1: 1st-stage tail current (A), I2: 2nd-stage branch current (A), Cc: Miller cap (F)
W1 = cp.Variable(pos=True, name="W1")
W6 = cp.Variable(pos=True, name="W6")
I1 = cp.Variable(pos=True, name="I1")
I2 = cp.Variable(pos=True, name="I2")
Cc = cp.Variable(pos=True, name="Cc")

# Technology constants (180nm-class analytical long-channel anchor parameters)
L = 0.5e-6
KP_N, KP_P = 180e-6, 45e-6          # u_n*Cox, u_p*Cox (A/V^2)
LAMBDA_Sum = 0.12                   # (lambda_n + lambda_p) channel-length mod (1/V)
VDD, CL = 1.8, 2.0e-12              # 1.8V supply, 2 pF load capacitance

# Monomial device physics expressions
gm1 = cp.sqrt(KP_N * (W1 / L) * I1)         # Diff-pair transconductance (Id = I1/2)
gm6 = cp.sqrt(2.0 * KP_P * (W6 / L) * I2)   # 2nd-stage PMOS driver gm
vov1 = cp.sqrt(I1 / (KP_N * (W1 / L)))      # Overdrive voltage V_GS - V_TH
vov6 = cp.sqrt(2.0 * I2 / (KP_P * (W6 / L)))
a_v1 = gm1 / (0.5 * I1 * LAMBDA_Sum)        # Stage-1 DC voltage gain
a_v2 = gm6 / (I2 * LAMBDA_Sum)              # Stage-2 DC voltage gain
gbw_rad = gm1 / Cc                          # Unity-gain bandwidth (rad/s)
p2_rad  = gm6 / (CL + Cc)                   # Non-dominant output pole (rad/s)
slew_rate = I1 / Cc                         # Slew rate (V/s)

constraints = [
    W1 >= 2e-6, W1 <= 300e-6, W6 >= 4e-6, W6 <= 600e-6,
    Cc >= 0.4e-12, Cc <= 8e-12,
    vov1 >= 0.10, vov1 <= 0.30,             # Keep transistors out of deep triode/crush
    vov6 >= 0.12, vov6 <= 0.35,
    a_v1 * a_v2 >= 2000.0,                  # Open-loop DC Gain >= 66 dB
    gbw_rad >= 2.0 * np.pi * 80e6,          # GBW >= 80 MHz
    p2_rad >= 2.6 * gbw_rad,                # Phase Margin >= ~63 deg (RHP zero nulled)
    slew_rate >= 80e6,                      # Slew Rate >= 80 V/us
]

# Objective: Minimize total quiescent power VDD * (I1 + I2)
prob = cp.Problem(cp.Minimize(VDD * (I1 + I2)), constraints)
prob.solve(gp=True)

print(f"GP Status : {prob.status} | Min Power: {prob.value * 1e3:.3f} mW")
print(f"W1 = {W1.value*1e6:.1f} um | W6 = {W6.value*1e6:.1f} um | Cc = {Cc.value*1e12:.2f} pF")
print(f"I1 = {I1.value*1e6:.1f} uA | I2 = {I2.value*1e6:.1f} uA | Gain = {20*np.log10((a_v1*a_v2).value):.1f} dB")
```

拿到这组毫秒级全局凸最优初值后，直接把它作为中心锚点喂给 `ngspice` + `SkyWater SKY130` 贝叶斯局部精调器，就能用不到纯黑盒搜索 1/5 的仿真次数收敛到通过全 PVT 签核的真实硅片网表！

---

## 模拟电路自动定参避坑指南

!!! warning "AI4EDA 与自动化模拟定参最容易翻车的三个物理陷阱"
    - **只看 `.ac` 小信号指标，漏检大信号阶跃瞬态震荡与压摆恢复**：小信号 `.ac` 分析只是对当前静态工作点的线性化泰勒展开！很多自动优化器搜出来的病态解在 `.ac` 报表上显示增益 85 dB、相位裕度 $65^\circ$，结果一喂入 `.tran` 单位增益大信号阶跃脉冲，要么因为零极点偶极子（Pole-Zero Doublet）出现长达微秒级的慢尾建立，要么直接在大摆幅下触发共模反馈锁死！**签核闭环必须同时包含 `.op` 饱和裕度、`.ac` 频域指标与 `.tran` 满摆幅阶跃建立时间。**
    - **只在标称角（TT $27^\circ\text{C}$）寻优导致的“悬崖边缘解”**：不受多工艺角约束的优化算法天生会把晶体管推到刚好贴着 $V_{DS} = V_{DS,\text{sat}}$ 悬崖边缘的极值点以换取最高增益。温度一升到 $125^\circ\text{C}$ 或工艺漂移到 `SS` 角，$V_{TH}$ 偏移 40 mV 立刻让尾电流源进入线性区，增益暴跌 35 dB！
    - **忽视版图寄生电容（Post-Layout Parasitics）余量**：原理图（Pre-layout）刚卡在 $\text{GBW} = 50.1\,\text{MHz}$ 压线达标的参数，画完版图提取 PEX 寄生电容后带宽必定掉到 40 MHz 以下。自动化定参必须在目标约束上预留 15%–25% 的寄生过设计余量（Over-design Margin）或在关键节点挂载经验版图寄生估算电容。

---

## 公开资源与研究链接

- **Stephen Boyd 斯坦福经典论文与讲义主页（*Optimizing CMOS Op-Amp Design via Geometric Programming*）**：<https://web.stanford.edu/~boyd/papers/opamp.html>
- **`SPECTRA` 开源模拟集成电路自动化综合与寻优研究参考仓库**：<https://github.com/appleweiping/SPECTRA>
- **`CVXPY` 官方几何规划（Disciplined Geometric Programming, DGP）文档**：<https://www.cvxpy.org/tutorial/dgp/index.html>
- **`BoTorch` 基于 PyTorch 的现代约束/多目标/多保真度贝叶斯优化库**：<https://botorch.org/>
