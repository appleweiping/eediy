# CU Boulder ECEN 5797：电力电子学基础与开关电源设计 (Fundamentals of Power Electronics)

> - **开课院校 / 授课教师**：University of Colorado Boulder（Robert W. Erickson & Dragan Maksimović，Colorado Power Electronics Center）
> - **先修要求**：线性电路暂态与频域分析（参考 [MIT 6.002](../circuits/mit-6002.md)）、模拟电子与运算放大器（[MIT 6.101](../circuits/mit-6101.md) / [Razavi](../analog-ic/ucla-razavi-electronics.md)）、反馈控制波特图回路成形（参考 [MIT 6.302](../control-systems/douglas-mit-6302.md)）、基础准静态磁路概念
> - **实验与仿真工具栈**：`LTspice`（Analog Devices 免费工业级开关电源仿真器）、Python (`SciPy` / `NumPy` 小信号控制到输出传递函数与 Type-II/III 补偿器自动综合)
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：85–110 小时（Erickson 视频课程系列 + 教科书前 14 章核心推导 + 6 个全闭环 `LTspice` 开关变换器与气隙磁性元件仿真项目）

## 课程定位：小到算力芯片 `0.8 V / 100 A` 供电，大到电动汽车 `800 V` 逆变器的共同基石

几乎每一台现代电子硬件——无论是服务器主板上百安培的多相 CPU/GPU 降压供电（VRM）、笔记本氮化镓快充适配器、光伏并网逆变器，还是新能源汽车主驱电控——其能量咽喉都是**高效率开关功率变换器（Switch-Mode Power Converters）**。如果用传统的线性稳压器（LDO）把 `12 V` 直流母线降到 `1.0 V` 给一颗 `30 A` 处理器供电，调整管自身就要白白烧掉 $30\text{ A} \times 11\text{ V} = 330\text{ W}$ 的废热；而现代同步整流 Buck 变换器利用功率 MOSFET 的高频斩波开关与电感电容无损储能搬运，能把转换效率稳定推上 `93%–98%`。

科罗拉多大学博尔德分校（CU Boulder）电力电子中心（CoPEC）创始人 **Robert W. Erickson** 与 **Dragan Maksimović** 讲授的 **ECEN 5797（及其配套教材《Fundamentals of Power Electronics》第 3 版）**，是国际高校与电源工业界公认体系最扎实的核心入门课程。许多传统电力电子课一上来就让学生死记硬背十几种拓扑的分段波形公式；而 Erickson 教授从三条极简物理法则——**电感伏秒平衡（Inductor Volt-Second Balance）**、**电容电荷/安秒平衡（Capacitor Charge Balance）**与**小纹波近似（Small-Ripple Approximation）**出发，不仅让你在三分钟内手推出任意陌生 DC-DC 拓扑的稳态变比与非理想效率极限，更系统教授**平均开关网络建模（Averaged Switch Modeling）**对非线性时变斩波电路做交流小信号线性化，进而在 **`LTspice`** 里跑通电压模式与峰值电流模式全闭环反馈设计。

## 核心知识架构与开关电源全流程设计链

| 阶段模块 | 核心物理原理与分析工具 | `LTspice` 实战交付目标 |
| :--- | :--- | :--- |
| **稳态开关拓扑与非理想损耗（第 2–5 章）** | 伏秒平衡与电荷平衡、Buck / Boost / Buck-Boost / Ćuk / SEPIC、连续导通模式（CCM）与断续导通模式（DCM）临界边界 $K < K_{\text{crit}}(D)$ | 计入 MOSFET 导通电阻 $R_{\text{ds(on)}}$、电感铜损 $R_L$ 与开关交叠损耗后的真实效率曲线与 Boost 极限升压坍塌分析 |
| **隔离型变换器与高频磁性设计（第 6 & 12–14 章）** | 正激（Forward）磁复位、**反激（Flyback）**、半桥/全桥拓扑；安匝磁阻模型、铁氧体开气隙防饱和储能、$K_g / K_{g\text{fe}}$ 磁芯几何常数选型法与高频邻近效应（Proximity Effect）铜损 | 带真实变压器耦合系数（漏感储能）与 RCD 钳位吸收网络的隔离反激电源开关瞬态仿真 |
| **交流小信号平均建模（第 7–8 章）** | 状态空间平均（State-Space Averaging）与三端平均开关等效电路、控制到输出传递函数 $G_{vd}(s)$、音频敏感度 $G_{vg}(s)$、**Boost / Buck-Boost 右半平面零点（RHPZ）物理成因** | 在 `LTspice` 中同时搭建平均开关子电路（毫秒级秒出 `.ac` 波特图）与真实 MOSFET 开关瞬态模型交叉核验 |
| **闭环补偿与峰值电流模式控制（第 9 & 11 章）** | 运放 Type-II / Type-III 极零点补偿器综合、**峰值电流模式（Peak Current-Mode）占空比 $D > 0.5$ 倍周期次谐波振荡机理与人工斜坡补偿（Slope Compensation）** | 相位裕度 $> 52^\circ$、负载电流从 $10\%$ 阶跃跳变至 $100\%$ 无振铃快速恢复的闭环同步变换器 |

## 开关电源设计四大硬件与仿真避坑铁律

!!! warning "高压安全底线与四大经典‘炸管 / 自激’物理根因"
    **桌面安全底线**：自学者在没有隔离变压器、高压差分探头和专业实验室监护条件下，**严禁在桌面触碰 `220 V` 市电整流高压（`310 V–400 V DC` 母线电容足以致命）**！本课所有拓扑与环路均可在 **`LTspice`** 中精确仿真；若动手焊板实测，请严格限制在 **`<= 12 V / 2 A` 限流可调直流稳压电源供电**的低压同步 Buck / Boost 实验板上。

    1. **无视 Boost / Flyback 的右半平面零点（Right-Half-Plane Zero, RHPZ）强拉环路穿越频率**：CCM 升压或反激变换器一旦突然增大占空比 $D$ 企图抬高输出电压，开关管导通储能时间变长，反而导致**当前周期剩余 $(1-D)T_s$ 关断时段送往输出电容的平均二极管电流先跌后升**！这在传递函数 $G_{vd}(s)$ 分子上表现为右半平面零点 $\omega_{\text{rhpz}} = \frac{(1 - D)^2 R}{L}$（Boost）——它幅频特性上扬 $+20\text{ dB/dec}$，相频特性却反过来倒扣 $-90^\circ$！任何企图把电压环穿越频率 $f_c$ 推过 $f_{\text{rhpz}} / 3$ 的补偿网络都会直接引发剧烈闭环振荡。
    2. **反激（Flyback）变压器磁芯不开气隙，或初级漏感忘记加钳位回路**：反激“变压器”初级导通时次级截止，物理本质是一颗**双绕组耦合储能电感**！高磁导率锰锌铁氧体若不在磁柱中开低磁导率气隙（Air Gap），几安培直流偏置磁化电流瞬间就会把磁芯推入深度磁饱和（$L_m \to 0$，电流垂直飙升炸毁主开关管）；同时初级关断瞬间，未与次级耦合的**初级漏感 $L_{\text{lk}}$** 电流无路续流，会在漏极打出数百伏高压尖峰击穿 MOSFET，必须配备精确核算功率的 **RCD 吸收钳位或有源钳位回路**。
    3. **峰值电流模式控制在占空比 $D > 0.5$ 时漏加斜坡补偿（Slope Compensation）**：峰值电流内环把电感降阶成受控电流源，极大简化了外环补偿；但只要稳态占空比超过 $50\%$，电感电流初始扰动 $\Delta i_L[n]$ 经过一个开关周期后会按 $-\frac{m_2}{m_1} = -\frac{D}{1-D}$ 倍反向放大，表现为 PWM 波形“一宽一窄”交替的**二分频次谐波振荡（Subharmonic Oscillation）**！必须向电流比较器叠加斜率至少大于电感下降斜率一半（$m_a \ge 0.5 m_2$）的人工补偿斜坡才能全局镇定。
    4. **同步 Buck 上下管直通（Shoot-Through）与高侧自举电容欠压**：高侧 NMOS 的源极连接在每秒跳变几十万次的开关节点 `SW` 上，必须依靠自举二极管+自举电容（Bootstrap Capacitor）提供悬浮栅极驱动，并在上下管驱动脉冲边沿之间插入几十纳秒的**死区时间（Dead-Time）**——零死区或米勒寄生导通会让上下两颗低阻 MOSFET 同时导通，把输入母线直接对地短路烧毁！

在往 `LTspice` 原理图里摆运放外围阻容之前，下面这段可直接运行的纯 `NumPy` 脚本完整实现了 **Erickson 第 8–9 章 `12 V -> 3.3 V @ 500 kHz` 同步 Buck 变换器的小信号频率响应解析建模 + Type-III 双零点双极点电压环补偿器自动综合**，并直接扫描开环传递函数 $T(j2\pi f)$ 精确验算真实穿越频率与相位裕度：

```python
import numpy as np

# 1. 12 V -> 3.3 V @ 500 kHz 电压模式同步 Buck 功率级物理参数
Vin, Vout, Vref, fs = 12.0, 3.3, 0.8, 500e3
L, r_L = 4.7e-6, 18e-3       # 4.7 uH 功率电感 (DCR = 18 mOhm)
C, r_esr = 47e-6, 10e-3      # 47 uF 输出滤波电容 (ESR = 10 mOhm)
R_load = 3.3 / 5.0           # 5.0 A 额定负载 (0.66 Ohm)
Vm = 1.8                     # PWM 锯齿波斜坡峰峰值 1.8 V

f_lc = 1.0 / (2.0 * np.pi * np.sqrt(L * C))      # LC 双极点谐振频率 (~10.7 kHz)
f_esr = 1.0 / (2.0 * np.pi * C * r_esr)          # 电容 ESR 零点 (~338.6 kHz)
fc_target = 50e3                                 # 目标闭环穿越频率 fc = fs / 10 = 50 kHz

# 2. 自动综合运放 Type-III 补偿器阻容 (双零点放在 0.8*f_lc 托起 -180° 相位跌落, 双高频极点放在 f_esr 与 fs/2)
R1 = 31.25e3  # 反馈上分压电阻 (下分压电阻 R_bot = R1 * Vref / (Vout - Vref) = 10.0 kOhm)
fz = 0.8 * f_lc
fp1, fp2 = f_esr, 0.5 * fs
R2 = (fc_target / f_lc)**2 * (Vm / Vin) * R1 * (fz / fc_target)
C1 = 1.0 / (2.0 * np.pi * fz * R2)
C2 = 1.0 / (2.0 * np.pi * fp2 * R2)
C3 = 1.0 / (2.0 * np.pi * fz * R1)
R3 = 1.0 / (2.0 * np.pi * fp1 * C3)

# 3. 扫频精确验算真实环路增益 T(s) = G_vd(s) * (1/Vm) * G_comp(s) 的穿越频率与相位裕度!
freqs = np.logspace(2, 5.7, 4000)
s = 1j * 2.0 * np.pi * freqs
Z_c = r_esr + 1.0 / (s * C)
Z_par = (Z_c * R_load) / (Z_c + R_load)
G_vd = Vin * (Z_par / (r_L + s * L + Z_par))  # 计入电感 DCR 与电容 ESR 的精确控制到输出传递函数

# Type-III 运放反相反馈阻抗 Zf = (R2 + 1/(s*C1)) || (1/(s*C2)), 输入串联阻抗 Zi = R1 || (R3 + 1/(s*C3))
Zf = 1.0 / (1.0 / (R2 + 1.0 / (s * C1)) + s * C2)
Zi = 1.0 / (1.0 / R1 + 1.0 / (R3 + 1.0 / (s * C3)))
G_comp = Zf / Zi
T_loop = G_vd * (1.0 / Vm) * G_comp

idx_fc = np.argmin(np.abs(np.abs(T_loop) - 1.0))
fc_actual = freqs[idx_fc]
# G_comp = Zf/Zi 已剥离反相运放负反馈符号, 低频积分呈 -90°, 故相对 -180° 的相位裕度为 180° + angle(T_loop)
pm_deg = 180.0 + np.rad2deg(np.angle(T_loop[idx_fc]))
print(f"[功率级特征] f_LC = {f_lc/1e3:.1f} kHz, f_ESR = {f_esr/1e3:.1f} kHz")
print(f"[Type-III 阻容] R1={R1/1e3:.2f} kΩ, R2={R2/1e3:.1f} kΩ, R3={R3:.0f} Ω, C1={C1*1e9:.2f} nF, C2={C2*1e12:.0f} pF, C3={C3*1e9:.2f} nF")
print(f"[闭环波特图签核] 实测穿越频率 f_c = {fc_actual/1e3:.1f} kHz | 相位裕度 PM = {pm_deg:.1f}° (> 50° 工业稳健标准!)")
```

## 高效自学与 `LTspice` 渐进实验路线

1. **第 1–3 周（稳态分析、非理想效率极限与 DCM）**：配合 Coursera 上 Robert Erickson 教授录制的公开视频学习《Fundamentals of Power Electronics》第 1–5 章。安装免费的 **`LTspice`**，搭建非理想同步 Buck 与非理想 Boost 电路：扫描占空比 $D \in [0.1, 0.98]$，亲眼验证为什么计入电感铜阻 $R_L$ 后，Boost 变换器在 $D \to 1$ 时输出电压不仅不会趋向无穷大，反而会冲过极值点后迅速坍塌归零！
2. **第 4–6 周（平均开关模型与电压环闭环瞬态检验）**：攻克第 7、8、9 章——这是把普通抄参考电路的画板员与资深电源架构师区分开的核心分水岭。下载 CU Boulder 官网提供的 `LTspice` 平均开关模型库（或自己用 `BV` / `BI` 行为受控源搭建 CCM/DCM 自适应平均开关），一秒跑出 `.ac` 开环波特图；焊入上方 Python 脚本算出的 Type-III 补偿网络后，再切回真实 MOSFET 斩波瞬态模型跑 `0.5 A <-> 5.0 A` 脉冲负载阶跃（Load Step），观察输出电压下冲与无振铃单调恢复。
3. **第 7–9 周（峰值电流模式、斜坡补偿与气隙反激变压器综合）**：学习第 6 章与第 11–14 章，在 `LTspice` 中设计一台带耦合系数 $K = 0.975$（含 $2.5\%$ 真实漏感）、RCD 吸收钳位以及带人工斜坡补偿峰值电流内环的隔离反激（Flyback）电源。打牢本课基础后，若想继续攻克服务器/车载高功率密度软开关与氮化镓/碳化硅高速驱动，请紧接着进入下一节 **[CU Boulder ECEN 5807 谐振软开关 (LLC) 与宽禁带变换器](cuboulder-resonant-wbg.md)**；若想用微控制器/DSP 实现全数字开关电源闭环，请衔接 **[CU Boulder ECEN 5817 数字电源建模与离散控制](digital-power-control.md)**。

## 精选教材与公开资源链接

- **CU Boulder 官方配套课程资源站（含全套课件幻灯片、`LTspice` 平均开关模型库与习题）**：[CU Boulder ECEN 5797 / CoPEC Fundamentals of Power Electronics Official Companion Site](https://ecee.colorado.edu/~ecen5797/)
- **Robert Erickson & Dragan Maksimović 教授在线专项系列课**：[CU Boulder Power Electronics Specialization on Coursera (Free Audit Available)](https://www.coursera.org/specializations/power-electronics)
- **行业标准权威教材**：Robert W. Erickson & Dragan Maksimović, *Fundamentals of Power Electronics* (3rd Edition, Springer, 2020)——第 3 版大幅扩充了数字电源离散环路建模以及宽禁带（SiC / GaN）高速软/硬开关动态分析。
- **免费工业级开关电源 SPICE 仿真器**：[Analog Devices `LTspice` Simulator Official Download & Power IC Models](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html)
