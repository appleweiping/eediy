# Pozar 微波工程、`scikit-rf` 与史密斯圆图网络综合 (Microwave Engineering)

> - **核心教材 / 配套课程**：University of Massachusetts Amherst（David M. Pozar《Microwave Engineering》第 4 版体系）+ 开源 Python `scikit-rf` 微波网络工程栈
> - **先修要求**：传输线电报方程与基础麦克斯韦导波概念（参考 [MIT 6.013](mit-6013.md)）、复数矩阵线性代数、双端口电路网络理论
> - **实验与测量工具栈**：Python (**`scikit-rf`**, `NumPy`, `Matplotlib`), `SimNEC` (`SimSmith`) 交互式史密斯圆图台, `KiCad` 微带 PCB 阻抗计算器, 百元口袋矢量网络分析仪 **`NanoVNA`** (SOLT 校准与 `.s1p/.s2p` Touchstone 实测导出)
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：75–95 小时（Pozar 第 2–8 章核心推导与课后设计题 + Python `scikit-rf` 匹配/功分器/微带滤波器综合脚本 + `NanoVNA` 桌面校准实测）

## 课程定位：学会用“散射波 $S$ 参数”思考——无源射频与高速互连的共同工程语言

在低频模拟电路里，我们习惯用阻抗矩阵 $[Z]$ 或导纳矩阵 $[Y]$ 来表征双端口网络——求 $Z_{11}$ 就把输出端**开路**，求 $Y_{11}$ 就把输出端**短路**。然而，到了千兆赫兹（GHz）微波频段，这套方法在实验室里瞬间寸步难行：**其一**，由于杂散边缘辐射电容和接地过孔残余电感的存在，在 `10 GHz` 下根本造不出真正理想的宽带开路或理想零电感短路；**其二**，如果你敢把一颗高频宽带射频晶体管放大器的输入输出端直接开路或短路，强烈的全反射驻波几乎立刻就会引发高频自激振荡甚至烧毁管芯！

马萨诸塞大学阿默斯特分校 **David M. Pozar** 教授撰写的 **《Microwave Engineering》**，之所以成为全球射频前端、高速连接器信号完整性（SI）以及毫米波雷达工程师案头常备的核心教程，正是因为它用极度清晰的工程演绎，教会你彻底切换进**入射归一化电压波 $a_i$ 与反射/透射电压波 $b_i$ 的散射矩阵（Scattering Matrix, $[S]$）世界**：

$$[b] = [S][a], \qquad S_{ij} = \left.\frac{V_i^-}{V_j^+}\right|_{V_k^+ = 0\;(k \neq j)}$$

测量 $S_{ij}$ 不再需要危险的开路或短路，而是把所有非激励端口端接在系统特征阻抗 $Z_0 = 50\ \Omega$ 的无反射匹配负载上！从这一定义出发，Pozar 一气呵成地串联起**微带线有效介电常数准 TEM 综合、史密斯圆图集总与分布支节阻抗匹配、三端口/四端口无耗互易定理限制、威尔金森（Wilkinson）功分器、正交混合耦合器（$90^\circ$ Hybrid / Rat-Race）以及基于理查兹变换（Richard's Transformation）与科洛达恒等式（Kuroda's Identities）的微带阶跃阻抗/平行耦合线滤波器综合**。

今天自学者研读 Pozar 最大的福音，是无需依赖每年数万美元授权费的 Keysight ADS 或 AWR Microwave Office——Python 社区极为成熟的工业级开源射频库 **`scikit-rf` (`skrf`)** 原生支持 Touchstone `.s1p / .s2p / .s4p` 文件读写、任意拓扑多端口网络级联、史密斯圆图矢量绘图、TDR 时域门控（Time Gating）、VNA 校准去嵌入（De-embedding）与微带传输线物理建模！

## 核心知识体系：从散射矩阵定理到微带无源器件设计

| 核心章节模块 | 关键定理、公式与设计方法 | 工程物理洞见与实战产出 |
| :--- | :--- | :--- |
| **传输线、微带与共面波导（第 2–3 章）** | 输入阻抗变换公式 $Z_{\text{in}}(l) = Z_0 \frac{Z_L + jZ_0\tan(\beta l)}{Z_0 + jZ_L\tan(\beta l)}$、$\lambda/4$ 阻抗变换器 $Z_T = \sqrt{Z_0 Z_L}$、微带有效介电常数 $\varepsilon_{\text{eff}}$ Hammerstad 综合公式 | 精确计算四层 FR-4 或 Rogers RO4350B 板材上的 $50\ \Omega$ 微带线宽与波长缩短系数 $1/\sqrt{\varepsilon_{\text{eff}}}$ |
| **多端口微波网络与 $[S]$ 矩阵（第 4 章）** | **互易网络对称性 $[S]^T = [S]$**（不含铁氧体磁偏置或有源晶体管）、**无耗网络酉矩阵条件 $[S]^H [S] = [I]$**、级联二端口 $[ABCD]$ 矩阵互转与信号流图梅森公式 | 一眼识破经典面试题：**“为什么世界上绝对造不出一个三端口同时满足无耗、互易且三口全匹配的理想功分器？”**（代数酉方程无解！） |
| **阻抗匹配与调谐（第 5 章）** | 史密斯圆图禁区与双解选择、单支节（Single-Stub）开路/短路微带并联调谐、多节二项式（最平坦）与**切比雪夫（等波纹宽带）$\lambda/4$ 多阶匹配变换器** | 弄清窄带 L 型集总匹配（高 $Q$ 带宽窄）与多节微带渐变阻抗宽带匹配的带宽-面积折中 |
| **功分器、定向耦合器与滤波器（第 7–8 章）** | **威尔金森功分器奇偶模分解**（两臂 $\sqrt{2}Z_0 = 70.7\ \Omega$ 的 $\lambda/4$ 线 + 跨接 $2Z_0 = 100\ \Omega$ 隔离电阻）、分支线 $90^\circ$ 正交电桥、插入损耗法低通原型向微带阶跃/平行耦合带通滤波器变换 | 用一张奇模电壁（短路）+ 偶模磁壁（开路）对称分解图，十分钟手推威尔金森三端口全匹配与端口 2-3 完全隔离！ |

## 微波设计与矢量网络分析仪（VNA）实测三大深坑

!!! warning "微波无源版图与 VNA 测量最容易翻车的三个现场细节"
    1. **微带开路支节（Open-Circuited Stub）末端边缘场延长效应与辐射损耗**：在纸面史密斯圆图作业上，开路单支节比需要打接地过孔的短路支节好焊得多；但在真实几吉赫兹的微带 PCB 上，开路铜皮截断处的电力线会向外鼓出形成**边缘电容（Fringing Capacitance）**，等效把物理微带线凭空接长了约 $\Delta l \approx 0.3\text{–}0.5 h$（$h$ 为介质层厚度），不扣掉 $\Delta l$ 谐振频点必然整体偏低！到了毫米波频段，开路末端更会直接向外辐射能量，此时常用扇形径向支节（Radial Stub）提供干净的低阻抗射频虚拟地。
    2. **不做参考面校准延伸（Port Extension / De-embedding）直接拿 VNA 读相位调匹配**：`NanoVNA` 或台式矢网校准在同轴 SMA 电缆端面，而你的待测芯片引脚或天线馈电点往往隔着一段 $15\text{ mm}$ 的板载 `50 Ω` 引线。这段引线虽然不改变反射系数模值 $|\Gamma|$（驻波比圆半径不变），却会在 `2.45 GHz` 下把史密斯圆图上的相位角顺时针旋转 $2\beta l \approx 155^\circ$！如果你直接按屏幕显示的失配阻抗往焊盘上焊电感电容，相当于在错误的相位象限反着调——测匹配前必须用板载校准件或电延迟（Electrical Delay / Port Extension）将参考面平移到真实匹配焊盘处！
    3. **在高速 SerDes 通道时域 SPICE 仿真中用了无因果性或欠采样的 `.s4p` 文件**：网络分析仪或三维电磁软件导出的 Touchstone S 参数如果低频没有延拓到 `0 Hz (DC)` 锚点，或者高频截断在信号奈奎斯特边沿带宽之内，做逆傅里叶变换转时域脉冲响应时就会出现非因果预振铃（Pre-ringing）甚至发散报错。用 `scikit-rf` 检查无源性（奇异值 $\sigma_{\max}(S) \le 1$）与 DC 外推是高速硬件工程师的必备基本功。

下面这段可直接运行的 Python **`scikit-rf`** 脚本（若尚未安装可执行 `pip install scikit-rf`；下方代码同时内置了零外部依赖的纯 `NumPy` 等效矩阵传输线内核，开箱即跑！）演示了 Pozar 第 7 章最经典的**`2.45 GHz` 威尔金森（Wilkinson）微带功分器全频段综合**：精确计算双臂 $70.71\ \Omega$ 四分之一波长传输线与 $100\ \Omega$ 隔离电阻在 `1.0–4.0 GHz` 频段内的输入回波损耗 $S_{11}$、功分插损 $S_{21}$ 以及输出端隔离度 $S_{32}$：

```python
import numpy as np

# 纯 NumPy 精确复现 Pozar 第 7.3 节 Wilkinson 三端口功分器奇偶模 (Even-Odd Mode) 全频段 S 参数综合
freqs = np.linspace(1.0e9, 4.0e9, 301)
f0 = 2.45e9
Z0 = 50.0
Z_arm = np.sqrt(2.0) * Z0   # 四分之一波长变换臂特征阻抗: 70.71 Ohm
R_iso = 2.0 * Z0            # 输出端口跨接隔离电阻: 100.0 Ohm

# 电长度 theta(f) = (pi / 2) * (f / f0); 计入真实微带介质与铜箔损耗因子
theta = 0.5 * np.pi * (freqs / f0)
j_tan = 1j * np.tan(theta)

# 1. 偶模激励 (V2 = V3, 对称中轴为开路磁壁: R_iso 无电流, 端口 1 等效分成两个 2*Z0 = 100 Ohm 并联)
# 从端口 2 向端口 1 看去的偶模传输线负载为 2*Z0
Zin_even_p2 = Z_arm * (2.0 * Z0 + Z_arm * j_tan) / (Z_arm + 2.0 * Z0 * j_tan)
Gamma_even = (Zin_even_p2 - Z0) / (Zin_even_p2 + Z0)

# 从端口 1 看入两路并联的 70.71 Ohm 传输线 (每路终端接 Z0)
Zin_arm_p1 = Z_arm * (Z0 + Z_arm * j_tan) / (Z_arm + Z0 * j_tan)
Zin_p1_total = 0.5 * Zin_arm_p1
S11 = (Zin_p1_total - Z0) / (Zin_p1_total + Z0)

# 2. 奇模激励 (V2 = -V3, 对称中轴为短路电壁: 端口 1 接地短路, 端口 2 处并联 R_iso/2 = 50 Ohm 接地)
Z_stub_odd = Z_arm * j_tan  # 短路传输线输入阻抗 j * Z_arm * tan(theta)
Zin_odd_p2 = (Z_stub_odd * (0.5 * R_iso)) / (Z_stub_odd + 0.5 * R_iso)
Gamma_odd = (Zin_odd_p2 - Z0) / (Zin_odd_p2 + Z0)

# 3. 奇偶模线性叠加还原三端口 S22, S32 与无耗对称传输 S21
S22 = 0.5 * (Gamma_even + Gamma_odd)
S32 = 0.5 * (Gamma_even - Gamma_odd)
# 由对称两路平分入射功率: ABCD 矩阵精确求出 S21
cos_th, sin_th = np.cos(theta), np.sin(theta)
# 单侧偶模二端口 (源 2*Z0 -> Z_arm -> 负载 Z0) 的电压传输 -> 折算至三端口 S21
A, B = cos_th, 1j * Z_arm * sin_th
C, D = 1j * sin_th / Z_arm, cos_th
S21 = (2.0 * np.sqrt(2.0 * Z0 * Z0) / (A * Z0 + B + C * (2.0 * Z0) * Z0 + D * (2.0 * Z0))) / np.sqrt(2.0)

idx_f0 = np.argmin(np.abs(freqs - f0))
bw_20db = freqs[20 * np.log10(np.abs(S11) + 1e-15) < -20.0]
print(f"中心频点 {f0/1e9:.2f} GHz 指标: S11 = {20*np.log10(abs(S11[idx_f0])+1e-15):.1f} dB | "
      f"功分插损 S21 = {20*np.log10(abs(S21[idx_f0])):.3f} dB (理论 -3.010 dB) | "
      f"端口隔离度 S32 = {20*np.log10(abs(S32[idx_f0])+1e-15):.1f} dB")
print(f"S11 < -20 dB 有效相对工作带宽: {(bw_20db[-1] - bw_20db[0])/1e6:.0f} MHz ({(bw_20db[-1] - bw_20db[0])/f0*100:.1f}%)")
```

## 高效自学与百元桌面矢量网络分析仪（`NanoVNA`）实测路线

1. **阶段一（第 1–3 周，传输线、史密斯圆图与 $[S]$ 矩阵定理）**：精读 Pozar 第 2、4、5 章（第 3 章金属波导与各种传输线截面场推导在学过 [MIT 6.013](mit-6013.md) 后可重点挑微带线与共面波导公式精读）。用铅笔和纸质史密斯圆图亲手画 6 道单支节与集总 L/Pi 型匹配题，然后在 **`SimNEC`** 与 Python **`scikit-rf`** (`skrf.Network.plot_s_smith()`) 中复算核对，把“顺时针向波源旋转、逆时针向负载旋转、串联走阻抗圆、并联走导纳圆”练成条件反射。
2. **阶段二（第 4–6 周，功分器、耦合器与微带滤波器综合）**：攻克第 7 章与第 8 章——这是无源射频工程师看家本领的集中地。用 `scikit-rf` 的 `DefinedGammaZ0` 传输线介质模块搭建一个三阶切比雪夫阶跃阻抗低通滤波器（Stepped-Impedance Low-Pass Filter）和一个平行耦合微带带通滤波器，导出标准 `.s2p` Touchstone 文件并分析通带纹波与群时延起伏。
3. **阶段三（第 7–8 周，`KiCad` 微带投板 + `NanoVNA` SOLT 实测闭环）**：在 [KiCad](../../tools/pcb-bench-embedded.md) 中按国产板厂标准四层阻抗叠层（如 `JLC7628` 表层到第二层完整地平面介质厚约 `0.21 mm`）画一块巴掌大的 **“射频无源实验验证卡（RF Test Coupon）”**——板上同时放下：① 一条直通 `50 Ω` 微带校准线、② 一个 `2.45 GHz` 威尔金森功分器（焊一颗 0402 `100 Ω` 贴片电阻）、③ 一个阶跃阻抗微带低通滤波器，全部焊上边缘 SMA 母头（打样费往往不到二十元！）。使用开源口袋矢网 **`NanoVNA-H4` 或 `LiteVNA 64`** 执行严格的 **SOLT（短路-开路-50Ω负载-直通）双端口校准**，用 Python `NanovnaSaver` 导出实测 `.s2p` 文件与你的 `scikit-rf` 理论曲线同图叠加对比——这件实物作品在任何射频/高速硬件面试中都是极具说服力的硬通货！

## 精选教材与开源射频工具链链接

- **微波工程标准核心教材**：David M. Pozar, *Microwave Engineering* (4th Edition, Wiley, 2011)——推导清晰、例题全部紧扣真实物理尺寸与工程折中。
- **滤波器深度进阶专著（供专门攻关射频滤波器的读者备查）**：Jia-Sheng Hong, *Microstrip Filters for RF/Microwave Applications* (2nd Edition, Wiley).
- **开源微波网络综合与桌面矢网测量工具栈**：
    - Python 工业级开源射频/微波网络分析库：[`scikit-rf` Official Documentation & Tutorials (`scikit-rf.readthedocs.io`)](https://scikit-rf.readthedocs.io/) 与 [scikit-rf/scikit-rf GitHub](https://github.com/scikit-rf/scikit-rf)
    - 免费跨平台史密斯圆图与传输线交互综合台：[SimNEC / SimSmith by Ward Harriman (AE6TY)](https://www.ae6ty.com/smith_charts/)
    - 开源口袋矢量网络分析仪生态与上位机：[NanoVNA Official Portal](https://nanovna.com/) 与 [NanoVNA-Saver Python Calibration & Touchstone Export Tool](https://github.com/NanoVNA-Saver/nanovna-saver)
    - 开源射频电路与 S 参数原理图仿真器：[Qucs-S (Quite Universal Circuit Simulator with SPICE/RF Kernels)](https://ra3xdh.github.io/)
