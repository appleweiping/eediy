# UCLA Razavi RF & PySDR：射频微电子与软件无线电实战 (RF Microelectronics & Software-Defined Radio)

> - **开课院校 / 授课教师**：UCLA（Behzad Razavi）& University of Maryland（Marc Lichtman，`PySDR` 作者）
> - **先修要求**：模拟集成电路基础（MOSFET 小信号模型与噪声，UCLA Razavi 模电 / MIT 6.012）、信号与系统、基础电磁传输线与阻抗匹配（MIT 6.013）
> - **实验与仿真工具栈**：Python (`PySDR` 代码栈, `NumPy`, `SciPy`), `NGspice` / `LTspice`（射频电路级瞬态与谐波失真仿真）, `GNU Radio`, 百元级 `RTL-SDR` / `PlutoSDR` 与 `NanoVNA`
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：95–125 小时（Razavi《RF Microelectronics》核心章节与公开演讲 + `PySDR` 全套交互实验 + 电路/SDR 联调闭环）

## 课程定位：左手芯片级射频收发机模拟前端，右手 `PySDR` 复基带 IQ 数字无线电

在现代无线通信芯片（Wi-Fi 7、蓝牙 BLE、5G 射频收发器、GPS 与毫米波雷达）里，传统的“纯模拟射频工程师”与“纯数字基带工程师”早已在**零中频（Zero-IF / Direct-Conversion）正交 IQ 混频架构**处彻底交汇：模拟射频工程师如果不懂复基带正交采样、镜像抑制与 OFDM 峰均比（PAPR），就根本定不出功率放大器的 1 dB 压缩点回退量与本振相位噪声指标；反过来，玩软件无线电（SDR）的数字工程师如果不懂级联噪声系数（Noise Figure）和三阶交调截点（IIP3），一旦遇到邻道强台阻塞让 ADC 前端饱和失敏，调一万行数字滤波器也救不回来！

因此，本指南首创将模拟射频 IC 教父 **Behzad Razavi（UCLA）** 的殿堂级名著与课程体系《RF Microelectronics》，同马里兰大学 **Marc Lichtman** 编写的开源交互式神书 **`PySDR`** 强强联合：

- **上半场（`PySDR` 系统与 IQ 复基带视角）**：用极度直观的动画与几十行 Python 代码彻底吃透正交 IQ 采样本质、功率谱密度与 `dBm / dBW` 换算、链路预算（Link Budget）、信道噪声、脉冲成形与实时 RTL-SDR 空中电波捕获。
- **下半场（Razavi 射频微电子收发机芯片内核）**：深入晶体管与电路拓扑级，逐块拆解**低噪声放大器（LNA 源极电感退化无噪输入匹配）**、**吉尔伯特双平衡混频器（Gilbert Cell Mixer）**、**LC 压控振荡器（VCO）与相位噪声（Leeson 模型）**，以及**整数/分数分频锁相环（PLL 频率综合器）**与收发机架构（超外差 vs. 零中频 DC 偏移与闪烁噪声 `1/f` 难题）。

## 核心射频链路指标与电路模块总览

| 核心专题 | 关键方程、物理瓶颈与拓扑 | 桌面验证或仿真手段 |
| :--- | :--- | :--- |
| **射频非线性与阻塞失敏** | `1 dB` 压缩点（`P_1dB`）、三阶交调截点（`IIP3`，理论近似高出 `P_1dB` 约 `9.6 dB`）、双音互调落入带内 | Python 双音非线性多项式仿真 + SPICE 双频瞬态 FFT |
| **级联噪声预算（Friis 公式）** | 噪声因子 `F = 1 + (F_2 - 1)/G_1 + ...`、噪声系数 `NF = 10 log10(F)`、热噪声底 `-174 dBm/Hz` | 接收机全链路 Excel/Python 灵敏度与动态范围（SFDR）预算表 |
| **射频前端电路核心** | 源极电感退化共源 LNA（无电阻热噪声实现 `50 Ω` 实部输入阻抗！）、无源/有源混频器本振馈通与偶次失真 | `LTspice` / `NGspice` 仿真 `2.4 GHz` CMOS LNA 的 `S11`、`S21` 与 `.noise` |
| **本振相位噪声与 PLL 环路** | VCO 相位噪声 `dBc/Hz`、倒易混频（Reciprocal Mixing）、电荷泵三阶 Type-II PLL 环路带宽与参考杂散折中 | 仿真强邻道干扰与有相噪本振混频后淹没微弱目标信号的物理过程 |

## 射频系统与前端设计三大黄金铁律

!!! danger "无数射频板与无线模块实测翻车的三个典型盲区"
    1. **把前级高增益放大器调得太猛，结果弱信号没变好、整机先被强邻道“打聋”了！** Friis 公式告诉我们第一级 LNA 的增益 `G_1` 能够压低后级混频器与基带的噪声贡献；但**级联线性度公式恰恰相反**——前级增益越高，打到后级混频器和 ADC 上的信号幅度越大，整机等效输入三阶交调截点 `IIP3` 就越差！射频接收机设计的灵魂艺术，永远是在**灵敏度（低 NF）**与**抗阻塞线性度（高 IIP3）**之间用自动增益控制（AGC）走钢丝。
    2. **以为“零中频（Direct-Conversion）架构省掉了片外声表滤波器”就是白捡的午餐**：Razavi 在第 4 章一针见血地指出，零中频把信号直接搬到 `0 Hz` 附近后，立刻撞上四大噩梦：**本振泄漏自混频产生的时变直流偏移（DC Offset）**、**I/Q 两路幅度相位失配导致的镜像自干扰**、**MOSFET 在低频极高的 `1/f` 闪烁噪声**以及偶次失真 `IIP2`！你在 RTL-SDR 或 PlutoSDR 频谱正中央 `0 Hz` 处永远能看到一根尖锐的 DC 尖峰，正是这一芯片物理机制的现场活教材！
    3. **错用电压增益而非可用功率增益计算非 `50 Ω` 级联噪声系数**：片上集成电路内部（如 LNA 输出直接驱动高输入阻抗混频器栅极）根本不做级间 `50 Ω` 功率匹配！此时必须严格按 Razavi 书中的电压噪声谱密度折合回源端等效计算，切忌无脑套用基于阻抗匹配假设的简化版 Friis 功率公式。

用 20 行 Python 直观复现 Razavi 整本书开篇最经典的物理现象——**两个带外强干扰（例如距离目标信道 `1 MHz` 和 `2 MHz` 处的邻近手机发射信号）如何通过前端三阶非线性 `a_3 * x^3` 精准生成落在目标载波正中央的三阶交调产物（IM3）**：

```python
import numpy as np

# 复现双音三阶交调 (Two-Tone IM3): 强邻道 f1=11 MHz, f2=12 MHz -> 2*f1 - f2 = 10 MHz 精准轰炸 10 MHz 微弱目标信道!
fs, N = 100e6, 100_000
t = np.arange(N) / fs
v_weak = 1e-4 * np.cos(2 * np.pi * 10e6 * t)  # -80 dBV 目标微弱有用信号 (10 MHz)
v_blockers = 0.1 * (np.cos(2 * np.pi * 11e6 * t) + np.cos(2 * np.pi * 12e6 * t))  # 两路强邻道干扰
v_in = v_weak + v_blockers

# 模拟带三阶压摆压缩的 LNA: y = g1 * x - g3 * x^3
v_out = 10.0 * v_in - 80.0 * (v_in**3)
freqs = np.fft.rfftfreq(N, 1 / fs)
spec_db = 20 * np.log10(np.abs(np.fft.rfft(v_out * np.hanning(N))) / (N / 4) + 1e-15)
idx_10m, idx_11m = np.argmin(np.abs(freqs - 10e6)), np.argmin(np.abs(freqs - 11e6))
print(f"11 MHz 主干扰输出: {spec_db[idx_11m]:.1f} dBV | 10 MHz 处被 IM3 假信号污染后读数: {spec_db[idx_10m]:.1f} dBV (原真实信号应为 -60 dBV!)")
```

## 自学路线：从 `PySDR` 空中电波直抵芯片晶体管级设计

1. **第 1–2 周（`PySDR` 快速破冰）**：通读免费在线交互教材 `PySDR` 的全部章节（Frequency Domain、IQ Sampling、Digital Modulation、Noise and dB、Link Budgets），配合 RTL-SDR（或 PlutoSDR）在 Python / GNU Radio 里亲眼观察零中频 `0 Hz` 直流尖峰、前端增益拉满导致 ADC 削顶后的满屏镜像交调假谱线。
2. **第 3–6 周（Razavi 射频系统概念与收发机架构）**：精读 Behzad Razavi《RF Microelectronics》（第 2 版）第 2 章（非线性、时间方差与噪声核心概念）与第 4 章（超外差、零中频、低中频与 Weaver 镜像抑制收发机架构），独立写出一份支持任意级数增益、`NF` 与 `IIP3` 联算的蓝牙/Wi-Fi 接收机链路预算脚本。
3. **第 7–10 周（核心射频模块 SPICE 仿真）**：学习第 5、6、8、9 章（LNA、混频器、LC 振荡器与 PLL 锁相环），在 `LTspice` 或开源 `SKY130 + NGspice` 工艺库下亲手搭一个源极电感退化 LNA 和电荷泵二阶锁相环行为/电路混合模型，验证环路相位裕度对锁定过冲与压控电压纹波杂散的影响。

## 精选教材与公开资源链接

- **开源交互式软件无线电第一入门神书**：[PySDR: A Guide to SDR and DSP using Python (Marc Lichtman)](https://pysdr.org/)
- **Behzad Razavi 教授 UCLA 官方学术与课程主页**：[UCLA Communication Circuits Laboratory — Prof. Behzad Razavi](https://www.seas.ucla.edu/brweb/)
- **射频集成电路行业绝对权威教材**：
    - Behzad Razavi, *RF Microelectronics* (2nd Edition, Prentice Hall, 2011)——逻辑极其严密，将系统指标与 CMOS 电路拓扑结合得天衣无缝。
    - Thomas H. Lee, *The Design of CMOS Radio-Frequency Integrated Circuits* (2nd Edition, Cambridge University Press)——文风风趣博学，包含大量珍贵的无线电发明史与窄带源极退化 LNA / 相位噪声时变 ISF 理论，与 Razavi 互参极佳。
- **开源软件无线电与桌面射频测量工具链**：
    - [GNU Radio Open-Source SDR Ecosystem](https://gnuradio.org/)
    - [NanoVNA Open-Source Pocket Vector Network Analyzer](https://nanovna.com/)
