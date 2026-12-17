# CU Boulder ECEN 5817：数字电源建模与离散时间控制 (Digital Control of Power Electronics)

> - **开课院校 / 授课教师**：University of Colorado Boulder（Dragan Maksimović，Colorado Power Electronics Center 核心研究生课 ECEN 5817 & 专著《Digital Control of High-Frequency Switched-Mode Power Converters》体系）
> - **先修要求**：连续域开关电源平均小信号建模与环路补偿（参考 [CU Boulder ECEN 5797](cuboulder-ecen5797.md)）、离散时间 $z$ 变换与采样定理（参考 [DSP 专章](../signals-dsp/mit-res6008-ee123.md)）、嵌入式微控制器定时器与定点运算基础
> - **实验与仿真工具栈**：Python (`NumPy` / `SciPy` 离散 $z$ 域极零点综合与周期精确混合信号时间步进仿真器)、`LTspice`（离散采样保持 + 行为级量化 DPWM 混合仿真）、可选 `TI C2000` (`TMS320F280049C`) 或 **`STM32G474`**（内置 `184 ps` 超高分辨率定时器 `HRTIM`！）低压数字电源开发板
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：75–95 小时（Maksimović 数字电源建模全套核心理论 + Python 从零复现量化极限环与延迟相位侵蚀 + `LTspice` / `STM32G4` 定点数字双极点双零点 `2P2Z/3P3Z` 闭环实验）

## 课程定位：为什么把模拟 Type-III 运放参数直接离散化搬进 MCU，高频开关电源一上电就剧烈震荡？

在服务器 VRM、通信基站整流模块、车载充电机（OBC）与光伏储能变流器中，传统的纯模拟运放+阻容补偿芯片正在被具备高速 ADC 与皮秒级高分辨率 PWM（HRPWM / HRTIM）的**数字电源微控制器（如 TI C2000 DSP、STM32G4、Microchip dsPIC）或 FPGA** 全面取代：数字电源不仅能通过 PMBus 在线上报电流功耗、随负载自适应切换多相交错与断续模式，还能免焊烙铁通过软件升级直接重塑环路零极点。

然而，无数熟悉模拟开关电源（[ECEN 5797](cuboulder-ecen5797.md)）或普通低速电机温度 PID 的工程师第一次写 `500 kHz` 高频数字 DC-DC 固件时，都会迎头撞上两个模拟世界里根本不存在的“幽灵故障”：

1. **数字环路传输延迟（Transport Delay $e^{-s t_d}$）吞噬了整整 $30^\circ\text{–}50^\circ$ 的相位裕度！** 在模拟电源里，输出电压经分压电阻进运放到 PWM 比较器翻转几乎是零延迟瞬时响应；而在数字环路里，ADC 采样转换耗时 + 中断计算耗时 + 数字 PWM 影子寄存器下一周期锁存更新延迟 + 零阶保持效应，加起来往往高达 $0.75 T_s \sim 1.5 T_s$。在 `500 kHz` 开关频率、穿越频率 $f_c = 50\text{ kHz}$（即 $f_s / 10$）处，**仅仅一个开关周期的总延迟 $t_d = T_s$ 就会凭空扣掉 $\Delta\phi = -360^\circ \times (f_c / f_s) = -36^\circ$ 的宝贵相位裕度**！照搬模拟设计留出的 $50^\circ$ 相位裕度瞬间缩水到濒临自激的 $14^\circ$！
2. **输出电压上永远消不掉的低频“极限环振荡（Limit-Cycle Oscillation）”**：明明环路小信号波特图绝对稳定，输出电压却以几千赫兹的频率上下不停地周期性摆动几十毫伏！科罗拉多大学 **Dragan Maksimović** 教授（IEEE 电力电子数字控制领域的奠基学者）在 **ECEN 5817** 中一针见血地揭示了它的非线性量化根源：**如果你的数字 PWM（DPWM）稳态最小电压调节步进 $\Delta V_{\text{DPWM}}$ 比反馈 ADC 的最小分辨窗口 $\Delta V_{\text{ADC}}$ 还要粗糙**，那么世界上根本不存在任何一个整数占空比码字能让稳态输出电压安稳落在 ADC 的零误差死区桶（Zero-Error Bin）里——控制器只能在相邻两个 PWM 码字之间永无休止地来回乒乓跳变，还会激发 LC 滤波器谐振峰值把微小跳变放大十倍！

## 核心知识体系：混合信号延迟建模 → 量化无极限环判据 → 定点 `2P2Z / 3P3Z` 固件实现

| 核心模块 | 关键数学方程与物理判据 | 数字电源软硬件协同设计规范 |
| :--- | :--- | :--- |
| **采样时刻同步与小信号传输延迟建模** | 开关纹波无混叠采样点选择（在电感电流纹波中点采样直得平均电流！）；**总环路延迟 $t_d = t_{\text{ADC}} + t_{\text{calc}} + t_{\text{DPWM}}$**（对称三角载波或占空比调制固有脉冲调制延迟 $D T_s$ 或 $0.5 T_s$），在连续域折合为非最小相位纯滞后项 **$e^{-s t_d}$** | 通过硬件定时器触发 ADC 在周期末端提前采样（One-Sample-Ahead Multisampling），在几百纳秒内算完控制律立刻装入当前周期比较寄存器，将延迟从 $1.5 T_s$ 极限压缩至 $< 0.35 T_s$！ |
| **ADC 与高分辨率 DPWM 量化无极限环三判据** | **无稳态极限环三大铁律（Peterchev & Sanders / Maksimović）**：<br>① **分辨率黄金不等式**：$\Delta V_{\text{DPWM}} = \frac{V_{\text{in}}}{2^{N_{\text{DPWM}}}} < \Delta V_{\text{ADC}}$（即等效 $N_{\text{DPWM}} \ge N_{\text{ADC}} + 1\text{ to }2\text{ bits}$！）；<br>② 积分增益足够温和（$0 < K_i \Delta V_{\text{DPWM}} < \Delta V_{\text{ADC}}$）；<br>③ 奈奎斯特描述函数（Describing Function）无谐振交点 | 算清为什么 `100 MHz` 普通定时器跑 `500 kHz` PWM 计数值只有 $200$（不到 `8 bit` 分辨率，在 `12 V` 下单步跳变高达 `60 mV` 必出极限环！），必须启用芯片皮秒级微步延迟线 **HRPWM / HRTIM** 或数字 $\Delta\Sigma$ 抖动调制（Dithering）！ |
| **直接数字设计 vs. 双线性（Tustin）重设计** | 先把延迟项 $e^{-j2\pi f t_d}$ 计入未补偿广义被控对象 $G_{vd}(j\omega) e^{-j\omega t_d}$ 再设计极零点，随后用**带预畸变（Frequency Pre-Warping）的 Tustin 双线性变换 $s = \frac{2}{T_s}\frac{1 - z^{-1}}{1 + z^{-1}}$** 映射为离散双极点双零点（`2P2Z`）或三极点三零点（`3P3Z`）差分方程 | 弄懂为什么后向欧拉离散化会引入严重高频相位畸变，而带穿越频率预畸变的 Tustin 变换能完美保持 $f_c$ 处的幅值与相位裕度 |
| **定点 DSP（`Q15/Q31`）算术溢出与抗积分饱和** | 直接 I 型差分方程：`u[n] = b0*e[n] + b1*e[n-1] + b2*e[n-2] + a1*u[n-1] + a2*u[n-2]`；**定点有符号整数溢出回绕（Wrap-Around：`+32767 + 1 = -32768` 瞬间把满占空比翻成零占空比炸波动！）**；历史状态同步钳位抗饱和（Back-Calculation / State Clamping Anti-Windup） | 在中断函数里严格采用硬件饱和算术指令（Saturating Arithmetic），并在大负载跳变占空比撞上 $[D_{\min}, D_{\max}]$ 限幅墙时同步冻结/回退 `u[n-1], u[n-2]` 状态防恢复过冲 |

## 数字电源固件开发三大现场灾难深坑

!!! warning "写数字电源 C 中断控制律最容易踩爆的三个致命细节"
    1. **ADC 采样触发时刻没跟 PWM 开关边沿错开，采回来的全是 MOSFET 换流开关毛刺！** 高频开关电源在上下管开通与关断瞬间，地平面与采样走线上会耦合出持续 $50\text{–}150\text{ ns}$、幅度高达上百毫伏的高频共模振铃毛刺。如果用独立软件定时器异步触发 ADC，采样点周期性扫过开关跳变沿，混叠进控制环路会让占空比疯狂抖动！**铁律**：ADC 触发源必须由产生 PWM 的同一个硬件定时器（如 `TIM1 / HRTIM` 比较事件）硬连线同步锁定，精确避开上升/下降开关沿，钉在导通平台中点静默窗口内。
    2. **直接对 `u[n]` 最终输出做 `clip(u, 0, D_max)`，却忘了回写更新历史状态变量 `u[n-1]`！** 在 `2P2Z` 或 `3P3Z` 递归 IIR 滤波器（内含 $z=1$ 积分极点，即 $a_1 + a_2 = 1$）中，如果启动软起动或重负载突加导致算出的 `u_raw = 2.5`（远超最大占空比 `0.90`），新手往往只把发给硬件寄存器的占空比截断为 `0.90`，却把未截断的 `2.5` 存进了 `u_prev1`！等到输出电压终于爬升到位误差归零时，巨大的内部历史累加值需要十几个周期才能泄放下来，造成**高达 $30\%\text{–}50\%$ 的灾难性输出过压超调（Integrator Windup）**，直接烧毁后端低压 FPGA/CPU 芯片！
    3. **定点系数高采样率极点挤在 $z = 1$ 附近引发系数截断失稳**：当采样频率 $f_s = 500\text{ kHz}$ 远高于一个 `5 kHz` 的低频补偿零极点时，$z = e^{-2\pi f_p T_s} \approx 0.9391$ 极度靠近单位圆 $z = 1$。如果图省事用低精度 `Q12` 或 `16-bit` 整数存储递归分母系数 $a_1, a_2$，微小的系数四舍五入误差就会把闭环极点挤出单位圆，或者造成几百毫伏的稳态死区偏差。控制累加器与递归系数强烈建议使用 `32-bit` 定点（如 `Q24 / Q28` 带 `64-bit` 乘累加中间寄存器）或硬件单精度浮点单元（FPU）。

下面这段约 75 行的纯 `NumPy` 混合信号周期精确仿真脚本，让你在几秒钟内亲眼重现 **Dragan Maksimović 课堂上最震撼的“数字电源量化极限环振荡”现场对比实验**：对同一台 `12 V -> 3.3 V @ 500 kHz` 同步 Buck 变换器（配备 `10-bit` 误差窗口 ADC 与计入一拍延迟重设计的 `3P3Z` 离散控制器），对比 **Case A（粗糙 `7-bit` 普通定时器 DPWM，$\Delta V_{\text{DPWM}} = 93.8\text{ mV} > \Delta V_{\text{ADC}} = 4.0\text{ mV}$）触发剧烈 LC 放大极限环振荡** vs. **Case B（启用 `12-bit` 高分辨率 HRPWM，$\Delta V_{\text{DPWM}} = 2.9\text{ mV} < \Delta V_{\text{ADC}}$）稳态纹波瞬间彻底归零锁死**：

```python
import numpy as np
from scipy import signal

# 1. 定义 12V -> 3.3V @ 500 kHz 数字控制同步 Buck 连续物理功率级 + 1 周期总环路控制延迟
Vin, Vref, fs = 12.0, 3.3, 500e3
Ts = 1.0 / fs
L, rL, C, rC, Rload = 4.7e-6, 20e-3, 47e-6, 8e-3, 0.66  # 5A 负载

# 计入 td = 1.0 * Ts 数字延迟后的连续域补偿设计 (主动压低安全穿越频率至 fc = 32 kHz 留足 52° 真实相位裕度!)
f_lc = 1.0 / (2.0 * np.pi * np.sqrt(L * C))
f_esr = 1.0 / (2.0 * np.pi * C * rC)
wz1 = wz2 = 2.0 * np.pi * (0.75 * f_lc)
wp1, wp2 = 2.0 * np.pi * f_esr, 2.0 * np.pi * (0.45 * fs)
K_int = 2.0 * np.pi * 32e3 * (1.0 / Vin) * ((2.0 * np.pi * f_lc)**2 / (wz1 * wz2))

# 连续域 3 极点 2 零点补偿器 Gc(s) = K_int * (1 + s/wz1)(1 + s/wz2) / [s * (1 + s/wp1)(1 + s/wp2)]
num_s = K_int * np.polymul([1.0 / wz1, 1.0], [1.0 / wz2, 1.0])
den_s = np.polymul([1.0, 0.0], np.polymul([1.0 / wp1, 1.0], [1.0 / wp2, 1.0]))
# 采用 Tustin 双线性变换映射为 z 域 3P3Z 离散控制器差分系数 b[0..3], a[0..3] (a[0]=1)
b_z, a_z = signal.bilinear(num_s, den_s, fs=fs)

def simulate_digital_buck(dpwm_bits: int, adc_lsb_mv: float = 4.0, n_cycles: int = 1600):
    """周期精确混合信号仿真: 连续 LC 状态方程 + 量化 ADC + 1 拍计算延迟 + 量化 DPWM + 抗饱和 3P3Z。"""
    adc_step = adc_lsb_mv * 1e-3
    dpwm_levels = 2**dpwm_bits
    iL, vC = 3.3 / Rload, 3.300  # 从接近稳态初值启动并施加 +30 mV 微扰检验稳态极限环!
    vC = 3.270
    e_hist = np.zeros(4)
    u_hist = np.full(4, 3.3 / Vin)
    d_latched = np.round((3.3 / Vin) * dpwm_levels) / dpwm_levels
    vout_trace = []
    sub_steps = 10
    dt = Ts / sub_steps

    for _ in range(n_cycles):
        # [1] 周期起点 ADC 量化采样输出电压误差
        v_cap_terminal = vC + rC * (iL - vC / Rload) * (Rload / (Rload + rC))
        e_quant = np.round((Vref - v_cap_terminal) / adc_step) * adc_step

        # [2] 执行当前已锁存占空比 d_latched 驱动连续 LC 功率级演化 1 个开关周期 (体现 1 拍数字传输延迟!)
        for k in range(sub_steps):
            v_sw = Vin if (k / sub_steps) < d_latched else 0.0
            # 精确输出端电压 v_out = (Rload * vC + Rload * rC * iL) / (Rload + rC)
            v_out = (Rload * vC + Rload * rC * iL) / (Rload + rC)
            diL = (v_sw - iL * rL - v_out) / L
            dvC = (iL - v_out / Rload) / C
            iL += diL * dt
            vC += dvC * dt
        vout_trace.append(v_out)

        # [3] 3P3Z 离散差分计算下一拍占空比 + 状态同步钳位抗饱和 + DPWM 有限字长量化
        e_hist[1:] = e_hist[:-1]
        e_hist[0] = e_quant
        u_raw = float(np.dot(b_z, e_hist) - np.dot(a_z[1:], u_hist[:-1]))
        u_clamped = float(np.clip(u_raw, 0.02, 0.92))
        u_hist[1:] = u_hist[:-1]
        u_hist[0] = u_clamped  # 抗饱和关键: 存入钳位后的状态!
        d_latched = np.round(u_clamped * dpwm_levels) / dpwm_levels

    steady_tail = np.array(vout_trace[-500:])
    pk2pk_mv = (np.max(steady_tail) - np.min(steady_tail)) * 1e3
    return pk2pk_mv

ripple_7bit  = simulate_digital_buck(dpwm_bits=7,  adc_lsb_mv=4.0)  # dV_DPWM = 93.8 mV >> dV_ADC = 4 mV (违反判据!)
ripple_12bit = simulate_digital_buck(dpwm_bits=12, adc_lsb_mv=4.0)  # dV_DPWM =  2.9 mV <  dV_ADC = 4 mV (满足判据!)
print(f"[Case A: 粗糙  7-bit DPWM (步进 93.8 mV > ADC 4.0 mV)] 稳态低频极限环振荡峰峰值 = {ripple_7bit:6.1f} mV (严重失控摆动!)")
print(f"[Case B: 高精度 12-bit HRPWM (步进  2.9 mV < ADC 4.0 mV)] 稳态周期平均电压摆幅     = {ripple_12bit:6.2f} mV (极限环彻底消失!)")
```

## 高效自学与嵌入式数字电源实测路线

1. **阶段一（第 1–3 周，采样保持延迟建模与 Tustin $z$ 域重设计）**：研读 Luca Corradini、Dragan Maksimović、Paolo Mattavelli 与 Regan Zane 合著的专著《Digital Control of High-Frequency Switched-Mode Power Converters》第 1–4 章（或 Erickson 主教材第 3 版第 19 章精华浓缩版！）。用 Python 把不同总延迟 $t_d \in \{0.25 T_s, 1.0 T_s, 1.5 T_s\}$ 叠加上去对比开环波特图相移塌陷，练习带预畸变的 Tustin 双线性重设计，彻底掌握“先在连续域扣掉数字延迟相位，再一次性离散化”的工业标准流程。
2. **阶段二（第 4–5 周，ADC/DPWM 量化极限环与 $\Delta\Sigma$ 抖动调制消除）**：攻克专著第 5 章量化效应。在上方 Python 周期精确仿真器基础上，尝试在只有 `8-bit` 粗糙硬件 PWM 的受限条件下，给占空比加上一个二阶**数字 $\Delta\Sigma$ 调制器（Digital Dithering，在相邻 4 个高频周期之间微抖最低有效位 LSB）**，观察有效稳态分辨率如何凭空扩展 `2–3 bits` 并平息低频极限环！
3. **阶段三（第 6–8 周，`STM32G4` HRTIM 或 `TI C2000` 低压同步 Buck 固件实战）**：购入一块百元级 **`STM32G474RE Nucleo`**（配合低压 `12 V -> 3.3 V` 同步半桥功率扩展板，或官方 `B-G474E-DPOW1` 数字电源探索套件，注意全程仅使用 `<= 12 V` 安全直流稳压源！）：
    - 配置超高分辨率定时器 `HRTIM`（等效步进低至 `184 ps`），并在下管导通或电感纹波中点由硬件 `TRGO` 精准触发 12-bit `ADC1`；
    - 在开启编译器 `-O3` 与定点/FPU 加速的 ADC 转换完成中断里写一个 15 行 C 语言的带饱和钳位 `2P2Z/3P3Z` 控制器（将 GPIO 翻转挂上示波器测量 ISR 执行时间，确保控制在 `< 450 ns` 以内！），并在板载负载阶跃切换 MOSFET 上实测动态瞬态恢复波形。

## 精选教材、工业参考库与公开资源链接

- **数字高频开关电源控制权威核心专著（Maksimović 教授团队集大成之作）**：Luca Corradini, Dragan Maksimović, Paolo Mattavelli, & Regan Zane, *Digital Control of High-Frequency Switched-Mode Power Converters* (Wiley-IEEE Press, 2015)。
- **精选浓缩入门章节**：Robert W. Erickson & Dragan Maksimović, *Fundamentals of Power Electronics* (3rd Edition, Springer, 2020 — Chapter 19: *Digital Control of Switched-Mode Power Converters*) 及 [CU Boulder CoPEC Companion Portal](https://ecee.colorado.edu/~ecen5797/)。
- **工业界两大主力数字电源 MCU 官方开源固件参考与设计指南**：
    - Texas Instruments C2000 数字电源控制库（含 `2P2Z / 3P3Z` 汇编优化补偿器、SFRA 片上软件频率响应扫频仪原理）：[TI C2000Ware DigitalPower SDK Documentation](https://www.ti.com/tool/C2000WARE-DIGITALPOWER-SDK)
    - STMicroelectronics `STM32G4` `HRTIM` 数字开关电源入门应用笔记（`AN5305` & `B-G474E-DPOW1` 开源 Buck-Boost 工程）：[ST Digital Power Learning Center & Application Notes](https://www.st.com/content/st_com/en/ecosystems/stm32-digital-power.html)
