# MIT RES.6-007 & UCB EE 120：信号与系统 (Signals and Systems)

> - **开课院校 / 授课教师**：MIT（Alan V. Oppenheim）& UC Berkeley（Babak Ayazifar / Miki Lustig）
> - **先修要求**：微积分、常微分方程（[MIT 18.03](../math-physics/mit-1803.md)）、复数代数与欧拉公式、基础线性代数（[MIT 18.06](../math-physics/mit-1806.md)）
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy.signal`, `Matplotlib`), Jupyter Notebook
> - **课程难度**：🌟🌟🌟
> - **预计学时**：70–90 小时（26 讲黑板录像 + 10 套理论习题 + 5 个 Python 仿真实验）

## 课程定位：为什么将 MIT 黑板经典与 Berkeley 现代实验合起来学？

在电子工程整套知识体系里，**信号与系统**是连接底层电路微分方程与上层[数字信号处理](mit-res6008-ee123.md)、[数字通信](../communications-wireless/mit-602-6450.md)及[反馈控制](../control-systems/douglas-mit-6302.md)的通用分析底座。只要一个物理子系统在工作点附近满足**线性时不变（LTI）**假设——无论是无源 RLC 滤波网络、机械弹簧阻尼器、声学房间混响还是视距多径无线信道——复指数信号 $e^{st}$ 与 $e^{j\Omega n}$ 就是该算子的特征函数，系统对它的作用仅仅是乘上一个复数特征值 $H(s)$ 或 $H(z)$。这一条结构性质，直接衍生出卷积表示、傅里叶频谱分析、采样重构与复频域零极点综合。

单看线上公开资源，两校课程恰好形成互补闭环：

1. **MIT RES.6-007（Alan V. Oppenheim 主讲）**：保留了教材原作者于 MIT 录制的 26 讲完整黑板课程。Oppenheim 极擅长用图形化几何直觉讲透卷积翻转滑动、调制解调频谱搬移以及零极点向量作图，但由于录制年代较早，缺少面向现代科学计算栈的编程实验。
2. **UC Berkeley EE 120（Babak Ayazifar / Miki Lustig 体系）**：以数学边界条件严密著称（尤其是双边拉普拉斯/Z 变换收敛域 ROC 与因果性、BIBO 稳定性的充要判据辨析），并配套了一整套基于 Jupyter Notebook 的真实音频重采样、图像空间滤波、心电信号去噪与正交幅度调制（QAM）代码实验。

**用 Oppenheim 的黑板推导建立物理与几何直觉，再用 UCB EE 120 的习题集与 Python Notebook 动手验证边界条件**，是目前独立自学信号与系统非常扎实的高效组合。

## 核心知识图谱与工程落点

| 模块 | 核心数学工具与物理概念 | 后续工程落点 |
| :--- | :--- | :--- |
| **时域 LTI 系统建模** | 单位冲激响应 $h(t)$ / $h[n]$、连续卷积积分与离散卷积和、因果性、BIBO 稳定性（$\|h\|_1 < \infty$） | 信道冲激响应辨识、FIR 抽头延迟线结构 |
| **四大傅里叶变换体系** | CTFS / CTFT / DTFS / DTFT 时频对偶性、Parseval 能量守恒、线性相位与群时延 $\tau_g(\omega) = -\frac{d\angle H(j\omega)}{d\omega}$ | 频谱仪测量解读、宽带脉冲色散与包络失真评估 |
| **采样、混叠与重构** | 冲激串调制、频谱周期延拓、Nyquist-Shannon 采样定理、欠采样混叠与零阶保持（ZOH）$\text{sinc}$ 滚降 | ADC 前端模拟抗混叠滤波器指标分解、DAC 反 $\text{sinc}$ 补偿 |
| **Laplace 与 Z 变换** | $s$ 平面与 $z$ 平面零极点几何、收敛域（ROC）拓扑性质、离散化映射（ZOH vs. Tustin 双线性变换） | 模拟运放频率补偿、数字 IIR 滤波器与数字控制器极点设计 |

## 自学方法与实战避坑指南

### 1. 摆脱“死算分段积分”，练出零极点几何看图内功

初学者最容易陷入的低效误区，是把几十个小时耗在繁琐的分段矩形脉冲手算卷积或高阶部分分式展开上，却忽略了系统结构的整体直觉。Oppenheim 在第 8–15 讲及第 21–25 讲反复示范的核心功底是**复平面向量作图法**：给定 $s$ 平面或 $z$ 平面上的零极点分布，把频率轮廓线（连续域虚轴 $s = j\omega$，离散域单位圆 $z = e^{j\Omega}$）看作一枚匀速移动的探针——探针贴近极点时幅频响应显著隆起、相位急剧旋转；贴近零点时幅频深陷成谷。

学完复频域章节后，你应当能在不展开传递函数多项式的前提下，仅凭零极点相对虚轴或单位圆的距离，在十秒内定性画出二阶带通谐振器、全通移相器或工频陷波器的幅频与相频走势，并理解为什么**同一个有理分式 $X(z) = \frac{1}{1 - a z^{-1}}$ 搭配 $|z| > |a|$ 与 $|z| < |a|$ 两个不同收敛域时，分别对应因果右边序列与反因果左边序列**。

!!! warning "工程高频踩坑：离散角频率 $\Omega$ 的 $2\pi$ 周期性与混叠不可逆性"
    连续时间角频率 $\omega$（单位 $\text{rad/s}$）可以沿实轴向无穷大延伸，而离散时间角频率 $\Omega = \omega T_s$（单位 $\text{rad/sample}$）天然以 $2\pi$ 为周期，$\Omega = \pi$ 就已经对应物理奈奎斯特折叠频率 $f_s / 2$。在硬件采集板上，如果高于 $f_s / 2$ 的开关电源纹波或射频杂散在进入 ADC 采样保持器之前没有被**模拟抗混叠低通滤波器（Analog Anti-Aliasing Filter）**充分衰减，它的能量就会直接折叠进数字基带 $[0, f_s/2]$ 内。一旦发生采样混叠，事后在 FPGA 或 Python 里设计再高阶的数字滤波器也无法把混叠干扰与真实基带信号剥离开。

### 2. 用 Python 打通连续模拟滤波器与不同离散化映射的差异

在连接连续物理世界与数字处理器时，零阶保持（ZOH）与双线性变换（Bilinear / Tustin）会带来截然不同的高频幅相畸变。建议每学完一个关键定理就用 `SciPy` 写一段对照验证脚本：

```python
import numpy as np
from scipy import signal

# 设计模拟二阶 Butterworth 低通滤波器 (截止频率 fc = 1.5 kHz)，在 fs = 10 kHz 下对比 ZOH 与双线性变换
fc, fs = 1500.0, 10000.0
b_a, a_a = signal.butter(2, 2 * np.pi * fc, btype="low", analog=True)
sys_c = signal.TransferFunction(b_a, a_a)

sys_zoh = sys_c.to_discrete(dt=1.0 / fs, method="zoh")
sys_tustin = sys_c.to_discrete(dt=1.0 / fs, method="bilinear")

freqs = np.linspace(10.0, fs / 2 - 50.0, 1024)
_, h_a = signal.freqs(b_a, a_a, worN=2 * np.pi * freqs)
_, h_zoh = signal.freqz(sys_zoh.num, sys_zoh.den, worN=freqs, fs=fs)
_, h_tus = signal.freqz(sys_tustin.num, sys_tustin.den, worN=freqs, fs=fs)

idx_fc = np.argmin(np.abs(freqs - fc))
print(f"模拟原型 @1.5kHz -> 幅值: {20*np.log10(np.abs(h_a[idx_fc])):.2f} dB | 相位: {np.angle(h_a[idx_fc], deg=True):.1f} deg")
print(f"ZOH 离散 @1.5kHz -> 幅值: {20*np.log10(np.abs(h_zoh[idx_fc])):.2f} dB | 相位: {np.angle(h_zoh[idx_fc], deg=True):.1f} deg (含半拍采样滞后)")
print(f"Tustin   @1.5kHz -> 幅值: {20*np.log10(np.abs(h_tus[idx_fc])):.2f} dB | 相位: {np.angle(h_tus[idx_fc], deg=True):.1f} deg (未预畸变导致频轴压缩)")
```

!!! tip "从上述脚本直接读出两条硬核工程结论"
    运行代码你会立刻观察到两个在后续课程中反复出现的现象：（1）**ZOH 离散化**在 $1.5\text{ kHz}$ 处额外引入了约 $-\omega T_s / 2 = -27^\circ$ 的附加相位滞后，这正是[经典反馈控制](../control-systems/douglas-mit-6302.md)中数字采样吞噬相位裕度的根源；（2）未做频率预畸变（Pre-warping）的**双线性变换**把无穷远虚轴压缩映射到了 $\Omega = \pi$，导致截止频率向低频偏移，这也是下一门 [MIT RES.6-008 数字信号处理](mit-res6008-ee123.md) 设计数字 IIR 滤波器时必须先做 $\omega_a = \frac{2}{T_s}\tan(\Omega_d / 2)$ 预畸变的原因。

### 3. 七周循序渐进刷题与实验规划

1. **第 1–3 周（时域卷积与四大傅里叶骨架）**：观看 MIT RES.6-007 第 1–13 讲，阅读《Signals and Systems》第 1–5 章。亲手画一张包含 CTFS、CTFT、DTFS、DTFT 的一页纸对偶总表，搞清楚**“某一个域的周期性，必然对应其对偶域的离散采样”**这一核心对称规律。
2. **第 4–5 周（采样重构与幅度/正交调制）**：观看第 14–19 讲，动手完成 UCB EE 120 关于图像抗混叠降采样、音频速率转换以及同步解调（I/Q 正交载波相乘为何要求严格本振同频同相）的 Jupyter Notebook 实验。
3. **第 6–7 周（Laplace、Z 变换与线性反馈稳定性）**：观看第 20–26 讲，重点攻克 UCB EE 120 历年期中期末关于收敛域（ROC）判定因果稳定性与逆 Z 变换的综合题，并推导闭环系统 $\frac{H(s)}{1 + G(s)H(s)}$ 极点随增益增大穿越虚轴产生自激振荡的过程。学完后可无缝衔接到 [Stanford EE 261](stanford-ee261.md) 深化傅里叶数学结构，或直接进入 [MIT RES.6-008 & UCB EE 123](mit-res6008-ee123.md) 与 [MIT 6.011 统计信号处理](mit-6011-stat-dsp.md)。

## 结课通关自检清单

在宣布自己学完《信号与系统》并进入下一阶段之前，建议合上笔记独立检验以下三项硬指标：

- **频谱对称与零极点盲绘**：给定任意实因果序列的有理 Z 变换表达式，能否不借助计算机直接标出收敛域（ROC）外边界，判断其最小相位属性，并仅凭单位圆到零极点的距离比值手绘出幅频响应峰值频率与 $-3\text{ dB}$ 带宽量级？
- **物理混叠频率精确手算**：当一个 $3.6\text{ kHz}$ 的机械振动谐波不慎漏入采样率为 $5.0\text{ kHz}$ 的无抗混叠 ADC 时，能否在五秒内算出它在数字 FFT 单边谱上会伪装成多少赫兹的虚假低频分量（$|3.6 - 5.0| = 1.4\text{ kHz}$），且其初相为何会发生共轭反转？
- **离散化相位损耗定量化**：能否定量解释为什么同一套连续时间二阶模拟控制器在 $10\text{ kHz}$ 采样零阶保持（ZOH）下稳定运行，降频到 $1\text{ kHz}$ 省电模式后却由于 $-\omega T_s / 2$ 附加相移吃光裕度而发生自激振荡？

## 精选教材与开源参考资源

- **MIT OCW 官方课程主页**：[MIT RES.6-007 Signals and Systems (Spring 2011)](https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/)（免费提供全部 26 讲修复版教学视频、课程讲义、习题集与完整官方解答）
- **UC Berkeley 课程与实验归档**：[UCB EE 120 Signals and Systems](https://ee120.eecs.berkeley.edu/) 及 [Berkeley EECS EE 120 Catalog Archive](https://www2.eecs.berkeley.edu/Courses/EE120/)
- **配套开源学习笔记与实验代码仓库**：
    - MIT 6.007 核心讲义梳理与 Python 习题仿真验证：[appleweiping/mit-6007-signals](https://github.com/appleweiping/mit-6007-signals)
    - UCB EE 120 专题推导笔记与 Jupyter 实验参考实现：[appleweiping/ucb-ee120-signals](https://github.com/appleweiping/ucb-ee120-signals)
- **标准配套教科书**：Alan V. Oppenheim, Alan S. Willsky with S. Hamid Nawab, *Signals and Systems* (2nd Edition, Prentice Hall)。建议每章先独立做完 8–10 道带标准答案的 **Basic Problems with Answers** 校准概念，再精选 3–4 道 **Advanced Problems** 训练跨模块建模能力。
