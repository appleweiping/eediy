# MIT RES.6-008 & UCB EE 123：数字信号处理 (Digital Signal Processing)

> - **开课院校 / 授课教师**：MIT（Alan V. Oppenheim）& UC Berkeley（Miki Lustig）
> - **先修要求**：信号与系统（MIT RES.6-007 / UCB EE 120）、线性代数、Python 科学计算基础
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy.signal`, `PyWavelets`), Jupyter Notebook, 百元级 USB `RTL-SDR` 软件无线电接收机 + 天线
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：85–110 小时（20 讲理论视频 + 6 个全链路 Jupyter / RTL-SDR 实时射频解调实验）

## 课程定位：从离散圣经理论直达百元 RTL-SDR 空中电波解调

很多同学学完校内《数字信号处理（DSP）》，满脑子只剩下蝶形运算连线图和双线性变换代换公式，一旦给出一串来自 ADC 或声卡的实时采样流，却连“如何设计低算力多速率抽取链路”“为什么分块实时滤波边缘全是爆音”都答不上来。

本指南推荐采用**“MIT 殿堂级理论内核 + Berkeley 空中电波实战”**双轨合璧方案：

1. **理论主轴（MIT RES.6-008 +《离散时间信号处理》Oppenheim & Schafer）**：吃透离散时间系统的底层骨架——全通系统与最小相位分解、双线性变换频率预畸变（Pre-warping）、FIR 等波纹最优滤波器（Parks-McClellan / Remez 交换算法）、多相（Polyphase）多速率抽取与插值架构，以及量化字长效应与过采样 `ΔΣ`（Delta-Sigma）噪声整形。
2. **实验主轴（UC Berkeley EE 123，Miki Lustig 主讲）**：全网公认最好玩的硬核 DSP 实验课！只需花约 150–250 元人民币购买一支基于 RTL2832U 的 **USB RTL-SDR 电视棒**，就能在 Jupyter Notebook 里直接捕获你窗外真实空中的无线电 IQ 采样流，亲手编写多级抽取滤波器解调 **商业立体声调频广播（FM Broadcast + RDS 台标子载波）**、解码 **1200 baud AFSK 业余无线电数据包（APRS / 国际空间站信标）**，并在最后完成基于小波变换与压缩感知（Compressed Sensing）的稀疏图像重构！

## 核心架构与工程实战精要

| 核心板块 | 关键算法与硬件约束 | UCB EE 123 对应实战项目 |
| :--- | :--- | :--- |
| **实时流式卷积与 FFT** | 圆周卷积混叠消除、Overlap-Add / Overlap-Save 分块流水线、STFT 时频谱图 | 声纳超声测距（笔记本扬声器发射 Chirp 脉冲并匹配滤波测距） |
| **FIR 与 IIR 滤波器综合** | Kaiser 窗法 vs. Parks-McClellan (`remez`) 等波纹最优逼近；双线性变换与二阶节（SOS）级联 | 音频与基带信道选择器，消除高阶直接型 IIR 极点量化发散 |
| **多速率与多相（Polyphase）架构** | Noble 恒等式、先滤波还是先降采样的算力飞跃、CIC / 半带（Half-band）抽取链 | 从 `2.4 MS/s` 宽带 RTL-SDR 采样流高效抽取至 `240 kS/s` 与 `48 kHz` 音频流 |
| **时频小波与稀疏恢复** | 离散小波变换（DWT）滤波器组、软阈值去噪、L1 正则化压缩感知重构 | 核磁共振（MRI）欠采样图像恢复（Lustig 教授本人的看家绝活） |

## 资深 DSP 工程师避坑备忘录

!!! danger "两大工业级 DSP 致命陷阱：直接型高阶 IIR 与整块 `fft` 拼接爆音"
    1. **永远不要用高阶传递函数 `(b, a)` 直接实现窄带 IIR 滤波器！** 当阶数超过 4 阶或截止频率远低于采样率（`f_c << f_s`）时，分母多项式系数对浮点/定点舍入误差极度病态敏感，极点极易飞出单位圆导致输出瞬间溢出为 `NaN`。在 `SciPy` 和嵌入式 C（CMSIS-DSP）中，**一律使用二阶节级联 `output='sos'` 配合 `scipy.signal.sosfilt`**。
    2. **永远不要对连续实时数据块直接做等长 `IFFT(FFT(x) * FFT(h))`！** 长度 `N` 的信号与长度 `M` 的 FIR 冲激响应做线性卷积，输出长度为 `N + M - 1`；若不补零至 `>= N + M - 1` 并维护跨帧状态（`Overlap-Add` / `Overlap-Save` 或 `sosfilt(..., zi=state)`），圆周卷积首尾卷绕会在每个音频块边界产生周期性咔哒爆音！

下面是一个与 UCB EE 123 Lab 3 一脉相承的 **Parks-McClellan 等波纹 FIR 设计 + FM 鉴频核心代码骨架**，展示了如何用极简复数共轭差分完成无锁相环的高效 FM 解调：

```python
import numpy as np
from scipy import signal

# 1. 用 Parks-McClellan (Remez) 设计 64 抽头等波纹信道低通滤波器 (fs = 240 kHz, 通带 80 kHz, 阻带 105 kHz)
h_lpf = signal.remez(numtaps=64, bands=[0, 80e3, 105e3, 120e3], desired=[1, 0], fs=240e3)

# 2. 极简复基带正交鉴频器 (Polar Discriminator): arg(z[n] * conj(z[n-1])) 正比于瞬时频偏!
def fm_demodulate_iq(iq_samples: np.ndarray) -> np.ndarray:
    iq_chan = signal.lfilter(h_lpf, [1.0], iq_samples)
    return np.angle(iq_chan[1:] * np.conj(iq_chan[:-1]))
```

## 高效自学路线规划

1. **理论筑基（第 1–4 周）**：跟着 MIT RES.6-008 视频与《Discrete-Time Signal Processing》第 4、5、7、8、9 章，彻底搞懂采样率变换的多相分解（为什么把 `M` 倍抽取移到滤波器抽头之前能直接省掉 `(M - 1)/M` 的乘法器功耗！）以及最小相位系统的群时延最小性质。
2. **无硬件热身（第 5–6 周）**：克隆或下载 UCB EE 123 的 Lab 1（笔记本声卡超声脉冲压缩雷达）与 Lab 2（DFT / STFT 时频分析与 AFSK 软件调制器），仅凭电脑自带麦克风与扬声器即可跑通真实物理声波收发。
3. **RTL-SDR 空中实战（第 7–9 周）**：插上 RTL-SDR，依次攻克 EE 123 Lab 3（宽带 FM 广播 + 19 kHz 导频提取 + 38 kHz 双边带立体声 L-R 解调 + 57 kHz 数字 RDS 解码）、Lab 4（实时 APRS 业余无线电数据包接收机）与 Lab 5（小波图像压缩与稀疏重构）。当你第一次从自己写的几十行 Python 滤波器里听见清晰的本地立体声广播电台时，DSP 就彻底融进你的血液了。

## 精选教材与公开资源链接

- **UC Berkeley 实验神课主页**：[UCB EE 123 Digital Signal Processing (Miki Lustig)](https://inst.eecs.berkeley.edu/~ee123/)（完整公开讲义幻灯片、Lab 1–5 全部 Jupyter Notebook 框架与测试离线 IQ 数据集——即使暂时没买 RTL-SDR 硬件也能用官方采集好的 `.npy` / `.raw` 基带文件跑完所有实验！）
- **MIT OpenCourseWare 理论主页**：[MIT RES.6-008 Digital Signal Processing (Alan V. Oppenheim)](https://ocw.mit.edu/courses/res-6-008-digital-signal-processing-spring-2011/)（20 讲大师级视频、学习指南与习题解答）
- **权威教科书**：
    - **DSP 圣经**：Alan V. Oppenheim & Ronald W. Schafer, *Discrete-Time Signal Processing* (3rd Edition, Pearson)
    - **工程师实战口碑神书**：Richard G. Lyons, *Understanding Digital Signal Processing* (3rd Edition, Prentice Hall)——把多速率 CIC 滤波器、CORDIC、正交混频与 FFT 小窍门讲得通透无比。
- **核心工具文档**：[SciPy Signal Processing (`scipy.signal`) Reference](https://docs.scipy.org/doc/scipy/reference/signal.html) 与 [pyrtlsdr Python Wrapper](https://github.com/pyrtlsdr/pyrtlsdr)
