# Georgia Tech ECE 2040: Linear Circuits 1 & 2（线性电路分析基础与交流稳态）

> - **开课院校 / 授课教师**：Georgia Institute of Technology / Bonnie H. Ferri
> - **先修要求**：单变量微积分（MIT 18.01）、复数四则与极坐标运算、基础电磁物理概念
> - **实验与仿真工具栈**：`ngspice` / `LTspice`（配合 `.tf` 端口等效指令、`.ac` 波特图扫频与 Python 复数矩阵核验手算）
> - **课程难度**：🌟🌟🌟
> - **预计学时**：50–65 小时（*Linear Circuits 1: DC Analysis* + *Linear Circuits 2: AC Analysis* 两门紧凑专项课 + 30 道手算与 SPICE 零误差对账练习）

## 课程定位：专治“受控源等效生疏、相量象限算错与复功率盲区”的标准化基本功靶场

**MIT 6.002** 与 **UCB EECS 16A/B** 在抽象分层与跨学科系统建模上视野极佳，但不少自学者在进入后续的 **UCLA Razavi 模拟集成电路** 或 **CU Boulder 电力电子** 时，常常因为一项非常朴素的短板卡壳——**电路代数基本功肌肉记忆不过关**：

- 一看见带压控电流源（VCCS，即所有晶体管小信号跨导源 $g_m v_{gs}$ 的原型）的三节点电路，就列不准超级节点（Supernode）控制量方程，甚至在求戴维南输出电阻时错误地把受控源也一并“置零关断”；
- 进入正弦交流稳态后，复阻抗串并联与复数分压的幅角象限频频算反（把 $\arctan(-b/-a)$ 漏加 $\pm 180^\circ$）；
- 碰到电机驱动、并网逆变器与开关电源前端所需的**无功功率、视在复功率三角形（$S = P + jQ$）与并联电容功率因数校正（PFC）**一头雾水；
- 面对多零极点有理传递函数 $H(s)$，无法在 30 秒内徒手画出幅频 `±20 dB/dec` 折线与相频渐近线。

佐治亚理工学院（Georgia Tech）**Bonnie Ferri** 教授主讲的 **ECE 2040（在线公开版拆分为 Coursera 上的 *Linear Circuits 1: DC Analysis* 与 *Linear Circuits 2: AC Analysis*）**，正是补齐这套电路分析肌肉记忆的高效训练营。客观评价其风格：每个视频小节仅有 8–15 分钟，不讲空泛哲学，开门见山直奔高频电路拓扑与标准化解题步骤，非常适合作为 6.002 的配套专项靶场或零基础初学者的第一门热身课。

## 核心训练模块与工程硬功夫

### 第一部分：直流网络、受控源戴维南提取与一阶开关瞬态（DC Analysis）

1. **系统化节点电压法（Nodal Analysis）与网孔电流法（Mesh Analysis）**
   练熟含跨接电压源的**超级节点（Supernode）**与含公共电流源的**超级网孔（Supermesh）**列写规范。重点攻克含四大受控源（VCVS、VCCS、CCVS、CCCS）的混合网络：强迫自己养成“先将受控源控制变量（如 $v_x, i_y$）全部改写为待求节点电压的差值，再合并同类项填入电导矩阵”的肌肉记忆。
2. **外加测试源法测定戴维南/诺顿输出阻抗（Test-Source Method）**
   当二端网络内部含有受控源时，仅靠电阻串并联化简完全失效。必须熟练掌握**将内部独立源全部置零（独立电压源短路、独立电流源开路，受控源原封不动保留！），在端口外加测试电压源 $v_{\text{test}}$ 求流入电流 $i_{\text{test}}$，从而算出 $R_{\text{th}} = v_{\text{test}} / i_{\text{test}}$**——这正是后续模拟 IC 课上手推共源共栅（Cascode）超高输出阻抗 $r_{\text{out}} \approx g_m r_{o1} r_{o2}$ 与源极跟随器低输出阻抗 $1/g_m$ 的标准动作。
3. **经典运放积木块输入/输出阻抗与一阶 `RC`/`RL` 三要素瞬态**
   定量对比反相放大器（输入阻抗仅等于输入串联电阻 $R_1$，直接挂高内阻传感器会严重分压衰减）、同相缓冲器、差动放大器与高共模抑制比**三运放仪表放大器**；练熟一阶开关切换三要素公式 $x(t) = x(\infty) + [x(0^+) - x(\infty)] e^{-t/\tau}$ 秒解任意分段脉冲激励响应。

### 第二部分：正弦相量稳态、复功率预算与频率响应滤波器（AC Analysis）

1. **相量域变换（Phasor Domain）与最大共轭功率传输匹配**
   把正弦稳态线性微分方程整体提升至复频域 $\mathbf{V} = \mathbf{I} \cdot Z(j\omega)$，无缝复用节点法、叠加定理（注意：**不同频率正弦源必须分别单独计算相量后回时域相加，严禁把不同 $\omega$ 的相量直接复数相加！**）与共轭阻抗匹配定理 $Z_L = Z_{\text{th}}^*$（射频天线与功放阻抗匹配网络的理论起点）。
2. **瞬时功率、有功/无功/视在复功率与功率因数校正（PFC）**
   补齐偏微电子导论课往往略过的工业电源必修板块：厘清有功功率 $P$（瓦特 $\text{W}$）、感性/容性无功功率 $Q$（乏 $\text{VAR}$）、视在功率 $|S|$（伏安 $\text{VA}$）以及滞后功率因数 $\cos(\theta_v - \theta_i)$，定量计算工业感性电机负载并联多大补偿电容才能将电网传输线无功电流降到最低。
3. **传递函数因式归一化、徒手 Bode 折线图与无源/有源滤波器**
   养成先把传递函数改写为标准零极点时间常数形式 $(1 + j\omega/\omega_z)$ 的习惯，快速手绘一阶/二阶低通、高通、带通与 `50/60 Hz` 工频陷波（Notch）滤波器的幅相曲线。

## 电路手算常见致命深坑

!!! warning "避坑指南：求戴维南电阻误关受控源、峰值相量与有效值（RMS）复功率差 2 倍"
    1. **求 $R_{\text{th}}$ 时把受控源 $g_m v_{gs}$ 也当成独立源关断**：受控源物理上代表晶体管或运放内部的本征能量放大耦合机理（在栅源存在微小电压变化 $v_{gs}$ 时必然伴随沟道电流 $g_m v_{gs}$），只要测试电压激励起了控制量 $v_{gs} \neq 0$，受控源就会主动反推或抽吸电流改变等效端口电阻！
    2. **复功率公式混用峰值振幅相量与有效值（RMS）相量漏掉 $\frac{1}{2}$ 因子**：北美电路教材（如本课与 Alexander & Sadiku）常以正弦**峰值幅度** $V_m \angle \theta_v$ 定义相量，此时复功率必须写为 $S = \frac{1}{2} \mathbf{V}_m \mathbf{I}_m^*$（注意电流必须取**复共轭 $*$**，否则算出的是二倍频波动项而非相角差！）；而电力系统手册多采用 **RMS 有效值相量**，对应 $S = \mathbf{V}_{\text{rms}} \mathbf{I}_{\text{rms}}^*$。动笔前务必先确认相量基准！

!!! tip "自学零错题闭环：把 `ngspice` / `LTspice` 当作你的全自动批改助教"
    免费旁听（Audit）公开课时无法提交付费测验也完全不用担心：每手算完一道电路题，花两分钟写 10 行 SPICE 网表跑 `.tf`（直流增益与输入/输出戴维南电阻）或 `.ac`（复相量幅值与相位角），做到连续 25 道含受控源与复阻抗习题手算与 SPICE 小数点后四位完全吻合，即可自信结课。

## `ngspice` 自动对账实验：含受控源模拟级 `.tf` 戴维南提取与感性负载 PFC 无功补偿验证

将下面这段网表保存为 `gt2040_audit.cir` 并运行 `ngspice gt2040_audit.cir`，前半段用一条 `.tf` 指令直接让 SPICE 精确测出带源极退化电阻的受控源小信号等效电路输出戴维南阻抗 $R_{\text{th}} = r_o + R_S + g_m r_o R_S$（模拟 IC 中负反馈抬高输出阻抗的经典原型）；后半段在 `60 Hz` 交流相量域验证并联功率因数校正电容如何在负载有功功率丝毫不变的前提下大幅削减供电母线总电流：

```spice
* Georgia Tech ECE 2040 Audit Lab: Dependent-Source Thevenin (.tf) & 60 Hz PFC Phasor Check
* --- Part 1: 源极退化跨导级小信号等效网络 (手算理论输出阻抗 R_out = ro + Rs + gm*ro*Rs = 20k + 1k + 5m*20k*1k = 121 kOhm) ---
Vin in 0 DC 0.0
Rs  src 0 1k
Ro  out src 20k
* 压控电流源 G1 模拟跨导 gm * (V(in) - V(src)), gm = 5 mS
G1  out src in src 5m
Rload_dummy out 0 1G

* --- Part 2: 60 Hz 感性电机负载 (R_m = 10 Ohm 串联 L_m = 30 mH) 并联 PFC 电容前后母线电流对比 ---
Vac_1 bus1 0 AC 120.0 0.0
Rm1   bus1 mid1 10.0
Lm1   mid1 0    30m

Vac_2 bus2 0 AC 120.0 0.0
Rm2   bus2 mid2 10.0
Lm2   mid2 0    30m
* 并联 PFC 补偿电容 C_pfc = L_m / (R_m^2 + (w*L_m)^2) ≈ 131.6 uF 使功率因数回到 1.0
Cpfc  bus2 0    131.6u

.control
  * 1. 执行直流小信号传输函数 (.tf) 一步吐出输出戴维南阻抗 output_impedance_at_V(out)
  tf v(out) Vin
  print output_impedance_at_v(out)

  * 2. 在 60 Hz 单频点运行 .ac 相量分析对账 PFC 补偿前后的母线电流幅值与相位角
  ac lin 1 60 60
  let i_uncomp = abs(i(Vac_1))
  let ph_uncomp_deg = 180.0 / pi * phase(-i(Vac_1))
  let i_pfc = abs(i(Vac_2))
  let ph_pfc_deg = 180.0 / pi * phase(-i(Vac_2))
  print i_uncomp ph_uncomp_deg i_pfc ph_pfc_deg
  quit
.endc
.end
```

## 按背景定制的高效刷课路径

根据你当前所处的学习阶段，推荐采用以下两种精简打开方式之一：

- **搭配 MIT 6.002 的“20 小时精准补强模式”**：无需重听基础欧姆定律和简单分压器，直接切入 *Linear Circuits 1* 的**含受控源超级节点与外加测试源戴维南提取模块**，以及 *Linear Circuits 2* 的**正弦稳态相量矩阵、复功率三角形与功率因数校正（PFC）、二阶无源/有源滤波器 Bode 折线速绘**四大专题，专门解决后续模拟 IC 与电力电子课上的高频计算卡点。
- **零基础起步的“50 小时完整筑基模式”**：按部就班从第一周跟到最后一周，配合 Alexander & Sadiku 教材每章末尾挑选 5 道带受控源或复阻抗的综合题，坚持先在草稿纸上手算完整解析值，再写十余行 `ngspice` 网表对账，彻底告别看电路图不敢下笔列方程的畏难心理。

## 公开资源与刷题教材搭配

- **Coursera 公开课第 1 部 — *Linear Circuits 1: DC Analysis*（Georgia Tech / Bonnie Ferri，注册后选择免费旁听 Audit 即可观看全部教学视频）**：<https://www.coursera.org/learn/linear-circuits-dcanalysis>
- **Coursera 公开课第 2 部 — *Linear Circuits 2: AC Analysis***：<https://www.coursera.org/learn/linear-circuits-ac-analysis>
- **Georgia Tech ECE 官方课程与教学资源门户**：<https://ece.gatech.edu/>
- **推荐刷题对账参考书**：Charles K. Alexander & Matthew N. O. Sadiku, *Fundamentals of Electric Circuits*（例题分步极其细致，适合针对受控源戴维南、三相/复功率与二阶 Bode 图薄弱章节专项抽刷）
- **免费仿真核验工具**：`ngspice`（<https://ngspice.sourceforge.io/>）与 Analog Devices `LTspice`（<https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html>）。
