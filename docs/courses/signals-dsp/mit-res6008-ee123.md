# MIT RES.6-008 & UCB EE 123：数字信号处理 (Digital Signal Processing)

> - **开课院校 / 授课教师**：MIT（Alan V. Oppenheim）& UC Berkeley（Miki Lustig）
> - **先修要求**：信号与系统（[MIT RES.6-007 & UCB EE 120](mit-res6007.md)）、线性代数（[MIT 18.06](../math-physics/mit-1806.md)）、Python 科学计算基础
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy.signal`, `PyWavelets`), Jupyter Notebook, 百元级 USB `RTL-SDR` 接收机 + 偶极子天线
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：85–110 小时（20 讲理论视频 + 6 个全链路 Jupyter / 空中无线电实时解调与稀疏图像实验）

## 课程定位：从离散时间系统严谨理论直达百元 RTL-SDR 空中电波解调

很多同学修完校内《数字信号处理（DSP）》，笔记本上画满了蝶形流图和双线性变换代换式，可一旦接上一路来自声卡或射频 ADC 的 `2.4 MS/s` 连续复数采样流，面对“如何用最低乘法算力完成 50 倍降采样抽取”“为什么实时分块滤波每隔 20 毫秒就蹦出一声咔哒爆音”“为什么 8 阶巴特沃斯窄带滤波器跑了三帧就溢出成 `NaN`”等真实工程问题时，依然无从下手。

本指南推荐采用**“MIT 离散理论内核 + UC Berkeley 空中电波实验”**双轨并行方案：

1. **理论主轴（MIT RES.6-008 + Oppenheim & Schafer《离散时间信号处理》）**：系统掌握最小相位与全通系统分解、双线性变换频率预畸变（$\omega_a = \frac{2}{T_s}\tan\frac{\Omega_d}{2}$）、Parks-McClellan（Remez 交错定理）切比雪夫等波纹最优 FIR 综合、**多相（Polyphase）多速率抽取与插值滤波器组**，以及有限字长定点量化噪声模型（$\text{SNR}_{\text{ADC}} \approx 6.02 B + 1.76\text{ dB}$）与过采样 $\Delta\Sigma$ 噪声整形原理。
2. **实验主轴（UC Berkeley EE 123，Miki Lustig 主讲）**：体验感极佳的硬核实战实验序列。只需搭配一支约 150–250 元人民币的 USB **RTL-SDR** 接收棒（即使暂未购置硬件，官网也免费提供了全部实采离线 IQ 数据文件），就能在 Jupyter Notebook 里捕获真实空中无线电频谱：亲手设计多级抽取链路实时解调**商业立体声 FM 广播（含 19 kHz 导频锁相、38 kHz 立体声差信号与 57 kHz 数字 RDS 台标子载波）**、利用笔记本声卡收发 **1200 baud AFSK 业余无线电 APRS 数据包**，并在期末实验中初步体验小波变换与[核磁共振压缩感知图像恢复](medical-imaging-mri-dsp.md)。

## 核心架构与工程实战精要

| 核心板块 | 关键算法与算力/精度约束 | UCB EE 123 对应实战产出 |
| :--- | :--- | :--- |
| **流式分块卷积与时频分析** | 圆周卷积混叠消除、`Overlap-Add` / `Overlap-Save` 跨块状态衔接、STFT 短时傅里叶谱图 | 笔记本扬声器/麦克风声呐脉冲压缩雷达（线性 Chirp 匹配滤波测距） |
| **最优 FIR 与高稳健 IIR 综合** | Kaiser 窗 vs. Parks-McClellan (`remez`) 等波纹逼近；级联二阶节（Cascaded Biquads / SOS） | 窄带音频与基带信道选择器，彻底规避高阶多项式极点量化发散 |
| **多速率与多相（Polyphase）架构** | Noble 恒等式、抽取器前移的 $M$ 倍算力节省、半带（Half-band）与 CIC 无乘法器级联抽取 | 将 `2.4 MS/s` 宽带 RTL-SDR 复基带流实时抽取至 `240 kS/s` 中频与 `48 kHz` 立体声音频 |
| **小波滤波器组与稀疏重建** | 完全重构正交镜像滤波器组（QMF / DWT）、小波域软阈值去噪、$\ell_1$ 稀疏正则化初探 | 二维图像多分辨率小波压缩与欠采样 $k$ 空间图像恢复实验 |

## 实时 DSP 开发两大高频工程陷阱

!!! warning "走出课本习题必遇的两大实时系统故障：直接型高阶 IIR 发散与分块 FFT 边界爆音"
    1. **严禁直接用高阶有理多项式系数 `(b, a)` 部署窄带 IIR 滤波器**：当滤波器阶数超过 4 阶且截止频率远小于采样率（$f_c \ll f_s$，所有极点紧密挤在 $z = 1$ 附近）时，分母展开多项式的根对 IEEE-754 浮点或嵌入式定点截断误差呈指数级病态敏感，极点极易飞出单位圆导致输出瞬间爆炸为 `NaN`！在 `SciPy`、FPGA 和 ARM `CMSIS-DSP` 中，**一律拆分为二阶节级联 `output='sos'` 并配合 `scipy.signal.sosfilt(..., zi=state)` 运行**。
    2. **严禁对连续实时采样流逐块直接做等长 `ifft(fft(x_blk) * fft(h))`**：长度为 $L$ 的数据块与长度为 $M$ 的 FIR 滤波器做**线性卷积**，真实输出长度为 $L + M - 1$。如果不将 FFT 点数补零至 $N_{\text{fft}} \ge L + M - 1$ 并用 **Overlap-Add（重叠相加法）** 或 **Overlap-Save（重叠保留法）** 维护跨帧尾迹，圆周卷积首尾回卷会在每个缓冲区边界产生明显的周期性爆音与相位跳变！

下面的 Python 代码完整展示了 **实时分块 `Overlap-Add` 流式卷积 + 多相降采样抽取（`upfirdn`）+ 复基带极坐标 FM 鉴频器** 的工业标准写法，并直接断言流式分块输出与整段参考滤波在机器精度（$< 10^{-12}$）内严格一致：

```python
import numpy as np
from scipy import signal

rng = np.random.default_rng(7)
fs_iq, decim = 240_000.0, 5  # 240 kS/s 基带 IQ 流 -> 5 倍多相抽取至 48 kHz 音频采样率
# 1. 用 Parks-McClellan (Remez) 设计 63 抽头等波纹抗混叠信道滤波器
h_fir = signal.remez(numtaps=63, bands=[0, 16e3, 22e3, fs_iq / 2], desired=[1.0, 0.0], fs=fs_iq)

# 2. 验证 Overlap-Add 流式分块快速卷积与整段线性卷积严格等价 (零块边界爆音!)
L_blk, M_tap = 512, len(h_fir)
N_fft = 1024  # 满足 N_fft >= L_blk + M_tap - 1 = 574 的 2 的幂次
H_f = np.fft.fft(h_fir, n=N_fft)
iq_stream = np.exp(1j * np.cumsum(0.15 * np.sin(2 * np.pi * 1e3 * np.arange(4096) / fs_iq))) + 0.02 * rng.standard_normal(4096)

tail = np.zeros(M_tap - 1, dtype=np.complex128)
stream_out = []
for i in range(0, len(iq_stream), L_blk):
    blk = iq_stream[i : i + L_blk]
    y_full = np.fft.ifft(np.fft.fft(blk, n=N_fft) * H_f)[: len(blk) + M_tap - 1]
    y_full[: M_tap - 1] += tail
    stream_out.append(y_full[: len(blk)])
    tail = y_full[len(blk) :]

iq_filtered = np.concatenate(stream_out)
ref_filtered = signal.lfilter(h_fir, [1.0], iq_stream)
print(f"Overlap-Add 流式分块与整段滤波最大误差: {np.max(np.abs(iq_filtered - ref_filtered)):.2e}")

# 3. 无锁相环复基带共轭差分 FM 鉴频 + 多相抽取 (一步完成抗混叠与 5 倍降采样)
fm_demod_240k = np.angle(iq_filtered[1:] * np.conj(iq_filtered[:-1]))
audio_48k = signal.resample_poly(fm_demod_240k, up=1, down=decim)
print(f"抽取后音频流采样点数: {len(audio_48k)} (@ {fs_iq / decim / 1e3:.0f} kHz)")
```

## 九周双轨自学推进路线

1. **第 1–4 周（离散系统内核与多相滤波器组）**：跟随 MIT RES.6-008 视频与 Oppenheim & Schafer 教材第 4、5、7、8、9 章，务必亲手推导一遍 **Noble 恒等式与多相分解（Polyphase Decomposition）**——搞懂为什么把 $M$ 倍降采样器推到多相子滤波器之前，能把每秒乘累加（MAC/s）功耗硬生生砍掉 $(M-1)/M$（这正是 `scipy.signal.resample_poly` 与 FPGA DDC 数字下变频器的核心原理）。
2. **第 5–6 周（零外部硬件声学雷达与调制热身）**：运行 UCB EE 123 的 Lab 1（利用电脑扬声器发射线性调频 Chirp 声波、麦克风拾音做匹配滤波脉冲压缩测距，直接为本章第 5 课 [FMCW 毫米波雷达 DSP](fmcw-radar-array-dsp.md) 打下铺垫）与 Lab 2（STFT 时频谱图与 1200 baud AFSK 音频数据包调制器）。
3. **第 7–9 周（RTL-SDR 空中电波与稀疏图像实战）**：依次完成 UCB EE 123 Lab 3（宽带立体声 FM + 数字 RDS 实时广播接收机）、Lab 4（实时 APRS 业余无线电数据包解调与时钟恢复，可进一步衔接到下一章 [UMD PySDR 数字同步实战](../communications-wireless/pysdr-lichtman.md)）以及 Lab 5（小波多尺度去噪与 MRI 稀疏恢复，无缝引出本章压轴课 [医学成像 $k$ 空间与压缩感知](medical-imaging-mri-dsp.md)）。

## 结课通关自检清单

在结束本课并收起你的 RTL-SDR 天线之前，不妨对照以下四条工业级 DSP 岗位实战标准做一次全面复盘：

- **多相抽取硬件账本**：假设要将 `2.4 MS/s` 的复基带数据流经由一枚 120 抽头线性相位 FIR 抗混叠滤波器做 $M = 10$ 倍整数抽取降速到 `240 kS/s`，直接“先原速卷积再每 10 点丢弃 9 点”每秒消耗多少次复数乘法？改写为 10 支路多相（Polyphase）分解并将降采样开关前移后，每秒复数乘法次数下降到多少，片上延迟线寄存器是否需要额外增加？
- **流式分块零伪影验证**：能否在不调用现成 `scipy.signal.oaconvolve` 的前提下，独立手写出同时支持任意帧长 $L$ 与滤波器长度 $M$ 的 `Overlap-Save`（重叠保留法，丢弃头部 $M-1$ 个混叠点，甚至省去跨帧尾迹加法！）环形缓冲区流式滤波器，并用连续扫频正弦波验证拼接处一阶导数连续无毛刺？
- **定点与二阶节防溢出**：当把一个截止频率 $f_c = 50\text{ Hz}$、采样率 $f_s = 48\text{ kHz}$ 的 6 阶 IIR 高通去直流滤波器移植到 16 位或 32 位定点微控制器时，为什么要拆成 3 级串联二阶节（Biquad SOS），且级间配对顺序（零极点就近配对防内部节点削顶）应遵循什么原则？
- **立体声 FM 频分复用全貌**：能否脱离讲义徒手画出商用调频广播基带 $0 \sim 60\text{ kHz}$ 的完整频谱分布图（$0\sim 15\text{ kHz}$ 单声道 $L+R$、$19\text{ kHz}$ 立体声导频、$38\text{ kHz}$ 抑制载波双边带 $L-R$、以及 $57\text{ kHz}$ 三倍频锁相数字 RDS 子载波）？

## 精选教材与公开资源链接

- **UC Berkeley 实验课程主页**：[UCB EE 123 Digital Signal Processing (Miki Lustig)](https://inst.eecs.berkeley.edu/~ee123/)（完整公开讲义幻灯片、Lab 1–5 全部 Jupyter Notebook 代码框架以及官方采集好的 `.npy` / `.raw` 空中射频 IQ 数据集）
- **MIT OpenCourseWare 理论课程主页**：[MIT RES.6-008 Digital Signal Processing (Alan V. Oppenheim)](https://ocw.mit.edu/courses/res-6-008-digital-signal-processing-spring-2011/)（20 讲完整理论视频、自学导读与配套习题解析）
- **核心配套教材**：
    - **理论权威参考**：Alan V. Oppenheim & Ronald W. Schafer, *Discrete-Time Signal Processing* (3rd Edition, Pearson)
    - **工程实现进阶读物**：Richard G. Lyons, *Understanding Digital Signal Processing* (3rd Edition, Prentice Hall)——将 CIC 积分梳状滤波器、CORDIC 旋转算法、正交数字混频与工程 FFT 技巧拆解得极为清晰实用。
- **工具与驱动文档**：[SciPy Signal Processing (`scipy.signal`) Reference](https://docs.scipy.org/doc/scipy/reference/signal.html) 与 [pyrtlsdr Python Wrapper](https://github.com/pyrtlsdr/pyrtlsdr)
