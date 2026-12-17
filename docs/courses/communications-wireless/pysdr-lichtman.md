# UMD PySDR：软件定义无线电与数字同步实战 (A Guide to SDR and DSP using Python)

> - **开课院校 / 作者**：University of Maryland, College Park（Marc Lichtman，`pysdr.org` 开源交互式教材）
> - **先修要求**：数字信号处理与多速率抽取（[MIT RES.6-008 & UCB EE 123](../signals-dsp/mit-res6008-ee123.md)）、数字通信基带与信号空间（[MIT 6.02 & 6.450](mit-602-6450.md)）
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy`, `Matplotlib`), 可选硬件 `RTL-SDR`（百元级接收）或 `ADI ADALM-Pluto (PlutoSDR)`（全双工收发，`pyadi-iio`）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：50–70 小时（14 章开源交互读本 + 5 个从零手写符号定时恢复、Costas 锁相环与实时 QPSK 收发机项目）

## 课程定位：补齐高校《通信原理》集体跳过的那一半核心工程——同步（Synchronization）

翻开几乎所有传统大学《通信原理》试卷，题目第一句话往往写着：“假设接收机已完成理想的载波同步与位定时同步……”。然而任何真正做过卫星调制解调器、无人机图传基带或 Wi-Fi/5G 物理层芯片的工程师都知道：**在真实无线接收机里，解调判决和译码往往只占 30% 的调试精力，剩下 70% 的汗水全都花在“如何在低信噪比下把未知的到达时刻、采样时钟频偏（SFO）和本振载波频偏/相偏（CFO / Phase Offset）死死锁住”！**

马里兰大学（UMD）教授 **Marc Lichtman** 编写并持续维护的开源在线交互教材 **`PySDR: A Guide to SDR and DSP using Python`（`pysdr.org`）**，正是全网罕见的、不靠拖拽黑盒图形模块（如不看源码直接连 GNU Radio 方块），而是**用几十行干净透明的纯 Python 代码把整套软件无线电前端与同步闭环拆开揉碎讲透**的实战宝典。

学完这门短小精悍的实战课，你将亲手打通从射频天线 SMA 接口一直到恢复出干净星座点与比特帧的每一个工程环节：

- 为什么真实零中频（Direct-Conversion / Zero-IF）射频前端会出现**直流偏置尖峰（DC Spike）**与 **I/Q 幅相不平衡镜像干扰（IQ Imbalance）**？
- 接收机 ADC 采样时钟与发射机符号时钟没有任何物理连线，**Mueller & Müller（M&M）或 Gardner 定时误差检测器**配合分数延迟插值滤波器是如何在软件里自动“追上”最佳眼图张开点的？
- 面对几十 kHz 的晶振载波频偏，为什么要先过**四次方（$s^4(t)$）FFT 粗频偏估计**，再交由**二阶数字 Costas 锁相环**消除残余频偏与相位抖动？

## 软件定义无线电接收机全链路关键技术

| 接收机流水线模块 | 物理损伤来源 | 核心 DSP / 闭环控制算法 |
| :--- | :--- | :--- |
| **IQ 正交零中频前端** | 混频器本振泄漏产生 DC 尖峰；I/Q 两路增益/正交度偏差产生 $-f_0$ 镜像分量；LNA 非线性产生三阶交调 $\text{IIP}_3$ | 低中频偏移调谐（Offset Tuning）避开 DC 区、Gram-Schmidt / 盲自适应 IQ 正交校准 |
| **匹配滤波与眼图成形** | 有限带宽矩形脉冲拖尾引发严重码间串扰（ISI）与带外邻道泄漏（ACLR） | 收发配对**根升余弦（RRC）**滤波（滚降因子 $\beta \in [0.2, 0.5]$），兼顾零 ISI 与白噪声最优 SNR |
| **符号定时恢复（Timing Sync）** | 收发两侧晶振采样率偏差（ppm 级 SFO）及无线传播未知小数符号延迟 $\tau \in [0, T_{\text{sym}})$ | 多相滤波器组 / 三次 Farrow 分数插值 + **Mueller & Müller**（判决导向）或 **Gardner**（每符号 2 点非判决导向）闭环 |
| **载波频偏与相位恢复（Carrier Sync）** | 本振晶振误差与多普勒频移导致星座图按 $e^{j(2\pi \Delta f t + \theta_0)}$ 连续高速旋转 | QPSK 四次方去调制 $\mathcal{F}\{r^4[n]\}$ 粗频偏捕获 + **二阶比例积分（PI）Costas 环**细频偏/相位锁定 + 差分编码或帧头解 $\pi/2$ 相位模糊 |

## SDR 实时链路调通三大实战避坑指南

!!! warning "调软件无线电 QPSK 收发机必踩的三个真实硬件大坑"
    1. **颠倒“符号定时恢复”与“精细 Costas 载波锁相”的先后顺序，或忽略粗频偏捕获范围**：二阶 Costas 环的鉴相误差曲线以 $\pi/2$（QPSK）为周期，捕获带宽通常只有符号率的 $1\% \sim 3\%$。若载波频偏 $\Delta f$ 较大，不仅 Costas 环会周期滑周（Cycle Slip）无法锁定，连前面匹配滤波器的复数包络都会失配衰减！工业级顺序应当是：**粗频偏估计与频移补偿（$r[n]e^{-j2\pi\hat{f}_c n/f_s}$，放在匹配滤波之前！）→ 接收匹配 RRC 滤波 → 符号定时恢复（插值降采样到 1 sample/symbol）→ 1 sps 精细 Costas 环锁相**。
    2. **以为 Costas 环锁死后出来的 QPSK 比特直接就是对的（漏掉 $90^\circ$ 四重相位模糊！）**：QPSK 星座具有 $\pi/2$ 旋转对称性——Costas 环稳定锁在 $0^\circ, 90^\circ, 180^\circ, 270^\circ$ 四个平衡点中的任何一个都同样满足鉴相误差为零！如果不加**已知巴克码/Zadoff-Chu 帧同步头（Unique Word）旋转校准**或差分编码，你有 $75\%$ 的概率解出全乱码比特流。
    3. **在 `PlutoSDR` 全双工自环或双机测试中把 TX 发射数字幅度推满 `1.0`**：DAC 与射频功率放大器一旦进入 1 dB 压缩点饱和区，RRC 脉冲包络的高峰均比（PAPR）峰值会被硬削顶，频谱两侧立刻长出高耸的三阶交调肩部（Spectral Regrowth），眼图闭合且 EVM 恶化。数字基带发射满幅建议控制在 `0.5 ~ 0.7` 并配合合适的硬件衰减器或拉远天线距离（防近场接收 LNA 过载饱和）。

## Python 实战：从含采样偏置、载波频偏与相偏的失真波形中闭环恢复 QPSK 星座

下面的纯 `NumPy` 脚本完整复现了 `PySDR` 第 7–8 章最核心的**“四次方粗频偏校正 + Mueller & Müller 分数插值符号定时环 + 二阶 QPSK Costas 载波锁相环 + 帧头解 $90^\circ$ 相位模糊”**全链路接收机，零误码恢复出经历任意分数采样延迟与大载波频偏的 QPSK 数据帧：

```python
import numpy as np

rng = np.random.default_rng(108)
sps, fs = 8, 80_000.0  # 符号率 Rs = 10 kSym/s, 采样率 fs = 80 kS/s (8 samples/symbol)

# 1. 构造含 40 符号环路锁定前导 + 32 符号已知同步头 (Unique Word) + 600 随机载荷符号的 QPSK 帧
warmup = np.exp(1j * (np.pi / 4.0 + (np.pi / 2.0) * rng.integers(0, 4, size=40)))
uw_syms = np.exp(1j * (np.pi / 4.0 + (np.pi / 2.0) * rng.integers(0, 4, size=32)))
payload_syms = np.exp(1j * (np.pi / 4.0 + (np.pi / 2.0) * rng.integers(0, 4, size=600)))
tx_syms = np.concatenate([warmup, uw_syms, payload_syms, np.zeros(8)])

# RRC 脉冲成形抽头 (beta = 0.35)
t_f = np.arange(-48, 49, dtype=np.float64) / sps
h_rrc = np.sinc(t_f) * np.cos(np.pi * 0.35 * t_f) / np.where(np.isclose(1 - (0.7 * t_f) ** 2, 0), 1e-12, 1 - (0.7 * t_f) ** 2)
h_rrc /= np.sqrt(np.sum(h_rrc**2))

up = np.zeros(len(tx_syms) * sps, dtype=np.complex128)
up[::sps] = tx_syms
tx_bb = np.convolve(up, h_rrc, mode="same")

# 2. 注入真实射频信道损伤: 未知分数采样延迟 (+3.35 samples)、大载波频偏 (+1,235 Hz = 12.35% 符号率!)、随机初相 (1.9 rad) 与 AWGN
t_sec = np.arange(len(tx_bb)) / fs
idx_shift = np.arange(len(tx_bb)) - 3.35
delayed = np.interp(idx_shift, np.arange(len(tx_bb)), tx_bb.real, left=0, right=0) + 1j * np.interp(idx_shift, np.arange(len(tx_bb)), tx_bb.imag, left=0, right=0)
rx_raw = delayed * np.exp(1j * (2 * np.pi * 1235.0 * t_sec + 1.9)) + 0.08 * (rng.standard_normal(len(tx_bb)) + 1j * rng.standard_normal(len(tx_bb)))

# 3. 第四次幂 (r^4) 高分辨率 FFT 粗频偏捕获 (放在匹配滤波前!)
n_fft = 65536
freqs4 = np.fft.fftshift(np.fft.fftfreq(n_fft, d=1.0 / fs))
cfo_coarse = freqs4[np.argmax(np.abs(np.fft.fftshift(np.fft.fft(rx_raw**4, n=n_fft))))] / 4.0
rx_cfo_corr = rx_raw * np.exp(-1j * 2 * np.pi * cfo_coarse * t_sec)
rx_mf = np.convolve(rx_cfo_corr, h_rrc, mode="same")

# 4. 16 相插值 + 联合二阶 QPSK Costas 载波解旋与判决导向 Mueller & Müller (M&M) 符号定时恢复环
grid_16x = np.linspace(0, len(rx_mf) - 1, len(rx_mf) * 16)
rx_16x = np.interp(grid_16x, np.arange(len(rx_mf)), rx_mf.real) + 1j * np.interp(grid_16x, np.arange(len(rx_mf)), rx_mf.imag)
mu, i_in = 0.0, 0
phase, freq = 0.0, 0.0
alpha, beta_loop = 0.12, 0.004
out_syms, out_rail = [], []
while i_in + int(mu * 16) < len(rx_16x) and i_in < len(rx_mf) - sps:
    # 先由 Costas NCO 消除残余初相/频偏，再送入判决导向 M&M 切片器以免象限跨越污染定时误差!
    v = rx_16x[i_in * 16 + int(mu * 16)] * np.exp(-1j * phase)
    rail = (np.sign(v.real) + 1j * np.sign(v.imag)) / np.sqrt(2.0)
    out_syms.append(v)
    out_rail.append(rail)
    p_err = np.sign(v.real) * v.imag - np.sign(v.imag) * v.real
    freq += beta_loop * p_err
    phase += freq + alpha * p_err
    if len(out_syms) >= 3:
        mm_err = np.real(np.conj(out_rail[-1]) * out_syms[-2] - np.conj(out_rail[-2]) * out_syms[-1])
        mu += sps - 0.30 * mm_err
    else:
        mu += sps
    i_in += int(np.floor(mu))
    mu -= np.floor(mu)
syms_locked = np.array(out_syms)

# 5. 滑动互相关定位 32 符号 Unique Word 起始边界并消除 Costas 90° 四重相位模糊
corrs = [np.vdot(uw_syms, syms_locked[off : off + 32]) for off in range(25, 55)]
best_idx = int(np.argmax(np.abs(corrs)))
best_off = 25 + best_idx
rot_ambig = np.exp(-1j * (np.round(np.angle(corrs[best_idx]) / (np.pi / 2.0)) * (np.pi / 2.0)))
rx_payload = syms_locked[best_off + 32 : best_off + 32 + 600] * rot_ambig

qpsk_slice = lambda z: (np.sign(z.real) + 1j * np.sign(z.imag)) / np.sqrt(2.0)
ser_payload = np.mean(np.abs(qpsk_slice(rx_payload) - payload_syms) > 1e-3)
print(f"粗频偏捕获: {cfo_coarse:.2f} Hz (真值 1235.00 Hz) | 定时+Costas+UW 锁定后 600 载荷符号误符号率 SER: {ser_payload:.5f}")
```

## 自学与空中电波实验推进计划

1. **第 1–2 周（IQ 采样、频域噪声与脉冲成形）**：在线通读 `pysdr.org` 的 *Frequency Domain*、*IQ Sampling*、*Pulse Shaping* 与 *Noise and dB* 四章，把书里的每一段嵌入式交互 Python 代码复制到本地 Jupyter Notebook 里运行，动手画出一幅干净的 RRC 过采样眼图。
2. **第 3–4 周（攻克定时恢复与载波锁相双环）**：精读 *Synchronization*、*Multipath Fading* 与 *Link Budgets* 章节。基于上方脚本把噪底慢慢调高、把频偏调大、甚至叠加上两个符号周期衰减反射径，测试你的 M&M 定时环与 Costas 环分别在多少 dB $E_s/N_0$ 下失锁滑周。
3. **第 5 周（真实 SDR 硬件空中收发闭环）**：如果你拥有一台 **ADI ADALM-Pluto（`PlutoSDR`）**，按照书末 *PlutoSDR in Python (`pyadi-iio`)* 章节，在 915 MHz ISM 免许可频段用两根鞭状天线把你打包好的 QPSK 文本消息真正发射到房间空气中，在另一端缓冲区里实时跑通同步与帧头检测打印出 ASCII 字符串——完成这一刻，你就真正跨过了通信算法工程师的实战门槛。

## 结课通关自检清单

- **本振频偏与采样钟频偏解耦判别**：在观察匹配滤波后的 QPSK 星座散点图时，如果看到四个星座点拖成了**匀速旋转的四个完整圆环**，和看到星座点没有旋转却**周期性地向原点弥散塌缩成一团乱麻再重新聚拢**，这两种截然不同的现象分别是由载波频偏（CFO）还是采样时钟频偏（SFO）引起的？
- **四次方去调制的信噪比门限**：为什么对含噪 QPSK 波形取四次方 $r^4[n]$ 能把四个象限的调制相位 $(2k+1)\pi/4$ 统一折叠到 $\pi$ 从而暴露出 $4\Delta f$ 单音尖峰，但在极低信噪比（如 $E_s/N_0 < 0\text{ dB}$）下四次方运算产生的“信号乘噪声”与“噪声四次方”交叉项为何会引发粗频偏捕获崩溃？

## 精选教材与开源参考资源

- **官方免费开源交互式教材**：[PySDR: A Guide to SDR and DSP using Python (Marc Lichtman, UMD)](https://pysdr.org/)（支持英文等多语种在线阅读，配丰富动态矢量动画与可复制代码）
- **教材开源仓库与示例源码**：[pysdr/pysdr GitHub Repository](https://github.com/pysdr/pysdr)
- **进阶数字接收机同步专著（工业界芯片设计标准案头书）**：
    - Michael Rice, *Digital Communications: A Discrete-Time Approach* (Pearson)——把离散时间分数插值滤波器（Farrow 结构）、二阶数字锁相环阻尼系数 $\zeta$ 与环路自然频率 $\omega_n$ 到比例积分增益 $(K_p, K_i)$ 的精确闭式映射讲得最为透彻的工程教材。
    - Heinrich Meyr, Marc Moeneclaey, & Stefan A. Fechtel, *Digital Communication Receivers: Synchronization, Channel Estimation, and Signal Processing* (Wiley)——基带同步芯片架构师深入查阅定时抖动克拉美-罗界（MCRB）的权威专著。
- **硬件驱动与开源无线电生态**：[ADI `pyadi-iio` PlutoSDR Python Interface](https://analogdevicesinc.github.io/pyadi-iio/) 与 [GNU Radio Tutorials Wiki](https://wiki.gnuradio.org/index.php/Tutorials)
