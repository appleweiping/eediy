# MIT RES.6-007 & UCB EE 120：信号与系统 (Signals and Systems)

> - **开课院校 / 授课教师**：MIT（Alan V. Oppenheim）& UC Berkeley（Babak Ayazifar / Miki Lustig）
> - **先修要求**：微积分、常微分方程（一阶/二阶线性 ODE）、复数代数与欧拉公式、基础线性代数
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy.signal`, `Matplotlib`), Jupyter Notebook
> - **课程难度**：🌟🌟🌟
> - **预计学时**：70–90 小时（26 讲视频 + 10 套习题 + 5 个 Python 仿真实验）

## 课程定位：为什么把 MIT 与 Berkeley 两门课合起来学？

在电子工程整套知识体系里，**信号与系统**是连接底层电路微积分与上层通信、控制、射频、音频/图像处理的通用母语。只要一个物理过程满足**线性时不变（LTI）**假设——无论是 RC 无源滤波网络、机械弹簧阻尼器、声学房间混响还是无线多径信道——它对复指数信号 `e^(st)` 或 `e^(jωn)` 的响应就只是乘上一个复数特征值。这一条看似简单的代数性质，直接衍生出卷积、傅里叶变换、拉普拉斯变换与 Z 变换整座大厦。

单看公开课资源，MIT 的 **RES.6-007** 保留了教材原作者 Alan V. Oppenheim 于 1987 年录制的 26 讲传世黑板录像：物理直觉极强，黑板推导行云流水，但缺少面向现代编程工具的实验闭环；而 UC Berkeley 的 **EE 120**（Babak Ayazifar 主讲）则以极其严密的数学边界训练（收敛域 ROC、因果性与稳定性判据）和配套的 Jupyter Python 实验著称。**用 Oppenheim 的录像建立几何与物理直觉，再用 UCB EE 120 的习题集与 Jupyter Notebook 动手写代码验证**，是目前自学信号与系统最高效的黄金组合。

## 核心知识图谱与工程重点

| 模块 | 核心数学工具与物理概念 | 后续工程落点 |
| :--- | :--- | :--- |
| **时域 LTI 分析** | 单位冲激响应 `h(t)` / `h[n]`、连续卷积积分与离散卷积和、因果性与 BIBO 稳定性 | 信道均衡、FIR 数字滤波器底层结构 |
| **傅里叶级数与变换** | CTFS / CTFT / DTFS / DTFT 四大形态、时频对偶性、Parseval 能量守恒、群时延 `τ_g(ω)` | 频谱分析仪读数解读、线性相位失真评估 |
| **采样与重构** | 冲激串调制、频谱周期延拓、Nyquist-Shannon 采样定理、混叠（Aliasing）与零阶保持（ZOH） | ADC 前端抗混叠滤波器设计、DAC 插值重构 |
| **Laplace 与 Z 变换** | 复频域零极点图、收敛域（ROC）与因果稳定性的充要绑定、线性反馈回路极点迁移 | 模拟运放稳定性补偿、数字 IIR 控制器极点配置 |

## 自学路线与实战避坑指南

### 1. 摆脱“死算积分”，练出零极点几何直觉
初学者最容易掉进的陷阱，是把大量时间花在分段卷积积分或繁琐的部分分式展开上。Oppenheim 在第 8–15 讲反复示范的真正内功是**向量作图法**：给定 s 平面或 z 平面上的零极点分布，直接把频率轴（虚轴 `s = jω` 或单位圆 `z = e^(jω)`）当作探针走一圈——探针靠近极点时幅频响应隆起、相位剧烈翻转；靠近零点时幅频凹陷。学完拉普拉斯变换与 Z 变换后，你应当能在 10 秒内不写一行公式，仅凭零极点图手绘出二阶谐振器或陷波器的波特图轮廓。

!!! warning "工程高频踩坑：DTFT 频率轴的周期性与混叠盲区"
    连续时间频率 `ω`（单位 `rad/s`）可以向无穷大延伸，而离散时间角频率 `Ω`（单位 `rad/sample`）天然以 `2π` 为周期，`Ω = π` 就已经对应物理采样率的一半（`f_s / 2`）。在用 `scipy.signal.freqz` 画数字滤波器频谱，或直接对传感器采样序列做 FFT 时，若物理信号在 `f_s / 2` 以上没有经过**模拟抗混叠低通滤波器**（Anti-Aliasing Filter）硬件衰减，高频开关噪声会直接折叠进基带，事后在数字域用任何多高阶的算法都无法将其剥离。

### 2. 用 15 行 Python 打通连续物理频率与离散采样序列
每学完一个章节，强烈建议立刻用 `SciPy` 搭建对照实验。例如验证零阶保持（Zero-Order Hold, ZOH）带来的 `sinc` 高频滚降与半周期附加相移——这在后续数字控制系统和高速 DAC 补偿中至关重要：

```python
import numpy as np
from scipy import signal

# 模拟二阶巴特沃斯抗混叠滤波器 (截止频率 1 kHz) 并转为 10 kHz 采样离散系统
b_analog, a_analog = signal.butter(2, 2 * np.pi * 1000, btype="low", analog=True)
sys_c = signal.lti(b_analog, a_analog)
sys_d = sys_c.to_discrete(dt=1e-4, method="zoh")

w, h_d = signal.freqz(sys_d.num, sys_d.den, worN=2048, fs=10000)
print(f"-3dB 处幅值验证 (@1kHz): {20 * np.log10(np.abs(h_d[np.argmin(np.abs(w - 1000))])):.2f} dB")
```

### 3. 分阶段刷题策略
1. **第 1–3 周（时域与傅里叶体系）**：观看 MIT RES.6-007 第 1–13 讲，阅读《Signals and Systems》第 1–5 章；重点攻克 CTFT 与 DTFT 的性质推导表，不要死记硬背系数，而是记住尺缩、时移、频移与帕塞瓦尔定理的物理量纲。
2. **第 4–5 周（采样、调制与通信雏形）**：观看第 14–19 讲，完成 UCB EE 120 关于欠采样混叠、音频重采样与正交幅度调制（QAM）频谱搬移的 Jupyter Notebook 实验。
3. **第 6–7 周（复频域与反馈）**：观看第 20–26 讲，重点厘清**同一个代数表达式搭配不同收敛域（ROC）对应截然不同的因果/反因果信号**，以及闭环传递函数 `H(s) / (1 + G(s)H(s))` 极点越过虚轴导致自激振荡的机制。

## 精选教材与开源参考资源

- **官方课程主页（MIT OCW）**：[MIT RES.6-007 Signals and Systems (Spring 2011)](https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/)（含全部 26 讲高清修复视频、讲义与完整习题解答）
- **UC Berkeley 课程与实验门户**：[UCB EE 120 Signals and Systems](https://ee120.eecs.berkeley.edu/) 及 [Berkeley EECS EE 120 Catalog Archive](https://www2.eecs.berkeley.edu/Courses/EE120/)
- **配套开源笔记与代码仓库**：
    - MIT 6.007 讲义梳理与习题代码验证：[appleweiping/mit-6007-signals](https://github.com/appleweiping/mit-6007-signals)
    - UCB EE 120 Python 实验与专题推导参考：[appleweiping/ucb-ee120-signals](https://github.com/appleweiping/ucb-ee120-signals)
- **标准教科书**：Alan V. Oppenheim, Alan S. Willsky with S. Hamid Nawab, *Signals and Systems* (2nd Edition, Prentice Hall)。建议重点选做每章末尾的 **Basic Problems with Answers** 先对齐概念，再挑 3–4 道 **Advanced Problems** 锻炼系统级建模能力。
