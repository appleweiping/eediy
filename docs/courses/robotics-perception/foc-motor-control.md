# PMSM / BLDC 电机磁场定向控制（FOC）原理与硬件实战

> - **参考课程 / 开源体系**：Texas Instruments Dave Wilson《Teaching Old Motors New Tricks》经典公开课 + MIT 6.685 / 机器人执行器专题（Benjamin Katz 四足关节电控论文）+ 开源 `SimpleFOC` 生态
> - **先修要求**：三相交流电路与电感暂态（参考 [MIT 6.002](../circuits/mit-6002.md)）、经典频域 PI 环路极零点补偿（参考 [MIT 6.302](../control-systems/douglas-mit-6302.md)）、半桥开关功率级与死区基础（参考 [CU Boulder ECEN 5797](../power-energy/cuboulder-ecen5797.md)）
> - **实验与仿真工具栈**：Python (`NumPy` 离散时域电机+逆变器+滑模观测器闭环仿真)、`LTspice`、开源 **`SimpleFOC`** 库 + 低压 `12 V` 云台/航模无刷电机 + 磁编码器（`AS5600` / `AS5047P`）+ `STM32G4` / `ESP32-S3` 三相驱动板
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：65–85 小时（Dave Wilson 全套讲座 + Python 从零手写 Clarke/Park/SVPWM/无感观测器 + 低压桌面无刷关节闭环力矩/位置实测）

## 课程定位：打通上层机器人控制律 $\tau_{\text{cmd}}$ 到三相铜线电磁转矩的“最后一厘米”

在 `MuJoCo` 或 `Drake` 物理仿真器里，你只需要写一行 `actuator_ctrl = tau_desired`，关节就能瞬间产生平滑精准的纯力矩；然而当你买回一颗三相永磁同步电机（**PMSM**）或无刷直流电机（**BLDC**）准备自己做协作机械臂关节、四足机器人灵巧腿（如 MIT Mini Cheetah 的准直驱 QDD 模组）、高精度相机云台或电动滑板车电调时，面对的却是三根悬空的粗铜线 $U, V, W$ 和六颗高速开关功率 MOSFET。如果只用传统的“六步方波换相（Six-Step Trapezoidal Commutation）”，电机每转过 $60^\circ$ 电角度电流就会剧烈换向跳变一次，不仅发出刺耳的电磁啸叫，低速下更是像卡顿的步进电机一样有着高达 $15\%$ 的转矩脉动（Torque Ripple），根本无法用于精密力控与柔顺阻抗交互！

**磁场定向控制（Field-Oriented Control, FOC，又称矢量控制）**的核心思想简洁而深邃：直流有刷电机之所以极易控制，是因为机械换向器+电刷在物理空间上永远把电枢电流磁场锁死在与转子永磁体磁场**严格正交（相差 $90^\circ$ 电角度）**的位置上，从而让输出转矩 $T_e = K_t I_a$ 保持线性恒定；而在拿掉了易磨损电刷的三相无刷电机里，我们借助微控制器（MCU）每秒上万次的实时坐标变换与三相正弦/马鞍波空间矢量调制，**在软件数学空间里虚拟出一套永不磨损、零延迟的“电子正交电刷”**！

德州仪器（TI）资深电机架构师 **Dave Wilson** 主讲的经典系列公开课 **《Teaching Old Motors New Tricks》**，配合当下全球创客与高校具身机器人社区极其活跃的开源项目 **`SimpleFOC`**（以及开源高性能伺服电调 **`ODrive` / `VESC`** 源码），构成了自学者掌握现代伺服驱控最接地气的黄金组合。

## FOC 矢量控制全链路数学架构

一套完整的工业级表贴式/内嵌式永磁同步电机（SPMSM / IPMSM）FOC 电流内环在每个 PWM 周期（典型开关频率 $f_{\text{PWM}} = 20\text{–}40\text{ kHz}$，即留给 MCU 中断执行全部算法的时间仅有 **$25\text{–}50\ \mu\text{s}$**！）内顺序执行以下五个硬实时步骤：

| 硬实时流水线阶段 | 核心数学方程与物理意义 | 硬件与嵌入式固件关键点 |
| :--- | :--- | :--- |
| **1. 三相定子电流重构与 Clarke 变换** | 基尔霍夫电流和 $i_a + i_b + i_c = 0$；等幅值 Clarke 变换将平面 $120^\circ$ 三相轴系投影为静止正交两相 $(\alpha, \beta)$：<br>$i_\alpha = i_a,\quad i_\beta = \frac{1}{\sqrt{3}}(i_a + 2i_b)$ | 硬件定时器中心对齐 PWM 在下桥臂全导通中点触发 ADC 双通道同步采样 |
| **2. 转子同步旋转系 Park 变换** | 读取磁编码器机械角并乘上极对数 $\theta_e = p \cdot \theta_m$，旋转至随转子磁极同步旋转的 $(d, q)$ 坐标系：<br>$i_d = i_\alpha \cos\theta_e + i_\beta \sin\theta_e,\quad i_q = -i_\alpha \sin\theta_e + i_\beta \cos\theta_e$ | **直轴电流 $i_d$** 平行于转子永磁磁链（控制弱磁/磁通），**交轴电流 $i_q$** 正交于转子磁链（纯粹产生电磁转矩 $T_e = \frac{3}{2} p \psi_f i_q$）！ |
| **3. $d/q$ 双通道解耦电流 PI 环** | 表贴电机令 $i_d^* = 0$（最大化每安培转矩 MTPA），$i_q^* = \tau_{\text{cmd}} / K_t$；利用电机电阻电感零极点对消整定比例积分增益：$K_{p,q} = \omega_{\text{bw}} L_q,\; K_{i,q} = \omega_{\text{bw}} R_s$；高速下叠加交叉反电动势前馈解耦项 $-\omega_e L_q i_q$ 与 $+\omega_e (L_d i_d + \psi_f)$ | 将交流正弦跟踪问题彻底降维成了两个对**直流直流量**做稳态零误差调节的标准 PI 控制器！ |
| **4. 逆 Park 变换与空间矢量调制（SVPWM）** | 将电压指令 $(v_d^*, v_q^*)$ 旋回静止系 $(v_\alpha^*, v_\beta^*)$，通过三次谐波零序中点电位注入（马鞍波 $v_{\text{offset}} = -\frac{1}{2}(\max(v_{abc}) + \min(v_{abc}))$）合成三相半桥占空比 | 相较于纯正弦 SPWM（最大线电压幅值 $\frac{\sqrt{3}}{2} V_{\text{dc}}$），**SVPWM 将直流母线电压利用率无失真提升了 $15.47\%$（达到 $\frac{2}{\sqrt{3}} = 1.1547$ 倍，线电压峰值直达 $V_{\text{dc}}$）**！ |
| **5. 无位置传感器转子观测器（Sensorless）** | 高速风扇、无人机电调或水泵无法安装编码器时，利用反电动势 $e_{\alpha\beta}$ 构建**滑模观测器（SMO）**或**非线性磁链观测器（ Ortega Flux-Linkage Observer）** + 正交锁相环（PLL）实时解算 $\hat{\theta}_e, \hat{\omega}_e$ | 零速/极低速下反电动势信噪比归零，需配合开环强拖启动（I/F Startup）或内嵌式电机高频脉振电压注入（HFI） |

## 电机 FOC 硬件联调与固件开发三大致命深坑

!!! warning "调无刷电机 FOC 最容易烧毁驱动板或电流失控啸叫的三个现场真凶"
    1. **低侧采样电阻（Low-Side Shunt）在高占空比区丢失采样窗口导致电流暴走！** 绝大多数低成本三相驱动板（如 `DRV8302`、常见分立半桥配三路低侧毫欧采样电阻）把采样电阻串在**下桥臂 NMOS 源极与功率地之间**——只有当下桥臂导通（即上桥臂关断）且扣掉开关死区振铃（约 $0.8\text{–}1.5\ \mu\text{s}$）后，电阻上流过的才是真实的相电流！当电机高速运转、某相例如 $A$ 相占空比推高到 $96\%$ 时，$A$ 相下桥臂导通窗口只剩不到 $1\ \mu\text{s}$，此时采回来的 ADC 数值全是开关毛刺噪声！**工业固件铁律**：必须在三路低侧电阻中动态挑出**当前周期占空比最低（即下桥臂导通时间最宽）的两相**（如 $i_b, i_c$）读取 ADC，再用 $i_a = -(i_b + i_c)$ 重构第三相电流！
    2. **编码器电角度零偏校准（Zero Electric Angle Alignment）反相或极对数 $p$ 填错**：机械编码器测出的是转子机械角 $\theta_m \in [0, 2\pi)$，而 Park 变换需要的是转子 $N$ 极磁链轴与定子 $A$ 相绕组磁轴重合时的**电角度 $\theta_e = p \cdot \theta_m - \theta_{\text{offset}}$**。如果编码器递增方向与 $A \to B \to C$ 相序相反，或者极对数 $p$ 填成了磁极总数 $2p$（例如 14 极 12 槽航模电机极对数是 $p=7$ 而非 $14$！），闭环上电瞬间正反馈就会把 $i_q$ 推成最大制动锁死电流，两秒内滚烫冒烟！上电校准时务必在低压限流电源（`12 V / 1.5 A` 限流保护）下给 $d$ 轴注入小电压吸合转子对齐零点。
    3. **主动制动与快速减速时的母线泵升过压（Regenerative Braking Voltage Surge）**：当负载惯量较大而你命令电机急停或反向加速时，电机瞬间变成三相永磁发电机，通过半桥体二极管/同步开关把机械动能倒灌回直流输入端！如果你用的是**只许输出不许倒灌电流的台式开关稳压电源**（而非动力锂电池），直流母线电容电压 $V_{\text{dc}}$ 会在几毫秒内从 `24 V` 飙升到 `65 V` 以上，瞬间击穿栅极驱动芯片与 MCU 供电 LDO！桌面使用稳压电源调高惯量电机时，母线上必须并联**泄放制动电阻斩波回路（Brake Chopper）**或大功率 TVS 保护管。

下面这段约 75 行的纯 `NumPy` 仿真脚本无需任何硬件即可在电脑上跑通一套**含真实 PMSM $dq$ 电磁微分方程、Clarke/Park 变换、解耦电流 PI 环、SVPWM 马鞍波调制以及 Ortega 非线性磁链无感位置观测器（Sensorless Flux Observer）**的完整 $20\text{ kHz}$ 离散闭环控制系统：

```python
import numpy as np

# 1. 定义一颗典型低压高速表贴式 PMSM 物理参数 (24V 母线, 7 极对数)
Rs, Ls = 0.35, 1.8e-4          # 定子相电阻 0.35 Ohm, 相电感 180 uH
psi_f = 0.0065                 # 永磁体转子磁链 6.5 mWb
poles = 7                      # 极对数 p = 7 (14 极转子)
J_rotor, B_fric = 1.2e-5, 1e-4 # 转子转动惯量与粘滞摩擦系数
Vdc = 24.0

# 2. 按电流环目标带宽 f_bw = 1200 Hz 自动极零点对消整定 PI 参数
w_bw = 2.0 * np.pi * 1200.0
Kp_i, Ki_i = w_bw * Ls, w_bw * Rs

dt = 50e-6  # 20 kHz FOC PWM 控制与物理积分步长 (50 us)
ia = ib = ic = 0.0
theta_e, omega_m = 0.0, 0.0
int_d = int_q = 0.0

# Ortega 非线性磁链无感观测器状态: x_hat = L*i_ab + psi_f*[cos(th), sin(th)]
eta_hat = np.array([psi_f, 0.0])  # 初始假定在 0 电角度附近 (故意注入 25 度初始观测偏差测试收敛!)
th_init_err = np.deg2rad(25.0)
eta_hat = psi_f * np.array([np.cos(th_init_err), np.sin(th_init_err)])
gamma_obs = 8000.0

iq_ref = 4.0  # 指令交轴转矩电流 i_q* = 4.0 A, 直轴磁通电流 i_d* = 0.0 A
v_max_svpwm = Vdc / np.sqrt(3.0)  # SVPWM 最大线性不失真相电压幅值 (比 SPWM 的 Vdc/2 高出 15.47%!)

for k in range(1200):  # 仿真 60 ms 加速过程
    # --- [A] Clarke 变换: (ia, ib) -> (i_alpha, i_beta) ---
    i_alpha = ia
    i_beta = (ia + 2.0 * ib) / np.sqrt(3.0)

    # --- [B] 从无感磁链观测器提取估计电角度 theta_hat ---
    flux_rotor = eta_hat - Ls * np.array([i_alpha, i_beta])
    theta_hat = np.arctan2(flux_rotor[1], flux_rotor[0])

    # --- [C] Park 变换: (i_alpha, i_beta) -> (id, iq) ---
    c, s = np.cos(theta_hat), np.sin(theta_hat)
    id_meas =  i_alpha * c + i_beta * s
    iq_meas = -i_alpha * s + i_beta * c

    # --- [D] d/q 轴电流 PI 调节器 + SVPWM 圆形电压限幅 ---
    err_d, err_q = 0.0 - id_meas, iq_ref - iq_meas
    int_d += Ki_i * err_d * dt
    int_q += Ki_i * err_q * dt
    vd = Kp_i * err_d + int_d
    vq = Kp_i * err_q + int_q
    v_mag = np.hypot(vd, vq)
    if v_mag > v_max_svpwm:
        vd, vq = vd * (v_max_svpwm / v_mag), vq * (v_max_svpwm / v_mag)

    # --- [E] 逆 Park 变换与三次谐波中点偏移注入 SVPWM 调制 ---
    v_alpha = vd * c - vq * s
    v_beta  = vd * s + vq * c
    va_ref = v_alpha
    vb_ref = -0.5 * v_alpha + (np.sqrt(3.0) / 2.0) * v_beta
    vc_ref = -0.5 * v_alpha - (np.sqrt(3.0) / 2.0) * v_beta
    v_offset = -0.5 * (max(va_ref, vb_ref, vc_ref) + min(va_ref, vb_ref, vc_ref))  # 马鞍波零序注入
    duty_abc = np.clip((np.array([va_ref, vb_ref, vc_ref]) + v_offset) / Vdc + 0.5, 0.0, 1.0)

    # --- [F] 更新 Ortega 非线性磁链无感位置观测器 ---
    flux_err = psi_f**2 - float(flux_rotor @ flux_rotor)
    eta_dot = np.array([v_alpha, v_beta]) - Rs * np.array([i_alpha, i_beta]) + 0.5 * gamma_obs * flux_rotor * flux_err
    eta_hat += eta_dot * dt

    # --- [G] 真实三相 PMSM 物理模型演化 (基于真实转子角 theta_e) ---
    v_leg = duty_abc * Vdc
    vn = np.mean(v_leg)  # 星形接法中性点电位
    v_phase = v_leg - vn
    omega_e = poles * omega_m
    bemf = omega_e * psi_f * np.array([-np.sin(theta_e), -np.sin(theta_e - 2*np.pi/3), -np.sin(theta_e + 2*np.pi/3)])
    di_dt = (v_phase - Rs * np.array([ia, ib, ic]) - bemf) / Ls
    ia, ib, ic = np.array([ia, ib, ic]) + di_dt * dt

    # 真实电磁转矩 Te = 1.5 * p * psi_f * iq_true
    iq_true = -(ia * np.sin(theta_e)) + ((ia + 2.0 * ib) / np.sqrt(3.0)) * np.cos(theta_e)
    Te = 1.5 * poles * psi_f * iq_true
    omega_m += ((Te - B_fric * omega_m) / J_rotor) * dt
    theta_e = (theta_e + poles * omega_m * dt + np.pi) % (2.0 * np.pi) - np.pi

angle_err_deg = np.rad2deg((theta_hat - theta_e + np.pi) % (2.0 * np.pi) - np.pi)
print(f"60 ms 后转速: {omega_m * 60 / (2*np.pi):.0f} RPM | 实际交轴电流 i_q: {iq_true:.2f} A (目标 4.00 A) | 无感观测电角度误差: {angle_err_deg:.2f}°")
```

## 低成本桌面实验与进阶通关路线

1. **阶段一（第 1–2 周，物理直觉破冰与 Python 仿真）**：完整观看 Dave Wilson 的 *Teaching Old Motors New Tricks* 四集系列讲座（把旋转磁动势、Clarke/Park 变换与串联/并联 PI 解耦讲得妙趣横生）。在电脑上运行上方 Python 脚本：试着把 `v_offset` 马鞍波注入注释掉切成纯正弦 SPWM，画出 `duty_abc` 波形，亲眼验证 SVPWM 鞍形双峰波形如何腾出额外 $15.47\%$ 的电压空间！
2. **阶段二（第 3–4 周，百元级 `SimpleFOC` 有感闭环桌面实测）**：不需要动辄几千元的工业伺服驱动器——用一台 `12 V / 2 A` 可调限流稳压电源、一块支持电流采样的开源 `SimpleFOCShield`（或基于 `STM32G431` 的百元 B-G431B-ESC1 官方评估板）加上一颗带径向磁铁与 `AS5047P`（SPI 高速接口，远优于高延迟 I2C 版 `AS5600`！）磁编码器的 `2804/4108` 低压云台无刷电机，依次跑通：**开环速度强拖 $\rightarrow$ 编码器电角度零点自动校准 $\rightarrow$ 纯电流力矩环（手拧电机感受虚拟弹簧 $K\Delta\theta$ 与虚拟阻尼 $B\omega$ 触觉反馈！） $\rightarrow$ 速度-位置三环级联控制**。
3. **阶段三（第 5–6 周，STM32 高级定时器寄存器级固件与机电一体化进阶）**：脱离 Arduino 封装层，阅读开源伺服驱动器 **`ODrive`** 或 **`VESC`** 的底层 C/C++ 中断源码，弄懂 `STM32` `TIM1` 中心对齐互补 PWM 死区插入（Dead-Time Insertion）与 `TRGO` 硬件触发双 ADC 注入组（Injected Channel）零 CPU 开销采样的硬件机制。若想进一步深入内嵌式永磁同步电机（IPMSM $L_d < L_q$）的磁阻转矩与铁芯非线性饱和有限元建模，可直接跨入第 17 章的 **[MIT 6.685 电机学与 FEMM 二维磁场有限元仿真](../power-energy/mit-6685-electric-machines.md)**。

## 精选公开课、工业应用笔记与开源硬件链接

- **Dave Wilson 经典电机 FOC 公开讲座（Texas Instruments 官方视频存档）**：[TI Training — Teaching Old Motors New Tricks (Part 1–4 by Dave Wilson)](https://www.ti.com/video/series/teaching-old-motors-new-tricks.html)
- **模块化极简开源 FOC 教学与原型生态（文档与交互动画极佳）**：[SimpleFOC Official Documentation & Theory Guide (`docs.simplefoc.com`)](https://docs.simplefoc.com/) 与 [simplefoc/Arduino-FOC GitHub](https://github.com/simplefoc/Arduino-FOC)
- **机器人准直驱（QDD）关节电控与工业级开源无刷伺服源码**：
    - MIT Mini Cheetah 四足机器人关节驱动器开源方案（Benjamin Katz 硕士论文与固件）：[bgkatz/3phase_integrated — MIT Cheetah Actuator Firmware](https://github.com/bgkatz/3phase_integrated)
    - 高性能双路机器人无刷伺服驱动器开源代码：[odriverobotics/ODrive (v3 Open-Source Firmware & Hardware)](https://github.com/odriverobotics/ODrive)
    - 内置 Ortega 非线性磁链无感观测器的经典开源电调（Benjamin Vedder）：[vedderb/bldc (VESC Open-Source ESC Firmware)](https://github.com/vedderb/bldc)
