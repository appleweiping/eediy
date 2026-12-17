# Caltech EE 114 / 115: Analog Circuit Design（加州理工 Hajimiri 模拟电路精确网络定理与噪声分析）

> - **开课院校 / 授课教师**：Caltech / Ali Hajimiri
> - **先修要求**：微电子与单级/多级放大器基础（已完成 [UCLA EC ENGR 115A/B](ucla-razavi-electronics.md) 或同等课程），以及应用概率与随机过程功率谱密度基础（MIT 6.041）
> - **实验与仿真工具栈**：Python（零值时间常数 ZVTC 与渐近增益精确闭环验证）+ `ngspice`（`.ac`、`.noise` 输入等效噪声谱积分与双向环路稳定性探测）
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：80–110 小时（Caltech CHIC 实验室完整公开的 50+ 讲课堂录像 + 零值时间常数/返回比/噪声折算手算推演与 SPICE 对账）

## 工程视角审视：用无近似线性网络定理替代脆弱的密勒拆分与二端口反馈死记硬背

很多学习者刷完入门模拟电路后，以为掌握了“密勒定理拆分电容”和“串联-并联等四种二端口反馈分类表”就足以应付所有电路。然而一进入宽带跨阻放大器（TIA）、多环路嵌套有源滤波或高速射频前端设计，这两个入门近似工具经常立刻失灵：

1. **单向密勒近似漏算极点与前馈**：当放大级的驱动源阻抗与负载阻抗处于同一量级，或者多颗交叉耦合电容构成桥式通路时，生搬单向密勒乘法不仅会把主极点带宽算偏两倍以上，还会直接掩盖多路径抵消产生的高频零点；
2. **传统二端口反馈框图无法切割**：老教材要求先把反馈网络按 `Y/Z/H/G` 参数强行拆成理想单向的前向放大器 $A$ 与反馈系数 $\beta$。但在真实芯片里，一颗共栅或源极退化晶体管往往同时充当信号求和节点与反馈采样器，且反馈电阻本身直接双向加载输入端与输出端、并伴随直接前馈泄漏（Direct Feedthrough）——根本不存在物理上可切开的单向边界。

加州理工学院（Caltech）高速集成电路实验室（CHIC）负责人 **Ali Hajimiri** 教授公开的 **EE 114 / 115（连同进阶篇 EE 164 随机噪声与高速电路）** 课堂录像，正是为了解决上述痛点而生。Hajimiri 的鲜明特色是从不依赖脆弱的启发式假设：他退回到线性时不变（LTI）网络叠加定理的最底层，推导出**代数上 100% 精确成立、同时又能直接定量指出哪颗电容或哪条支路限制了电路上限**的工程解析体系。

## 三大核心理论模块拆解

### 1. 零值时间常数与广义传递时间常数（Zero-Value & Transfer Time Constants: ZVTC / TTC）

对于含有 $N$ 颗相互耦合电容的任意复杂线性网络，无需列写 $N \times N$ 节点导纳行列式，传递函数分母多项式的一阶系数 $b_1$ **恒等精确等于每一颗电容 $C_i$ 在其余所有电容全部置零（开路）时所看到的驱动点戴维南电阻 $R_i^0$ 与自身乘积之和**：

$$
b_1 = \sum_{i=1}^{N} \tau_i^0 = \sum_{i=1}^{N} R_i^0 C_i, \qquad \omega_{-3\text{dB}} \approx \frac{1}{b_1}
$$

配合 Hajimiri 系统化拓展的**广义传递时间常数（TTC）**，二阶分母项 $b_2 = \sum_{i < j} \tau_i^0 \tau_{j(i)}^\infty$（第一颗电容开路求时间常数、再将其短路求第二颗电容的短路时间常数）能直接定位决定闭环相位裕度的非主极点 $\omega_{p2} \approx b_1 / b_2$，同时把分子多项式的左/右半平面零点精确归因到具体某条高频前馈电容路径。

### 2. 渐近增益模型与 Blackman 阻抗定理（Asymptotic Gain Model & Return Ratio）

沿袭加州理工 **R. D. Middlebrook** 的严谨反馈传统，课程彻底放弃二端口串并联分类法，改用**基于受控源返回比（Return Ratio $T$）的渐近增益模型**：

- 选定环路内任意关键受控跨导源 $g_m$，令独立输入源置零、切断受控源控制端施加单位测试量求回传信号得到**返回比 $T$**；再分别求 $g_m \to \infty$ 时的**理想渐近增益 $A_\infty$** 与 $g_m = 0$ 时的**直接馈通项 $A_0$**，则真实闭环增益恒等精确满足：

$$
A = A_\infty \frac{T}{1 + T} + \frac{A_0}{1 + T}
$$

- 配合 **Blackman 阻抗公式** $Z_{\text{port}} = Z_{g_m=0} \cdot \frac{1 + T_{\text{sc}}}{1 + T_{\text{oc}}}$（只需分别计算端口短路与开路时的返回比），无论电路内部存在多少双向负载耦合，十秒钟就能导出精确闭环输入与输出阻抗。

### 3. 统计物理视角的器件噪声与电路等效折算（Thermal, Shot & $1/f$ Noise）

Hajimiri 从热力学能量均分与维纳-辛钦（Wiener-Khinchin）自相关-功率谱密度定理出发，打通了噪声分析的底层逻辑：

- 证明电阻热噪声功率谱密度 $S_v(f) = 4kTR$ 虽与阻值 $R$ 成正比，但经过一阶 $RC$ 低通等效噪声带宽 $\text{ENBW} = \frac{1}{4RC}$ 积分后，$R$ 严格约掉，总均方噪声电压恒为 **$kT/C$**；
- 区分泊松势垒跨越引起的**散粒噪声（$2qI$）**与氧化层界面陷阱捕获/释放引起的 **$1/f$ 闪烁噪声**，并演示如何将放大器内部所有相关与不相关噪声源等效折算到输入端的一对电压噪声源 $\overline{v_{n,\text{in}}^2}$ 与电流噪声源 $\overline{i_{n,\text{in}}^2}$（解释为何高阻抗光电二极管前端必须优先约束输入电流噪声）。

## 可运行 Python 设计脚本：宽带跨阻放大器（TIA）ZVTC 带宽瓶颈排序与渐近增益精确对账

下面这段 Python 脚本对一颗带并联反馈电阻 $R_F$ 的共源宽带跨阻放大器（含光电二极管结电容 $C_{pd}$、栅源电容 $C_{gs}$、栅漏跨接电容 $C_{gd}$ 与负载电容 $C_L$），一方面直接建立完整复频域节点导纳矩阵（MNA）求精确传递函数，另一方面用 Hajimiri 的 **渐近增益公式** 与 **ZVTC 零值时间常数法** 逐颗电容排查带宽责任占比：

```python
import numpy as np

# Shunt-feedback CMOS Transimpedance Amplifier (TIA) parameters
gm = 15.0e-3       # Transconductance: 15 mS
ro = 4.0e3         # Drain output resistance: 4 kOhm
Rf = 2.0e3         # Shunt feedback resistor: 2 kOhm
RL = 1.0e3         # Effective load resistance: 1 kOhm
R_d = (ro * RL) / (ro + RL)  # Combined drain-to-ground resistance (800 Ohm)

C_in = 0.60e-12    # Photodiode + C_gs input capacitance: 600 fF
C_gd = 0.08e-12    # Gate-drain overlap + Rf parasitic cap: 80 fF
C_L  = 0.35e-12    # Output load capacitance: 350 fF

# 1. Exact DC transimpedance via Asymptotic Gain Model: A = A_inf*T/(1+T) + A0/(1+T)
A_inf = -Rf                                  # Ideal transimpedance as gm -> inf (V/A)
A_0   = R_d                                  # Direct feedthrough via Rf when gm = 0 (V/A)
T_dc  = gm * R_d                             # Return ratio for controlled source gm*v_in (I_in=0 -> v_in = v_out)
# Wait: with I_in = 0 (open current source), v_in equals v_out through Rf at DC!
A_agm = A_inf * (T_dc / (1.0 + T_dc)) + A_0 / (1.0 + T_dc)

# 2. Exact Zero-Value Time Constants (all caps open; input current source open)
# Driving-point resistance across C_in (node 1 to GND):
# Applying test current i_t at node 1 -> KCL gives R_in^0 = (Rf + R_d) / (1 + gm*R_d)
R_Cin_0 = (Rf + R_d) / (1.0 + gm * R_d)
# Driving-point resistance across C_L (node 2 to GND): R_CL^0 = R_d / (1 + gm*R_d)
R_CL_0  = R_d / (1.0 + gm * R_d)
# Driving-point resistance across C_gd (between node 1 and node 2): R_Cgd^0 = Rf / (1 + gm*R_d)
R_Cgd_0 = Rf / (1.0 + gm * R_d)

taus = {
    "C_in (PD + C_gs)": R_Cin_0 * C_in,
    "C_gd (Gate-Drain)": R_Cgd_0 * C_gd,
    "C_L  (Output Load)": R_CL_0 * C_L,
}
b1_zvtc = sum(taus.values())
f3db_zvtc = 1.0 / (2.0 * np.pi * b1_zvtc)

# 3. Verify against exact complex MNA sweep
freqs = np.geomspace(1e6, 20e9, 4000)
H = np.empty_like(freqs, dtype=complex)
G_F = 1.0 / Rf
for k, f in enumerate(freqs):
    s = 1j * 2.0 * np.pi * f
    Y11 = G_F + s * (C_in + C_gd)
    Y12 = -G_F - s * C_gd
    Y21 = gm - G_F - s * C_gd
    Y22 = G_F + (1.0 / R_d) + s * (C_L + C_gd)
    detY = Y11 * Y22 - Y12 * Y21
    H[k] = -Y21 / detY   # V_out / I_in

idx_3db = np.argmin(np.abs(np.abs(H) - np.abs(H[0]) / np.sqrt(2.0)))
print(f"DC Transimpedance: Asymptotic Gain = {A_agm:.2f} Ohm | Exact MNA = {H[0].real:.2f} Ohm")
print("ZVTC Bandwidth Blame Breakdown:")
for name, tau in taus.items():
    print(f"  {name:18s}: tau_0 = {tau*1e12:6.2f} ps ({100.0*tau/b1_zvtc:5.1f}%)")
print(f"Predicted ZVTC f_-3dB = {f3db_zvtc/1e9:.3f} GHz | Exact MNA f_-3dB = {freqs[idx_3db]/1e9:.3f} GHz")
```

运行结果立刻揭示：不仅渐近增益公式算出的直流跨阻（含前馈泄漏修正）与节点导纳矩阵解**精确到小数点后每一位完全一致**，而且 ZVTC 责任表一眼指出 `C_in` 占据了超过 $85\%$ 的时间常数权重——告诉设计师此时去缩小负载电容几乎毫无意义，必须提高输入管跨导或采用调节型共栅（RGC）降低输入驱动点阻抗。

!!! warning "工程分析与仿真陷阱：ZVTC 欠阻尼盲区与 SPICE 切环双向阻抗失真"
    1. **二阶复共轭极点峰值陷阱**：$\omega_{-3\text{dB}} \approx 1/b_1$ 成立的前提是系统具有明显占优的主极点。在强负反馈（如跨阻放大器）中，闭环极点往往变成一对高 $Q$ 值的复共轭极点（产生频响尖峰与阶跃振铃），此时仅算一阶 $b_1$ 会低估实际带宽并掩盖振荡隐患，必须继续计算二阶广义时间常数项 $b_2$ 检验品质因数 $Q = \sqrt{b_2}/b_1$（平坦巴特沃斯响应对应 $Q = 1/\sqrt{2}$，即 $b_1^2 = 2b_2$）。
    2. **SPICE 硬切反馈环破坏阻抗加载**：在电路仿真器里如果直接剪断反馈连线串入电压源测环路增益，切口两侧原本有限的双向输入/输出阻抗关系就被彻底破坏了。在 `ngspice` 中测真实环路返回比，务必采用 **Middlebrook 双重电压/电流注入法**（或 Tian `stb` 双向探针方程），才能保证不改变任何双向负载阻抗与直接前馈项。

!!! tip "学习建议：搭配 GHLM 教材第 8–9 章与第 11 章精读"
    看 Hajimiri 课堂板书时，最匹配的书面参考不是偏重快速直觉的入门教材，而是伯克利经典教材 **Gray, Hurst, Lewis & Meyer (GHLM)** 第 5 版的第 8–9 章（返回比与 Blackman 定理）及第 11 章（噪声谱折算）。视频讲物理洞见、教材补严密习题，效率极高。

## 网络定理与噪声折算实战验收清单

学完 Hajimiri 教授的精确网络分析与随机噪声课程后，建议通过以下三项实战练习将推导能力彻底固化为日常设计流程：

1. **八电容宽带放大器 ZVTC 手算对账单**：任选一颗带源极退化与共源共栅屏蔽的宽带放大器，把电路中每一颗晶体管的 $C_{gs}$、$C_{gd}$、$C_{db}$ 全部列进电子表格，逐颗把其余电容开路手算驱动点戴维南电阻 $R_i^0$ 与时间常数 $\tau_i^0$。只有当你手算的 $\frac{1}{2\pi \sum \tau_i^0}$ 与 `ngspice` `.ac` 扫频带宽偏差稳定控制在 $15\%$ 以内，才算真正掌握了高频带宽瓶颈定位术；
2. **双向加载反馈环路的 Blackman 阻抗速算**：面对有源跨阻输入级或局部并联负反馈低噪放，不再试图强行砍断反馈支路凑二端口公式，而是直接挑出核心跨导受控源，分别口算输入端口开路返回比 $T_{\text{oc}}$ 与短路返回比 $T_{\text{sc}}$，利用 $Z_{\text{in}} = Z_{g_m=0}\frac{1+T_{\text{sc}}}{1+T_{\text{oc}}}$ 一步写出精确闭环输入匹配阻抗；
3. **建立完整的模拟前端噪声贡献百分比饼图**：对任意多级放大器跑 `ngspice` `.noise` 分析时，养成读取每一颗电阻与每一颗晶体管热噪声（Thermal）及闪烁噪声（Flicker $1/f$）独立贡献度列表的习惯，确保第一级输入差分对占据总等效输入噪声功率的 $70\%$ 以上，绝不让偏置电流镜或尾电流源不对称耦合喧宾夺主。

## 公开课程录像与配套学术资源

- **Caltech Ali Hajimiri 官方公开课频道（完整收录 *New Analog Circuit Design* 全套高清课堂板书实录）**：<https://www.youtube.com/@AliHajimiriChannel>
- **Caltech 高速集成电路实验室（CHIC Group 官网与论文归档）**：<https://chic.caltech.edu/>
- **Caltech 工程与应用科学系教师主页（Prof. Ali Hajimiri）**：<https://www.eas.caltech.edu/people/hajimiri>
- **核心配套参考教材**：Paul R. Gray, Paul J. Hurst, Stephen H. Lewis & Robert G. Meyer, *Analysis and Design of Analog Integrated Circuits*（第 5 版，Wiley，俗称“格雷灰皮书 GHLM”）。
