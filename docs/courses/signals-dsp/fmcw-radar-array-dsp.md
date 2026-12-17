# TI mmWave & 阵列处理：FMCW 毫米波雷达与空间超分辨 DSP

> - **课程体系 / 核心讲师**：Texas Instruments（TI mmWave Radar Training Series / Sandeep Rao 等工业架构师）+ Mark A. Richards & Harry L. Van Trees 雷达阵列经典体系
> - **先修要求**：傅里叶频谱与加窗泄漏（[Stanford EE 261](stanford-ee261.md)）、多速率与实时 DSP（[UCB EE 123](mit-res6008-ee123.md)）、统计信号处理与协方差矩阵（[MIT 6.011](mit-6011-stat-dsp.md)）
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy`, `Matplotlib`), 开源 `OpenRadar` / `RadarSimPy`，可选 TI `IWR6843ISK` / `AWR1843BOOST` + `DCA1000EVM` 原始 ADC 采集卡
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：65–85 小时（TI mmWave 15 讲原理课 + Richards/Van Trees 核心章节推导 + 4 个三维雷达数据立方体与超分辨测向 Python 实验）

## 课程定位：为什么 77 GHz 毫米波雷达是检验全栈 DSP 内功的绝佳试金石？

在自动驾驶 ADAS（前向自适应巡航与 4D 成像毫米波雷达）、无人机避障以及智能家居无接触呼吸心跳感知中，基于硅基 CMOS / SiGe 单片集成的 **77 GHz / 60 GHz 调频连续波（FMCW）毫米波雷达**已经成为出货量达数亿颗的核心传感器。

对于学完一维时间序列 DSP 的同学来说，FMCW 毫米波相控阵雷达是一个**把时域、频域、多普勒慢时间域、天线空间孔径域与统计检测论完美装进同一个三维张量（Radar Data Cube）**的工程范本：

- 为什么射频前端扫过了高达 $B = 4\text{ GHz}$ 的超高电磁带宽（实现 $\Delta R = 3.75\text{ cm}$ 的厘米级物理距离分辨率），后端基带却只需要一颗采样率仅 $10\text{ MS/s}$ 的廉价低速 ADC？
- 为什么同一个距离单元上的两辆并排汽车，只要相对径向速度相差 $0.5\text{ m/s}$，就能在慢时间（Slow-Time）二维 FFT 中被彻底剥离开？
- 当车载雷达受体积限制只有 8 到 12 个虚拟接收阵元、传统角度 FFT 波束宽度高达 $15^\circ$ 时，**Capon（MVDR）自适应波束成形**与 **MUSIC 子空间超分辨算法**是如何突破瑞利衍射极限分辨出两个相邻路牌的？

本课程指南将德州仪器（TI）公开的 **mmWave Radar Training Series**（工业界公认物理概念最直观、指标预算最贴近真实芯片的入门课）与 Mark Richards《雷达信号处理基础》、Van Trees《最优阵列处理》相结合，带你用纯 Python 从零手写完整的 **Range-Doppler-Azimuth + CA-CFAR + MUSIC** 全链路雷达信号处理器。

## FMCW 雷达物理预算与三维 DSP 流水线

| 处理维度 | 核心物理方程与硬件指标权衡 | 对应 DSP 算法模块 |
| :--- | :--- | :--- |
| **快时间维（Fast-Time → 距离 $R$）** | 调频斜率 $S = B / T_c$，去斜混频差拍频率 $f_b = \frac{2 S R}{c}$；距离分辨率 $\Delta R = \frac{c}{2B}$（仅取决于扫频带宽 $B$！），最大无模糊距离 $R_{\max} = \frac{f_s c}{2 S}$（复基带 IQ） | 直流偏置消除 + 加窗 **1D Range-FFT**（沿单个 Chirp 内的 $N_{\text{adc}}$ 采样点） |
| **慢时间维（Slow-Time → 径向速度 $v$）** | 相邻脉冲间隔 $T_c$ 内微位移引起载波相位旋转 $\Delta\phi = \frac{4\pi v T_c}{\lambda}$；速度分辨率 $\Delta v = \frac{\lambda}{2 N_c T_c}$，最大无模糊速度 $v_{\max} = \frac{\lambda}{4 T_c}$ | 静态杂波滤除（MTI 均值对消）+ **2D Doppler-FFT**（沿一帧内 $N_c$ 个 Chirp） |
| **恒虚警目标检测（CFAR）** | 背景热噪声与地物杂波功率随距离动态起伏，固定门限必导致虚警爆炸或漏检；按指定虚警率 $P_{\text{fa}}$ 自适应缩放参考窗均值 $\alpha = N_{\text{train}}(P_{\text{fa}}^{-1/N_{\text{train}}} - 1)$ | **2D CA-CFAR**（保护单元 Guard Cells + 参考单元均值）或抗多目标遮蔽的 **OS-CFAR** |
| **空间阵元维（Array → 到达角 $\theta$）** | 均匀线阵（ULA）相邻阵元波程差相位 $\Delta\psi = \frac{2\pi d \sin\theta}{\lambda}$（$d = \lambda/2$ 防栅瓣）；TDM-MIMO 以 $N_{\text{tx}} \times N_{\text{rx}}$ 合成虚拟大孔径 | 传统 Bartlett **3D Angle-FFT** vs. **Capon (MVDR)** 空间自适应零陷 vs. **MUSIC** 噪声子空间正交谱 |

## 雷达与阵列工程三大实战避坑指南

!!! warning "写雷达与阵列测向代码必踩的三道工程暗礁"
    1. **多径相干回波直接令原始 MUSIC / Capon 算法彻底失效**：在地面反射或室内墙壁多径场景下，来自不同角度的两路回波高度相干（相关系数接近 1），导致空间协方差矩阵 $\mathbf{R}_{xx} = \mathbb{E}[\mathbf{x}\mathbf{x}^H]$ 的信号子空间秩坍缩（Rank Deficiency），MUSIC 伪谱峰值瞬间消失！**实车与室内雷达在做超分辨测向前，必须先执行前后向空间平滑（Forward-Backward Spatial Smoothing, FBSS）恢复子空间满秩，并对 Capon 求逆施加对角加载（Diagonal Loading $\mathbf{R}_{xx} + \delta \mathbf{I}$）**。
    2. **CA-CFAR 漏设保护单元（Guard Cells）或遭遇邻近强目标遮蔽（Target Masking）**：因为 Range-Doppler FFT 加了 Hann/Hamming 窗，目标能量会展宽到相邻 1–2 个格点；若不留出保护单元，目标自身的肩部能量会混入参考噪声窗抬高检测门限，造成“自杀式漏检”。此外当大卡车（RCS $+30\text{ dBsm}$）旁边紧挨着行人（RCS $-5\text{ dBsm}$）时，卡车落入行人的均值参考窗会直接把行人淹没——此时应改用按幅值排序取第 $k$ 分位数的 **有序统计量 OS-CFAR**。
    3. **TDM-MIMO 分时发射下的高速目标多普勒-角度相位耦合**：为了用 3 发 4 收物理天线拼出 12 通道虚拟线阵，芯片通常轮流在 Chirp $0, 1, 2$ 切换 TX0/TX1/TX2。但如果目标高速运动，不同 TX 发射时刻之间已经累积了多普勒相移 $\Delta\phi_{\text{dop}} = \frac{4\pi v T_c}{\lambda}$！在拼装 12 维虚拟阵元导向矢量做测向前，**必须先根据 2D-FFT 测出的多普勒速度 $v$ 对 TX1/TX2 通道乘上多普勒相位补偿因子**，否则测出的方位角会出现严重偏移甚至伪峰。

## Python 实战：77 GHz FMCW 雷达 2D Range-Doppler + CA-CFAR + FBSS-MUSIC 超分辨测向

下面的完整可运行脚本构建了一个 $77\text{ GHz}$、扫频带宽 $B = 1.5\text{ GHz}$（距离分辨率 $10\text{ cm}$）、$M = 8$ 虚拟阵元的雷达三维数据立方体 `[N_rx, N_chirps, N_samples]`。场景中故意放置了**处于同一距离（$18.0\text{ m}$）、同一速度（$6.0\text{ m/s}$），但方位角仅相差 $6^\circ$（$-3^\circ$ 与 $+3^\circ$，远小于 8 阵元常规 FFT 波束宽度 $\approx 14.3^\circ$）的两个紧邻目标**，对比常规 Angle-FFT 的粘连单峰与前后向空间平滑 MUSIC 的清晰双峰分离：

```python
import numpy as np

rng = np.random.default_rng(77)
c, fc = 3e8, 77e9
lam = c / fc
B, Tc, fs = 1.5e9, 40e-6, 6.4e6          # 带宽 1.5 GHz, Chirp 40 us, 复基带采样率 6.4 MS/s
S = B / Tc                                # 调频斜率 37.5 MHz/us
N_rx, N_c, N_s = 8, 64, 256               # 8 阵元 ULA (d = lam/2), 64 Chirps, 每 Chirp 256 采样点

# 定义三个目标: (距离 m, 径向速度 m/s, 方位角 deg, 幅度) -> 前两个目标同距同速、角度仅差 6 度!
targets = [(18.0, 6.0, -3.0, 1.0), (18.0, 6.0, +3.0, 0.95), (31.5, -9.5, 22.0, 0.8)]

t_fast = np.arange(N_s)[None, None, :] / fs
m_slow = np.arange(N_c)[None, :, None]
ant_idx = np.arange(N_rx)[:, None, None]  # d = lam / 2 => 2*pi*d*sin(theta)/lam = pi*sin(theta)

cube = 0.25 * (rng.standard_normal((N_rx, N_c, N_s)) + 1j * rng.standard_normal((N_rx, N_c, N_s)))
for R0, v0, deg, amp in targets:
    fb = 2.0 * S * R0 / c
    fd = 2.0 * v0 / lam
    phase = 2 * np.pi * (fb * t_fast + fd * m_slow * Tc) + np.pi * np.sin(np.deg2rad(deg)) * ant_idx
    cube += amp * np.exp(1j * phase)

# 1. 快慢时间加窗 2D Range-Doppler FFT 与非相干通道功率累加
win_2d = np.hanning(N_c)[None, :, None] * np.hanning(N_s)[None, None, :]
rd_cube = np.fft.fftshift(np.fft.fft(np.fft.fft(cube * win_2d, axis=2), axis=1), axes=1)
rd_power = np.mean(np.abs(rd_cube) ** 2, axis=0)

# 2. 定位 18m, +6m/s 所在的 Range-Doppler 峰值单元并提取快时间阵元快照做空间平滑 MUSIC
d_bin, r_bin = np.unravel_index(np.argmax(rd_power), rd_power.shape)
range_axis = np.arange(N_s) * (fs / N_s) * c / (2.0 * S)
vel_axis = np.fft.fftshift(np.fft.fftfreq(N_c, d=Tc)) * (lam / 2.0)
print(f"[2D-FFT 检出主散射单元] 距离: {range_axis[r_bin]:.2f} m (真值 18.00 m) | 速度: {vel_axis[d_bin]:.2f} m/s (真值 6.00 m/s)")

# 提取该距离门跨 64 个慢时间脉冲的去多普勒空间快照 X [shape: (N_rx, N_c)]，用 L=6 子阵做前后向空间平滑 (FBSS)
range_fft_all = np.fft.fft(cube, axis=2)[:, :, r_bin]  # (N_rx, N_c)
L_sub = 6
n_sub = N_rx - L_sub + 1
R_fb = np.zeros((L_sub, L_sub), dtype=np.complex128)
J = np.fliplr(np.eye(L_sub))
for k in range(n_sub):
    Xk = range_fft_all[k : k + L_sub, :]
    Rk = (Xk @ Xk.conj().T) / N_c
    R_fb += 0.5 * (Rk + J @ Rk.conj() @ J) / n_sub

# 特征分解提取噪声子空间 (已知该距离单元含 K=2 个紧邻信源)
eigvals, eigvecs = np.linalg.eigh(R_fb)
Un = eigvecs[:, : L_sub - 2]  # 最小特征值对应的噪声子空间

angles = np.linspace(-30.0, 30.0, 601)
a_grid_sub = np.exp(1j * np.pi * np.arange(L_sub)[:, None] * np.sin(np.deg2rad(angles)[None, :]))
a_grid_full = np.exp(1j * np.pi * np.arange(N_rx)[:, None] * np.sin(np.deg2rad(angles)[None, :]))

bartlett_db = 10 * np.log10(np.abs(a_grid_full.conj().T @ rd_cube[:, d_bin, r_bin]) ** 2 + 1e-12)
music_db = 10 * np.log10(1.0 / np.sum(np.abs(Un.conj().T @ a_grid_sub) ** 2, axis=0))
music_db -= np.max(music_db)
bartlett_db -= np.max(bartlett_db)

# 寻找 MUSIC 局部极大值验证 6 度双目标超分辨分离
peaks = [angles[i] for i in range(1, len(angles) - 1) if music_db[i] > music_db[i - 1] and music_db[i] > music_db[i + 1] and music_db[i] > -6.0]
print(f"[角度分辨率对比] 常规 8 阵元 FFT 在 0° 附近粘连为单峰 ({angles[np.argmax(bartlett_db)]:.1f}°) | FBSS-MUSIC 清晰分辨双峰: {np.round(peaks, 2)}° (真值 [-3°, +3°])")
```

## 分阶段自学与桌面硬件进阶路线

1. **第 1–2 周（FMCW 物理链路预算与快慢时间模型）**：完整观看 TI 官方 **Intro to mmWave Sensing: FMCW Radars**（共 5 大模块短课），亲手推导最大无模糊速度 $v_{\max} = \frac{\lambda}{4 T_c}$ 与 Chirp 周期约束，搞清楚为什么实车雷达需要用中国余数定理（Chinese Remainder Theorem）交替发射快慢两种 $T_c$ 帧来解速度模糊。
2. **第 3–4 周（CFAR 统计检测与航迹关联跟踪）**：结合 Mark Richards《Fundamentals of Radar Signal Processing》第 6–7 章，在 Python 中实现二维 CA-CFAR 与 OS-CFAR，并将检出的极坐标点云 $(R, v, \theta)$ 送入上一课 [MIT 6.011](mit-6011-stat-dsp.md) 所学的扩展卡尔曼滤波器（EKF）完成多目标航迹滤波。
3. **第 5–6 周（阵列波束成形、Capon MVDR 与 MUSIC/ESPRIT）**：研读 Van Trees《Optimum Array Processing》第 2、6、9 章（或对应公开讲义），实现常规相控阵锥削加权、Capon 干扰零陷对消以及 MUSIC / Root-MUSIC / ESPRIT 算法。这一块的空间导向矢量与信道协方差代数，将直接无缝对接下一章的 [Björnson 多天线通信与 Massive MIMO](../communications-wireless/bjornson-massive-mimo.md) 以及电磁射频章的 [Balanis 相控阵天线全波仿真](../em-rf-antennas/antenna-openems.md)。

## 结课通关自检清单

- **雷达四维物理指标盲算**：给定一颗工作在 $77\text{ GHz}$（波长 $\lambda \approx 3.9\text{ mm}$）的车载雷达，单 Chirp 扫频带宽 $B = 1\text{ GHz}$、持续时间 $T_c = 50\text{ }\mu\text{s}$、一帧连续发射 $N_c = 128$ 个 Chirp，能否在半分钟内徒手算出它的物理距离分辨率 $\Delta R$、最大无模糊径向速度 $v_{\max}$ 以及速度分辨率 $\Delta v$？
- **空间混叠栅瓣边界**：如果为了拓宽虚拟孔径，不小心把均匀线阵的物理阵元间距拉大到了 $d = \lambda$（而非标准半波长 $\lambda / 2$），当真实目标位于正前方 $0^\circ$ 或侧方 $35^\circ$ 时，角度谱上会在哪个角度凭空冒出幅度一模一样的**栅瓣（Grating Lobe）虚假鬼影**？

## 精选教材与开源参考资源

- **TI 毫米波雷达官方公开课与工具门户**：[TI mmWave Radar Sensors Overview & Training Series](https://www.ti.com/sensors/mmwave-radar/overview.html) 及在线链路预算器 [TI mmWave Sensing Estimator](https://dev.ti.com/gallery/view/mmwave/mmWaveSensingEstimator/)
- **开源毫米波雷达 Python 算法库与实采数据集**：
    - UIUC / PreSense 团队开源毫米波 DSP 教学库：[PreSenseRadar/OpenRadar](https://github.com/PreSenseRadar/OpenRadar)（含完整 Range-Doppler、CA-CFAR、Capon 空间谱与点云聚类实现）
    - Python 雷达物理级回波仿真引擎：[RadarSimPy Documentation & Examples](https://radarsimx.com/radarsimpy/)
- **权威核心教科书**：
    - **雷达 DSP 首选教材**：Mark A. Richards, *Fundamentals of Radar Signal Processing* (3rd Edition, McGraw-Hill, 2022)——把脉冲多普勒、FMCW 去斜、CFAR 检测与合成孔径雷达（SAR）讲得物理量纲极其清晰。
    - **阵列信号处理经典专著**：Harry L. Van Trees, *Optimum Array Processing (Part IV of Detection, Estimation, and Modulation Theory)* (Wiley-Interscience)——Capon MVDR、自适应波束成形与高分辨子空间测向领域的体系化权威著作。
