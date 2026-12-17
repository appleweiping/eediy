# MIT 6.011：统计信号处理、维纳与卡尔曼滤波 (Signals, Systems and Inference)

> - **开课院校 / 授课教师**：MIT（Alan V. Oppenheim & George C. Verghese）
> - **先修要求**：信号与系统（[MIT RES.6-007](mit-res6007.md)）、概率论与随机变量（[MIT 6.041](../math-physics/mit-6041.md)）、线性代数（[MIT 18.06](../math-physics/mit-1806.md)）
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy.signal`, `SciPy.linalg`, `Matplotlib`), Jupyter Notebook
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：75–95 小时（MIT OCW 24 讲课堂讲义 + 配套教材精读 + 5 个随机谱估计与 Wiener/Kalman 仿真实验）

## 课程定位：从“无噪理想波形”迈向“不确定物理世界的最优统计推断”

在入门课 [MIT RES.6-007](mit-res6007.md) 和 [MIT RES.6-008](mit-res6008-ee123.md) 里，待滤除的干扰往往被理想化为“位于 $3\text{ kHz}$ 以上的高频正弦波”——设计一个陡峭的低通滤波器就能将其干净切除。但在真实传感器、通信接收机与导航控制工程中，信号和噪声往往**重叠在同一个频段内**，且两者都无法写出确定性的闭合时间函数：运放的热噪声与闪烁噪声、心电图里的肌电干扰、无线信道里的瑞利散射杂波、MEMS 陀螺仪的随机游走漂移，本质上全都是**随机过程（Stochastic Processes）**。

由 Alan V. Oppenheim 与 George C. Verghese 在 MIT 联袂打磨多年的高年级本科旗舰核心课 **MIT 6.011（Introduction to Communication, Control, and Signal Processing / Signals, Systems and Inference）**，正是把确定性 LTI 系统理论、状态空间动力学与概率统计推断熔为一炉的桥梁课程。学通这门课，你将彻底明白：

- 既然平稳随机噪声在无穷时间上能量发散、根本不存在经典的傅里叶变换，工程师口中的**功率谱密度（Power Spectral Density, PSD）**在数学与测量仪器上究竟是如何严格定义的？
- 当有用信号与干扰频谱相互交叠时，如何利用**正交性原理（Orthogonality Principle）**构造均方误差最小的因果与非因果 **维纳滤波器（Wiener Filter）**？
- 当系统处于非平稳瞬态或多变量耦合演化时，维纳滤波又是如何自然演化为现代导航、飞控与机器人 SLAM 须臾不可离的**离散时间卡尔曼滤波器（Kalman Filter）**？

## 核心知识体系与推断演进脉络

| 专题模块 | 核心数学方程与物理直觉 | 典型工程应用场景 |
| :--- | :--- | :--- |
| **宽平稳过程与功率谱密度** | 宽平稳（WSS）自相关 $R_{xx}[m] = \mathbb{E}[x[n+m]x^*[n]]$、**Wiener-Khinchin 定理** $S_{xx}(e^{j\Omega}) = \mathcal{F}\{R_{xx}[m]\} \ge 0$、LTI 功率谱传递 $S_{yy} = |H|^2 S_{xx}$ | 射频相位噪声预算、ADC 量化白噪声谱密度折算、运放输入噪声积分 |
| **非参数谱估计（Welch 法）** | 裸周期图（Periodogram）方差不一致性（$\text{Var}\{\hat{S}\} \approx S^2$ 不随点数 $N$ 衰减！）、**Welch 分段加窗重叠平均**的方差-分辨率折中 | 振动故障诊断、脑电/音频微弱窄带谱线检出、激光器线宽测量 |
| **LMMSE 与 Wiener 滤波** | 线性最小均方误差正交性 $\mathbb{E}[e \cdot \mathbf{x}^H] = \mathbf{0}$、FIR Wiener-Hopf 托普利兹方程 $\mathbf{R}_{xx}\mathbf{h} = \mathbf{r}_{dx}$、非因果 $S_{dx}/S_{xx}$ vs. **因果谱分解白化** | 自适应电话回声消除（AEC）、有噪信道线性均衡、图像运动模糊逆滤波 |
| **状态空间与卡尔曼滤波** | 状态演化 $\mathbf{x}_{k+1} = \mathbf{A}\mathbf{x}_k + \mathbf{B}\mathbf{u}_k + \mathbf{w}_k$、新息（Innovation）白化序列、**预测-修正（Predictor-Corrector）**协方差递推 | GPS/INS 组合导航、雷达机动目标航迹跟踪、[LQG 状态反馈控制](../control-systems/brunton-control-bootcamp.md) |

## 统计信号处理三大高频踩坑指南

!!! warning "随机信号分析与滤波实现中最易翻车的三个盲区"
    1. **直接对单段长噪声序列做 `abs(fft(x))**2 / N` 估计功率谱密度**：这是初学者最反直觉的统计陷阱！对于高斯白噪声，单次裸周期图（Raw Periodogram）在任意频点上的标准差**等于其均值本身（100% 相对误差）**——哪怕你把采样点数从 $10^3$ 增加到 $10^7$，谱曲线只会变得更密、却**绝不会变得更平滑**（统计不一致估计量）！工程测量必须采用 `scipy.signal.welch` 将长序列切分为 $K$ 段 50% 重叠加窗子块求平均，用约 $K$ 倍主瓣展宽换取方差下降 $K$ 倍。
    2. **把非因果维纳滤波器 $H_{\text{nc}}(e^{j\Omega}) = \frac{S_{dx}(e^{j\Omega})}{S_{xx}(e^{j\Omega})}$ 直接套用到实时控制或流式通信中**：非因果频率响应的逆变换通常是双边无限长序列，需要偷看“未来时刻”的观测样本，只能用于离线事后批处理（如录播音频降噪或整幅图像复原）。实时系统要么求解有限阶因果 FIR Wiener-Hopf 托普利兹线性方程组，要么对 $S_{xx}(z) = \sigma_v^2 M(z)M(z^{-1})$ 做**最小相位谱因子分解（Spectral Factorization）**：先用因果可逆白化滤波器 $1/M(z)$ 把观测变成白噪声新息，再提取因果投影 $[S_{dx}(z) / (\sigma_v^2 M(z^{-1}))]_+$。
    3. **卡尔曼滤波协方差更新写成朴素 $(I - K_k C)P_{k|k-1}$ 引发数值非正定崩溃**：在长时间运行的嵌入式浮点环境中，减法舍入误差可能破坏协方差矩阵的对称半正定性，导致卡尔曼增益发散。工业飞控与导航代码应优先采用对称保正定的 **Joseph 稳定格式**：$P_{k|k} = (I - K_k C) P_{k|k-1} (I - K_k C)^T + K_k R K_k^T$（或平方根 QR 分解滤波）。

## Python 实战：FIR 维纳滤波 vs. 离散卡尔曼预测-修正跟踪器

下面的独立脚本同时演示了 MIT 6.011 第 10–12 章的两大核心武器：（1）利用 `scipy.linalg.solve_toeplitz` 在 $O(M^2)$ 复杂度内精确求解因果 FIR Wiener-Hopf 滤波器压制有色宽带干扰；（2）用带 Joseph 协方差保护的离散时间二阶常速（Constant-Velocity）卡尔曼滤波器，从强测量噪声中同步恢复真实位置与未直接测量的隐状态速度：

```python
import numpy as np
from scipy import linalg, signal

rng = np.random.default_rng(2026)

# === 实验 A: 因果 16 阶 FIR Wiener-Hopf 最优线性滤波 (从一阶 AR 有色噪声中提取窄带随机信号) ===
N = 6000
# 有用信号 d[n]: 二阶谐振有色随机过程; 干扰 v[n]: 高频增强噪声
d = signal.lfilter([0.15], [1.0, -1.6, 0.85], rng.standard_normal(N))
v = signal.lfilter([0.8, -0.6], [1.0], rng.standard_normal(N))
x = d + v  # 含噪观测 x[n]

M = 16  # 因果 FIR Wiener 滤波器抽头数
# 计算观测自相关 r_xx[0..M-1] 与互相关 r_dx[0..M-1]，求解 Toeplitz 方程 R_xx @ h_opt = r_dx
lags = np.arange(M)
r_xx = np.array([np.mean(x[k:] * x[: N - k]) for k in lags])
r_dx = np.array([np.mean(d[k:] * x[: N - k]) for k in lags])
h_wiener = linalg.solve_toeplitz(r_xx, r_dx)
d_hat = signal.lfilter(h_wiener, [1.0], x)
print(f"[Wiener FIR] 原始观测 SNR: {10*np.log10(np.var(d)/np.var(v)):.2f} dB -> 滤波后输出 SNR: {10*np.log10(np.var(d[100:])/np.var(d[100:]-d_hat[100:])):.2f} dB")

# === 实验 B: 离散时间常速运动模型 Kalman Predictor-Corrector 状态估计 ===
dt, steps = 0.05, 400
A = np.array([[1.0, dt], [0.0, 1.0]])          # 状态转移 [位置; 速度]
C = np.array([[1.0, 0.0]])                     # 仅能观测含强噪声的位置
Q = np.array([[1e-4, 0.0], [0.0, 4e-2]])       # 过程加速度扰动协方差
R = np.array([[0.64]])                         # 位置传感器噪声方差 (sigma = 0.8 m)

x_true = np.zeros((steps, 2))
x_est = np.zeros((steps, 2))
state = np.array([0.0, 2.5])                   # 初始真实状态: 0 m, 2.5 m/s
x_hat = np.array([0.0, 0.0])                   # 滤波器盲初值 (速度未知设为 0)
P = np.diag([2.0, 5.0])

for k in range(steps):
    w = rng.multivariate_normal([0.0, 0.0], Q)
    state = A @ state + w
    y_meas = float((C @ state)[0] + rng.normal(0.0, np.sqrt(R[0, 0])))
    # 1. Time Update (Predict)
    x_pred = A @ x_hat
    P_pred = A @ P @ A.T + Q
    # 2. Measurement Update (Correct with Joseph stabilized covariance)
    S_inn = C @ P_pred @ C.T + R
    K_gain = (P_pred @ C.T) @ np.linalg.inv(S_inn)
    x_hat = x_pred + (K_gain[:, 0] * (y_meas - float((C @ x_pred)[0])))
    I_KC = np.eye(2) - K_gain @ C
    P = I_KC @ P_pred @ I_KC.T + K_gain @ R @ K_gain.T
    x_true[k], x_est[k] = state, x_hat

pos_rmse = np.sqrt(np.mean((x_true[50:, 0] - x_est[50:, 0]) ** 2))
vel_rmse = np.sqrt(np.mean((x_true[50:, 1] - x_est[50:, 1]) ** 2))
print(f"[Kalman Filter] 传感器原始位置噪声 σ=0.800 m -> 估计位置 RMSE: {pos_rmse:.3f} m | 隐状态速度 RMSE: {vel_rmse:.3f} m/s")
```

## 自学推进路线与跨章节衔接

1. **第 1–2 周（状态空间模态与能量/功率自相关）**：阅读 Oppenheim & Verghese 教材《Signals, Systems and Inference》第 1–6 章（或 MIT OCW 6.011 讲义前半部），重点补齐多变量状态空间可观性/可达性结构以及确定性自相关函数的谱性质。
2. **第 3–5 周（WSS 随机过程、PSD 与 LMMSE / Wiener 滤波）**：精读教材第 7–11 章。务必亲手推导一遍正交性原理 $\mathbb{E}[(d - \hat{d})\mathbf{x}^T] = \mathbf{0}$ 的希尔伯特空间几何投影图景，并在 Python 中用 `scipy.signal.welch` 改变 `nperseg` 窗长，直观观察**主瓣频率分辨率与谱曲线平滑度（估计方差）此消彼长的铁律**。
3. **第 6–8 周（因果谱分解、卡尔曼滤波与假设检验检测论）**：攻克第 11 章下半部分的因果维纳白化推导、离散卡尔曼滤波递推以及第 9/13 章的奈曼-皮尔逊（Neyman-Pearson）似然比检测与 ROC 虚警-检测概率曲线——最后这一块正是无缝迈向下一课 [FMCW 毫米波雷达 CFAR 恒虚警目标检测](fmcw-radar-array-dsp.md) 与通信章 [MIT 6.450 匹配滤波接收机](../communications-wireless/mit-602-6450.md) 的理论基石。

## 结课通关自检清单

- **谱估计分辨率与方差预算**：给定采样率 $10\text{ kHz}$ 下采集的 $N = 40{,}000$ 点平稳振动噪声数据，若要求用 50% 重叠 Hann 窗 Welch 法同时分辨间隔 $10\text{ Hz}$ 的两条共振谱线，子段长度 `nperseg` 至少应取多少点？此时大约能平均多少个子段，相比裸周期图功率谱方差降低了多少倍？
- **正交性原理几何自检**：能否用希尔伯特随机变量内积空间中的“残差向量垂直于全部已知观测张成的线性子空间”一句话直接写出 Wiener-Hopf 方程与卡尔曼新息（Innovation）序列互不相关的充要证明？
- **白化与预测-修正调参手感**：在实际调卡尔曼滤波器时，当过程噪声协方差 $\mathbf{Q}$ 远大于测量噪声 $\mathbf{R}$、或者反过来 $\mathbf{Q} \to \mathbf{0}$ 时，稳态卡尔曼增益 $\mathbf{K}$ 分别退化向什么极限，滞后延迟与平滑度会如何变化？

## 精选教材与公开资源链接

- **MIT OpenCourseWare 官方课程归档**：[MIT 6.011 Introduction to Communication, Control, and Signal Processing (Spring 2010)](https://ocw.mit.edu/courses/6-011-introduction-to-communication-control-and-signal-processing-spring-2010/)（含全套 24 讲详尽课程讲义 PDF、习题集、测验真题及 MATLAB/Python 可复现实验说明）
- **官方配套旗舰教材**：Alan V. Oppenheim & George C. Verghese, *Signals, Systems and Inference* (Pearson, 2015)——由 MIT 6.011 十年教学讲义正式凝练出版，写作严密且充满物理与几何直觉。
- **进阶估计与检测权威参考**：
    - Steven M. Kay, *Fundamentals of Statistical Signal Processing, Vol. I: Estimation Theory & Vol. II: Detection Theory* (Prentice Hall)——深入查询克拉美-罗下界（CRLB）、最大似然估计与广义似然比检验（GLRT）的工业界标准案头手册。
    - Monson H. Hayes, *Statistical Digital Signal Processing and Modeling* (Wiley)——包含极清晰的 Levinson-Durbin 递推、AR/ARMA 参数化谱估计与 LMS/RLS 自适应滤波推导。
- **科学计算库文档**：[SciPy Spectral Analysis (`scipy.signal.welch` / `csd`)](https://docs.scipy.org/doc/scipy/reference/signal.html#spectral-analysis)
