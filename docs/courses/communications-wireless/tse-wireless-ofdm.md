# Tse & Viswanath：无线通信原理、多径衰落与 OFDM 系统

> - **开课院校 / 教材作者**：UC Berkeley / Stanford（David Tse）& UIUC（Pramod Viswanath）
> - **先修要求**：数字通信与信号空间（[MIT 6.02 & 6.450](mit-602-6450.md)）、信息论与信道容量（[MacKay ITILA](mackay-itila.md)）、随机过程与线性代数
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy`, `Matplotlib`), Jupyter Notebook
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：75–95 小时（开源权威专著前 6 章精读 + 双选瑞利衰落信道建模 + CP-OFDM 导频均衡与注水算法 Python 仿真）

## 课程定位：彻底看穿无线电磁波“从灾难性衰落到并行子载波红利”的物理本质

在有线同轴电缆或光纤通道（[MIT 6.450](mit-602-6450.md) 的加性高斯白噪声 AWGN 模型）里，误码率随信噪比呈陡峭的**指数衰减**（$\text{BER} \sim e^{-\text{SNR}}$）——只要发射功率提高几个 dB，误码率就能下降好几个数量级。然而一旦把信号送入城市楼宇与移动车流构成的无线电空间，接收天线同时收到直射径与几十条经墙面、地面反射折射的多径电磁波：当多条路径恰好反相叠加（相消干涉）时，接收信号幅度会瞬间跌落 $20\text{–}30\text{ dB}$（**深衰落 Deep Fade**），致使单链路瑞利信道误码率退化为极其缓慢的**线性倒数衰减**（$\text{BER} \approx \frac{1}{4\,\text{SNR}}$）！这意味着在无分集瑞利衰落中，为了达成 $10^{-5}$ 的误码率，单纯靠加大发射功率会比有线信道多耗费超过 $30\text{ dB}$（一千倍！）的射频功耗。

由信息论与无线通信学者 **David Tse** 与 **Pramod Viswanath** 合著并向全球永久免费开放电子版的《Fundamentals of Wireless Communication》，摒弃了繁杂过时的经验传播损耗拟合公式，直接从**物理多径电磁传播与基带等效离散抽头模型**出发，用高度统一的线性代数与信息论视角回答了现代 4G LTE、5G NR 与 Wi-Fi 6/7 的三大根基问题：

1. 终端高速移动带来的**多普勒扩展（Doppler Spread）**与建筑反射带来的**多径时延扩展（Delay Spread）**，如何定量切割出无线信道的相干时间 $T_c$ 与相干带宽 $W_c$？
2. 为什么通过时间交织、频率跳变或多天线创造 $L$ 条独立衰落支路（**分集 Diversity**），能把误码率斜率重新掰回 $\text{SNR}^{-L}$？
3. **循环前缀正交频分复用（CP-OFDM）**究竟施了什么线性代数魔法，能仅凭一段拷贝到头部的循环前缀和一次 FFT，就把棘手的宽带频率选择性多径卷积信道拆解成数千个互不串扰的平坦单抽头复数乘法器，并结合**注水功率分配（Waterfilling）**榨干频率选择性容量？

## 无线信道双选特征与 OFDM 核心知识架构

| 核心板块 | 物理量纲与数学判据 | 4G / 5G / Wi-Fi 工程设计落点 |
| :--- | :--- | :--- |
| **时变多普勒与时间选择性** | 最大多普勒频移 $f_d = \frac{v f_c}{c}$，多普勒扩展 $D_s = 2 f_d$，**相干时间** $T_c \approx \frac{1}{4 D_s}$ | 决定时域导频（DMRS）插入密度；高铁 $350\text{ km/h}$ @ $3.5\text{ GHz}$ 下 $T_c$ 仅约 $0.22\text{ ms}$ |
| **多径色散与频率选择性** | 多径最大时延差 $T_d = \tau_{\max} - \tau_{\min}$，**相干带宽** $W_c \approx \frac{1}{2 T_d}$；信号带宽 $W \ll W_c$ 为平坦衰落，$W \gg W_c$ 为频率选择性衰落 | 决定 OFDM 子载波间隔 $\Delta f$ 与循环前缀长度：$T_{\text{cp}} \ge T_d$ 且 $\Delta f \ll W_c$ |
| **分集增益（Diversity Order）** | 瑞利幅度包络 $|h|$，功率 $|h|^2 \sim \text{Exp}(1)$；$L$ 阶最大比合并（MRC）或 Alamouti 空时码将深衰落概率压低至 $\text{SNR}^{-L}$ | 比特交织编码调制（BICM）、HARQ 跨时隙重传、双极化接收分集 |
| **CP-OFDM 循环对角化与注水** | 循环前缀将时域托普利兹线性卷积矩阵 $\mathbf{H}_{\text{lin}}$ 转化为**循环矩阵 $\mathbf{H}_{\text{circ}} = \mathbf{F}^H \mathbf{\Lambda} \mathbf{F}$**；最优功率 $P_k^* = \left(\mu - \frac{N_0}{|\tilde{H}[k]|^2}\right)^+$ | 单抽头频域均衡（1-Tap FDE）、自适应调制编码（AMC / Bit-Loading） |

## 宽带 OFDM 系统设计三大实战避坑指南

!!! warning "OFDM 仿真与硬件射频落地必避的三大工程暗礁"
    1. **循环前缀长度 $N_{\text{cp}}$ 小于多径信道最大阶数 $L-1$，或放错位置**：循环前缀**不是补零**（Zero-Padding 另有 ZP-OFDM 重叠相加体制），而是把 IFFT 输出符号**末尾**的 $N_{\text{cp}}$ 个时域采样点原封不动地剪切复制到符号**最前端**！一旦真实室外多径最大时延 $\tau_{\max}$ 超过 $T_{\text{cp}}$，前一个 OFDM 符号的残余尾迹不仅会侵入当前符号引发符号间串扰（ISI），还会破坏当前符号自身的循环周期性，令子载波正交性崩塌产生严重的**载波间干扰（ICI）**。
    2. **忽视 OFDM 极高的峰均功率比（PAPR）烧毁功放线性度**：$N$ 个独立调制的子载波在时域经过 IFFT 同相叠加时，瞬时峰值功率可高达平均功率的 $10\text{–}13\text{ dB}$！若直接送进射频功放（PA）饱和区，非线性削峰不仅让带内星座图弥散（EVM 超标），更会引起带外频谱再生违反无线电频谱掩模法规。工程上必须搭配削峰滤波（CFR）、数字预失真（DPD）或上行采用 DFT-s-OFDM 单载波预变换。
    3. **在未消除载波频偏（CFO）前直接做接收端 FFT**：单载波系统里微小的频偏只会让星座缓慢旋转，但在子载波间隔仅 $\Delta f = 15\text{ kHz}$ 的 LTE/5G OFDM 中，哪怕只有 $1.5\text{ kHz}$（$10\%$ 子载波间隔）的频偏，也会令 $\text{sinc}$ 频谱采样点整体偏离过零点——所有子载波瞬间互相串扰（ICI）！接收机必须先利用循环前缀首尾重复段的自相关 $\angle\left(\sum_{n} r^*[n]\,r[n+N]\right)$ 在时域修掉小数频偏，再送入 FFT。

## Python 实战：验证 CP-OFDM 循环矩阵对角化与频率选择性信道注水功率分配

下面的独立 Python 脚本先在一条 6 抽头宽带多径瑞利色散信道上严格验证 **CP-OFDM 时域线性卷积与频域单抽头对角乘法的机器精度等价性**，随后实现二分搜索**注水算法（Waterfilling）**，对比等功率分配与信道自适应注水在频率选择性深凹陷信道下的香农容量提升：

```python
import numpy as np

rng = np.random.default_rng(2026)
N_sc, N_cp = 64, 16  # 64 子载波 OFDM, 16 点循环前缀 (可容忍最高 17 抽头多径时延扩展)

# 1. 构造 6 抽头指数功率延迟谱 (PDP) 宽带频率选择性多径复信道 h[0..5]
L_ch = 6
pdp = np.exp(-0.45 * np.arange(L_ch))
pdp /= np.sum(pdp)
h_mp = np.sqrt(pdp / 2.0) * (rng.standard_normal(L_ch) + 1j * rng.standard_normal(L_ch))

# 2. 发射端: 64 子载波 16-QAM 频域符号 -> IFFT -> 头部拼接末尾 N_cp 点循环前缀
qam_pts = np.array([-3, -1, 1, 3]) / np.sqrt(10.0)
X_freq = rng.choice(qam_pts, N_sc) + 1j * rng.choice(qam_pts, N_sc)
x_time = np.fft.ifft(X_freq, norm="ortho")
tx_cp = np.concatenate([x_time[-N_cp:], x_time])

# 3. 物理多径信道真实时域线性卷积 + 接收端剥除 CP + FFT + 单抽头频域迫零/MMSE 均衡
rx_lin = np.convolve(tx_cp, h_mp, mode="full")
H_sub = np.fft.fft(h_mp, n=N_sc)  # 注意信道频率响应不带 ortho 缩放因子!
Y_freq_clean = np.fft.fft(rx_lin[N_cp : N_cp + N_sc], norm="ortho")
diag_err = np.max(np.abs(Y_freq_clean - H_sub * X_freq))
print(f"[CP-OFDM 循环对角化定理验证] 时域线性卷积 vs 频域单抽头 H[k]*X[k] 最大误差: {diag_err:.2e}")

# 注入 AWGN (平均接收 SNR = 22 dB，适配 16-QAM 解调工作点) 并执行单抽头 LMMSE 频域均衡
n0 = 10.0 ** (-22.0 / 10.0)
Y_noisy = Y_freq_clean + np.sqrt(n0 / 2.0) * (rng.standard_normal(N_sc) + 1j * rng.standard_normal(N_sc))
X_mmse = ( np.conj(H_sub) / (np.abs(H_sub) ** 2 + n0) ) * Y_noisy
evm_pct = 100.0 * np.sqrt(np.mean(np.abs(X_mmse - X_freq) ** 2))
print(f"[1-Tap MMSE 频域均衡] 6 抽头严重码间串扰信道均衡后星座误差矢量幅度 EVM: {evm_pct:.2f}%")

# 4. 频率选择性子载波注水功率分配 (Waterfilling): max sum log2(1 + P_k |H_k|^2 / N0) s.t. sum(P_k) = N_sc
g_over_n0 = (np.abs(H_sub) ** 2) / (10.0 ** (-5.0 / 10.0))  # 在中低信噪比 (5 dB) 下注水增益最为显著
inv_g = 1.0 / np.maximum(g_over_n0, 1e-12)
lo, hi = np.min(inv_g), np.max(inv_g) + 5.0
for _ in range(60):
    mu = 0.5 * (lo + hi)
    if np.mean(np.maximum(mu - inv_g, 0.0)) > 1.0:
        hi = mu
    else:
        lo = mu
p_wf = np.maximum(0.5 * (lo + hi) - inv_g, 0.0)
cap_unif = float(np.mean(np.log2(1.0 + 1.0 * g_over_n0)))
cap_wf = float(np.mean(np.log2(1.0 + p_wf * g_over_n0)))
print(f"[5 dB 频率选择性容量] 等功率分配: {cap_unif:.3f} bps/Hz -> 注水分配 (关闭 {int(np.sum(p_wf == 0))} 个深衰落子载波): {cap_wf:.3f} bps/Hz")
```

## 八周高效啃书与实验路线

1. **第 1–2 周（无线多径信道物理建模）**：精读 Tse & Viswanath《Fundamentals of Wireless Communication》第 2 章（*The Wireless Channel*）。亲手从自由空间双径地面反射和多普勒频移方程推导出离散基带时变脉冲响应 $h_\ell[m]$，把相干时间 $T_c$、相干带宽 $W_c$ 与克拉克（Clarke/Jakes）U 型多普勒功率谱画在本地 Notebook 上。
2. **第 3–5 周（点对点衰落检测、分集与 CP-OFDM）**：精读第 3 章（*Point-to-Point Communication: Detection, Diversity and Channel Uncertainty*）。重点推导相干 vs. 非相干检测误差、时间/天线/频率分集（包括精妙的 $2\times 1$ **Alamouti 正交空时分组码**为何在发射端完全不知信道时依然能拿到满分集增益！）以及 CP-OFDM 架构。
3. **第 6–8 周（蜂窝网容量、机会波束与 MIMO 桥梁）**：精读第 5 章（信道容量与注水定理）、第 6 章（多用户上行/下行容量与正交多址 OFDMA 比例公平调度）以及第 7–8 章（MIMO 空间自由度与 $V$-BLAST / SVD 结构），由此顺滑过渡到下一课 [Björnson 多天线与 Massive MIMO](bjornson-massive-mimo.md)。

## 精选教材与公开资源链接

- **作者官方免费全书主页**：[David Tse & Pramod Viswanath — *Fundamentals of Wireless Communication* (Cambridge University Press, 官网免费完整版 PDF)](https://web.stanford.edu/~dntse/wireless_book.html)
- **互补工程参考教材**：
    - Andrea Goldsmith, *Wireless Communications* (Cambridge University Press)——在阴影衰落统计建模、自适应调制（MQAM 速率阶梯切换）与蜂窝组网干扰分析上覆盖极其详实，与 Tse 的信息论视角高度互补。
    - Erik Dahlman, Stefan Parkvall, & Johan Sköld, *5G NR: The Next Generation Wireless Access Technology* (Academic Press)——当你学完 Tse 的原理后想看真实 3GPP 5G NR 标准如何配置灵活子载波间隔（$\mu = 0\dots 4$, $15\text{–}240\text{ kHz}$）与 DMRS 导频网格时，这是工业界最标准的协议架构指南。
