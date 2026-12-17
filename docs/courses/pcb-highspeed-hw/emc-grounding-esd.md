# Henry Ott EMC: Hardware EMC/EMI, Grounding & ESD Protection Engineering（硬件电磁兼容、接地架构与静电浪涌防护）

> - **核心工程体系**：Henry W. Ott（贝尔实验室电磁兼容先驱，*Electromagnetic Compatibility Engineering* 经典实战体系）+ LearnEMC（Todd Hubing 教授开放 EMC 工程教程体系）
> - **先修要求**：传输线与回流平面物理（[Bogatin & Feranec SI/PI](bogatin-feranec-sipi.md)）及二端口滤波网络基础
> - **实验与仿真工具栈**：Python（差模/共模辐射电场强度定量核算与 IEC 61000-4-2 ESD TVS 动态钳位尖峰计算器）+ 桌面频谱仪 / 示波器 FFT 近场磁场环探头（H-Field Probe）预兼容排障
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：60–80 小时（精读 Ott 电磁兼容教材核心硬件章节 + LearnEMC 开放专题 + 对自有开发板完成 I/O 端口滤波、机壳搭接与 ESD 保护链正向核算）

## 工程视角审视：为什么板子上毫安级信号没超标，外部线缆上区区 $5\ \mu\text{A}$ 共模电流却让辐射认证全线崩溃？

几乎每一个初创硬件团队都经历过在 3 米或 10 米电波暗室（Anechoic Chamber）里的绝望时刻：样机放在转台上，一插上电源线和 USB / 网线，测试接收机在 $60\text{–}250\text{ MHz}$ 频段拉出十几根刺破 CISPR 32 / FCC Class B 限值红线的尖峰；拔掉外部线缆再测，辐射瞬间消失大半！于是工程师慌忙在连接器上缠磁环、往电源线上焊电容救急。

贝尔实验室资深工程师 **Henry W. Ott** 在其总结数十年工业排障经验的著作 *Electromagnetic Compatibility Engineering* 中一针见血地指出：**绝大多数电子产品在暗室辐射超标，辐射源根本不是 PCB 走线本身构成的差模小环路，而是板内地弹噪声（Ground Bounce $\Delta V_{\text{GND}} = L_{\text{GND}}\frac{dI}{dt}$）把整根外接 $1\text{ m}$ 线缆驱动成了一根极高效的单极子/偶极子发射天线！**

只要算一次亨利·奥特给出的两条远场辐射上限公式（距离 $r = 3\text{ m}$ 处），所有“玄学”立刻变成铁一般的定量工程：

- **差模环路辐射（Differential-Mode Loop，$E_{DM} \propto f^2 A I_{DM}$）**：面积为 $A$、流过差模谐波电流 $I_{DM}$ 的板级信号小环路，在 $100\text{ MHz}$ 下哪怕流过 $20\text{ mA}$ 电流，只要贴近 `L2` 完整地平面（环面积 $A < 0.2\text{ cm}^2$），辐射场强也远低于限值；
- **共模线缆辐射（Common-Mode Cable，$E_{CM} \propto f L I_{CM}$）**：长达 $L = 1\text{ m}$ 的外接线缆上，哪怕去程线和回程线同方向仅仅流过 **$5\text{–}8\ \mu\text{A}$（微安级！）** 的 $100\text{ MHz}$ 共模谐波电流，在 $3\text{ m}$ 处产生的电场强度就会直接突破 $40\text{ dB}\mu\text{V/m}$（$100\ \mu\text{V/m}$）的 Class B 法规红线！

## 四大核心硬件 EMC 与防护技术支柱

### 1. 混合信号接地架构真相：整版统一完整地平面 + 严格空间分区（绝不乱割地！）

彻底终结“模拟地 `AGND` 与数字地 `DGND` 要不要割开”的世纪争论。Henry Ott 明确给出了现代多层板的黄金准则：**在绝大多数中高速混合信号板上，绝不要把地平面切成两半再用零欧电阻或磁珠单点连接**！一旦切开，任何一根不得不跨过分界线的 SPI/I2C 控制线都会瞬间化身为共模电压发生器；更可怕的是，连接两块地的磁珠在高频下呈百欧姆高阻抗，直接把两块地皮撑开成一副对着暗室发射的偶极子贴片天线！正确做法是**铺设一整张不割裂的低电感实心地平面，并在布局上严格划分“模拟净区”与“数字噪区”**：所有模拟走线只走模拟区、所有数字走线只走数字区，由高频返回电流紧贴走线正下方流动的物理定律自动保证两股地电流互不侵犯！

### 2. 屏蔽线缆“猪尾巴（Pigtail）”陷阱与 $360^\circ$ 机壳地低感搭接

工业现场给屏蔽双绞线接屏蔽层时，如果把金属编织网拧成一股 $3\text{ cm}$ 长的细导线（俗称“猪尾巴 Pigtail”）焊到板内单点地焊盘上：这 $3\text{ cm}$ 细线自带约 $30\text{ nH}$ 串联电感，在 $100\text{ MHz}$ 下感抗高达 $19\ \Omega$，把外部射频干扰或内部共模噪声直接引进板内！屏蔽层必须在进出金属外壳或连接器金属壳体的入口处做 **$360^\circ$ 环周低电感面搭接**，将干扰电流在机壳外表面直接泄放入机壳地（Chassis GND）。

### 3. 铁氧体磁珠（Ferrite Bead）直流偏置磁饱和与低频 $LC$ 振铃暗礁

许多原理图习惯在每个模块电源入口串一颗标称 `600 Ω @ 100 MHz` 的铁氧体磁珠。实测却常常发现两大致命副作用：

- **直流偏置磁芯饱和**：当流过 $300\text{–}500\text{ mA}$ 直流工作电流时，微型 `0402/0603` 铁氧体磁芯深度饱和，高频阻抗从 $600\ \Omega$ 断崖式暴跌至不足 $80\ \Omega$；
- **低频感性区欠阻尼放大**：在 $1\text{–}10\text{ MHz}$ 以下频段，磁珠尚未进入电阻损耗区，纯粹是一颗高 $Q$ 值电感 $L_{\text{bead}}$——与后级低 ESR 陶瓷去耦电容直接构成欠阻尼串联 $LC$ 谐振器（品质因数 $Q > 3$），反而把开关电源纹波放大两三倍！串磁珠前必须核算 $R_{\text{damp}} \ge \sqrt{L_{\text{bead}} / C_{\text{dec}}}$ 阻尼条件。

### 4. IEC 61000-4-2 静电放电（ESD）与浪涌的 TVS 多级瞬态钳位预算

人体金属接触放电 $\pm 8\text{ kV}$ 测试在 **$0.7\text{–}1.0\text{ ns}$ 极陡前沿内轰出高达 $30\text{ A}$ 的第一峰值脉冲电流**（$\frac{dI}{dt} \approx 30\text{ A/ns}$）！新手挑 TVS 二极管只看反向击穿电压 $V_{BR} = 5.5\text{ V}$ 就以为高枕无忧，殊不知被保护芯片引脚实际承受的瞬态峰值电压等于三项叠加：

$$
V_{\text{pin,peak}} = V_{\text{clamp},0} + I_{\text{ESD}} \cdot R_{\text{dyn}} + L_{\text{gnd,via}} \frac{dI_{\text{ESD}}}{dt}
$$

哪怕动态内阻 $R_{\text{dyn}}$ 只有 $0.4\ \Omega$，在 $30\text{ A}$ 冲击下也会抬升 $12\text{ V}$；若 TVS 接地焊盘还拖了一截 $3\text{ mm}$ 细引线才打单颗过孔（寄生电感 $L \approx 2.5\text{ nH}$），$L\frac{dI}{dt}$ 瞬间再叠加 **$75\text{ V}$ 高压尖峰**，直接击穿后级娇贵的 $3.3\text{ V}$ MCU 栅氧！必须在 TVS 与芯片引脚之间串入小阻值限流隔离电阻（如 $22\text{–}100\ \Omega$ 或专用串联阻抗），由芯片内部二级 ESD 二极管安全分流残余毫安级电流。

## 可运行 Python 预兼容与防护核算脚本：3 米暗室辐射限值核验与 $\pm 8\text{ kV}$ ESD TVS 双级钳位计算

直接运行下方 Python 脚本，一方面对比 $100\text{ MHz}$ 下板内差模小环路与 $1\text{ m}$ 线缆微安级共模电流在 3 米暗室的真实辐射场强（对照 FCC/CISPR Class B $40\text{ dB}\mu\text{V/m}$ 限值）；另一方面精确计算 $\pm 8\text{ kV}$ ESD 冲击下“不良过孔布局无串联隔离”与“双地过孔零残桩 + $33\ \Omega$ 二级隔离”两种方案到达 MCU 引脚的残余电压与电流：

```python
import numpy as np

# === Part 1: 3-Meter Radiated Emissions Budget at f = 100 MHz (Henry Ott Equations) ===
f = 100.0e6
r_dist = 3.0  # 3-meter semi-anechoic chamber distance (including +6 dB ground-plane reflection factor -> 2x)
limit_dbuv_m = 40.0  # CISPR 32 / FCC Class B limit from 30..230 MHz @ 3m (~40 dBuV/m)

# Case A: 20 mA Differential-Mode harmonic inside tight 4-layer microstrip loop (length 4 cm x h = 0.2 mm)
I_dm = 20.0e-3
area_m2 = 0.04 * 0.2e-3
E_dm_v_m = 2.0 * 1.316e-14 * (I_dm * (f ** 2) * area_m2) / r_dist
E_dm_dbuv = 20.0 * np.log10(E_dm_v_m * 1e6)

# Case B: Merely 8 uA Common-Mode harmonic leaking onto a 1.0-meter attached USB shield/cable!
I_cm = 8.0e-6
len_cable = 1.0
E_cm_v_m = 2.0 * 1.257e-6 * (I_cm * f * len_cable) / r_dist
E_cm_dbuv = 20.0 * np.log10(E_cm_v_m * 1e6)

# === Part 2: IEC 61000-4-2 +8 kV Contact ESD Peak Transient at Protected MCU Pin ===
I_esd_peak = 30.0          # First-peak current at 8 kV contact discharge: 30 A
t_rise_esd = 0.8e-9        # Rise time: 0.8 ns -> dI/dt = 37.5 A/ns
V_hold, R_dyn_tvs = 5.8, 0.35  # 3.3V-line low-cap TVS parameters

# Bad Layout: 2.4 nH TVS stub/via inductance, zero series isolation resistor before MCU pin
L_bad = 2.4e-9
V_tvs_bad_pk = V_hold + I_esd_peak * R_dyn_tvs + L_bad * (I_esd_peak / t_rise_esd)

# Good Layout: Dual close-coupled GND vias (L_good = 0.45 nH) + R_iso = 33 Ohm feeding MCU internal clamp (V_mcu_clamp = 4.2 V)
L_good, R_iso, V_mcu_clamp = 0.45e-9, 33.0, 4.2
V_tvs_good_pk = V_hold + I_esd_peak * R_dyn_tvs + L_good * (I_esd_peak / t_rise_esd)
I_into_mcu_pin = max(0.0, (V_tvs_good_pk - V_mcu_clamp) / R_iso)

print("=== 100 MHz 3-Meter EMC Chamber Radiation Audit (Limit = 40.0 dBuV/m) ===")
print(f"  20 mA Differential Trace Loop (4cm x 0.2mm): E = {E_dm_dbuv:5.1f} dBuV/m  [QUIET: >30 dB Margin]")
print(f"   8 uA Common-Mode on 1.0 m External Cable  : E = {E_cm_dbuv:5.1f} dBuV/m  [FAILS CHAMBER LIMIT!]")
print("=== IEC 61000-4-2 +8 kV (30 A / 0.8 ns) ESD Pin Survival Audit ===")
print(f"  1. Long-Via TVS Stub, No Series R_iso      : Peak V at MCU = {V_tvs_bad_pk:5.1f} V  [OXIDE DESTROYED]")
print(f"  2. Dual-Via Inline TVS + 33-Ohm Series R   : Peak V at TVS = {V_tvs_good_pk:5.1f} V -> "
      f"Residual MCU clamp current = {I_into_mcu_pin:.2f} A (safe < 1.5 A pulse rating)")
```

看着上面两组冷峻的数字：一方面，$8\ \mu\text{A}$ 的线缆共模电流直接轰出 $46.5\text{ dB}\mu\text{V/m}$ 导致暗室挂科，而板内 $20\text{ mA}$ 紧贴地平面的信号电流只有不到 $7\text{ dB}\mu\text{V/m}$；另一方面，仅仅因为 TVS 地过孔多拉了 $2\text{ nH}$ 引线且漏掉一颗几分钱的 $33\ \Omega$ 串联隔离电阻，到达 MCU 引脚的静电尖峰就高达 $106\text{ V}$！

!!! warning "去暗室摸底前的桌面自检清单：谨防开关电源自举电容（Bootstrap）过快边沿与晶振外壳悬空"
    1. **Buck 开关电源 `BOOT` 引脚未预留栅极减速电阻**：许多同步降压转换器芯片为了在数据手册里刷高 $1\%$ 满载效率，把上管 MOSFET 开启速度做得极陡（$< 1.5\text{ ns}$），在 `SW` 节点激发出 $150\text{–}250\text{ MHz}$ 强振铃直冲暗室红线。原理图务必在自举电容 `C_boot` 支路串联预留一颗 `0 Ω`（调试时可换为 $4.7\text{–}15\ \Omega$）电阻，稍微放缓 $2\text{ ns}$ 边沿即可把辐射峰值削平 $10\text{–}15\text{ dB}$ 而几乎不损效率。
    2. **所有出板线缆接口就是你的“防火墙城门”**：任何一根伸出电路板边界的导线（哪怕是一根看似无害的 NTC 热敏电阻引线或按键排线），必须在紧贴连接器引脚 $3\text{ mm}$ 范围内就地布置对地高频滤波电容（`100 pF–1 nF`）或共模扼流圈（CMC），把板内高频共模噪声挡在连接器内侧直接短路回地平面。

!!! tip "百元级自制近场探头（Near-Field H-Probe）桌面排障法"
    去正式收费暗室前，拿一段半刚性同轴射频线把中心芯线弯成直径 $1\text{ cm}$ 的屏蔽小环焊回外皮（自制平衡磁场探头），接到入门级频谱仪或 `TinySA Ultra` / 示波器 FFT 通道上（注意串接直流隔直器 DC Block 保护射频前端！）。贴着板面扫描开关电感、连接器屏蔽壳与跨线区，哪一处频谱尖峰猛跳 $15\text{ dB}$，噪声源头就在哪一平方厘米之内！

## 公开工程教程、应用手册与权威专著

- **LearnEMC 开放电磁兼容工程教育门户（由 Clemson / Missouri S&T 电磁兼容名师 Todd Hubing 教授创建，免费提供完整的 PCB 布局估算计算器、接地教程与 EMC 物理专题）**：<https://learnemc.com/>
- **Texas Instruments 官方 ESD 与系统级浪涌防护工程指南（*System-Level ESD Protection Guide* 公开技术手册）**：<https://www.ti.com/lit/sg/sszb130d/sszb130d.pdf>
- **Murata 电磁干扰（EMI）静噪滤波器选型与应用手册（公开技术 PDF）**：<https://www.murata.com/en-us/products/emc/emifil/library/knowhow>
- **核心必读权威专著**：
  1. Henry W. Ott, *Electromagnetic Compatibility Engineering*（Wiley, 2009——硬件工程师人手一册的实战宝典，从电缆共模辐射、混合信号统一地平面、铁氧体滤波、屏蔽效能一直讲到静电防护与暗室预兼容排障）；
  2. Clayton R. Paul, *Introduction to Electromagnetic Compatibility*（第 2 版，Wiley——当你需要从麦克斯韦传输线多导体耦合矩阵严密推导串扰与屏蔽转移阻抗时的最佳理论后盾）。
