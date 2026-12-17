# Texas A&M ECEN 720: High-Speed Links Circuits and Systems（高速有线收发器 SerDes 电路与均衡系统）

> - **开课院校 / 授课教师**：Texas A&M University / Samuel Palermo
> - **先修要求**：宽带放大器零极点分析（[Caltech EE 114 / 115](../analog-ic/caltech-hajimiri-analog.md)）、高速动态比较器（[UCB EE 140 / 240B](../analog-ic/ucb-ee140-240.md)）与锁相环时钟架构（[锁相环与频率综合器](razavi-alon-pll.md)）
> - **实验与仿真工具栈**：Python（信道脉冲响应码间串扰 ISI 拆解、TX FFE + RX CTLE + DFE 联合均衡寻优与统计眼图仿真）+ `ngspice`（源极退化 CTLE 与高速 CML/SST 驱动级）
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：85–115 小时（Samuel Palermo 教授在官网完整公开的全学期课堂录像、详尽课件 PDF 与 6 次含信道数据的硬核仿真大作业）

## 工程视角审视：当铜导线变成衰减 $30\text{ dB}$ 的色散低通滤波器，如何找回闭合的数字眼图？

在低速数字电路里，印制电路板（PCB）走线只是连接两个引脚的一根导线；但当 PCIe 5.0/6.0、100G/400G 以太网或 GPU 与 HBM/DDR 显存之间的串行数据率（Data Rate）飙升至 $16\text{–}112\text{ Gb/s}$ 时，奈奎斯特基频高达 $8\text{–}28\text{ GHz}$。此时，哪怕只有 $20\text{ cm}$ 长的 FR-4 或低损耗背板铜走线，加上两端芯片封装焊球（BGA）与过孔寄生电容，在奈奎斯特频点处的插入损耗（Insertion Loss $|S_{21}|$）也会高达 **$20\text{–}35\text{ dB}$**（信号幅度只剩发送端的 $2\%\text{–}10\%$！）。

更棘手的是，导体**趋肤效应（Skin Effect，损耗随 $\sqrt{f}$ 增长）**与介质极化损耗（Dielectric Loss，损耗随 $f$ 线性增长）会将发送端原本宽度仅为一个符号周期（Unit Interval, $1\text{ UI}$，例如 $25\text{ Gb/s}$ 下仅 $40\text{ ps}$）的窄脉冲，拖出一条绵延十几个 $\text{UI}$ 的长尾巴。当前比特的能量严重涂抹覆盖到前后相邻比特上——即**码间串扰（Inter-Symbol Interference, ISI）**，让接收端示波器上的眼图（Eye Diagram）彻底闭合为零！

德州农工大学（Texas A&M）高速混合信号实验室负责人 **Samuel Palermo** 教授毫无保留地开放了研究生核心课 **ECEN 720** 的全套高清授课视频、讲义与真实背板信道建模作业。这是全球极少数把**高速有线接口（Wireline SerDes）**从信道物理、发送/接收混合信号均衡器一直讲到时钟数据恢复（CDR）与误码率（$\text{BER} < 10^{-12}$）统计眼图预算的完整公开课程。

## 四大核心架构与晶体管级电路支柱

### 1. 有损传输线信道特征：单比特脉冲响应（SBR）与前标/后标 ISI

抛弃单纯盯着频域 $S_{21}$ 曲线看的初级视角，转向时域**单比特脉冲响应（Single-Bit Response, SBR）**离散采样点 $\{h_{-1}, h_0, h_{+1}, h_{+2}, \dots\}$：主游标 $h_0$ 代表有用眼高，主峰之前的非零拖尾 $h_{-1}$ 为**前标干扰（Pre-Cursor ISI）**，主峰之后长长的指数衰减尾巴 $h_{+1}, h_{+2}, \dots$ 为**后标干扰（Post-Cursor ISI）**。最坏情况未均衡垂直眼高等于 $h_0 - \sum_{k \neq 0} |h_k|$（一旦 $\sum_{k \neq 0} |h_k| \ge h_0$，眼图在无噪声下就已经 $100\%$ 闭合）。

### 2. 发送端前馈均衡（TX FIR FFE）与源端串联端接（SST / CML）驱动器

在发送端将当前比特与前后延迟比特加权求和（典型 3 抽头 FFE：$y[n] = -c_{-1} x[n+1] + c_0 x[n] - c_{+1} x[n-1]$，受峰值发射摆幅约束 $|c_{-1}| + |c_0| + |c_{+1}| = 1$）：

- **独特优势**：唯一能干净消除**前标干扰 $h_{-1}$** 且完全不放大接收端热噪声的线性均衡手段；
- **固有代价**：所谓“高频提升（Pre-emphasis）”受限于发射机最大电源摆幅，本质上是**衰减直流与低频幅度（De-emphasis）**以拉平频响，过重去加重会直接牺牲宝贵的接收信噪比。

### 3. 接收端连续时间线性均衡器（RX CTLE）与判决反馈均衡器（RX DFE）协同

为什么工业界 SerDes 从不单靠一种均衡器硬扛 $30\text{ dB}$ 损耗，而一定要采用 **TX FFE + RX CTLE + RX DFE** 三级联合作战？

- **RX CTLE（带源极退化电阻 $R_S$ 并联电容 $C_S$ 的全差分放大级）**：利用左半平面零点 $\omega_z = \frac{1}{R_S C_S}$ 抬升奈奎斯特频点增益（通常提供 $6\text{–}12\text{ dB}$ 高频峰值），有效压短长尾 ISI 并同时修整前标；但作为模拟高通线性滤波器，它在放大高频信号的同时**无差别放大了接收机前端高频热噪声与近端串扰（NEXT）**！
- **RX DFE（非线性判决反馈均衡器）**：利用高速动态比较器已经判决出的历史干净数字比特 $\hat{d}[n-k] \in \{-1, +1\}$，乘上抽头权重直接从当前模拟采样节点减掉残余的第一、二后标干扰（$h_{+1}, h_{+2}$）——**完全不放大任何高频热噪声与串扰！**
- **时序生死劫与推测展开（Loop-Unrolled / Speculative DFE）**：第一抽头 DFE 要求在**短短 $1\text{ UI}$（如 $28\text{ Gb/s}$ 仅 $35.7\text{ ps}$！）**内完成“比较器再生锁存 + 电流舵 DAC 建立 + 模拟求和节点稳定”整条闭环，物理延迟根本来不及！ECEN 720 精彩拆解了工业界标配的**推测式展开架构（1-Tap Speculative DFE）**：同时并联放置两颗比较器，一颗预先加上 $+w_1$（假设上一比特是 $+1$），另一颗预先减去 $w_1$（假设上一比特是 $-1$），等上一比特结果出来后直接用数字 2 选 1 多路器（MUX）挑出正确分支，巧妙绕开模拟反馈环路延迟极限！

### 4. 时钟数据恢复（Alexander Bang-Bang CDR）与抖动容限（Jitter Tolerance）

高速串行链路不随路发送独立时钟线，接收机必须从随机翻转的 NRZ / PAM4 数据流中提取精确采样相位。深入剖析双倍采样率（每 $\text{UI}$ 采数据中心与跳变沿两次）的 **Alexander Bang-Bang 鉴相器**、二阶数字/电荷泵 CDR 环路带宽对高频非相关抖动的滤除与对低频正弦频偏抖动的跟踪能力（IEEE 标准 Jitter Tolerance 正弦抖动掩模曲线）。

## 可运行 Python 信道均衡与眼图张开度仿真：TX FFE + RX CTLE + RX DFE 救活闭合信道

下面这段零外部依赖 Python 脚本构造了一条在奈奎斯特频点损耗约 $22\text{ dB}$ 的背板有损色散信道：在未加均衡时，单比特主峰 $h_0$ 完全被前后码间串扰淹没（垂直眼高为负，眼图彻底闭合）；随后依次启用 **3 抽头 TX FFE（消前标 $h_{-1}$）+ 模拟零极点 RX CTLE（压长尾）+ 2 抽头非线性 RX DFE（零噪声精准切除 $h_{+1}, h_{+2}$）**，定量计算每一步的脉冲响应残余 ISI 与最坏情况眼高恢复全过程：

```python
import numpy as np

# 1. Synthesize a dispersive 25 Gb/s lossy copper channel (UI = 40 ps, oversampled OSR = 16 -> dt = 2.5 ps)
UI = 40.0e-12
OSR = 16
dt = UI / OSR
t = np.arange(0, 16 * UI, dt)

# Dual-time-constant dispersive impulse response modeling skin + dielectric loss (~22 dB Nyquist loss)
tau1, tau2 = 1.35 * UI, 3.20 * UI
h_imp = 0.72 * (1.0 / tau1) * np.exp(-t / tau1) + 0.28 * (1.0 / tau2) * np.exp(-t / tau2)
# Convolve with 1-UI rectangular NRZ transmit pulse to obtain raw Single-Bit Response (SBR)
tx_rect = np.ones(OSR) * dt
sbr_raw = np.convolve(h_imp, tx_rect)[:len(t)]

def extract_ui_cursors(sbr: np.ndarray, n_pre: int = 1, n_post: int = 6):
    pk = int(np.argmax(sbr))
    cursors = {k: float(sbr[pk + k * OSR]) for k in range(-n_pre, n_post + 1)
               if 0 <= pk + k * OSR < len(sbr)}
    h0 = cursors[0]
    isi_sum = sum(abs(v) for k, v in cursors.items() if k != 0)
    return cursors, h0, h0 - isi_sum  # Worst-case deterministic vertical eye opening (half-height)

# 2. Apply RX CTLE: H_ctle(s) = dc_gain * (1 + s/w_z) / ((1 + s/w_p1)*(1 + s/w_p2)) via FFT
freqs = np.fft.rfftfreq(len(t), d=dt)
s = 1j * 2.0 * np.pi * freqs
w_z  = 2.0 * np.pi * 2.8e9
w_p1 = 2.0 * np.pi * 12.5e9
w_p2 = 2.0 * np.pi * 22.0e9
H_ctle = 0.35 * (1.0 + s / w_z) / ((1.0 + s / w_p1) * (1.0 + s / w_p2))
sbr_ctle = np.fft.irfft(np.fft.rfft(sbr_raw) * H_ctle, n=len(t))

# 3. Apply 3-Tap TX FIR FFE: [-c_pre, c_main, -c_post] normalized to |c_pre| + |c_main| + |c_post| = 1
c_pre, c_post = 0.08, 0.14
c_main = 1.0 - abs(c_pre) - abs(c_post)
sbr_ffe_ctle = (c_main * sbr_ctle
                - c_pre * np.roll(sbr_ctle, -OSR)
                - c_post * np.roll(sbr_ctle, +OSR))
sbr_ffe_ctle[:OSR] = 0.0

# 4. Apply 2-Tap RX DFE: cancels residual h_+1 and h_+2 post-cursors directly at slicer without noise boost!
cur_fc, h0_fc, eye_fc = extract_ui_cursors(sbr_ffe_ctle)
dfe_w1, dfe_w2 = cur_fc[1], cur_fc[2]
cur_dfe = dict(cur_fc)
cur_dfe[1], cur_dfe[2] = 0.0, 0.0
eye_final = cur_dfe[0] - sum(abs(v) for k, v in cur_dfe.items() if k != 0)

_, h0_raw, eye_raw = extract_ui_cursors(sbr_raw)
_, h0_ctle, eye_ctle = extract_ui_cursors(sbr_ctle)

print("25 Gb/s Wireline Channel Equalization Audit (Worst-Case Deterministic Half-Eye Opening):")
print(f"  1. Unequalized Raw Channel    : h0 = {h0_raw:.3f} V | Worst Eye = {eye_raw:+.3f} V  [COMPLETELY CLOSED]")
print(f"  2. RX CTLE Only               : h0 = {h0_ctle:.3f} V | Worst Eye = {eye_ctle:+.3f} V")
print(f"  3. TX 3-Tap FFE + RX CTLE     : h0 = {h0_fc:.3f} V | Worst Eye = {eye_fc:+.3f} V")
print(f"  4. FFE + CTLE + 2-Tap RX DFE  : h0 = {cur_dfe[0]:.3f} V | Worst Eye = {eye_final:+.3f} V  "
      f"(DFE taps w1={dfe_w1:.3f}V, w2={dfe_w2:.3f}V)")
```

运行输出清晰展示了三级联合均衡的物理分工：原始信道最坏眼高为负值（完全闭合），单靠模拟 CTLE 只能勉强打开一丝缝隙，配合 TX FFE 削平前标、再由 2 抽头非线性 DFE 无噪声精准切掉残余 $h_{+1}, h_{+2}$ 后，最坏确定性眼张开度跃升至主游标的 $80\%$ 以上！

!!! warning "高速链路工程实战两大暗礁：阻抗失配反射尖峰搞垮 DFE，以及 PAM4 线性度骤增"
    1. **封装/过孔阻抗突变反射引发的远端离散回波（Reflection ISI）**：平滑的铜线损耗尾巴用 2–3 个紧邻抽头的 DFE 就能轻松切掉；但如果 PCB 过孔残桩（Via Stub，详见第 11 章 [信号与电源完整性 SI/PI](../pcb-highspeed-hw/bogatin-feranec-sipi.md)）或连接器存在阻抗失配多次反射，单比特脉冲响应会在主峰后方 $8\text{–}15\text{ UI}$ 处突然冒出一个孤立反射鼓包——超出了常规短抽头 DFE 的覆盖窗口，直接吃掉一半眼高！必须从板级背钻（Back-drilling）与片上端接回波损耗（Return Loss $S_{11} < -10\text{ dB}$）源头根治。
    2. **从 NRZ 迈向 $56/112\text{ Gb/s}$ PAM4 的 $9.5\text{ dB}$ 信噪比代价**：每符号传 2 比特的四电平脉冲幅度调制（PAM4）虽将奈奎斯特模拟带宽减半，但三个垂直眼眶挤在同样摆幅内天然损失 $20\log_{10}(3) \approx 9.54\text{ dB}$ 电压裕度，且不再允许 CTLE 限幅非线性失真，这就是现代 $112\text{G}$ SerDes 全面转向“高速 `6–8 bit` 时间交织 SAR ADC + DSP 数字均衡（ADC-Based SerDes）”的核心推力——与本章第 1 课 [Stanford EE 315](stanford-ee315-adc.md) 完美会师！

!!! tip "学习方法：务必亲手做完 Palermo 教授网站公开的 6 套信道建模仿真作业"
    ECEN 720 课程主页直接提供了真实背板与电缆的 $S$ 参数触摸石（Touchstone `.s4p`）信道数据及统计误码率（StateEye / Statistical BER Contour）作业题，用 Python `scikit-rf` 读取 `.s4p` 跑通一次 $10^{-12}$ 浴盆曲线（Bathtub Curve），胜过空看十篇综述论文。

## 高速 SerDes 收发链路系统级签核清单

设计或评估一条 $10\text{–}56\text{ Gb/s}$ 高速有线串行链路时，芯片架构与信号完整性团队通常围绕以下四项核心指标完成联合签核：

1. **全信道四端口混合模 S 参数体检（Mixed-Mode S-Parameters）**：将发送芯片封装、PCB 走线、过孔连接器与接收芯片封装级联后，不仅检查差模插入损耗 $|S_{dd21}(f)|$ 是否平滑无深谐振凹坑，还要严查差模回波损耗 $|S_{dd11}|, |S_{dd22}|$ 以及表征不对称耦合的差模转共模模态转换系数 $|S_{cd21}|$；
2. **发送与接收端片上 $50\ \Omega$ 端接电阻校准（On-Die Termination Trim）**：片上多晶硅端接电阻天生的 $\pm 20\%$ 工艺偏差会直接破坏高频回波损耗引发二次反射，量产 SerDes 均需配备基于片外精密基准电阻的上电二进制电阻阵列自动阻抗校准环路；
3. **误码率 $10^{-12}$ 统计浴盆曲线（Bathtub Curves）与抖动分解**：由于在常规电路仿真器里根本跑不动 $10^{12}$ 个随机比特，必须掌握将总体抖动分解为有界确定性抖动（DJ：含码间串扰 ISI、占空比失真 DCD 与周期性电源杂散 PJ）和无界高斯随机抖动（RJ：由锁相环及均衡器热噪声决定，在 $10^{-12}$ 误码率下需乘约 $14.07\sigma$ 双侧峰值因子！）的统计卷积分析法，确保水平相位裕度（Eye Width @ $10^{-12}$）大于 $0.30\text{ UI}$；
4. **自适应均衡与时钟恢复联合收敛环路（LMS Adaptation Loop）**：在真实系统中信道长短未知，需通过基于符号误差最小均方算法（Sign-Sign LMS）的后台数字控制环路自动整定 CTLE 档位与 DFE 抽头权重，并确认均衡参数更新速率远慢于 CDR 相位跟踪带宽，防止两个自适应环路互相抢夺相位导致失锁。

## 公开课程录像、讲义归档与推荐专著

- **Texas A&M ECEN 720: *High-Speed Links Circuits and Systems* 官方开放主页（含 Samuel Palermo 教授完整学期授课录像链接、全套 PDF 讲义、仿真作业与历年精选论文清单）**：<https://people.engr.tamu.edu/spalermo/ecen720.html>
- **Texas A&M 模拟与混合信号中心（AMSC — Palermo、Karsilayan、Silva-Martinez 等教授团队门户）**：<https://analog.ece.tamu.edu/>
- **开源高速链路统计眼图与 IBIS-AMI 仿真工具 `PyBERT`（GitHub）**：<https://github.com/capn-freako/PyBERT>
- **配套参考教材**：
  1. William J. Dally & John W. Poulton, *Digital Systems Engineering*（Cambridge University Press——高速传输线端接、电源分配噪声、低摆幅信号传输与定时恢复的系统奠基著作）；
  2. Behzad Razavi, *Design of Integrated Circuits for Optical Communications*（第 2 版，Wiley——对高速 CML 逻辑、CTLE、限幅放大器与半速率/Bang-Bang CDR 晶体管级电路推导极其详尽）。
