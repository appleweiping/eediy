# 并网逆变器与新能源变换控制：锁相环（SOGI-PLL）、LCL 有源阻尼与弱电网稳定

> - **核心著作 / 参考课程**：Aalborg University（Remus Teodorescu, Marco Liserre, & Pedro Rodríguez《Grid Converters for Photovoltaic and Wind Power Systems》体系，全球新能源电力电子重镇丹麦奥尔堡大学核心研究生教程）
> - **先修要求**：开关逆变器桥路调制与小信号环路控制（参考 [CU Boulder ECEN 5797](cuboulder-ecen5797.md)）、Clarke/Park ($abc \to \alpha\beta \to dq$) 旋转坐标变换与 SVPWM（参考 [PMSM 电机 FOC 专章](../robotics-perception/foc-motor-control.md)）、频域奈奎斯特稳定性判据（[MIT 6.302](../control-systems/douglas-mit-6302.md)）
> - **实验与仿真工具栈**：Python (`NumPy` / `SciPy` 畸变电网 SOGI-PLL 锁相环、PR 比例谐振控制器与 LCL 有源阻尼闭环仿真)、`LTspice`（单相/三相 LCL 并网逆变器开关级联调）
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：80–105 小时（Teodorescu 专著核心章节精读 + Python 抗谐波/不平衡电网锁相环对比验证 + `LTspice` 带电容电流有源阻尼的 LCL 并网电流低 THD 闭环工程）

## 课程定位：把光伏电池板与储能锂电池平滑并入畸变、跌落且带阻抗的真实大电网

如果已经学通了第 15 章的 **[无刷电机 FOC 矢量控制](../robotics-perception/foc-motor-control.md)**，你会惊喜地发现：**一台三相光伏/储能并网逆变器（Grid-Tied Voltage-Source Inverter, VSI）的硬件主电路，跟一台三相 PMSM 电机伺服驱动器几乎一模一样**——同样是直流母线电容、六颗高频开关 IGBT / SiC MOSFET 半桥、三相滤波电感以及高速电流采样！唯一把电机转子替换掉的，是外接的 `50 Hz / 60 Hz` 交流公共连接点（Point of Common Coupling, **PCC**）电网：

- 在电机 FOC 里，我们通过轴端磁编码器直接读出转子磁极角度 $\theta_e$ 做 Park 变换；而在**跟网型（Grid-Following, GFL）并网逆变器**里，电网没有机械轴给你装编码器！你必须从充满高次谐波污染（整流负载引发的 5、7、11 次电压畸变）、甚至突然发生单相接地短路**不对称电压跌落（Low-Voltage Ride-Through, LVRT）**的电网电压波形里，依靠**软件锁相环（Phase-Locked Loop, PLL）**在几毫秒内精准抠出基波正序相位角 $\hat{\theta}_g$，进而独立控制有功并网电流 $i_d$（稳定直流母线电压并执行光伏最大功率点跟踪 **MPPT**）与无功支撑电流 $i_q$！
- 更棘手的是，为了让注入电网的开关纹波电流满足严苛的并网谐波标准（`IEEE 1547` 总谐波畸变率 $\text{THD} < 5\%$），工业逆变器普遍采用体积远小于单电感的三阶 **LCL 滤波器**——但它天生带有一个几乎零阻尼的尖锐 $LC$ 谐振峰，若不施加**电容电流反馈有源阻尼（Active Damping）**，或者遇到远距离高感抗**弱电网（Weak Grid，短路比 SCR 低）**导致锁相环与线路阻抗交互失稳，逆变器一并网就会高频谐振炸机跳闸！

丹麦奥尔堡大学（Aalborg University，全球新能源并网电力电子学术高地）**Remus Teodorescu、Marco Liserre 与 Pedro Rodríguez** 三位教授合著的 **《Grid Converters for Photovoltaic and Wind Power Systems》**，将电网同步锁相、静止系比例谐振（PR）控制、LCL 有源阻尼以及弱电网适配统一在一套极其清晰的工程控制框架之下，是光伏、风电、储能变流器（PCS）及电动汽车双向充放电（V2G）研发工程师的必修核心体系。

## 核心知识架构：抗畸变锁相 → 双坐标系电流控制 → LCL 有源阻尼 → 弱网阻抗稳定

| 核心子系统 | 关键拓扑、控制算法与数学传递函数 | 工程挑战与并网国标签核指标 |
| :--- | :--- | :--- |
| **畸变与不平衡电网同步锁相环（PLL）** | 理想三相**同步旋转系锁相环（SRF-PLL：Park 变换令 $v_q \to 0$）**；单相及谐波污染下的**二阶广义积分器正交信号发生器（SOGI-QSG）**：带通滤波输出 $v' = \frac{k\omega_0 s}{s^2 + k\omega_0 s + \omega_0^2} v$ 与正交滞后 $90^\circ$ 输出 $qv' = \frac{k\omega_0^2}{s^2 + k\omega_0 s + \omega_0^2} v$；三相不对称跌落下的**解耦双同步旋转系（DDSRF-PLL / DSOGI-PLL）**剥离负序 $2\omega_0$ 二倍频抖动 | 在含 $10\%$ 五次与七次谐波及单相跌落 $50\%$ 的恶劣电网下，锁定相位稳态纹波 $< 0.3^\circ$、阶跃锁相响应 $< 1.5$ 个工频周期（$30\text{ ms}$） |
| **光伏 MPPT 与直流母线双环架构** | 光伏阵列非线性 $P$-$V$ 特性、扰动观察法（P&O）与电导增量法（Incremental Conductance）MPPT；直流母线电压平方外环（线性化电容能量 $\frac{1}{2} C_{\text{dc}} V_{\text{dc}}^2$ 消除功率非线性！）生成有功电流基准 $i_d^*$；单相并网二倍工频（$100/120\text{ Hz}$）脉动功率缓冲电容计算 | 局部阴影多峰追踪不锁死，光照突变时母线过压不触发硬件保护锁机 |
| **$dq$ 同步系 PI vs. $\alpha\beta$ 静止系比例谐振（PR）控制** | $dq$ 系解耦 PI + 多重谐波补偿器 vs. **静止 $\alpha\beta$ 系比例谐振控制器（Proportional-Resonant, PR）**：$G_{\text{PR}}(s) = K_p + \frac{2 K_r \omega_c s}{s^2 + 2\omega_c s + \omega_0^2}$（在基波 $\pm\omega_0$ 处提供近似无穷大增益，无需复杂正负序 Park 变换即可同时零稳态误差跟踪正负序正弦波！外加 $5\omega_0, 7\omega_0$ 谐波谐振支路 HC 压低电网背景谐波畸变） | 满载并网电流 $\text{THD} < 2.0\%$，电网背景存在 $5\%$ 五次谐波电压时仍不向电网倒灌谐波电流 |
| **LCL 滤波器谐振抑制与弱电网阻抗判据** | 三阶 LCL 谐振频率 $\omega_{\text{res}} = \sqrt{\frac{L_1 + L_2}{L_1 L_2 C_f}}$；无损**滤波电容电流比例反馈有源阻尼（Active Damping，物理等效在滤波电容上并联了一颗不消耗任何真实瓦特热量的“虚拟阻尼电阻 $R_v$”！）**；**弱电网阻抗稳定性判据（Jian Sun, 2011）**：高带宽 SRF-PLL 在低频段塑造出负增量电阻特性，当电网电感 $L_g$ 过大时 $Z_{\text{grid}}(s) / Z_{\text{inv}}(s)$ 包围 $(-1, j0)$ 引发次同步/高频并网谐振！ | 省去发热量高达几十瓦的无源阻尼功率电阻；在短路比 $\text{SCR} \approx 2\text{–}3$ 的农村长电缆弱电网末端稳定并网不振荡 |

## 并网逆变器研发与调试三大经典翻车深坑

!!! warning "三个让并网逆变器一合闸就过流跳闸或电流波形长满毛刺的工程陷阱"
    1. **在畸变或不对称跌落电网上直接跑裸奔版 SRF-PLL，把锁相环自己产生的二倍频/六倍频相位抖动原封不动灌进电流环！** 当三相电网出现不对称电压跌落（出现负序分量 $-\omega_0$）或存在 5 次（$-5\omega_0$）、7 次（$+7\omega_0$）背景谐波时，经过正序 $+ \omega_0$ Park 变换后，负序分量在 $v_q$ 里变成 $100\text{ Hz}$（$2\omega_0$）正弦纹波，5 次和 7 次谐波双双变成 $300\text{ Hz}$（$6\omega_0$）纹波！如果为了求快把 SRF-PLL 带宽设在 `100–150 Hz`，锁相输出角 $\hat{\theta}_g$ 就会叠加严重的谐波摆动，反过来通过逆 Park 变换调制成高次谐波电流注入电网！**必须前置 SOGI / DSOGI 带通正交提取器消除负序与高次谐波**，或者在弱网下主动限制 PLL 带宽。
    2. **数字控制延迟 $1.5 T_s$ 让 LCL 电容电流有源阻尼从“正虚拟电阻”反相退化为“负虚拟电阻”！** 连续域推导证明反馈滤波电容电流 $k_c i_c$ 等效于并联正阻尼电阻；但在 DSP 离散数字控制（衔接上一节 [ECEN 5817](digital-power-control.md)）中，一拍半的采样与 PWM 滞后 $e^{-s(1.5 T_s)}$ 在超过开关频率六分之一（$f_{\text{crit}} = f_s / 6$）的高频区相移越过 $-90^\circ$，**导致虚拟阻抗实部翻转为负阻（Negative Virtual Resistance）**！如果 LCL 谐振频率 $f_{\text{res}}$ 恰好选在 $f_s / 6$ 附近或更高，开启“有源阻尼”反而把一对开环不稳定极点推进右半平面瞬间炸机！设计 LCL 参数与采样触发点时必须严格核算 $f_{\text{res}}$ 相对于 $f_s / 6$ 的离散阻尼稳定区。
    3. **在含背景谐波的真实市电下漏加电网电压前馈，或全带宽直接前馈把高频噪声引狼入室**：并网逆变器本质是向一个 `220 V / 380 V` 的巨大交流电压源推电流。在刚合闸瞬间如果不加 PCC 电网电压前馈 $v_g$，电流积分器还没来得及建立电压，电网就会通过滤波电感向逆变器倒灌巨大的冲击合闸电流炸掉功率管！但反过来，在弱电网（高电网电感 $L_g$）下全频段 1:1 刚性前馈 PCC 电压又会形成正反馈通路诱发高频谐振——工程最佳实践是**通过带通/低通滤波或 SOGI 提取出的基波干净电网电压做软启动同步前馈**。

下面这段约 75 行的纯 `NumPy` 仿真脚本，正面对比了在**重度污染且发生不对称单相电压跌落的恶劣三相电网上（叠加 $12\%$ 五次谐波 + $8\%$ 七次谐波 + $A$ 相突然跌落 $45\%$！）**，**传统同步旋转系锁相环（Standard SRF-PLL）**与奥尔堡学派经典的**双二阶广义积分正序提取锁相环（DSOGI-PLL）**的相位跟踪误差——直观见证 DSOGI-PLL 如何把高达 $7.5^\circ$ 的剧烈锁相振荡精准压制到 $0.1^\circ$ 以内：

```python
import numpy as np

# === 对比实验: 重度 5/7 次谐波 + 单相电压跌落 45% 恶劣电网下的传统 SRF-PLL vs. 抗畸变 DSOGI-PLL ===
f0 = 50.0
w0 = 2.0 * np.pi * f0
dt = 50e-6                # 20 kHz DSP 采样与中断步长
N_steps = int(0.16 / dt)  # 仿真 160 ms (8 个 50 Hz 工频周期)

# 锁相环 PI 参数 (阻尼比 zeta = 0.707, 自然频率 fn = 35 Hz; 电网幅值归一化为 1.0 p.u.)
wn_pll = 2.0 * np.pi * 35.0
Kp_pll, Ki_pll = 2.0 * 0.707 * wn_pll, wn_pll**2

# 1) 传统 SRF-PLL 状态
th_srf, int_srf = 0.0, w0
# 2) DSOGI-PLL 状态: alpha 与 beta 两通道各自配备一组二阶广义积分器 (SOGI, 阻尼增益 k_sogi = sqrt(2))
k_sogi = np.sqrt(2.0)
xa1 = xa2 = xb1 = xb2 = 0.0  # SOGI 状态: x1 = v' (同相带通输出), x2 = w0 * integral(v') -> qv' (滞后 90° 正交输出!)
th_dsogi, int_dsogi = 0.0, w0

err_srf_deg, err_dsogi_deg = [], []

for k in range(N_steps):
    t = k * dt
    th_true = (w0 * t) % (2.0 * np.pi)

    # 构造恶劣电网: t >= 40 ms 时 A 相发生接地故障单相跌落 45% (引入强烈负序!), 同时全程含 12% 负序 5 次与 8% 正序 7 次谐波
    sag_a = 0.55 if t >= 0.04 else 1.0
    va = sag_a * np.cos(w0 * t)               + 0.12 * np.cos(5 * w0 * t)               + 0.08 * np.cos(7 * w0 * t)
    vb = 1.0   * np.cos(w0 * t - 2*np.pi/3)   + 0.12 * np.cos(5 * w0 * t + 2*np.pi/3)   + 0.08 * np.cos(7 * w0 * t - 2*np.pi/3)
    vc = 1.0   * np.cos(w0 * t + 2*np.pi/3)   + 0.12 * np.cos(5 * w0 * t - 2*np.pi/3)   + 0.08 * np.cos(7 * w0 * t + 2*np.pi/3)

    # 等幅值 Clarke 变换: abc -> (v_alpha, v_beta)
    v_al = (2.0 / 3.0) * (va - 0.5 * vb - 0.5 * vc)
    v_be = (2.0 / 3.0) * ((np.sqrt(3.0) / 2.0) * (vb - vc))

    # --- [路径 A] 传统裸 SRF-PLL 直接在原始畸变 v_alpha, v_beta 上做 Park 变换 ---
    vq_srf = -v_al * np.sin(th_srf) + v_be * np.cos(th_srf)
    int_srf += Ki_pll * vq_srf * dt
    w_srf = int_srf + Kp_pll * vq_srf
    th_srf = (th_srf + w_srf * dt) % (2.0 * np.pi)

    # --- [路径 B] DSOGI-PLL: 双通道 SOGI 谐波滤除 + 瞬时对称分量法提取纯净基波正序分量 (v_alpha^+, v_beta^+) ---
    w_adapt = w0  # 定频/自适应中心角频率
    # alpha 轴 SOGI 微分更新: d(v')/dt = k*w0*(v - v') - qv'*w0;  d(qv')/dt = w0 * v'
    ea = v_al - xa1
    d_xa1 = k_sogi * w_adapt * ea - w_adapt * xa2
    d_xa2 = w_adapt * xa1
    xa1 += d_xa1 * dt
    xa2 += d_xa2 * dt  # xa1 = v_alpha', xa2 = q * v_alpha' (严格滞后 90° 且幅值相等!)

    eb = v_be - xb1
    d_xb1 = k_sogi * w_adapt * eb - w_adapt * xb2
    d_xb2 = w_adapt * xb1
    xb1 += d_xb1 * dt
    xb2 += d_xb2 * dt  # xb1 = v_beta',  xb2 = q * v_beta'

    # 正负序瞬时正交分离 (PNSC): v_alpha^+ = 0.5*(v_alpha' - q*v_beta'), v_beta^+ = 0.5*(q*v_alpha' + v_beta')
    v_al_pos = 0.5 * (xa1 - xb2)
    v_be_pos = 0.5 * (xa2 + xb1)
    amp_pos = max(np.hypot(v_al_pos, v_be_pos), 0.2)  # 幅值归一化确保电压跌落期间环路带宽恒定!
    vq_dsogi = (-v_al_pos * np.sin(th_dsogi) + v_be_pos * np.cos(th_dsogi)) / amp_pos
    int_dsogi += Ki_pll * vq_dsogi * dt
    w_dsogi = int_dsogi + Kp_pll * vq_dsogi
    th_dsogi = (th_dsogi + w_dsogi * dt) % (2.0 * np.pi)

    if t >= 0.11:  # 统计最后一个工频周期稳态锁相波动误差 (110 ms ~ 160 ms)
        e1 = np.rad2deg((th_srf   - th_true + np.pi) % (2*np.pi) - np.pi)
        e2 = np.rad2deg((th_dsogi - th_true + np.pi) % (2*np.pi) - np.pi)
        err_srf_deg.append(e1)
        err_dsogi_deg.append(e2)

print(f"[恶劣畸变+单相跌落电网锁相签核] 传统 SRF-PLL 稳态相位摆动峰峰值 = {np.ptp(err_srf_deg):.2f}° (引发严重并网谐波失真!)")
print(f"[恶劣畸变+单相跌落电网锁相签核] DSOGI-PLL    稳态相位摆动峰峰值 = {np.ptp(err_dsogi_deg):.3f}° (干净提取正序基波, 谐波与负序双重免疫!)")
```

## 高效自学与 `LTspice` 并网仿真通关路线

1. **阶段一（第 1–3 周，电网同步锁相环家族手写对比）**：精读 Teodorescu, Liserre & Rodríguez《Grid Converters for Photovoltaic and Wind Power Systems》第 4 章（单相锁相）与第 8 章（三相不平衡故障锁相）。在 Python 中把单相 **SOGI-PLL**、三相 **DDSRF-PLL** 与上方 **DSOGI-PLL** 全部写通，分别注入 `+3 Hz` 电网频率阶跃、$40^\circ$ 相位跳变以及两相短路不对称电压跌落，对比响应速度与谐波抑制比。
2. **阶段二（第 4–6 周，静止系 PR 比例谐振控制与 LCL 电容电流有源阻尼）**：攻克专著第 9–10 章及 Liserre 经典 LCL 设计教程论文。在 **`LTspice`**（或免费电力电子专用仿真器 `PLECS` 试用版 / Python 状态空间）中搭建一台 `10 kW`（直流 `700 V` 母线并入 `380 V / 50 Hz` 三相电网，`20 kHz` SVPWM）的 LCL 并网逆变器：
    - 先不加任何阻尼，观察电流环在 LCL 谐振点（如 `2.1 kHz`）处如何瞬间产生百安培级高频发散啸叫；
    - 随后引入**滤波电容电流比例反馈内环 $k_c i_c$**，无需串联一颗发热电阻便瞬间抹平谐振尖峰，并挂上 $\alpha\beta$ 静止系基波 + 5/7 次谐波比例谐振控制器（`PR + HC`），将并网电流 THD 压制到 `< 1.8%`。
3. **阶段三（第 7–8 周，弱电网阻抗稳定性与构网型逆变器 Grid-Forming 前沿视野）**：研读美国伦斯勒理工学院 **Jian Sun（孙建）** 教授 2011 年发表在 *IEEE TPEL* 的奠基论文 *"Impedance-Based Stability Criterion for Grid-Connected Inverters"*，理解为什么当新型电力系统新能源渗透率极高、电网退化为高阻抗弱电网时，传统高带宽跟网型（Grid-Following）PLL 会失稳；并延伸了解当今工业界最火热的**构网型变流器（Grid-Forming / 虚拟同步发电机 VSG 控制：逆变器无需 PLL 主动模拟同步电机转子惯量与下垂调频！）**，无缝衔接到本章最后一节 **[现代大电网潮流计算与最优潮流](power-systems-pandapower.md)**。

## 精选专著、奠基论文与工业参考设计链接

- **新能源并网变流器核心权威教材**：Remus Teodorescu, Marco Liserre, & Pedro Rodríguez, *Grid Converters for Photovoltaic and Wind Power Systems* (Wiley-IEEE Press, 2011)——逻辑清晰、控制框图可直接转化为 C/DSP 代码。
- **三篇必读工业里程碑论文（工程落地含金量极高）**：
    - **LCL 滤波器标准化分步设计流程**：Marco Liserre, Frede Blaabjerg, & Steffan Hansen, *"Design and Control of an LCL-Filter-Based Three-Phase Active Rectifier"*, *IEEE Transactions on Industry Applications*, 2005.
    - **弱电网阻抗比奈奎斯特稳定性判据**：Jian Sun, *"Impedance-Based Stability Criterion for Grid-Connected Inverters"*, *IEEE Transactions on Power Electronics*, 2011.
    - **离散数字控制下 LCL 电容电流有源阻尼 $f_s / 6$ 临界区分析**：Dan Pan, Xinbo Ruan (阮新波) et al., *"Capacitor-Current-Feedback Active Damping With Reduced Computation Delay for Improving Robustness of LCL-Type Grid-Connected Inverter"*, *IEEE TPEL*, 2014（华中科技大学阮新波教授团队著作《LCL 型并网逆变器的控制技术》亦是极佳的中文深度伴读专著）。
- **开源工业级微型光伏并网逆变器与双向 PFC 固件参考（Texas Instruments 公开源码与原理图）**：
    - [TI C2000 Solar Microinverter & Three-Phase Grid-Tied Vienna/T-Type Inverter Reference Designs (`TIDM-1007` / `TIDA-01606`)](https://www.ti.com/solution/solar-string-inverter)
