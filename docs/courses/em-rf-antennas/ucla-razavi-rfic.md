# UCLA Razavi：射频微电子与 CMOS 无线收发机芯片设计 (RF Microelectronics)

> - **开课院校 / 授课教师**：UCLA（Behzad Razavi，Communication Circuits Laboratory，对应 UCLA ECE 215C / *RF Microelectronics* 第 2 版体系）
> - **先修要求**：模拟 CMOS 集成电路核心（小信号跨导、频率响应与热噪声/闪烁噪声，参考 [UCLA Razavi 模电](../analog-ic/ucla-razavi-electronics.md) 或 [MIT 6.012](../analog-ic/mit-6012.md)）、传输线与阻抗匹配（[MIT 6.013](mit-6013.md) / [Pozar](pozar-microwave-skrf.md)）、数字调制与复基带概念（推荐配合 [UMD PySDR](../communications-wireless/pysdr-lichtman.md)）
> - **实验与仿真工具栈**：开源 `xschem` + **`ngspice 42`** + **`SkyWater SKY130` (130nm CMOS) / `IHP SG13G2` (130nm SiGe BiCMOS)** 开源射频 PDK（详见 [开源模拟 IC 工具栈](../../tools/analog-spice-sky130.md)）、Python 收发机级联链路预算与双音非线性测试台
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：100–130 小时（Razavi《RF Microelectronics》第 2 版第 1–10 章精读 + Python 全链路 NF/IIP3 系统预算器 + `SKY130 / ngspice` LNA、吉尔伯特混频器与交叉耦合 LC-VCO 电路级仿真）

## 课程定位：把系统级无线电指标拆解到每一颗片上 MOSFET 与螺旋电感上

如果已经学过了 [模拟集成电路核心](../analog-ic/index.md) 里的五管 OTA、带隙基准与两级密勒运放，初入射频集成电路（**RFIC**）时往往会遭遇一次剧烈的思维冲击：在基带模拟运放里，我们靠成百上千倍的开环低频增益和深度负反馈来获得高线性度，几乎从不关心输入端是不是 `50 Ω`，也很少在硅片上画占面积巨大的无源电感；而在 `2.4 GHz`（BLE / Wi-Fi）、`5 GHz` 或蜂窝频段的无线收发机前端里，晶体管的截止频率 $f_T$ 已不再高枕无忧，全局负反馈极易因为相移发散而变身振荡器，你必须在**皮瓦（$-100\text{ dBm}$）级微弱天线信号与毫瓦（$0\text{ dBm}$）级邻道强干扰同时涌入栅极**的恶劣电磁环境下，依靠片上平面螺旋电感谐振、无噪电抗阻抗变换以及时变非线性开关混频，把有用频谱干净地搬移到复基带（衔接 [UMD PySDR 软件定义无线电与正交 IQ 同步](../communications-wireless/pysdr-lichtman.md)）。

加州大学洛杉矶分校（UCLA）**Behzad Razavi** 教授撰写的 **《RF Microelectronics》（第 2 版）**，是全球无线芯片设计界公认系统架构与晶体管电路衔接极其严密的核心教材。Razavi 的高明之处在于拒绝孤立地罗列电路图——全书前四章先把**非线性互调失真、级联噪声预算与零中频/低中频收发机架构**铸造成一把精密标尺，随后在第五至第十章逐一揭示：为什么每一个模块（LNA、无源/有源混频器、LC-VCO、PLL 频率综合器与功率放大器 PA）必须长成今天工业界标准拓扑的模样！

## 核心知识体系：从收发机系统指标到 CMOS 晶体管模块

| 核心章节板块 | 关键物理机制、解析方程与经典拓扑 | `SKY130` / `ngspice` 与 Python 验证项目 |
| :--- | :--- | :--- |
| **射频非线性与动态范围（第 2 章上半）** | 谐波失真、增益压缩 **`1 dB` 压缩点（$A_{\text{1dB}}$）**、双音互调 **`IIP3`（三阶交调截点，弱三次压缩下高出 $P_{\text{1dB}}$ 约 $9.6\text{ dB}$）**、交叉调制与级联线性度方程 $\frac{1}{A_{\text{IIP3,tot}}^2} \approx \frac{1}{A_{\text{IIP3,1}}^2} + \frac{\alpha_1^2}{A_{\text{IIP3,2}}^2} + \cdots$ | Python + `ngspice` 双音（Two-Tone）瞬态大信号加汉宁窗 FFT 提取真实晶体管级 `IIP3` |
| **噪声系数与收发机架构（第 2 章下半 & 第 4 章）** | 热噪声底 $-174\text{ dBm/Hz}$、噪声因子 $F = \text{SNR}_{\text{in}}/\text{SNR}_{\text{out}}$、**Friis 级联公式与片内非匹配电压域噪声折算**；超外差镜像干扰 vs. **零中频（Direct-Conversion）四大顽疾**（本振泄漏自混频 DC 偏移、I/Q 失配、$1/f$ 闪烁噪声、偶次失真 `IIP2`）与低中频（Low-IF）多相滤波 | 编写 BLE / Wi-Fi 零中频接收机从天线到基带 ADC 的完整增益、NF、IIP3 与无杂散动态范围（SFDR）预算表 |
| **低噪声放大器 LNA（第 5 章）** | 电阻端接的 $3\text{ dB}$ 噪声下限陷阱；**源极电感退化共源极（Inductively Degenerated CS）LNA**：利用源极键合线/片上电感 $L_s$ 与 $C_{gs}$ 产生**无热噪声的等效实部输入阻抗 $R_{\text{in}} = \frac{g_m L_s}{C_{gs}} = \omega_T L_s = 50\ \Omega$**，同时用栅极电感 $L_g$ 谐振消去虚部；共栅（CG）宽带噪声抵消 LNA | 在 `SKY130` `ngspice` 中设计 `2.45 GHz` 源极退化 Cascode LNA，同时跑通 `S11 < -15 dB` 与 `.noise` 最小噪声系数协同匹配 |
| **无源与有源混频器（第 6 章）** | 时变线性系统视角；**有源吉尔伯特双平衡混频器（Gilbert Cell）**跨导级线性度与尾电流闪烁噪声往射频/中频搬移机制；现代主流**电流驱动无源开关混频器（Current-Driven Passive Mixer + 跨阻基带 TIA）**的高线性度与低 $1/f$ 噪声优势 | 仿真双平衡开关混频器的转换增益、本振馈通抑制以及本振方波上升沿占空比对噪声系数的影响 |
| **交叉耦合 LC-VCO 与功率放大器（第 8 & 12 章）** | 片上螺旋电感有限品质因数 $Q_L$（衬底涡流损耗）、交叉耦合负阻对 $-2/g_m$ 起振裕度、**相位噪声 Leeson 模型与倒易混频（Reciprocal Mixing）**、变容管 AM-PM 转换；A/AB/C/E/F 类射频功放效率与负载牵引（Load-Pull，非 $50\ \Omega$ 共轭匹配！） | `ngspice` 交叉耦合 CMOS互补负阻 `-Gm` LC-VCO 瞬态起振、调谐曲线（$K_{\text{VCO}}$）与电源推频仿真（PLL 闭环详见 [锁相环专章](../mixed-signal-ic/razavi-alon-pll.md)） |

## 射频芯片与前端设计四大硬核工程铁律

!!! warning "四个让无数模电老手在 RFIC 设计中栽跟头的物理陷阱"
    1. **无脑拉高前级 LNA 增益，结果弱信号没变好，整机先被邻道强信号“打聋”了！** Friis 噪声公式 $F_{\text{tot}} = F_1 + \frac{F_2 - 1}{G_1} + \cdots$ 诱惑你把第一级 LNA 增益 $G_1$ 做得越高越好以压低后级混频器噪声；然而**级联线性度公式恰恰相反**：$\frac{1}{A_{\text{IIP3,tot}}^2} \approx \frac{1}{A_{\text{IIP3,1}}^2} + \frac{G_{v1}^2}{A_{\text{IIP3,2}}^2}$——前级电压增益 $G_{v1}$ 每抬高 $6\text{ dB}$，打到混频器输入端的强邻道阻塞幅度就翻一倍，把系统等效 `IIP3` 直接拉垮 $6\text{ dB}$！现代接收机永远要设置可编程增益步进（LNA 高/低增益旁路档 + 基带 PGA），在灵敏度与抗阻塞动态范围之间动态平衡。
    2. **在芯片内部乱套基于 `50 Ω` 功率匹配的简化 Friis 公式**：片外分立射频模块级间都匹配到 $50\ \Omega$ 走同轴或微带线；但在一颗 CMOS 射频芯片内部，LNA 漏极谐振负载距离混频器栅极只有几十微米（远小于波长！），**片内级间根本不做 $50\ \Omega$ 功率共轭匹配，而是最大化电压摆幅传输**！此时若照搬功率增益版 Friis 公式会算出完全荒谬的级联 NF——必须严格按照 Razavi 第 2.3 节定义的“折合回天线源内阻 $R_S = 50\ \Omega$ 的等效输入电压噪声谱密度”对整条链路联合积分。
    3. **以为本振相位噪声只影响自己信道的星座图旋转，忽略了更致命的“倒易混频（Reciprocal Mixing）”**：就算你接收的是极低阶调制的窄带信号，对相位抖动本身不敏感，一旦距离目标微弱信道（比如 $-95\text{ dBm}$）仅 $2\text{ MHz}$ 处蹲着一个 $-25\text{ dBm}$ 的强邻道发射台，下变频混频时**有相位噪声裙边的本振（LO）不仅会把微弱信号搬到中频，还会把强邻道信号与本振在 $\Delta f = 2\text{ MHz}$ 频偏处的相位噪声裙边卷积搬移到同一中频通带内**，直接把底噪抬高几十 dB 彻底淹没目标信号！这正是蜂窝与 Wi-Fi 标准对 LC-VCO 远端相位噪声（$\text{dBc/Hz @ }\Delta f$）卡得极其严苛的根本原因。
    4. **混淆 LNA 的共轭功率匹配与 PA（功率放大器）的负载线（Load-Pull）大信号匹配**：小信号放大器输出端做共轭匹配 $Z_L = Z_{\text{out}}^*$ 是为了不顾晶体管击穿极限榨取最大小信号增益；而射频功率放大器（PA）受限于 CMOS 栅氧击穿电压（例如 `1.8 V` 管子漏极最大峰值摆幅不超过 `3.6 V`），为了输出 `20 dBm (100 mW)` 功率，**最佳负载阻抗由电压摆幅上限决定（Cripps Load-Line：$R_{\text{opt}} \approx \frac{V_{DD}^2}{2 P_{\text{out}}} \approx 16\ \Omega$）**，然后通过片上/片外低损匹配网络将天线 $50\ \Omega$ 下变换成 $16\ \Omega$，绝不是去共轭匹配功放管自身几百欧姆的小信号输出内阻 $r_o$！

下面这段可直接运行的 Python 工程脚本一次性完成了两件 RFIC 核心设计任务：**① 自动综合一颗 `2.45 GHz` 源极电感退化 CMOS LNA 的无噪 $50\ \Omega$ 输入匹配参数（$L_s, L_g, W/L$）**，揭示如何在不放任何发热电阻的前提下凭空造出 $50\ \Omega$ 实部输入阻抗；**② 完整核算一条三级零中频无线接收机（LNA $\rightarrow$ 无源混频器+TIA $\rightarrow$ 基带滤波与 ADC）的级联增益、噪声系数 `NF`、三阶交调截点 `IIP3`、灵敏度与倒易混频本振相噪上限**：

```python
import numpy as np

# === 任务 1: 2.45 GHz 130nm CMOS 源极电感退化 LNA 无噪 50 Ohm 输入匹配参数综合 ===
f0 = 2.45e9
w0 = 2.0 * np.pi * f0
Rs = 50.0

# 设定 130nm NMOS 在特征电流密度下的器件指标: gm = 32 mS, fT = 42 GHz -> Cgs = gm / (2*pi*fT)
gm = 32e-3
fT = 42e9
wT = 2.0 * np.pi * fT
Cgs = gm / wT

# 核心魔术方程 (Razavi Eq. 5.56): Zin(jw0) = j*w0*(Lg + Ls) + 1/(j*w0*Cgs) + (gm / Cgs)*Ls
# 1) 实部无噪匹配: Re(Zin) = wT * Ls = 50 Ohm -> 直接锁死源极退化电感 Ls!
Ls = Rs / wT
# 2) 虚部串联谐振清零: w0*(Lg + Ls) = 1/(w0*Cgs) -> 锁死栅极串联谐振电感 Lg!
Lg = 1.0 / (w0**2 * Cgs) - Ls
Q_in = 1.0 / (2.0 * w0 * Cgs * Rs)
print(f"[2.45 GHz LNA 综合] Cgs = {Cgs*1e15:.0f} fF | 源极电感 Ls = {Ls*1e9:.2f} nH (键合线级!) | 栅极电感 Lg = {Lg*1e9:.2f} nH | 输入栅压被动谐振放大倍数 Q_in = {Q_in:.2f}")

# === 任务 2: 无线接收机三级级联链路预算 (灵敏度 + 级联 IIP3 + 倒易混频相噪指标反推) ===
# 各级参数 (折算至统一 50 Ohm 等效接口): [模块名, 功率增益(dB), 噪声系数NF(dB), 输入IIP3(dBm)]
stages = [
    ("Band-Select SAW + LNA",  16.0,  2.2,  -4.0),
    ("Passive Mixer + BB TIA", 12.0,  7.5, +11.0),
    ("Active LPF + PGA + ADC", 24.0, 14.0, +18.0),
]

G_lin  = [10.0**(s[1] / 10.0) for s in stages]
F_lin  = [10.0**(s[2] / 10.0) for s in stages]
P_iip3 = [10.0**(s[3] / 10.0) for s in stages]  # mW

# Friis 级联噪声因子与级联 IIP3 (功率域倒数累加)
F_tot = F_lin[0]
inv_iip3_tot = 1.0 / P_iip3[0]
G_cum = 1.0
for k in range(1, len(stages)):
    G_cum *= G_lin[k - 1]
    F_tot += (F_lin[k] - 1.0) / G_cum
    inv_iip3_tot += G_cum / P_iip3[k]

NF_tot_db = 10.0 * np.log10(F_tot)
IIP3_tot_dbm = 10.0 * np.log10(1.0 / inv_iip3_tot)

# 计算 2 MHz 信道带宽、解调门限 SNR_min = 10 dB 下的接收灵敏度与 SFDR
BW = 2.0e6
SNR_req_db = 10.0
noise_floor_dbm = -174.0 + 10.0 * np.log10(BW) + NF_tot_db
sensitivity_dbm = noise_floor_dbm + SNR_req_db
sfdr_db = (2.0 / 3.0) * (IIP3_tot_dbm - noise_floor_dbm)

# 倒易混频反推 LC-VCO 相位噪声要求: 假设 5 MHz 频偏处有 -25 dBm 强阻塞, 要求倒易混频噪声不高于热噪声底
P_blocker_dbm = -25.0
L_max_dbc_hz = noise_floor_dbm - P_blocker_dbm - 10.0 * np.log10(BW)
print(f"[接收机级联预算] 总增益={sum(s[1] for s in stages):.0f} dB | 总 NF={NF_tot_db:.2f} dB | 系统 IIP3={IIP3_tot_dbm:.2f} dBm")
print(f"[系统动态指标] 接收灵敏度={sensitivity_dbm:.1f} dBm | 无杂散动态范围 SFDR={sfdr_db:.1f} dB | VCO 相噪上限 <= {L_max_dbc_hz:.1f} dBc/Hz @ 5 MHz")
```

## 基于开源 `SKY130` / `IHP SG13G2` PDK 的实战通关路线

1. **阶段一（第 1–3 周，射频系统度量衡与收发机架构）**：精读 Razavi《RF Microelectronics》第 2 章与第 4 章。如果对复基带正交 IQ 混频、镜像频率抑制或 OFDM 峰均比（PAPR）尚不熟悉，强烈建议先花 3–4 天交叉阅读通信专章的 **[UMD PySDR 软件定义无线电实战](../communications-wireless/pysdr-lichtman.md)**，用几行 Python 把零中频接收机的 I/Q 幅相失配（比如 $\Delta A = 3\%,\; \Delta\phi = 2^\circ$）如何限制镜像抑制度（IRR 跌至约 $30\text{ dB}$）画成直观频谱图。
2. **阶段二（第 4–7 周，LNA 与混频器在开源 PDK 下的晶体管级设计）**：按照本指南 **[开源模拟 IC 全流程工具栈](../../tools/analog-spice-sky130.md)** 启动 `IIC-OSIC-TOOLS` 环境（内置 **SkyWater SKY130** 射频 MOSFET 模型以及专为毫米波/射频开源流片打造的德国 **IHP SG13G2 130nm SiGe BiCMOS PDK**，后者自带带衬底屏蔽的高 Q 金属顶层电感与 $f_T > 300\text{ GHz}$ 的异质结双极晶体管！）：
    - 搭建上方综合出的 **`2.45 GHz` 源极电感退化共源共栅（Cascode）LNA**，在 `ngspice` 中分别运行小信号端口网络分析提取 $S_{11}, S_{21}, S_{12}$、运行 `.noise` 扫描最小噪声系数 $NF_{\min}$，以及运行 `2.450 GHz + 2.455 GHz` 双音大信号 `.tran` + FFT 提取 `IIP3`；
    - 搭建一个**四管无源环形开关混频器 + 运放跨阻（TIA）基带级**，验证本振交叠占空比（$25\%$ vs. $50\%$ LO Duty Cycle）对转换增益与噪声系数的显著影响。
3. **阶段三（第 8–10 周，交叉耦合 LC-VCO、PLL 综合器与前沿毫米波延伸）**：攻克第 8 章（LC 振荡器）与第 9–10 章（整数/分数 $\Delta\Sigma$ 锁相环频率综合器，可与混合信号专章 **[Razavi / UCB 锁相环专课](../mixed-signal-ic/razavi-alon-pll.md)** 合流学习）。在 `ngspice` 中为交叉耦合互补 CMOS LC-VCO 加入有损电感并联等效电阻 $R_p = Q_L \omega_0 L$ 与 MOS 变容管阵列，验证最小起振跨导条件 $g_m R_p \ge 2$ 及调谐频段覆盖。若想继续向 `28/60/77 GHz` 硅基毫米波与高速光电前端迈进，请直接进入本章最后一节 **[高速光通信与硅基毫米波前端](optical-mmwave-frontends.md)**。

## 精选教材、公开视频与开源射频芯片资源链接

- **Behzad Razavi 教授 UCLA 官方学术主页与公开演讲资料**：[UCLA Communication Circuits Laboratory — Prof. Behzad Razavi](https://www.seas.ucla.edu/brweb/)
- **两本互补的射频集成电路核心教材**：
    - Behzad Razavi, *RF Microelectronics* (2nd Edition, Prentice Hall, 2011)——将无线标准指标、收发机架构与现代纳米 CMOS 电路拓扑严丝合缝结合的体系化主教材。
    - Thomas H. Lee, *The Design of CMOS Radio-Frequency Integrated Circuits* (2nd Edition, Cambridge University Press)——文笔博学风趣，对窄带固定功耗/固定电压源极退化 LNA 噪声优化以及 Hajimiri-Lee 时变脉冲灵敏度函数（ISF）振荡器相位噪声理论的阐述尤为精彩。
- **可真实流片的开源射频 PDK 与设计参考库**：
    - 德国 IHP 开源 130nm 射频/毫米波 SiGe BiCMOS 工艺库（含射频电感与 MIM 电容模型）：[IHP-GmbH/IHP-Open-PDK (`SG13G2`)](https://github.com/IHP-GmbH/IHP-Open-PDK)
    - 一键预装 `SKY130` + `IHP SG13G2` + `xschem` + `ngspice` + `openEMS` 的开源芯片容器：[iic-jku/IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS)
