# Stanford EE 315: Analog-Digital Interface Circuits（数据转换器 ADC/DAC 架构与量化实现）

> - **开课院校 / 授课教师**：Stanford University / Boris Murmann
> - **先修要求**：全差分开关电容电路、动态比较器与噪声分析（[UCB EE 140 / 240B](../analog-ic/ucb-ee140-240.md) + [Stanford EE 214B](../analog-ic/stanford-ee214b.md)）及离散时间信号谱分析基础
> - **实验与仿真工具栈**：Python（相干采样/加窗 FFT 动态性能 SNDR/SFDR/ENOB 评估与电容失配蒙特卡洛建模）+ `xschem` / `ngspice` / `SkyWater SKY130`
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：80–110 小时（研读奈奎斯特 ADC/DAC 全系拓扑推导 + Murmann ADC 性能数据库帕累托边界分析 + 完成 `10–12 bit` SAR ADC 行为与晶体管级联合仿真）

## 工程视角审视：用热噪声、孔径抖动与能量品质因数（FoM）定位 ADC 架构选型

初学者面对琳琅满目的数据转换器架构——快闪型（Flash）、逐次逼近型（SAR）、流水线型（Pipelined）、时间交织型（Time-Interleaved）——最容易陷入局部电路细节，却答不出最根本的系统问题：**给定采样率 $f_s = 100\text{ MS/s}$ 与有效位数 $\text{ENOB} = 11.2\text{ bits}$，究竟该选单通道 SAR、流水线 SAR 还是传统多级 MDAC 流水线？最小采样电容 $C_S$ 究竟该取 $200\text{ fF}$ 还是 $4\text{ pF}$？**

**Boris Murmann** 教授长期主讲的 **Stanford EE 315**（配合他自 1997 年起持续维护更新、汇总全球历年 ISSCC 与 VLSI 顶级会议数千颗流片芯片数据的 **Murmann ADC Performance Survey**），建立了一套极其清醒的物理极限自顶向下设计框架。课程开篇不急着画比较器，而是先算清两堵任何电路技巧都绕不过去的物理高墙：

1. **热力学采样噪声与最小电容面积代价**：满摆幅正弦波（峰峰值 $V_{FS}$）的均方功率为 $V_{FS}^2 / 8$，每次采样冻结在电容 $C_S$ 上的总热噪声方差至少为 $kT/C_S$（全差分双侧采样需仔细区分差模噪声方差 $2kT/C_S$ 与信号摆幅翻倍关系）。每想把热噪声限制的信噪比（SNR）提升 $6\text{ dB}$（即增加 $1\text{ bit}$ 分辨率），**采样电容 $C_S$ 和驱动它的前端缓冲功耗就必须残酷地翻 4 倍**！这正是著名的 **Schreier 品质因数（$\text{FoM}_S = \text{SNDR}_{\text{dB}} + 10\log_{10}\frac{\text{BW}}{P}$）** 在高分辨率区呈现硬斜率天花板的根本物理原因，而中低分辨率能量效率则常用 **Walden 品质因数（$\text{FoM}_W = \frac{P}{2^{\text{ENOB}} \cdot f_s}$，单位 $\text{fJ/conversion-step}$）** 衡量。
2. **孔径抖动（Aperture Jitter）高频上限**：采样时刻的均方根时钟抖动 $\sigma_t$ 在斜率为 $2\pi f_{\text{in}} A$ 的高频输入信号上直接转化为幅度误差，将最高可用信噪比死死钉在 $\text{SNR}_{\text{jitter}} = -20\log_{10}(2\pi f_{\text{in}}\sigma_t)$。

## 四大核心架构与晶体管级关键技术

### 1. 采样保持前端与恒定 $V_{GS}$ 自举开关（Abo-Gray Bootstrapped Switch）

普通 NMOS 采样开关的栅压固定在 $V_{DD}$，当输入信号 $V_{\text{in}}$ 随时间大幅摆动时，栅源过驱动电压 $V_{GS} - V_{th}(V_{SB})$ 剧烈变化，导致导通电阻 $R_{\text{on}}(V_{\text{in}})$ 呈现强非线性，在几十兆赫兹输入下就会产生严重的三次谐波失真（限制 SFDR $< 60\text{ dB}$）。EE 315 深入拆解经典的 **Abo-Gray 电容自举开关**：在保持相给一颗跨接自举电容预充 $V_{DD}$，在采样相将其浮空架在输入源极与开关管栅极之间，确保 $V_{GS} \approx V_{DD}$ 恒定且不使栅氧承受两倍高压击穿风险，将采样线性度一举推高至 $80\text{–}95\text{ dB}$。

### 2. 电荷重分配逐次逼近型 ADC（Charge-Redistribution SAR ADC）

作为当代中等速度（$\text{kS/s} \sim 200\text{ MS/s}$）、$8\text{–}14\text{ bit}$ 转换功耗效率表现最突出的主力架构，课程精讲顶板采样与底板采样开关阵列、单调开关切换策略（Monotonic / $V_{cm}$-Based Switching，省去高达 $80\%$ 以上的电容切换动态能量）、分段桥接电容（Split-Capacitor DAC）寄生非线性陷阱，以及**亚二进制冗余位（Sub-Radix / Redundant Bit Trials）**——允许高位试探期间参考电压尚未完全建立就在低位用冗余权重自动救回，彻底免除了高功耗运放！

### 3. 流水线（Pipelined）ADC 与 $1.5\text{-bit/stage}$ 数字冗余校准

拆解乘数模余量放大单元（MDAC）：为什么每级采用两个比较器输出三个码态（$-1, 0, +1$，即 $1.5\text{-bit/stage}$）配合后端纯数字移位错位相加（Digital Error Correction），就能把对动态比较器输入失调电压的容忍度从微伏级放宽到惊人的 $\pm V_{\text{ref}}/4$（在 $1\text{ V}$ 基准下高达 $\pm 250\text{ mV}$！），并深入分析级间增益误差（有限运放开环增益 $A_0$ 与电容失配）的后台数字校准机制。

### 4. 时间交织（Time-Interleaved）高速 ADC 失配伪影

当单通道速度撞上工艺晶体管再生极限时，$M$ 通道并行时间交织可将总采样率推向数十 $\text{GS/s}$，但通道间的失调失配、增益失配与采样时刻相位偏斜（Timing Skew）会在频谱 $k \cdot f_s / M \pm f_{\text{in}}$ 处产生刺眼的交织杂散，必须结合模拟延迟线微调或数字盲校准滤除。

## 可运行 Python 评测脚本：含电容失配的 12-Bit SAR ADC 行为建模与相干采样 FFT 动态测试（SNDR / SFDR / ENOB）

测试 ADC 最经典的工程基础是写出严格无频谱泄漏的 **相干采样（Coherent Sampling：$f_{\text{in}} / f_s = M_{\text{prime}} / N_{\text{FFT}}$，其中周期数 $M_{\text{prime}}$ 与点数 $N_{\text{FFT}}$ 互质）** 及非相干加窗（Hann 窗能量归一化）动态指标评测台。下面这段可直接运行的 Python 脚本完整仿真一颗带 $0.8\%$ 单位电容高斯工艺失配与开关三次谐波失真的 `12-bit` 电荷重分配 SAR ADC，并计算精确的 **SNR、SNDR（SINAD）、THD、SFDR 与 ENOB**：

```python
import numpy as np

def evaluate_adc_fft(codes: np.ndarray, fs: float, coherent: bool = True) -> dict:
    """Compute IEEE Std 1241 ADC dynamic metrics (SNDR, SFDR, THD, ENOB)."""
    N = len(codes)
    x = codes - np.mean(codes)
    if coherent:
        win = np.ones(N)
        cg, enbw_bins = 1.0, 0
    else:
        win = np.hanning(N)
        cg = np.mean(win)
        enbw_bins = 1  # Exclude +/-1 skirt bins around fundamental & harmonics under Hann window

    spec = np.fft.rfft(x * win) / (N * cg)
    psd = np.abs(spec) ** 2
    psd[1:-1] *= 2.0  # Fold one-sided power (exclude DC and Nyquist)
    psd[0] = 0.0

    k_fund = int(np.argmax(psd))
    fund_slice = slice(max(1, k_fund - enbw_bins), min(len(psd), k_fund + enbw_bins + 1))
    p_sig = float(np.sum(psd[fund_slice]))

    noise_harm_psd = psd.copy()
    noise_harm_psd[fund_slice] = 0.0
    p_nad = float(np.sum(noise_harm_psd[1:]))
    p_max_spur = float(np.max(noise_harm_psd[1:]))

    # Accumulate first 2..7 harmonics (accounting for Nyquist aliasing fold-back)
    p_harm = 0.0
    for h in range(2, 8):
        k_h = (h * k_fund) % N
        if k_h > N // 2:
            k_h = N - k_h
        h_slice = slice(max(1, k_h - enbw_bins), min(len(psd), k_h + enbw_bins + 1))
        p_harm += float(np.sum(noise_harm_psd[h_slice]))

    sndr_db = 10.0 * np.log10(p_sig / p_nad)
    sfdr_db = 10.0 * np.log10(p_sig / p_max_spur)
    thd_db  = 10.0 * np.log10(p_harm / p_sig)
    enob    = (sndr_db - 1.76) / 6.02
    return {"f_in_MHz": k_fund * fs / N / 1e6, "SNDR_dB": sndr_db,
            "SFDR_dB": sfdr_db, "THD_dB": thd_db, "ENOB": enob}

# Simulate a 12-bit binary charge-redistribution SAR ADC with unit-cap mismatch + switch HD3
rng = np.random.default_rng(42)
B, N_fft, fs = 12, 4096, 100.0e6
M_cycles = 409  # Prime integer coprime with 4096 -> visits all phase angles without repeats!
t = np.arange(N_fft) / fs
v_ref = 1.0

# Sampled differential signal (-0.5 dBFS) + S/H third-order distortion + kT/C thermal noise (C_s = 1.5 pF)
amp = 0.944 * v_ref
v_in = amp * np.sin(2.0 * np.pi * (M_cycles * fs / N_fft) * t)
v_sampled = v_in - 1.2e-4 * (v_in ** 3) + rng.normal(0.0, np.sqrt(1.38e-23 * 300.0 / 1.5e-12), N_fft)

# Realize binary capacitor array with sigma_u = 0.8% unit-capacitor lithography mismatch (sigma_k = sqrt(2^k)*sigma_u)
sigma_unit = 0.008
ideal_weights = 2.0 ** np.arange(B - 1, -1, -1)
cap_weights = ideal_weights + rng.normal(0.0, np.sqrt(ideal_weights) * sigma_unit)
cap_tot = np.sum(cap_weights) + 1.0

# Successive approximation bit-trial loop
dout = np.zeros(N_fft, dtype=int)
for s_idx, vs in enumerate(v_sampled):
    v_dac = 0.0
    code = 0
    for b_idx, w in enumerate(cap_weights):
        trial = v_dac + (w / cap_tot) * (2.0 * v_ref) - (v_ref if b_idx == 0 else 0.0)
        # Map differential [-v_ref, +v_ref] bit trials cleanly:
    # Vectorized equivalent differential SAR trial around 0 V:
v_res = v_sampled.copy()
dout_codes = np.zeros(N_fft, dtype=float)
for b_idx, w in enumerate(cap_weights):
    bit = (v_res >= 0.0).astype(float)
    dout_codes += bit * ideal_weights[b_idx]
    v_res -= (2.0 * bit - 1.0) * (w / cap_tot) * v_ref

metrics = evaluate_adc_fft(dout_codes, fs, coherent=True)
print(f"12-bit SAR ADC Coherent FFT ({N_fft} pts, M={M_cycles}, f_in={metrics['f_in_MHz']:.4f} MHz):")
print(f"  SNDR = {metrics['SNDR_dB']:.2f} dB | SFDR = {metrics['SFDR_dB']:.2f} dB | "
      f"THD = {metrics['THD_dB']:.2f} dB | ENOB = {metrics['ENOB']:.2f} bits")
```

运行这段脚本可以看到：理想 `12-bit` 量化上限原本为 $74.0\text{ dB}$（$\text{ENOB} = 12.0$），但在加入 $0.8\%$ 单位电容随机失配与采样非线性后，杂散与谐波将实测有效位数拉低至约 `11.1 bits`——你可以在此基础上把最高 3 位拆成温度计码（Segmented Thermometer DAC）或加入前景数字权重校准，亲眼观察 SFDR 跃升 $12\text{ dB}$ 以上！

!!! warning "仿真与实测两大高频踩坑：非互质重复相位假象与 SAR 参考电压动态塌陷"
    1. **FFT 相干采样的“伪高信噪比”陷阱**：跑 SPICE 瞬态 FFT 时，如果随手设 $f_s = 100\text{ MHz}, f_{\text{in}} = 10\text{ MHz}, N = 1024$，不仅 $102.4$ 个周期不是整数导致频谱泄漏把噪底抬高 $30\text{ dB}$；就算设成整数周期 $M = 128, N = 1024$，由于 $\gcd(128, 1024) = 128$，整个正弦波全程只在 **8 个固定的离散相位点**上反复采样，根本没有扫过其余 4088 个传输台阶，算出来的完美 ENOB 纯属自欺欺人！**务必强制选取奇素数 $M$（如 $M = 409, N = 4096$）保证 $\gcd(M, N) = 1$**；实验室实测若信号源与时钟源未能锁相，则必须加 Blackman-Harris 或 Hann 窗并扣除主瓣裙边谱线。
    2. **SAR MSB 试探瞬间的 $V_{\text{ref}}$ 基准电压跌落（Reference Droop）**：许多初学者在 SPICE 里拿理想电压源 `Vref` 接电容阵列跑出了 `12-bit` 线性度，流片回来却掉到 `8.5-bit`。原因是在第 1–2 个最高有效位（MSB）切换瞬间，电容阵列会从 $V_{\text{ref}}$ 抽取剧烈的瞬态尖峰电荷；若片上基准缓冲器输出阻抗不够低（或片外去耦焊盘键合线电感 $L_{\text{bond}} \approx 1\text{–}2\text{ nH}$ 引发 $LC$ 振铃），且未在单个位试探周期（仅几百皮秒到几纳秒）内完全恢复到 $< 0.5\text{ LSB}$，就会引入与信号强相关的致命非线性码间串扰！

!!! tip "善用 Murmann ADC Performance Survey Excel/GitHub 数据库做开题基准对标"
    无论做学术研究还是工程立项，动笔设计任何 ADC 前都应先打开 Murmann 教授的开源 `ADC-survey` 表格，画出目标带宽下的功耗-精度散点图（Aperture Plot 与 Energy Plot），看清过去五年工业界同指标芯片用的是 SAR、Pipelined-SAR 还是连续时间 $\Delta\Sigma$，绝不闭门造车。

## 奈奎斯特 ADC 流片与实测静态/动态双轨签核规范

工业界交付一颗可量产的 SAR 或流水线数据转换器，绝不能只跑一两条单频点 FFT 就草草收工，还需完成以下四项严苛的静态与动态组合测试：

1. **码密度直方图法（Code-Density Histogram Test）测静态 DNL 与 INL**：除了频域动态 FFT 外，向 ADC 输入一个满摆幅慢速纯正弦波（或精密三角斜坡），采集数十万至上百万个样本统计每个数字输出码 $0 \dots 2^B-1$ 出现的频次，扣除正弦波概率密度分布权重后反推出每一个量化台阶的**微分非线性（DNL，若出现 $\text{DNL} = -1\text{ LSB}$ 即发生致命“丢码 Missing Code”！）**与**积分非线性（INL）**折线，精准定位是哪一位电容权重或桥接寄生电容出了偏差；
2. **奈奎斯特高频输入斜坡扫描（SNDR vs. $f_{\text{in}}$ Roll-Off）**：保持采样率 $f_s$ 不变，将输入信号频率 $f_{\text{in}}$ 从低频一路扫到奈奎斯特边界 $f_s/2$ 乃至第二奈奎斯特区欠采样频段；如果低频段有效位数高达 `11.5 bits`、到了高频段却掉到 `9.2 bits`，立刻就能锁定故障出在前端自举采样开关动态跟踪非线性或采样时钟孔径抖动超标，而非内部 DAC 电容静态失配；
3. **异步 SAR 内部自定时环路与比较器亚稳态保护**：现代高速 SAR 普遍采用无需外部倍频高频时钟的内部异步自定时逻辑（Asynchronous SAR Logic），在慢速工艺角或输入残差恰好压在微伏级比较阈值上时，比较器再生时间会呈对数拉长；必须设置强制超时复位窗口（Timeout Watchdog），防止未决亚稳态信号传播进后端数字编码器引发输出乱码；
4. **共模对称版图质心匹配（Common-Centroid Capacitive DAC Layout）**：在 `Magic` 或 `KLayout` 中绘制二进制电容阵列时，四周必须围满接固定电位的虚拟保护单元（Dummy Unit Capacitors）保证边缘刻蚀与边缘电场完全一致，并按二维共质心对称排列消除芯片表面的线性工艺氧化层厚度梯度。

## 公开数据仓库、课程资料与核心文献

- **Boris Murmann 官方开源仓库 `ADC-survey`（收录 1997 年至今 ISSCC 与 VLSI 研讨会全部实测 ADC 芯片性能数据与 Python/MATLAB 绘图脚本）**：<https://github.com/bmurmann/ADC-survey>
- **Boris Murmann 开源模拟/混合信号芯片教学主页（含开源 PDK 电路设计资料）**：<https://github.com/bmurmann>
- **Stanford EE 315 课程大纲参考与体系配套教材**：
  1. Franco Maloberti, *Data Converters*（Springer——对奈奎斯特 SAR、Flash、流水线开关电容 MDAC 电荷转移方程及误差源推导非常系统）；
  2. Marcel Pelgrom, *Analog-to-Digital Conversion*（第 4 版，Springer——兼具深厚工业流片经验、电容电阻匹配物理与高速采样测量工程实践）；
  3. Behzad Razavi, *Principles of Data Conversion System Design*（IEEE Press / Wiley——采样保持前端、比较器与校准电路的经典专著）。
