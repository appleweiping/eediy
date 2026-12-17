# TAMU ECEN 610 & Rincón-Mora: Power Management Integrated Circuits（电源管理芯片 PMIC：带隙基准、LDO 与片上 DC-DC）

> - **核心体系与主讲学者**：Aydin Karsilayan / Jose Silva-Martinez（Texas A&M 模拟与电源管理课程体系）+ Gabriel A. Rincón-Mora（Georgia Tech 低压差线性稳压器 LDO IC 经典专著体系）
> - **先修要求**：两级放大器频率补偿与零极点分裂（[UCLA EC ENGR 115A/B](../analog-ic/ucla-razavi-electronics.md)）、返回比与闭环阻抗（[Caltech EE 114 / 115](../analog-ic/caltech-hajimiri-analog.md)）及基础带隙基准（[UCB EE 140 / 240B](../analog-ic/ucb-ee140-240.md)）
> - **实验与仿真工具栈**：`xschem` + `ngspice` + `SkyWater SKY130` 开源工艺（搭建全负载范围片上 LDO 瞬态阶跃负载与高频 PSRR 仿真台）+ Python（开关电容电荷泵 SSL/FSL 阻抗损耗曲线建模）
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：75–100 小时（研读 Rincón-Mora LDO 专著与 TAMU 电源管理讲义 + 在 `SKY130` 上完成曲率补偿带隙基准与 `100 mA` 低压差 LDO 全负载角签核）

## 工程视角审视：当输出极点随负载电流在四个数量级间剧烈漂移时，如何守住环路稳定与超低纹波？

许多刚入门模拟 IC 的学生轻视**电源管理集成电路（PMIC）**，误以为低压差线性稳压器（LDO）不就是“一颗误差放大器 + 一颗大尺寸 PMOS 调整管 + 两个分压电阻”吗？直到第一次真正动手做流片签核，才会体会到 PMIC 为什么是芯片公司最考验环路功底与版图大电流物理直觉的硬骨头：

1. **跨越 4 个数量级的移动极点噩梦**：普通运放驱动的是基本固定的容性负载；而一颗给物联网 MCU 或射频收发机供电的 LDO，负载电流 $I_{\text{load}}$ 会在纳秒级时间内从休眠态的 **$10\ \mu\text{A}$** 暴增到全速发射态的 **$100\text{ mA}$**！由于 PMOS 功率调整管的输出导纳 $g_{ds} \propto I_{\text{load}}$，输出节点的极点频率 $\omega_{p,\text{out}} \approx \frac{g_{ds,\text{pass}}}{C_{\text{out}}}$ 会在**四个数量级（$10,000\times$）范围内大幅游移**——满载时稳如泰山的环路，一进轻载休眠态就因为输出极点滑进环路带宽内部，与误差放大器主极点撞在一起发生剧烈自激振荡！
2. **大尺寸功率调整管几百皮法的栅极电容负载**：为了在 $100\text{ mA}$ 满载下把压差（Dropout Voltage $V_{DO} = I_{\text{load}} R_{\text{on}}$）压进 $150\text{ mV}$，PMOS 功率管的总栅宽往往高达数万微米（$W = 20\text{–}60\text{ mm}$），其栅极寄生电容 $C_{gg,\text{pass}}$ 高达 $30\text{–}100\text{ pF}$，直接在误差放大器输出端砸下一个极低频的第二极点！

结合德州农工大学（Texas A&M）模拟与混合信号中心（AMSC）深厚的 PMIC 教学传统与佐治亚理工学院 **Gabriel Rincón-Mora** 教授的工业界案头专著 *Analog IC Design with Low-Dropout Regulators*，本课系统打通高阶带隙基准、外置大电容与无片外电容（Cap-Less）LDO 频率补偿、高频电源抑制比（PSRR）优化以及片上开关电容/电感式 DC-DC 转换器。

## 四大核心技术支柱

### 1. 亚 1V 带隙基准（Banba 电流模）与高阶曲率补偿（Curvature Compensation）

在一阶带隙基准（PTAT 线性电压抵消 $V_{BE}$ 一阶斜率）基础上深挖非理想残差：硅双极结电压 $V_{BE}(T)$ 含有天然的非线性对数弯曲项 $T \ln(T/T_0)$，导致一阶基准在 $-40^\circ\text{C} \sim 125^\circ\text{C}$ 呈现抛物线“弓背”温漂（极限约 $15\text{–}25\text{ ppm/}^\circ\text{C}$）。课程拆解经典 **Brokaw / Kuijk 基准**、突破 $1.2\text{ V}$ 供电限制的 **Banba 电阻分流亚 1V 带隙结构**（可输出 $0.5\text{–}0.8\text{ V}$ 供先进低压工艺），以及分段线性/指数二阶曲率补偿与斩波失调消除技术，将全温区漂移推进至 $< 5\text{–}8\text{ ppm/}^\circ\text{C}$。

### 2. 外接电容型（External-Cap）与片上无电容型（Output-Cap-Less）CMOS LDO 环路稳定术

彻底厘清两套截然不同的主极点分配哲学：

- **传统外接微法级陶瓷电容（$C_{\text{out}} = 1\text{–}4.7\ \mu\text{F}$）LDO**：主极点强行钉在芯片外部输出端 $\omega_{p1} = \frac{1}{R_{\text{out}} C_{\text{out}}}$，误差放大器内部输出极点必须推到单位增益带宽之外（借助低阻缓冲器 Buffer 驱动功率管大栅电容），或者利用输出电容等效串联电阻（ESR）乃至片上零点补偿网络产生左半平面零点抵消内部极点；
- **片上全集成无片外电容（Cap-Less）LDO**（为 SoC 内部 VCO 或数字核局部供电，片上局部去耦电容仅 $C_L = 50\text{–}200\text{ pF}$）：主极点退回芯片内部（利用密勒/Ahuja 电流缓冲极点分裂），此时最凶险的工况恰恰是**极轻载（$I_L \to 0$）**——输出次极点 $\frac{g_{m,\text{eff}}}{C_L}$ 左移跌入带宽内引发振荡，必须配置最小泄放电流（Bleeder）或自适应零点/Q值阻尼网络（Damping-Factor Control）。

### 3. 全频段电源抑制比（PSRR）退化机理与负载瞬态下冲（Load-Transient Droop）

- **高频 PSRR 三条泄漏暗道**：低频 PSRR 靠环路增益压制；到了 $1\text{–}20\text{ MHz}$（恰好是前级 Buck 开关电源谐波区！），环路增益早已跌穿 $0\text{ dB}$，此时上游电源纹波直接顺着 ① PMOS 功率管源漏电导 $g_{ds}$、② 误差放大器自身电源镜像不对称导致栅压未完全跟随源极纹波（注意：对共源 PMOS 调整管而言，要让漏极电流不受源极电源纹波调制，其**栅极交流纹波必须 $1:1$ 同幅同相跟随源极 $V_{DD}$ 纹波**以保持 $v_{sg} = 0$！）、③ 功率管栅漏电容 $C_{gd}$ 与输出去耦电容的分压比直接灌进负载；
- **负载阶跃瞬态下冲方程**：当负载电流在 $\Delta t_{\text{edge}}$ 内阶跃 $\Delta I_{\text{load}}$ 时，在环路带宽 $\omega_{\text{BW}}$ 来得及响应调整栅压之前，最大电压下冲由响应响应时间 $\Delta t_1 \approx \frac{1}{\omega_{\text{BW}}} + \frac{C_{gg,\text{pass}}\Delta V_G}{I_{\text{slew,buf}}}$ 决定：$\Delta V_{\text{droop}} \approx \frac{\Delta I_{\text{load}} \cdot \Delta t_1}{C_{\text{out}}} + \Delta I_{\text{load}} R_{\text{ESR}}$。

### 4. 片上开关电容电荷泵（Switched-Capacitor DC-DC）与集成 Buck 转换器基础

定量推导开关电容倍压/降压（如 2:1 串并联转换器）的等效输出阻抗两极渐近线：**慢开关极限（SSL，$R_{\text{SSL}} \propto \frac{1}{C_{\text{fly}} f_{sw}}$，受飞跨电容电荷搬运量限制）**与**快开关极限（FSL，$R_{\text{FSL}} \propto \sum R_{\text{on}}$，受开关导通电阻限制）**，以及底板寄生电容充放电开关损耗决定峰值转换效率上限的物理权衡（与后续电力电子板块深度衔接）。

## 可运行 `ngspice` 仿真测试台：CMOS LDO 轻/重载瞬态阶跃下冲与恢复动力学验证

将下方网表保存为 `ldo_load_transient.cir` 并直接执行 `ngspice -b ldo_load_transient.cir`。该测试台建立了一颗输入 $1.8\text{ V}$、输出稳压 $1.2\text{ V}$（基于 $0.6\text{ V}$ 基准源、含中间栅极缓冲级驱动大栅容 PMOS 功率管以及带真实 `ESR` 的 $1\ \mu\text{F}$ 输出陶瓷电容）的完整 CMOS LDO 电路模型（可直接替换为 `SkyWater SKY130` `sky130_fd_pr__pfet_01v8` 功率阵列），实测负载电流在 $50\text{ ns}$ 内从 **$100\ \mu\text{A}$ 轻载突变至 $50\text{ mA}$ 满载** 时的最大瞬态电压跌落（Droop）与恢复建立时间：

```spice
* CMOS LDO Regulator Load-Transient & Recovery Testbench (1.8V -> 1.2V, 100uA to 50mA step)
* Run with: ngspice -b ldo_load_transient.cir

VDD  vin   0  DC 1.8 AC 1
VREF vref  0  DC 0.6

* --- Error Amplifier (OTA: Gm_ea = 0.8 mS, Ro_ea = 250 kOhm -> Av_ea = 46 dB) ---
G_ea  0    n_ea  fb  vref  0.8m
R_ea  n_ea 0     250k
C_ea  n_ea 0     0.4p
* Clamp internal node within [0, 1.8V] supply rails
B_buf n_buf 0 V = min(1.8, max(0.0, 0.9 + v(n_ea)))
R_buf n_buf vgate 120

* --- Large PMOS Pass Transistor (W/L scaled for 50 mA @ 150 mV dropout; C_gs ~ 35 pF) ---
.model PMOS_PASS PMOS (LEVEL=1 KP=140u VTO=-0.42 LAMBDA=0.06)
M_pass vout vgate vin vin PMOS_PASS W=36000u L=0.5u
C_gs_ext vgate vin 32p
C_gd_ext vgate vout 6p

* --- Feedback Divider (1.2V -> 0.6V) + Feedforward Zero Cap C_ff ---
R_fb1 vout fb   60k
R_fb2 fb   0    60k
C_ff  vout fb   4p

* --- Off-Chip 1 uF MLCC Decoupling Capacitor (with realistic 25 mOhm ESR) & Dynamic Load ---
R_esr vout n_cap 25m
C_out n_cap 0    1.0u
I_load vout 0 PULSE(100u 50m 10u 50n 50n 30u 80u)

.control
tran 20n 60u
meas tran v_nom    FIND v(vout) AT=9u
meas tran v_min    MIN  v(vout) FROM=10u TO=25u
meas tran v_max    MAX  v(vout) FROM=40u TO=55u
let droop_mv = (v_nom - v_min) * 1e3
let overshoot_mv = (v_max - v_nom) * 1e3
echo "=== LDO 100uA -> 50mA Load-Step Transient Sign-Off ==="
print v_nom v_min droop_mv overshoot_mv
quit
.endc
.end
```

你可以亲手在网表里做两个极具启发性的对照实验：① 把反馈分压上臂并接的前馈相位加速电容 `C_ff` 改成 `0.01p`，观察阶跃恢复期间是否出现持续多次欠阻尼振铃；② 把栅极驱动缓冲输出阻抗 `R_buf` 从 `120` 欧姆加大到 `5k` 欧姆（模拟去掉缓冲级直接用高阻 OTA 推功率管大栅容），亲眼目睹栅压压摆率受限导致输出电压瞬间暴跌数百毫伏！

!!! warning "流片版图与封装签核两大血泪教训：功率管金属走线 IR 压降与开尔文（Kelvin）反馈采样点接错"
    1. **金属连线寄生电阻吃光压差与负载调整率**：一颗输出 $200\text{ mA}$ 的 LDO，哪怕你把晶体管导通电阻做到 $0.5\ \Omega$，如果功率管漏极汇聚走线和键合焊盘（Bondpad）用了窄顶层金属带来 $0.4\ \Omega$ 寄生金属电阻，且**反馈电阻分压点 `R_fb1` 随手接在了功率管漏极附近而不是芯片输出焊盘（甚至封装引脚远端）**，负载一拉满，焊盘输出电压就会凭空跌掉 $200\text{ mA} \times 0.4\ \Omega = 80\text{ mV}$，彻底毁掉负载调整率（Load Regulation）！**必须将反馈采样线作为无大电流流过的独立开尔文检测线（Kelvin Sense Trace）直接拉到最终受电焊盘处**，并用宽厚顶层金属网格（Metal Mesh）铺设功率管源漏阵列。
    2. **MLCC 陶瓷电容直流偏压容值腰斩陷阱**：外接一颗标称 `1 μF 0402` 的陶瓷电容，在施加 $1.2\text{–}3.3\text{ V}$ 直流偏压及高温后，真实有效电容量往往缩水至 $0.35\text{–}0.5\ \mu\text{F}$（详见第 11 章 [SI/PI 与 PDN 设计](../pcb-highspeed-hw/bogatin-feranec-sipi.md)），导致输出极点频率被动翻倍！LDO 稳定性工艺角签核必须同时把外部电容容差按 $-60\% \sim +30\%$、ESR 按 $5\text{ m}\Omega \sim 200\text{ m}\Omega$ 纳入四角包络矩阵。

!!! tip "开源 `SKY130` 实战衔接建议"
    在 `SkyWater SKY130` 工艺中，芯片外部输入往往是 $3.3\text{ V}$ 或 $5.0\text{ V}$ 电池/USB 轨，而内部数字与模拟核为 $1.8\text{ V}$——此时功率调整管与第一级误差放大器必须选用厚栅氧 `5.0V` 高压器件（`sky130_fd_pr__pfet_g5v0d10v5`），千万不能误用薄栅氧 `1.8V` 核心管直接承受 $3.3\text{ V}$ 跨压导致栅氧击穿！

## 公开课程资料、学者主页与权威专著

- **Texas A&M 模拟与混合信号中心（AMSC — Prof. Aydin Karsilayan `ECEN 610 / 607` 混合信号与电源管理教学研究门户）**：
  - Prof. Aydin Karsilayan 学术与课程主页：<https://people.engr.tamu.edu/karsilay/>
  - TAMU AMSC 官方网站：<https://analog.ece.tamu.edu/>
- **Georgia Tech 集成电源管理实验室（Prof. Gabriel A. Rincón-Mora 官网，开放大量 LDO、带隙基准与能量采集经典论文及讲义图表）**：<https://rincon-mora.gatech.edu/>
- **三大核心配套专著**：
  1. Gabriel A. Rincón-Mora, *Analog IC Design with Low-Dropout Regulators*（第 2 版，McGraw-Hill——把 LDO 从负载极点追踪、缓冲阻抗设计、无电容补偿到 PSRR 和版图热分布讲得透彻详实的工业界标准参考书）；
  2. Bernhard Wicht, *Design of Power Management Integrated Circuits*（Wiley, 2024——全面覆盖现代片上 LDO、栅极驱动器、电平移位器、Buck/Boost 开关变换器与开关电容电荷泵 IC 设计）；
  3. Gabriel A. Rincón-Mora, *Voltage References: From Diodes to Precision High-Order Bandgap Circuits*（IEEE Press / Wiley——专攻一阶与高阶曲率补偿带隙基准源设计）。
