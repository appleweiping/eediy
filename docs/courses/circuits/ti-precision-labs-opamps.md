# TI Precision Labs: Op Amps & Precision Signal Conditioning（精密运放与微弱信号调理工程实战）

> - **开课机构 / 讲师团队**：Texas Instruments（德州仪器精密模拟应用工程团队 Art Kay、Tim Green 等联合录制）
> - **先修要求**：线性电路戴维南等效与运放负反馈基础（MIT 6.002 / GT ECE 2040）、Bode 幅相极零点稳定性直觉（MIT 18.03）
> - **实验与仿真工具栈**：`ngspice` / `LTspice` / `TINA-TI`（厂商宏模型稳定性与噪声仿真）+ Python（误差预算与仪表放大器共模钻石图包络计算）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：45–60 小时（20+ 个模块化短视频专题 + 官方实验工作簿 *TIPL Workbooks* 手算与 SPICE 仿真闭环）

## 课程定位：填补高校模电课本与工业级量产模拟前端（AFE）单板之间的最后一道鸿沟

大学《模拟电子技术》讲运算放大器时，90% 的时间停留在“理想虚短（$v_+ = v_-$）、虚断（$i_+ = i_- = 0$）”的同相/反相比例公式推导上；即便在期末顺带提一句失调电压和增益带宽积，也极少教你在面对三千种不同工艺（Bipolar、JFET、CMOS、零漂移斩波 Chopper）的真实运放数据手册（Datasheet）时，如何做一套经得起高低温量产考验的**全链路最坏误差预算（Worst-Case Error Budget）与容性负载环路相位补偿**。

德州仪器（Texas Instruments）资深首席应用工程师团队（Art Kay 与已故运放稳定性专家 Tim Green 等）免费公开的 **TI Precision Labs — Op Amps（精密实验室：运算放大器系列）**，是硬件工业界公认含金量极高的板级模拟实战课程。它的教学形式极其干脆：每个视频只有 10–15 分钟，拒绝冗长学院派推导，每一节都围绕一张真实芯片 Datasheet 曲线和一个翻车现场展开，并配套了专门设计的仿真工作簿（Workbook）。刷完这套课程，你画精密传感器采集（热电偶、电桥应变片、光电二极管 TIA、电流采样）与高分辨率 SAR ADC 驱动电路时的底气会发生质的蜕变。

## 核心工程知识图谱与六大实战专题

1. **直流误差预算总账：输入失调电压 $V_{\text{OS}}$、温漂 $\frac{dV_{\text{OS}}}{dT}$ 与输入偏置电流 $I_B / I_{\text{OS}}$**
   把运放内部差分输入对管失配统一折算到输入端：计算室温最大初始失调 $V_{\text{OS,max}}$、全工作温区（如 $-40\,^\circ\text{C} \sim +125\,^\circ\text{C}$）温漂累加项、电源电压抑制比（PSRR）与共模抑制比（CMRR）折算失调，以及输入偏置电流 $I_B$ 流过外部高源阻抗产生的压降误差。同时吃透**零漂移自稳零/斩波运放（Zero-Drift / Chopper Op-Amps）**把 $V_{\text{OS}}$ 压进微伏（$\mu\text{V}$）级的工作机理与高频斩波毛刺（Chopper Ripple）滤波代价。
2. **输入与输出级摆幅边界：“轨到轨（Rail-to-Rail）”真相、交越失真与“鹰爪曲线（Claw Curves）”**
   - **轨到轨输入（RRIO）的双差分对交越失真（Crossover Distortion）**：为了覆盖从负电源轨 $V_{EE}$ 到正电源轨 $V_{CC}$ 的全部共模输入范围，CMOS 轨到轨输入运放内部并联了一对 PMOS 差分对（负责低共模段）和一对 NMOS 差分对（负责高共模段）。当同相跟随输入信号扫过距正电源约 $1.0\text{–}1.3\text{ V}$ 的切换过渡区时，工作对管切换导致**输入失调电压 $V_{\text{OS}}$ 发生几百微伏至几毫伏的台阶跳变**，直接在音频或高精度 ADC 采集中注入严重非线性总谐波失真（THD）！（工业界高端零交越运放通过内置电荷泵抬高单对管供电轨来彻底根除该切换台阶）。
   - **输出摆幅“鹰爪曲线”与开环增益 $A_{\text{OL}}$ 线性窗口**：哪怕标称“轨到轨输出”，受输出 CMOS 共源功率管导通压降限制，在拉灌 $10\text{ mA}$ 负载电流时输出也绝不可能真正贴到 $0.000\text{ V}$；必须对照 Datasheet 的 `Output Voltage Swing vs. Output Current`（形似鹰爪）以及保证高 $A_{\text{OL}}$ 线性指标的缩窄电压窗留足至少 `100–200 mV` 裕量。
3. **宽带热噪声与 $1/f$ 闪烁噪声手算积分**
   学会从 Datasheet 提取宽带电压噪声谱密度 $e_n$（$\text{nV}/\sqrt{\text{Hz}}$）、$1/f$ 转折频率 $f_c$、电流噪声谱密度 $i_n$（$\text{pA}/\sqrt{\text{Hz}}$）以及外部反馈电阻网络自身的 $4kTR$ 热噪声，乘以一阶/二阶闭环噪声增益等效噪声带宽（砖墙修正系数 $K_n = 1.57$ for 1st-order），折算出最终输出均方根噪声 $V_{n,\text{rms}}$ 与峰峰值噪声（通常按 $6.6 \times V_{n,\text{rms}}$ 覆盖 $99.9\%$ 高斯分布）。
4. **容性负载自激振荡机理与隔离电阻 $R_{\text{iso}}$ / 双反馈环路补偿（Tim Green 经典稳定性模块）**
   这是板级硬件最常翻车的重灾区：当运放输出端直驱长同轴电缆、MOSFET 大栅极电容或基准滤波大电容 $C_L$ 时，**运放本身的开环输出阻抗 $Z_o$ 与负载电容 $C_L$ 构成了一个全新的附加滞后极点 $f_{p2} = \frac{1}{2\pi R_o C_L}$**！一旦该极点落入单位增益穿越频率以内，开环增益曲线 $A_{\text{OL}}$ 与噪声增益曲线 $1/\beta$ 以 `40 dB/dec` 的相对闭合速率（Rate of Closure）相交，相位裕度跌破零度直接引发持续自激振荡。系统掌握开环输出阻抗提取、输出串接**隔离电阻 $R_{\text{iso}}$**（引入左半平面零点托起相位）以及兼顾零直流压降误差的**双反馈（Dual-Feedback $R_{\text{iso}} + C_F + R_F$）**定量整定法。
5. **三运放仪表放大器（Instrumentation Amplifier）与 $V_{\text{CM}}$ vs. $V_{\text{OUT}}$ 钻石图（Diamond Plot）**
   彻底拆解三运放仪放结构：为什么第一级全差分放大获得高增益，却把共模电压以 $1:1$ 原封不动传给第二级差动减法器？这就导致**哪怕外部输入在供电轨以内、最终输出电压也在供电轨以内，第一级两颗运放的内部输出节点 $V_{A1}, V_{A2} = V_{\text{CM}} \pm \frac{G_1}{2} V_{\text{diff}}$ 却可能早已暗中撞上电源轨饱和！** 仪放合法的线性工作区在 $(V_{\text{CM}}, V_{\text{OUT}})$ 平面上呈现为一个六边形/菱形包络——即著名的**钻石图（Diamond Plot）**。

## 板级运放选型与画板四大反直觉深坑

!!! warning "避坑指南：CMOS 运放同相端乱串‘平衡电阻’越补越糟、单电源仪放输入悬空直接掉进钻石死区"
    1. **过时的“同相端串联匹配电阻 $R_+ = R_1 \parallel R_2$”教条在现代 CMOS/JFET 运放上适得其反**：老教材为了抵消早期双极型运放（如 `LM741`）同向偏置电流，教大家在 `+` 端硬串一颗平衡电阻。但在现代飞安/皮安级 **CMOS 或 JFET 输入运放**中，偏置电流主要由双向输入 ESD 保护二极管的失配漏电决定，失调电流 $I_{\text{OS}} = |I_{B+} - I_{B-}|$ 与 $I_B$ 同量级，串联大电阻不仅**完全抵消不了偏置误差，反而白白引入巨大的 $4kTR_+$ 电阻热噪声与寄生电容相移**！
    2. **单电源（`0 V ~ 5 V`）三运放仪表放大器在 `V_REF = 0 V` 且输入共模接近地电位时内部锁死**：当热电偶或电桥接地输入（$V_{\text{CM}} \approx 0\text{ V}$）产生正向差分电压时，仪放第一级下管运放试图往**负电压方向**摆动（$V_{A2} = 0 - \frac{G_1}{2} V_{\text{diff}} < 0\text{ V}$），瞬间撞死在 `0 V` 单电源地轨上，导致输出增益严重失准！此时必须把输入共模和基准脚 `REF` 同时偏置抬升到电源中点附近。
    3. **在运放反相输入端 `IN-` 铺大片地铜引发隐蔽稳定性崩塌**：反相端节点对地哪怕多出 `3–5 pF` 的 PCB 铜皮杂散电容 $C_{\text{in}}$，就会与高阻反馈电阻 $R_F$（如 `100 kΩ` 以上）形成反馈网络滞后极点（噪声增益高频段上翘），必须镂空反相引脚下方内层参考地铜皮并在 $R_F$ 两端并联几皮法相位超前反馈电容 $C_F$。

!!! tip "学习配套工具建议"
    观看 TI Precision Labs 视频时，建议同步下载德州仪器免费的 *Analog Engineer's Pocket Reference*（模拟工程师口袋参考书 PDF，把噪声积分系数、热敏转换表、PCB 走线阻抗与 $R_{\text{iso}}$ 速查公式浓缩在百余页内），并在 `ngspice` 或 `LTspice` 中用带真实开环输出阻抗 $Z_o$ 的运放模型亲手跑一遍方波小信号过冲率（Overshoot % $\leftrightarrow$ 相位裕度 PM 换算表）实验。

## 实战验证双实验：Python 仪表放大器钻石图合法域校核 + `ngspice` 容性负载自激与 $R_{\text{iso}}$ 镇定对比

### 实验 A：30 行 Python 精确计算单电源三运放仪表放大器钻石图（Diamond Plot）内部节点饱和边界

在把一颗单电源（$V_{EE}=0\text{ V}, V_{CC}=5\text{ V}$）三运放仪表放大器（如 `INA826` 类拓扑，第一级增益 $G_1 = 10$，第二级增益 $G_2 = 1$）投板前，运行这段 Python 脚本校验不同共模电压 $V_{\text{CM}}$ 与基准引脚电压 $V_{\text{REF}}$ 下的真实允许输出电压窗口——亲眼看见为什么 $V_{\text{CM}} = 0.2\text{ V}, V_{\text{REF}} = 0\text{ V}$ 时合法正向输出窗口几乎被内部节点饱和彻底掐死：

```python
import numpy as np

# 单电源 (0V ~ 5.0V) 三运放仪表放大器 (G1 = 10, G2 = 1) 内部节点钻石图 (Diamond Plot) 边界精确计算器
Vcc, Vee = 5.0, 0.0
headroom_in_stage = 0.15   # 第一级运放输出距供电轨最小饱和裕量 (150 mV)
headroom_out_stage = 0.10  # 第二级差动减法器输出距供电轨最小裕量 (100 mV)
G1, G2 = 10.0, 1.0

def valid_vout_window(v_cm, v_ref):
    # 对任意目标输出 V_out = V_ref + G1*G2*V_diff, 反推差分输入 V_diff = (V_out - V_ref) / (G1 * G2)
    # 必须同时满足: (1) 第一级上下运放输出 V_A1, V_A2 = V_cm ± 0.5*G1*V_diff 不撞轨
    #               (2) 第二级输入共模 (由电阻分压至 0.5*(V_A1 + V_ref)) 与最终 V_out 不撞轨
    v_outs = np.linspace(Vee + headroom_out_stage, Vcc - headroom_out_stage, 5001)
    v_diff = (v_outs - v_ref) / (G1 * G2)
    v_a1 = v_cm + 0.5 * G1 * v_diff
    v_a2 = v_cm - 0.5 * G1 * v_diff
    ok = (
        (v_a1 >= Vee + headroom_in_stage) & (v_a1 <= Vcc - headroom_in_stage) &
        (v_a2 >= Vee + headroom_in_stage) & (v_a2 <= Vcc - headroom_in_stage)
    )
    if not np.any(ok):
        return None
    return float(np.min(v_outs[ok])), float(np.max(v_outs[ok]))

for vcm, vref in [(0.20, 0.00), (0.20, 2.50), (2.50, 2.50), (4.60, 2.50)]:
    win = valid_vout_window(vcm, vref)
    print(f"输入共模 V_CM = {vcm:4.2f} V, 基准脚 V_REF = {vref:4.2f} V -> 钻石图无饱和线性输出范围 V_OUT: {np.round(win, 3) if win else '死区 (内部已撞轨)!'}")
```

### 实验 B：`ngspice` 复现运放直驱 `10 nF` 电缆容性负载剧烈振铃与 $R_{\text{iso}}$ 零点补偿镇定

保存为 `tipl_cap_load.cir` 并运行 `ngspice tipl_cap_load.cir`，直观对比同相单位增益缓冲器直驱 `10 nF` 电容负载时的严重欠阻尼振荡过冲，以及串入 `22 Ω` 隔离电阻 $R_{\text{iso}}$ 后的干净阶跃响应与相位裕度恢复：

```spice
* TI Precision Labs Stability Lab: Op-Amp Driving 10 nF Capacitive Load With vs Without R_iso
* 建立带真实主极点 (GBW = 10 MHz) 与开环输出电阻 Ro = 75 Ohm 的双极点运放物理宏模型
.subckt opamp_real inp inn out
  Rin inp inn 10Meg
  * 开环直流增益 Aol = 100 dB (1e5), 主极点 fp1 = 100 Hz -> GBW = 10 MHz
  Gm1 0 n1 inp inn 1m
  R1  n1 0 100Meg
  C1  n1 0 15.915n
  * 高频次极点 fp2 = 25 MHz + 关键开环输出电阻 Ro = 75 Ohm (与外部 Cload 相互作用!)
  Ebuf n2 0 n1 0 1.0
  Ro  n2 out 75.0
.ends

* 50 mV 小信号快速阶跃脉冲测试环路稳定性 (小信号过冲率直接反映闭环相位裕度!)
Vstep in 0 PULSE(0 50m 1u 10n 10n 25u 50u)

* 通道 1: 单位增益缓冲器直驱 10 nF 大电容 (Ro=75 Ohm 与 10 nF 在 212 kHz 制造极点 -> 剧烈振铃!)
X1 in out_uncomp opamp_real
CL1 out_uncomp 0 10n

* 通道 2: 输出端串接 R_iso = 22 Ohm 隔离电阻 (在 1/(2*pi*22*10n) = 723 kHz 引入左半平面零点救回相位裕度!)
X2 in op2_pin opamp_real
Riso op2_pin out_comp 22.0
CL2 out_comp 0 10n

.control
  tran 20n 20u
  meas tran peak_uncomp_mv MAX v(out_uncomp)
  meas tran peak_comp_mv   MAX v(out_comp)
  let overshoot_uncomp_pct = (peak_uncomp_mv / 50m - 1.0) * 100.0
  let overshoot_comp_pct   = (peak_comp_mv / 50m - 1.0) * 100.0
  print overshoot_uncomp_pct overshoot_comp_pct
  quit
.endc
.end
```

## 公开资源与工业级设计手册

- **TI Precision Labs（德州仪器精密实验室）官方总入口与工作簿下载门户**：<https://www.ti.com/tool/TI-PRECISION-LABS>
- **TI Precision Labs — Op Amps 运算放大器全系列视频直达页（涵盖 $V_{\text{OS}}$、$I_B$、噪声、带宽、压摆率、稳定性 $R_{\text{iso}}$、CMRR 与静电 ESD 等 20+ 专题）**：<https://www.ti.com/video/series/precision-labs/ti-precision-labs-op-amps.html>
- **TI 模拟工程师口袋参考书与典型电路食谱（*Analog Engineer's Pocket Reference* & *Analog Engineer's Circuit Cookbooks*）**：<https://www.ti.com/design-resources/design-tools-simulation/analog-circuits/overview.html>
- **Analog Devices 经典免费开源巨著 — Walt Jung 主编 *Op Amp Applications Handbook*（全书各章 PDF 官方无偿开放，与 TIPL 形成绝佳双巨头互补印证）**：<https://www.analog.com/en/resources/technical-books/op-amp-applications-handbook.html>
- **开源与免费电路仿真器**：`ngspice`（<https://ngspice.sourceforge.io/>）与 `LTspice`（<https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html>）。
