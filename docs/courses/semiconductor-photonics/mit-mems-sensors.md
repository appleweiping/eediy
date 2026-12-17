# MIT 6.777J / Senturia: Microelectromechanical Systems (MEMS) & Microsensors（微机电系统与传感器）

> - **开课院校 / 授课教师**：MIT / Stephen D. Senturia、Martin A. Schmidt、Jeffrey H. Lang（MIT 6.777J / 2.751J）
> - **先修要求**：电磁学电容储能与静电力（MIT 8.02）、二阶谐振微分方程（MIT 18.03）、线性电路戴维南与二端口等效（MIT 6.002）
> - **实验与仿真工具栈**：Python（`NumPy` / `SciPy` 机电耦合吸合分岔与布朗热噪声仿真）+ `ngspice` / `LTspice`（MEMS 变压器等效电路与电荷放大读出）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：65–85 小时（MIT OCW 6.777J 完整讲义与设计专题 + Senturia 教材核心章节 + 机电等效电路 SPICE/Python 建模实验）

## 课程定位：把微米级硅悬臂梁、静电梳齿与惯性质量块直接翻译成电路网表

智能手机里的六轴惯性测量单元（IMU 加速度计与科里奥利音叉陀螺仪）、真无线耳机里的硅麦（MEMS Microphone）、汽车安全气囊碰撞传感器、5G 射频滤波器（BAW / FBAR）以及激光投影微振镜（DMD），本质上全是在硅晶圆上用微电子光刻腐蚀工艺雕刻出来的**微机电耦合系统（MEMS）**。很多纯电路出身的硬件工程师在给这类传感器设计模拟调理前端（AFE）时，往往把传感器简化成一颗孤立的固定电容或电阻，结果一通电高频激励就把微结构吸死短路，或者被传感器自身的机械谐振高 $Q$ 尖峰激发出剧烈饱和振荡。

由微系统工程学科奠基学者 **Stephen D. Senturia** 创立并由 **Martin Schmidt**、**Jeffrey Lang** 等在 MIT 联合执教的跨系核心课 **MIT 6.777J（与机械系合开代号 2.751J，配套 Senturia 的体系化专著 *Microsystem Design*）**，为电子工程师提供了一套极具威力的跨界统一语言：**能量共轭集总等效电路建模（Conjugate Power Variables & Lumped Equivalent Circuits）**。在这门课的视角下，机械质量块 $m$、弹簧刚度 $k$、挤压膜空气阻尼 $b$ 以及压电/静电换能耦合系数，能够严丝合缝地映射为电感、电容、电阻与理想机电变压器，直接放进同一个 **`ngspice` / `LTspice`** 网表里与 CMOS 电荷放大器做全系统闭环瞬态、交流及噪声联调！

## 核心知识图谱与微系统设计四大支柱

1. **体硅微加工（Bulk Micromachining）、表面微加工（Surface Micromachining）与工艺约束**
   从光刻、氧化、LPCVD 多晶硅沉积出发，重点对比湿法各向异性腐蚀（如 KOH 沿硅 $\langle 111\rangle$ 晶面停蚀刻出精准 $54.7^\circ$ V 型槽）、深反应离子刻蚀（**Bosch DRIE** 高深宽比垂直沟槽）以及氢氟酸腐蚀二氧化硅牺牲层释放悬浮可动多晶硅微梁的完整工艺流。理解残余应力梯度如何导致悬臂梁出平面翘曲，以及为什么释放清洗干燥阶段的毛细管表面张力会导致微梁永久粘连在衬底上（**Stiction 粘附失效**）。
2. **静电驱动力学：平行板吸合不稳定性（Pull-in Instability $V_{\text{PI}}$）与横向梳齿（Comb-Drive）**
   利用虚功原理对电容器余能 $W_e^*(x, V) = \frac{1}{2} C(x) V^2$ 求位置偏导，一步导出静电力 $F_e = \frac{1}{2}\frac{\partial C}{\partial x} V^2$：
   - **法向平行板致动与吸合电压 $V_{\text{PI}}$**：当可动极板间距从初始 $g_0$ 缩减为 $g = g_0 - x$ 时，静电吸力按 $1/(g_0-x)^2$ 非线性暴涨，而胡克弹簧恢复力仅按 $k x$ 线性增长。当位移超过初始间隙的三分之一（**临界吸合点 $x_{\text{PI}} = \frac{1}{3}g_0$，即剩余间隙 $\frac{2}{3}g_0$**）时，静电力负刚度彻底压倒机械正刚度，极板瞬间失稳拍合到底！对应的**临界吸合电压**精确为：

     $$
     V_{\text{PI}} = \sqrt{\frac{8 k g_0^3}{27 \varepsilon_0 A}}
     $$

   - **横向交指梳齿驱动器（Lateral Comb-Drive）**：由于交叠电容 $C(x)$ 随横向插入深度呈严格线性增长（$\frac{\partial C}{\partial x} = \text{const}$），静电力与位移 $x$ 解耦无关，彻底消除了法向行程受限于 $g_0/3$ 的吸合瓶颈，成为陀螺仪谐振驱动的主力结构。
3. **压阻、电容与压电传感机制及微尺度挤压膜阻尼（Squeeze-Film Damping）**
   定量分析单晶硅压阻张量（压力传感器惠斯通电桥温度补偿）、差分三极板电容微加速度计（消除平方非线性，输出与位移严格成正比 $\Delta C / C_0$）以及微米间隙内稀薄气体粘性流动主导的**挤压膜阻尼系数 $b \propto \mu_{\text{air}} L W^3 / g_0^3$**——解释为什么高 $Q$ 陀螺仪必须采用晶圆级高真空封装，而高过载加速度计则故意利用常压空气挤压膜实现临界阻尼防撞振。
4. **多物理场能量共轭等效电路与布朗热机械噪声极限（Thermo-Mechanical Noise）**
   采用 `力 F <-> 电压`（或 `速度 u <-> 电压` 迁移率类比），将微机械谐振器围绕直流偏置点 $V_{\text{DC}}$ 线性化，导出**静电负弹簧刚度软化效应 $k_{\text{eff}} = k_m - \frac{\varepsilon_0 A V_{\text{DC}}^2}{g_{\text{eq}}^3}$**（外加直流偏压越高，传感器机械谐振频率越往低频漂移！）。更深刻的是，根据统计物理涨落-耗散定理，唯一耗散能量的空气机械阻尼器 $b$ 必然像电阻产生 $4kTR$ 热噪声一样，持续对质量块施加白噪声随机分子撞击力 $S_F(f) = 4 k_B T b$（**布朗热机械噪声**），决定了微型加速度计与硅麦不可逾越的物理信噪比底限！

## MEMS 设计与电路接口常见深坑

!!! warning "避坑指南：自检偏压越过 $V_{\text{PI}}$ 烧毁芯片、焊盘寄生电容吞噬飞法级信号"
    1. **直流偏置叠加交流大振幅动态提前触发动态吸合（Dynamic Pull-in）**：静态缓变电压的吸合阈值是 $V_{\text{PI}}$，但如果阶跃上电（存在欠阻尼近两倍位移过冲）或在机械谐振峰附近施加交流激励，远低于静态 $V_{\text{PI}}$ 的电压就会让瞬时位移越过 $g_0/3$ 死亡线，若未设计绝缘防粘突点（Dimples / Stoppers），上下极板直接焊接短路报废！
    2. **把分立 PCB 导线接到裸 MEMS 电容电极上被皮法级寄生电容淹没**：一颗微机械加速度计满量程差分电容变化量往往只有 $\Delta C \approx 10\text{–}50\text{ fF}$（甚至亚飞法），而几毫米 PCB 走线与封装引脚寄生电容高达 $5\text{–}15\text{ pF}$（比有效信号大三个数量级！）。因此 MEMS 裸片必须在同一封装内紧贴一颗专用低输入电容 ASIC 电荷积分/开关电容读出芯片（直接衔接第三章 **[TI Precision Labs](../circuits/ti-precision-labs-opamps.md)** 与 **[UCB EECS 16A](../circuits/ucb-ee16ab.md)**）。

!!! tip "高效自学路径建议"
    建议以 **MIT OCW 6.777J** 公开的全套 25 讲模块化讲义幻灯片为主纲，重点精读 Senturia *Microsystem Design* 第 5、6、9、10 章（集总建模、静电致动吸合分岔、流体阻尼与热机械噪声电路协同设计），无需在工艺化学配比细节上花费过多记忆精力。

## Python 机电耦合仿真实验：静电平行板吸合电压 $V_{\text{PI}}$ 分岔曲线、静电弹簧软化与热机械噪声本底计算

运行下面这段约 40 行的 Python 脚本，对一颗真实微加工电容式加速度计敏感单元（质量块 $10\,\mu\text{g}$、初始间隙 $g_0 = 2.0\,\mu\text{m}$、刚度 $k = 2.5\text{ N/m}$）数值追踪平衡位移随偏置电压的变化直至 $x = g_0/3$ 鞍结分岔崩溃点，同时验证偏压引起的谐振频率静电软化漂移以及室温空气阻尼决定的微重力噪声等效加速度（$\mu g/\sqrt{\text{Hz}}$）：

```python
import numpy as np
from scipy import optimize

# 微加工硅电容式加速度计机电参数
eps0 = 8.854187817e-12
kB, T = 1.380649e-23, 300.0
m = 1.0e-8            # 可动检测质量块 m = 10 ug (1e-8 kg)
k_m = 2.5             # 折叠硅梁机械弹簧刚度 k = 2.5 N/m
g0 = 2.0e-6           # 零偏压极板初始间隙 g0 = 2.0 um
A = 400e-6 * 400e-6   # 有效极板正对面积 400 um x 400 um
Q_mech = 5.0          # 常压空气挤压膜封装机械品质因数 Q = 5

w0 = np.sqrt(k_m / m)
f0 = w0 / (2.0 * np.pi)
b_damp = np.sqrt(k_m * m) / Q_mech

# 1. 理论吸合失稳电压 V_PI 与数值力平衡 k_m * x = 0.5 * eps0 * A * V^2 / (g0 - x)^2 校核
V_pi_theory = np.sqrt(8.0 * k_m * (g0**3) / (27.0 * eps0 * A))
print(f"无偏压固有机械频率 f0 = {f0/1e3:.2f} kHz | 理论静态吸合电压 V_PI = {V_pi_theory:.4f} V")

for frac in [0.25, 0.60, 0.90, 0.999]:
    V_dc = frac * V_pi_theory
    # 在稳定分支 x in [0, g0/3) 内用 Brent 求根精确解静电-胡克恢复力平衡点
    f_bal = lambda x: k_m * x - 0.5 * eps0 * A * (V_dc**2) / ((g0 - x) ** 2)
    x_eq = optimize.brentq(f_bal, 0.0, g0 / 3.0 - 1e-12)
    g_eq = g0 - x_eq
    # 静电负刚度软化后的有效刚度 k_eff = k_m - eps0 * A * V_dc^2 / g_eq^3
    k_eff = k_m - eps0 * A * (V_dc**2) / (g_eq**3)
    f_eff = np.sqrt(max(k_eff, 0.0) / m) / (2.0 * np.pi)
    print(f"V_DC = {frac*100:5.1f}% V_PI ({V_dc:5.3f} V) | 平衡位移 x/g0 = {x_eq/g0:.4f} | 静电软化后谐振频率 = {f_eff/1e3:5.2f} kHz")

# 2. 布朗热机械噪声等效加速度谱密度 a_noise = sqrt(4 * kB * T * b) / m (换算为 ug / sqrt(Hz))
g_earth = 9.80665
a_noise_ug = (np.sqrt(4.0 * kB * T * b_damp) / m) / (g_earth * 1e-6)
print(f"室温 300K 布朗热机械噪声本底 = {a_noise_ug:.2f} ug/sqrt(Hz)")
```

## 公开资源与参考教材

- **MIT OCW 6.777J / 2.751J 官方课程主页（*Design and Fabrication of Microelectromechanical Devices*，含完整 25 讲课件 PDF、作业集、工艺设计规则与传感器综合课题）**：<https://ocw.mit.edu/courses/6-777j-design-and-fabrication-of-microelectromechanical-devices-spring-2007/>
- **MIT OCW 2.674 微纳工程实验导论归档（微流控、微悬臂梁表征与传感器标定实验资料）**：<https://ocw.mit.edu/courses/2-674-micro-nano-engineering-laboratory-spring-2016/>
- **普渡 `nanoHUB` 微机电与纳机电（MEMS / NEMS）在线仿真与公开讲座专区**：<https://nanohub.org/>
- **开源机电等效电路与科学计算工具栈**：`ngspice` 电路仿真器（<https://ngspice.sourceforge.io/>）与 `SciPy` 数值求解库（<https://scipy.org/>）
- **核心配套专著**：
  - Stephen D. Senturia, *Microsystem Design*（Springer 出版，直接脱胎于 MIT 6.777J 讲义，是微机电等效电路与吸合分岔建模领域的标准参考书）；
  - Ville Kaajakari, *Practical MEMS*（语言极度贴近工业界芯片研发，专门深入拆解了消费级电容加速度计、音叉陀螺仪、FBAR 射频谐振器与开关电容低噪声读出 ASIC 协同指标）。
