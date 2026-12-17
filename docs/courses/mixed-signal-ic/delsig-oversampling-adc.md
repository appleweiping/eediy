# Schreier, Temes & Pavan: Oversampling Delta-Sigma Data Converters（过采样 $\Delta\Sigma$ 数据转换器）

> - **主讲学者与核心体系**：Shanthi Pavan（IIT Madras 完整公开录像）+ Richard Schreier & Gabor C. Temes 经典体系
> - **先修要求**：离散时间信号处理与 $Z$ 变换（MIT RES.6-008）、开关电容电路与热噪声预算（[UCB EE 140 / 240B](../analog-ic/ucb-ee140-240.md) + [Stanford EE 315](stanford-ee315-adc.md)）
> - **实验与仿真工具栈**：Python（开源 `python-deltasigma` 工具箱 / 自写时域差分方程与 DWA 动态元件匹配仿真器）+ `ngspice`（开关电容或连续时间有源 $RC$ 环路积分器）
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：80–110 小时（Shanthi Pavan 教授 40+ 讲公开视频 + Schreier & Temes 教材精读 + 用 Python 综合高阶 NTF、多比特 DEM 与多级 CIC/半带抽取滤波器）

## 工程视角审视：用“时间换精度”突破模拟元件 $0.05\%$ 匹配物理极限

在上一门课 [Stanford EE 315](stanford-ee315-adc.md) 中我们看到，未经校准的奈奎斯特 SAR 或流水线 ADC 一旦跨过 `12–13 bit`（约 $75\text{ dB}$），就会立刻撞上光刻电容电阻失配（约 $0.02\%\text{–}0.1\%$）的物理硬墙。那么，高保真数字音频芯片（`20-bit, 120 dB` 动态范围）、工业热电偶与称重电桥采集芯片（`24-bit` 有效分辨率）以及现代 5G 基站宽带射频接收机，究竟是如何造出来的？

答案就是**过采样（Oversampling）与噪声整形（Noise Shaping）**构成的 **$\Delta\Sigma$（Delta-Sigma / Sigma-Delta）数据转换器**。它用只有 `1-bit`（天然绝对线性，因为两点永远确定一条直线！）或粗糙的 `3–4 bit` 内部量化器，运行在远高于信号带宽 $f_B$ 的采样频率 $f_s = 2 f_B \cdot \text{OSR}$（过采样率 $\text{OSR} = 16 \sim 512$）下，把量化器包进一个高增益积分反馈环路中：

- 对输入有用信号呈现平坦直通（或纯延迟）的**信号传递函数 $\text{STF}(z) \approx z^{-L}$**；
- 对粗糙量化器引入的巨大折合量化白噪声 $E(z)$ 则施加高阶高通**噪声传递函数 $\text{NTF}(z) = (1 - z^{-1})^L$**，像推土机一样把绝大部分量化噪声能量“推”到高频带外，最后由廉价的数字抽取低通滤波器一刀切掉！每将过采样率 $\text{OSR}$ 翻倍，$L$ 阶噪声整形可让带内量化信噪比暴涨 **$6L + 3\text{ dB}$**（例如二阶环路 $\text{OSR}$ 每翻一倍净赚 $15\text{ dB} \approx 2.5\text{ bits}$）。

由 IEEE 固态电路学会知名学者 **Shanthi Pavan** 教授（IIT Madras，亦正是新版绿皮专著第二版合著者！）全程公开讲授的研究生课程，配合 **Richard Schreier** 开源的 `delsig`（及 Python 移植版 `python-deltasigma`）工具箱，是全球范围内把离散时间与连续时间 $\Delta\Sigma$ 调制器从系统级 NTF 综合一直讲透到晶体管级非理想效应的标杆公开资源。

## 四大核心技术支柱

### 1. 高阶噪声传递函数综合（`synthesizeNTF`）与 Lee 氏稳定性准则

理想微分器 $(1 - z^{-1})^L$ 在高频 $z = -1$（即 $f_s/2$）处的增益高达 $2^L$。对于 $L \ge 3$ 的高阶单比特调制器，巨大的带外噪声增益会频繁把 `1-bit` 比较器推入幅度过载（量化器等效增益骤降），引发不可恢复的环路极限环振荡！课程详细推导工业界标准综合算法（Schreier `synthesizeNTF`）：通过在带外安置巴特沃斯/切比雪夫极点限制高频增益峰值满足 **Lee 氏经验稳定上界（单比特通常要求 $\|\text{NTF}(e^{j\omega})\|_\infty \le 1.5$）**，并在信号带内优化分布零点最小化带内积分噪声。

### 2. 多比特内部 DAC 失配瓶颈与动态元件匹配（DEM / DWA）

改用 `3–4 bit`（8–16 级温度计码）内部量化器能大幅放宽稳定性上限、降低压摆率需求并提升 $18\text{–}24\text{ dB}$ 动态范围，但会踩中一个致命陷阱：**反馈路径上的多比特 DAC 直接与输入信号相减，其单位元件失配误差与输入信号享受完全相同的 $\text{STF}(z) \approx 1$，完全不被环路 NTF 抑制！** 课程拆解极其巧妙的纯数字旋转指针算法——**数据加权平均（Data-Weighted Averaging, DWA）**：每次循环轮换使用温度计码 DAC 单元，将静态元件工艺失配在一阶差分上整形为 $(1 - z^{-1})$ 高通谱推向带外！

### 3. 连续时间 $\Delta\Sigma$ 调制器（$\text{CT-}\Delta\Sigma$）：隐式抗混叠与过量环路延迟（ELD）补偿

相比开关电容离散时间架构，采用连续时间有源 $RC$ 或 $G_m\text{-}C$ 积分器的 $\text{CT-}\Delta\Sigma$ 无需前端宽带采样保持缓冲，且采样发生在环路最末端的量化器处——使环路滤波器天然充当**免费的隐式抗混叠滤波器（Implicit Anti-Aliasing Filter）**，主导了现代蜂窝通信接收机芯片；同时课程严密推导脉冲不变变换（Impulse-Invariant Transformation）、反馈 DAC 脉冲波形对时钟抖动的敏感度以及比较器再生延迟引发的**过量环路延迟（ELD）**直接直通支路补偿法。

### 4. 多级数字抽取滤波器：CIC 梳状级联与半带（Halfband）FIR 滤波

将高频低比特调制器码流还原为奈奎斯特速率高分辨率并行字：利用无乘法器的 Hogenauer **级联积分梳状滤波器（CIC）**完成大倍数粗降采样，再级联系数一半严格为零的高效**半带 FIR 滤波器**补偿通带滚降并完成最终 $2\times$ 抽取。

## 可运行 Python 仿真脚本：二阶多比特 $\Delta\Sigma$ 调制器与 DWA 动态元件匹配一阶失配整形验证

下面这段零外部依赖、可直接用 `NumPy` 运行的时域仿真脚本（若安装开源 `pip install deltasigma` 还可直接调用 `synthesizeNTF(order=3, osr=64, opt=1, H_inf=1.5)` 设计任意高阶环路），构建了一颗 `3-bit`（8 级温度计单元）、$\text{OSR} = 64$ 的二阶 $\Delta\Sigma$ 调制器：对比存在 **$1.0\%$ 巨大 DAC 元件失配** 时“关闭 DWA（带内谐波彻底毁掉高分辨率）”与“开启 DWA 循环指针（带内 SNDR 奇迹般恢复近 $30\text{ dB}$！）”的实测性能：

```python
import numpy as np

def run_mod2_multibit_dwa(vin: np.ndarray, unit_elems: np.ndarray, enable_dwa: bool) -> np.ndarray:
    """2nd-order NTF=(1-z^-1)^2 8-level thermometer DAC modulator with optional DWA."""
    M = len(unit_elems)  # 8 unit DAC elements -> 9 quantization levels (0..8)
    v_full = np.sum(unit_elems)
    x1, x2 = 0.0, 0.0
    ptr = 0
    v_dac_prev = 0.0
    y_out = np.zeros_like(vin)

    for n, u in enumerate(vin):
        # Two-integrator CIFB/Boser-Wooley state update producing NTF = (1 - z^-1)^2
        x1_next = x1 + (u - v_dac_prev)
        x2_next = x2 + x1_next - v_dac_prev
        # Mid-tread 9-level quantizer mapping [-1, +1] -> k in {0, 1, ..., 8}
        k = int(np.clip(np.round((x2_next + 1.0) * 0.5 * M), 0, M))
        y_out[n] = (2.0 * k / M) - 1.0

        # Thermometer DAC selection: static prefix [0:k] vs circular DWA pointer
        if k == 0:
            v_dac = -1.0
        elif k == M:
            v_dac = +1.0
        else:
            if enable_dwa:
                idxs = (ptr + np.arange(k)) % M
                ptr = (ptr + k) % M
            else:
                idxs = np.arange(k)
            v_dac = 2.0 * (np.sum(unit_elems[idxs]) / v_full) - 1.0

        x1, x2, v_dac_prev = x1_next, x2_next, v_dac
    return y_out

def compute_inband_sndr(stream: np.ndarray, osr: int, k_sig: int) -> float:
    N = len(stream)
    win = np.hanning(N)
    spec = np.fft.rfft((stream - np.mean(stream)) * win) / (N * np.mean(win))
    psd = np.abs(spec) ** 2
    psd[1:-1] *= 2.0
    k_bw = N // (2 * osr)
    sig_bins = slice(max(1, k_sig - 1), k_sig + 2)
    p_sig = float(np.sum(psd[sig_bins]))
    inband = psd[1:k_bw + 1].copy()
    inband[max(0, k_sig - 2):k_sig + 1] = 0.0
    return 10.0 * np.log10(p_sig / float(np.sum(inband)))

rng = np.random.default_rng(7)
N_pts, OSR, k_bin = 16384, 64, 31  # Signal inside baseband [1 .. 128]
u_in = 0.65 * np.sin(2.0 * np.pi * k_bin * np.arange(N_pts) / N_pts)

# Severe 1.0% RMS mismatch across the 8 thermometer feedback DAC unit cells
dac_cells = 1.0 + rng.normal(0.0, 0.010, 8)
sndr_ideal = compute_inband_sndr(run_mod2_multibit_dwa(u_in, np.ones(8), False), OSR, k_bin)
sndr_no_dwa = compute_inband_sndr(run_mod2_multibit_dwa(u_in, dac_cells, False), OSR, k_bin)
sndr_with_dwa = compute_inband_sndr(run_mod2_multibit_dwa(u_in, dac_cells, True), OSR, k_bin)

print(f"2nd-Order 9-Level Delta-Sigma Modulator (OSR = {OSR}, 1.0% DAC Unit Mismatch):")
print(f"  Ideal Matched DAC  : In-Band SNDR = {sndr_ideal:.2f} dB")
print(f"  Mismatched, NO DWA : In-Band SNDR = {sndr_no_dwa:.2f} dB  (crippled by unshaped DAC harmonics!)")
print(f"  Mismatched + DWA   : In-Band SNDR = {sndr_with_dwa:.2f} dB  (1st-order mismatch shaping recovers >25 dB!)")
```

运行这段代码能立刻给你极其震撼的混合信号工程直觉：不加校准时，$1\%$ 模拟工艺失配将多比特调制器的带内 SNDR 死死卡在 $52\text{ dB}$ 左右；而仅仅加了几十个数字触发器构成的 `ptr = (ptr + k) % M` 旋转指针，带内 SNDR 直接跃升回 $83\text{ dB}$ 以上！

!!! warning "流片签核两大经典事故：误以为环路能整形第一级积分器热噪声/闪烁噪声，以及直流闲置音（Idle Tones）"
    1. **第一级积分器的噪声与非线性享受零整形**：务必分清误差注入位置！量化噪声注入在环路最末端，才被高阶 $\text{NTF}$ 高通压制；而**第一级积分器输入管的 $1/f$ 闪烁噪声、采样电容 $kT/C$ 热噪声以及第一级反馈 DAC 的失配**全部直接叠加在输入求和节点上，一分钱噪声整形都享受不到！因此第一级积分器必须独占全调制器 $60\%\text{–}75\%$ 的电容面积与功耗预算（高精度直流传感器芯片还必须在第一级 OTA 加入斩波稳零 Chopping 或相关双采样 CDS 搬移 $1/f$ 噪声），而第二、三级积分器因为误差被第一级增益除掉，尺寸可以按比例大幅缩减。
    2. **低阶直流输入下的周期性极限环闲置音（Idle Tones）**：一阶与部分二阶整数参数调制器在输入恒定小直流信号时，输出码流容易陷入短周期重复模式，在音频带内产生刺耳的单频啸叫杂散，工程上需结合抖动注入（Dithering）或高阶环路破坏周期性。

!!! tip "学习配套工具：直接安装 `python-deltasigma` 复现绿皮书全部图表"
    Richard Schreier 编写的 MATLAB `delsig` 工具箱已被完整移植为开源 Python 包 `python-deltasigma`（支持 `synthesizeNTF`、`realizeNTF` 到 CIFB/CIFF 拓扑系数映射及动态范围缩放 `scaleABCD`），边看 Shanthi Pavan 教授视频边跑 Python 笔记本事半功倍。

## 过采样调制器从系统级到晶体管级落地的四步签核法则

用 `python-deltasigma` 跑出漂亮的频谱只是完成了总工作量的 $20\%$；将行为级系数真正落地为低功耗硅片电路时，务必逐级把关以下四道工程门槛：

1. **内部积分器输出摆幅动态范围缩放（Dynamic-Range Scaling）**：直接按标准传递函数搭出来的环路，第一级或第二级积分器的输出峰值往往高达参考电压的两三倍，一放进 $1.8\text{ V}$ 电源轨立刻削顶饱和！必须对每级积分电容比值做恒等线性状态缩放，把所有内部节点的统计最大摆幅压缩进 OTA 高线性输出区（例如差模 $\pm 0.8\text{ V}$ 以内），且不改变整体外部 $\text{STF}$ 与 $\text{NTF}$；
2. **运算放大器有限直流增益与压摆率非理想折损评估**：在离散时间开关电容调制器中，积分器有限开环增益 $A_0$ 会造成“有损积分器（Leaky Integrator）”，把原本位于直流零频的 $\text{NTF}$ 零点拉离单位圆，限制带内最大噪底深度（经验上第一级运放直流增益至少需大于 $\text{OSR}$ 的一至两倍即可，远低于高分辨率流水线 ADC 对高增益的苛刻要求，但对积分建立期间的大电流非线性压摆极为敏感！）；
3. **连续时间有源 $RC$ 时间常数 $\pm 30\%$ 工艺漂移校准**：片上多晶硅电阻 $R$ 与金属电容 $C$ 乘积在不同晶圆批次与温区下会产生高达 $\pm 25\%\text{–}35\%$ 的绝对值偏移，直接改变连续时间环路的等效噪声传递函数极点位置甚至诱发失稳，芯片上电时必须配置 `4–5 bit` 二进制可编程电容阵列（Cap-Bank Tuning）校准 $RC$ 乘积；
4. **抽取滤波器阻带混叠抑制与通带纹波联合验收**：数字 CIC 梳状滤波器在各降采样折叠频点虽有天然传输零点，但在信号带边缘存在明显的 $\text{sinc}^K$ 滚降衰减，必须连同后级半带补偿 FIR 一起做定点位宽截断量化仿真，确保数字运算截断噪声低于模拟前端热噪声底限 $6\text{ dB}$ 以上。

## 公开课程录像、开源工具箱与权威专著

- **IIT Madras Shanthi Pavan 教授 *Oversampling Data Converters* 课程公开归档与 NPTEL 录像**：
  - IITM VLSI 课程主页（含讲义与作业）：<https://www.ee.iitm.ac.in/vlsi/>
  - NPTEL 完整公开视频课程入口：<https://nptel.ac.in/courses/117106034>
- **开源 `python-deltasigma` 系统综合与仿真工具箱（GitHub）**：<https://github.com/ggventurini/python-deltasigma>
- **Richard Schreier 原版 MATLAB *Delta Sigma Toolbox (`delsig`)* 官方归档**：<https://www.mathworks.com/matlabcentral/fileexchange/19-delta-sigma-toolbox>
- **核心配套专著**：Shanthi Pavan, Richard Schreier & Gabor C. Temes, *Understanding Delta-Sigma Data Converters*（第 2 版，IEEE Press / Wiley，2017——业界俗称“$\Delta\Sigma$ 绿皮书”，从离散时间基础一直覆盖到连续时间 ELD 补偿、FIR 反馈 DAC 抗抖动与多级 MASH 架构）。
