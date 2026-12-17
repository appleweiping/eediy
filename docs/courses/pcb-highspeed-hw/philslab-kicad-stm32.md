# Phil's Lab: Mixed-Signal STM32 & DSP 4-Layer KiCad PCB Design to SMT Assembly（KiCad 混合信号四层板全流程实战）

> - **主讲工程师 / 开源体系**：Philip Salmony（Phil's Lab，剑桥工程背景硬件/DSP 系统设计师，完整公开长视频实战流与开源 KiCad 工程）
> - **先修要求**：模拟与数字电路基础（MIT 6.002 / [TI Precision Labs 运放基础](../circuits/ti-precision-labs-opamps.md)）及微控制器外设接口概念
> - **EDA 与投产工具栈**：`KiCad 8 / 9`（层次化原理图、受控阻抗约束规则、3D 检查）+ Python（微带线特征阻抗与晶振参数核算）+ JLCPCB / PCBWay 四层受控阻抗叠层与贴片（SMT）DFM 规范
> - **课程难度**：🌟🌟🌟
> - **预计学时**：45–65 小时（跟随 2–3 套两小时级从零到投产完整实录 + 独立画完并投产一块含 STM32、LDO/Buck、USB 与音频/传感器 ADC 的四层混合信号板）

## 工程视角审视：彻底淘汰老旧双面板跳线思维，建立现代四层板低感标准化工作流

许多高校电子竞赛和初学者教程至今还在教大家画双面 PCB，或者在四层板上沿用二十年前教科书里的 `顶层信号 (SIG) - 内电层地 (GND) - 内电层整版电源 (PWR) - 底层信号 (SIG)` 传统叠层。结果一画混合信号电路（包含 `STM32H7` 主控、开关电源、晶振、USB 差分对以及 `16/24-bit` 音频或传感器 ADC/DAC），板子回来的底噪和电源纹波惨不忍睹。

资深混合信号与数字信号处理硬件工程师 **Philip Salmony（Phil's Lab）** 在其系统化的 **KiCad 全流程无删减硬件设计实录** 中，向全球硬件自学者普及了一套极其干净、现代且一版成功率极高的四层板工业级规范。这套教程最宝贵的价值不是教你点哪个菜单图标，而是把**每一条走线、每一个过孔落点背后的回路电感与可制造性（DFM）逻辑**边画边讲清楚。

## 五大核心板级设计规范拆解

### 1. 现代四层板黄金叠层：`SIG - GND - GND - SIG/PWR` 为何完胜传统内电源层？

在今天四层板打样与双面板几乎同价（五片 10cm×10cm 四层板仅需几十元人民币 / 数美元）的制造背景下，Phil's Lab 强烈推崇采用非对称薄外层半固化片（如 `7628` 或 `3313` Prepreg，外层铜箔距相邻内层仅 **$0.10\text{–}0.20\text{ mm}$**，中间芯板 Core 约 $1.0\text{–}1.2\text{ mm}$）的 **`L1(信号+局部电源) - L2(完整地平面) - L3(完整地平面) - L4(信号+局部树状/多边形电源)`** 叠层：

- **电磁场极致束缚**：表层信号距离下方完整 GND 平面仅 $0.1\text{–}0.2\text{ mm}$，电磁场绝大部分锁死在极薄介质层内，线间串扰和对外辐射比 $1.6\text{ mm}$ 双面板低一个数量级以上；
- **换层过孔零回流断层**：当一条高速信号线从 `L1` 打过孔换到 `L4` 时，它的高频镜像返回电流也要从 `L2` 切换到 `L3`！由于 `L2` 和 `L3` 都是地平面，只需在信号过孔旁紧挨着打一颗**缝合地过孔（GND Stitching Via）**，返回电流就能零阻抗无缝切换；而在传统 `SIG-GND-PWR-SIG` 叠层中，信号换层意味着参考面从 `GND` 突变成异电位的 `PWR`，返回电流被迫绕行到远处跨接电容才能形成回路！
- **去耦效果更优**：传统内层 `GND` 与 `PWR` 之间隔着 $1.0\text{ mm}$ 以上的厚芯板（Core），极板间距太大导致平板电容微乎其微；不如在表层芯片引脚旁直接铺局部电源铜皮配合紧贴 `L2` 地的低感去耦电容。

### 2. 去耦电容的“安装回路电感（Mounting Loop Inductance）”极小化布局

原理图上画在角落的一排 `100 nF` 去耦电容并不自动起作用！在百兆赫兹高频下，决定去耦效果的不是容值，而是 `电源焊盘 -> 电容内部 -> 地过孔 -> 地平面 -> 芯片地引脚` 围成的**电流环面积（回路寄生电感 $L_{\text{loop}}$）**。标准动作是：选小封装（`0402` 优于 `0805`，因焊盘间距更短），将电容紧贴芯片引脚放置，且在电容焊盘外侧/侧面**直接成对打下地过孔与电源连接（先经过电容焊盘再进芯片引脚）**，绝不允许几颗电容共用一条细长引线再去打单颗过孔。

### 3. 皮尔斯（Pierce）无源晶振抗干扰布局与外接负载电容精确计算

新手最常翻车的点是直接把晶振数据手册上的标称负载电容（如 $C_{\text{load,spec}} = 8\text{ pF}$ 或 $12\text{ pF}$）焊到两脚对地电容上，导致时钟频偏超标甚至低温不起振！因为两颗外接电容 $C_1, C_2$ 在晶体两端看进去是**串联**关系，且必须扣除 MCU 引脚与走线杂散电容 $C_{\text{stray}} \approx 3\text{–}5\text{ pF}$：

$$
C_{1} = C_{2} = 2 \cdot \left(C_{\text{load,spec}} - C_{\text{stray}}\right)
$$

同时，晶振下方 `L1` 禁布任何无关数字/电源走线，外圈包地铜皮并密集打缝合过孔锚定到 `L2` 完整地平面，防止包地浮铜变成寄生单极子谐振天线，并核验晶振驱动功率（Drive Level）防止过驱老化。

### 4. USB $90\ \Omega$ 差分对受控阻抗布线、ESD 就近拦截与相位等长

根据代工厂真实层压参数计算共面/边缘耦合微带线线宽与线距（锁定奇模差分阻抗 $Z_{\text{diff}} = 90\ \Omega \pm 10\%$）；高速信号从 Type-C 连接器进板后**必须严格按直线穿过超低结电容（$< 0.5\text{ pF}$）TVS 保护阵列的焊盘，绝不留分叉残桩（Stub）**，并在发散不对称处（连接器焊盘出口处）就近做平滑小蛇形相位补偿。

### 5. 从 KiCad ERC/DRC 签核到 SMT 贴片厂生产交付（Gerber + BOM + CPL 坐标旋转校验）

完整走通层次化子原理图（Hierarchical Sheets）复用、自定义约束规则（`kicad_dru`）、丝印极性点对齐、钻孔与阻焊开窗审查，以及最容易导致整批贴反芯片的 **CPL（Component Placement List 贴片坐标与 `0°` 第一引脚旋转角在贴片厂 3D 预览界面的人工逐颗复核）**。

## 可运行 Python 硬件参数核算脚本：四层板 `7628` 叠层 $50\ \Omega$ / $90\ \Omega$ 差分线宽与晶振负载电容计算器

在打开 KiCad 配置 `Board Setup -> Constraints` 前，直接运行下方 Python 脚本，即可针对国内主流打样厂（如嘉立创 `JLC04161H-7628` 四层标准叠层：`L1-L2` 介质厚 $h = 0.2104\text{ mm}, \varepsilon_r = 4.6$，外层 $1\text{ oz}$ 铜厚 $t = 0.035\text{ mm}$）利用 Wadell / IPC-2141 工程公式精确反解出 **$50\ \Omega$ 单端线宽**、**USB $90\ \Omega$ 紧密耦合差分对线宽/线距**以及**无源晶振匹配电容与跨导起振安全裕度（Gain Margin $> 5$）**：

```python
import numpy as np

def microstrip_z0(w_mm: float, h_mm: float = 0.2104, t_mm: float = 0.035, er: float = 4.6) -> float:
    """Hammerstad-Jensen / IPC-style outer-layer microstrip characteristic impedance Z0 (Ohm)."""
    w_eff = w_mm + (t_mm / np.pi) * np.log(1.0 + (4.0 * np.e * h_mm) / (t_mm * (1.0 / np.tanh(np.sqrt(6.517 * w_mm / h_mm))) ** 2))
    u = w_eff / h_mm
    er_eff = 0.5 * (er + 1.0) + 0.5 * (er - 1.0) * ((1.0 + 12.0 / u) ** (-0.5))
    if u <= 1.0:
        z0 = (60.0 / np.sqrt(er_eff)) * np.log(8.0 / u + 0.25 * u)
    else:
        z0 = (120.0 * np.pi / np.sqrt(er_eff)) / (u + 1.393 + 0.667 * np.log(u + 1.444))
    return float(z0)

def diff_microstrip_zdiff(w_mm: float, s_mm: float, h_mm: float = 0.2104, t_mm: float = 0.035, er: float = 4.6) -> float:
    """Edge-coupled differential microstrip impedance Z_diff (Kirschning-Jansen coupling approximation)."""
    z0_single = microstrip_z0(w_mm, h_mm, t_mm, er)
    # Empirical tight edge-coupling reduction factor for s/h in [0.4, 3.0]
    k_couple = 1.0 - 0.48 * np.exp(-0.96 * (s_mm / h_mm))
    return float(2.0 * z0_single * k_couple)

# 1. Solve 50-Ohm single-ended & 90-Ohm USB differential trace geometry on 4-layer 7628 stackup (h = 0.2104 mm)
w_candidates = np.linspace(0.12, 0.55, 1000)
w_50 = w_candidates[np.argmin([abs(microstrip_z0(w) - 50.0) for w in w_candidates])]
s_usb = 0.15  # 0.15 mm (~6 mil) manufacturer-friendly differential gap
w_usb90 = w_candidates[np.argmin([abs(diff_microstrip_zdiff(w, s_usb) - 90.0) for w in w_candidates])]

# 2. Pierce Crystal Oscillator Load Capacitor & Startup Transconductance Margin Check (STM32 HSE 25 MHz)
f_xtal, C_load_spec, C_stray, C0_shunt, R_esr = 25.0e6, 8.0e-12, 3.2e-12, 2.5e-12, 50.0
gm_mcu = 15.0e-3  # MCU inverter transconductance: 15 mS
C_ext = 2.0 * (C_load_spec - C_stray)
gm_crit = 4.0 * R_esr * ((2.0 * np.pi * f_xtal) ** 2) * ((C0_shunt + C_load_spec) ** 2)
gain_margin = gm_mcu / gm_crit

print("=== 4-Layer 7628 Stackup (h = 0.2104 mm, er = 4.6, 1 oz Cu) Routing Rules ===")
print(f"  50-Ohm Single-Ended Trace : W = {w_50:.3f} mm -> Z0 = {microstrip_z0(w_50):.2f} Ohm")
print(f"  90-Ohm USB Diff Pair      : W = {w_usb90:.3f} mm, Gap S = {s_usb:.3f} mm -> Z_diff = {diff_microstrip_zdiff(w_usb90, s_usb):.2f} Ohm")
print("=== 25 MHz HSE Crystal Startup & Load Capacitance Audit ===")
print(f"  External C1 = C2          : {C_ext*1e12:.1f} pF (recommend standard NP0/C0G 10 pF 0402)")
print(f"  Critical gm_crit          : {gm_crit*1e3:.2f} mS | Startup Gain Margin (gm/gm_crit) = {gain_margin:.1f}x [Target > 5.0x]")
```

只需看最后两行输出：如果你为了追求低漂移误买了一颗大标称负载电容 $C_{\text{load,spec}} = 20\text{ pF}$ 且高串联内阻 $R_{\text{ESR}} = 100\ \Omega$ 的廉价小封装 $25\text{ MHz}$ 晶振，临界起振跨导 `gm_crit` 会按平方律暴涨近 10 倍，把 `gain_margin` 直接压到 `< 2.0x`——在冬天 $-20^\circ\text{C}$ 冷启动时整批板子晶振停振死机！学会在画图前用 15 行 Python 验算晶振跨导裕度，正是量产工程师与业余爱好者的分界线。

!!! warning "SMT 贴片投产三大低级翻车事故：BGA/QFN 散热焊盘塞满锡膏、自制封装引脚镜像与晶振电容错选 X7R"
    1. **QFN 底部裸露散热焊盘（EPad）钢网 $100\%$ 开窗导致芯片浮高虚焊**：QFN 封装底部中心大接地散热焊盘如果钢网全开窗，回流焊时大量融化的锡膏会把芯片像救生圈一样往上顶浮起来，导致四周密脚信号引脚全部悬空开路！KiCad 封装属性中中心大焊盘的钢网层（`F.Paste`）必须拆分为覆盖率约 **$50\%\text{–}65\%$ 的田字格小窗口（Windowed Paste Aperture）**，且散热地过孔注意阻焊塞孔或避开锡膏区以防漏锡。
    2. **晶振匹配电容严禁使用 X7R / X5R 介质**：X7R 陶瓷电容容值随温度剧烈漂移 $\pm 15\%$ 且具有压电微音效应，焊在晶振两端会直接毁掉实时时钟与 USB 时钟频偏精度；晶振外接几皮法至十几皮法电容**必须强制指定 `C0G / NP0`（$\pm 30\text{ ppm/}^\circ\text{C}$ 零偏压衰减）I 类高频陶瓷介质**。
    3. **未用 3D 贴片预览核对二极管阴极横杠与芯片 Pin-1 圆点**：不同元器件厂商卷带包装里的 `0°` 初始朝向千差万别，下单 SMT 前务必在打样厂在线 DFM 3D 贴片仿真器里放大逐颗确认每颗 LDO、TVS、二极管和 MCU 的第 1 脚极性圆点完全吻合。

!!! tip "实操通关建议：克隆 Phil's Lab 开源 KiCad 工程对照走线细节"
    打开他的 GitHub 开源仓库，直接用 KiCad 打开一块已量产的 STM32 + 音频编解码器四层板 `.kicad_pcb` 文件，逐层开关 `F.Cu`、`In1.Cu`、`In2.Cu`、`B.Cu` 观察他如何处理开关电源 `SW` 高压斩波节点最小化铜皮面积与反馈线远端避让，两个晚上就能纠正你过去几年的坏习惯。

## 公开课程录像、开源硬件仓库与工具文档

- **Phil's Lab 官方公开教学频道（含 2 小时+ 完整 *KiCad STM32 PCB Design Full Walkthrough*、*Mixed-Signal PCB Layout* 与 *4-Layer PCB Stackup Guidelines* 系列实录）**：<https://www.youtube.com/@PhilsLab>
- **Philip Salmony 官方开源硬件与 DSP 代码仓库（GitHub `pms67`）**：<https://github.com/pms67>
- **KiCad EDA 官方文档与自定义设计规则（Custom Design Rules `.kicad_dru`）手册**：<https://docs.kicad.org/>
- **ST 官方微控制器晶振起振裕度硬件设计应用笔记（AN2867 *Oscillator Design Guide for STM8AF/AL/S, STM32 MCUs and MPUs*）**：<https://www.st.com/resource/en/application_note/cd00221665-oscillator-design-guide-for-stm8afals-stm32-mcus-and-mpus-stmicroelectronics.pdf>
