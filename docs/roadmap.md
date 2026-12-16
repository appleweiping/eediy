# EE 学习规划与路线图

电子与计算机工程（EE / ECE）的知识树长得像一棵**粗壮树干 + 四大独立树冠**的橡树：大一到大二上半学期的**工程数学、电磁物理、电路分析、信号与系统、数字逻辑**是所有方向共享的共同语言；一旦跨过这五门地基课，模拟芯片设计、数字体系结构/VLSI、信号通信/控制机器人、嵌入式与电力电子便迅速分叉到截然不同的物理尺度与数学工具上。

因此，最高效的自学策略绝不是“把所有课平铺刷一遍”，而是：**用 4–6 个月打穿公共核心底盘，随后立刻选定一条主修专精路线（Track A–D）纵深突破，并把开源 EDA / 仿真项目跑通。**

---

## 全局先修依赖图

```mermaid
flowchart TD
    subgraph Foundations["1. 数学与物理地基"]
        M1806["MIT 18.06 线性代数"]
        M1803["MIT 18.03 常微分方程"]
        M6041["MIT 6.041 概率系统"]
        M802["MIT 8.02 电磁学"]
        EE364A["Stanford EE 364A 凸优化"]
    end

    subgraph Core["2. EE 四大公共主干"]
        EE16["UCB EECS 16A/B 信息设备与系统"]
        C6002["MIT 6.002 / GT ECE 2040 电路与电子"]
        DDCA["ETHZ DDCA + HDLBits 数字逻辑与体系结构"]
        SIG["MIT RES.6-007 & UCB EE 120 信号与系统"]
    end

    subgraph AnalogTrack["Track A: 模拟 / 射频芯片"]
        LAB6101["MIT 6.101 模电实验"]
        RAZAVI["UCLA Razavi 电子学 I/II & MIT 6.012 器件"]
        HAJ["Caltech Hajimiri 模拟设计精髓"]
        IC["Stanford EE 214B (gm/Id) & UCB EE 140/240B"]
        RF["MIT 6.013 电磁场 → Razavi RF & PySDR"]
    end

    subgraph DigitalTrack["Track B: 数字系统 / 体系结构 / 流片"]
        N2T["Nand2Tetris / MIT 6.004"]
        ARCH["UCB CS 61C → Cornell ECE 4750"]
        FPGA["MIT 6.111 & Cornell ECE 5760 FPGA SoC"]
        ASIC["MIT 6.375 → TinyTapeout / OpenROAD 流片"]
    end

    subgraph SignalControlTrack["Track C: DSP / 通信 / 控制与机器人"]
        FFT["Stanford EE 261 傅里叶 → UCB EE 123 DSP"]
        COMMS["MIT 6.02/6.450 数字通信 & MacKay 信息论"]
        CTRL["Control Bootcamp & MIT 6.302 反馈控制"]
        ROBO["MIT 6.832 欠驱动机器人 & ETHZ AMR / ROS 2"]
    end

    subgraph EmbeddedPowerTrack["Track D: 嵌入式 / CPS / 电力电子"]
        EMB["Stanford CS 107E 裸机 & UT EE 319K ARM"]
        CPS["UCB EECS 149 信息物理系统"]
        PWR["CU Boulder ECEN 5797 电力电子"]
    end

    M1806 --> EE16
    M1803 --> C6002
    M802 --> C6002
    M1803 --> SIG
    M1806 --> SIG
    M1806 --> EE364A

    C6002 --> LAB6101 --> RAZAVI --> HAJ --> IC
    M802 --> RF
    RAZAVI --> RF

    DDCA --> N2T --> ARCH --> ASIC
    DDCA --> FPGA --> ASIC

    SIG --> FFT --> COMMS
    M6041 --> COMMS
    SIG --> CTRL --> ROBO
    EE364A --> ROBO

    DDCA --> EMB --> CPS
    C6002 --> PWR
    CTRL --> PWR
```

---

## 阶段零：破冰起步（给零基础或跨专业同学的最小集）

如果你来自纯软件背景或刚上大一，面对微积分、麦克斯韦方程组和密密麻麻的晶体管网表感到无从下手，推荐先走这条**最快建立正反馈的 4 门最小闭环**：

1. **[MIT 18.06 线性代数](courses/math-physics/mit-1806.md)** + **[UCB EECS 16A/B 信息设备与系统](courses/circuits/ucb-ee16ab.md)**：伯克利用电容触摸屏、图像压缩重构、GPS 扩频相关定位和卡尔曼滤波小车，把枯燥的矩阵和基尔霍夫定律串成了看得见摸得着的 Python + 电路实验。
2. **[Nand2Tetris](courses/digital-arch/nand2tetris.md)** → **[ETHZ DDCA](courses/digital-arch/ethz-ddca.md)** + **[HDLBits](courses/digital-arch/hdlbits.md)**：两周内打通“与非门 → ALU → RISC-V 流水线 CPU → 汇编与编译器”的全栈认知，再通过 HDLBits 养成真正的硬件并行时序思维（彻底戒掉把 Verilog 当 C 语言写的毛病）。
3. **[MIT 6.002 电路与电子学](courses/circuits/mit-6002.md)**（配合 `LTspice`）：理解集总参数抽象（Lumped-Matter Discipline），看懂同一个 MOSFET 如何既能当数字开关又能当小信号模拟放大器。

---

## 四大专精方向路线详解

### Track A：模拟、混合信号与射频集成电路 (Analog / AMS / RF IC)

这是芯片设计里最讲究物理直觉与工程折中（Noise–Power–Speed–Linearity 八边形博弈）的硬核路线：

1. **电路与分立元件手感**：[MIT 6.002](courses/circuits/mit-6002.md)（或基本功扎实的 [Georgia Tech ECE 2040](courses/circuits/gt-linear-circuits.md)）→ [MIT 6.101 模拟电子实验](courses/circuits/mit-6101.md)（在 `LTspice` 里亲手调通偏置、运放反馈稳定性和开关电源）。
2. **晶体管物理与拉扎维基本功**：同步推进 [MIT 6.012 微电子器件](courses/analog-ic/mit-6012.md) 与 **[UCLA Razavi 电子学 I & II](courses/analog-ic/ucla-razavi-electronics.md)**（拉扎维本尊黑板手推共源/共栅/共漏、Cascode、差分对、电流镜与频率响应，必刷神课）。
3. **大师高阶直觉与现代纳米 CMOS 设计**：看 **[Caltech Hajimiri 模拟设计](courses/analog-ic/caltech-hajimiri-analog.md)** 掌握时间常数法（ZVT/TTC）与噪声物理本质；随后进入 **[Stanford EE 214B ($g_m/I_D$ 现代模拟 IC)](courses/analog-ic/stanford-ee214b.md)** 与 **[UCB EE 140 / 240B](courses/analog-ic/ucb-ee140-240.md)**——彻底告别在 130nm 以下早已失效的手算平方律公式，结合本指南的 **[xschem + ngspice + SKY130 工具教程](tools/analog-spice-sky130.md)** 完成真实工艺角下的 OTA、带隙基准与高速比较器设计。
4. **向高频与射频延伸**：补齐 [MIT 6.013 电磁场与传输线](courses/em-rf-power/mit-6013.md)，进入 **[UCLA Razavi RF Microelectronics & PySDR](courses/em-rf-power/razavi-rf-pysdr.md)**，打通噪声系数、IIP3 线性度、LNA、混频器与锁相环（PLL）。

### Track B：数字系统、计算机体系结构与开源数字芯片 (Digital / Architecture / VLSI)

适合热爱 CPU 微架构、硬件加速器（AI/图形/密码学加速）、FPGA SoC 与数字后端（RTL-to-GDSII）的学习者：

1. **数字逻辑与 Verilog 基本功**：[ETHZ DDCA (Onur Mutlu)](courses/digital-arch/ethz-ddca.md) + [HDLBits 在线刷题](courses/digital-arch/hdlbits.md)（建立坚实的组合/时序逻辑、建立保持时间与有限状态机功底）。
2. **RISC-V 微架构进阶三连**：先刷 [UCB CS 61C](courses/digital-arch/ucb-cs61c.md) 或 [MIT 6.004](courses/digital-arch/mit-6004.md) 亲手搭出带数据旁路转发的五级流水线 RISC-V 核；接着强烈推荐 **[Cornell ECE 4750](courses/digital-arch/cornell-ece4750.md)**——这是全网极少数系统讲授工业级模块化 RTL 验证（测试向量、断言、流水线—Cache—多核片上网络全链路联调）的宝藏课。
3. **FPGA 复杂系统实战**：通过 [MIT 6.111 / 6.205](courses/vlsi-fpga/mit-6111.md) 攻克跨时钟域（CDC）、AXI 流式握手机制与片上 BRAM 时序收敛；再用 [Cornell ECE 5760](courses/vlsi-fpga/cornell-ece5760.md) 体验定点硬件加速器的极致吞吐设计。
4. **高层次综合与真实流片**：学习 [MIT 6.375 复杂数字系统](courses/vlsi-fpga/mit-6375.md) 的 PPA（功耗、性能、面积）权衡思想，最后跟着 **[TinyTapeout & OpenLane](courses/vlsi-fpga/tinytapeout-openlane.md)** 与 **[OpenROAD 数字流片工具指南](tools/digital-rtl-openroad.md)**，用 `Yosys + OpenROAD + KLayout` 把你的 Verilog 跑成通过 DRC/LVS 与静态时序分析（OpenSTA）的 GDSII 版图。

### Track C：信号处理、现代通信、优化与机器人控制 (Signals / Comms / Control / Robotics)

这是数学味最浓、与现代机器学习和具身智能（Embodied AI）交叉最紧密的路线：

1. **数学双翼**：除了 [18.06 线性代数](courses/math-physics/mit-1806.md) 与 [18.03 微分方程](courses/math-physics/mit-1803.md)，必须拿下 [MIT 6.041 概率系统](courses/math-physics/mit-6041.md) 与 **[Stanford EE 364A 凸优化 (Stephen Boyd)](courses/math-physics/stanford-ee364a.md)**——现代波束成形、压缩感知、MPC 轨迹规划本质上全都在解凸优化或序列凸规划。
2. **信号与 DSP 主干**：[MIT RES.6-007 & UCB EE 120 信号与系统](courses/signals-comms/mit-res6007.md) → [Stanford EE 261 傅里叶变换](courses/signals-comms/stanford-ee261.md)（把对偶性、冲击串采样和二维频谱讲得如艺术品一般透彻）→ **[MIT RES.6-008 & UCB EE 123 数字信号处理](courses/signals-comms/mit-res6008-ee123.md)**（用百元 RTL-SDR 接收真实无线电信号并用 Python 实时解调 FM 广播与数字信标）。
3. **数字通信与信息论分支**：[MIT 6.02 & 6.450 数字通信](courses/signals-comms/mit-602-6450.md)（码间串扰、眼图、匹配滤波、QAM 与维特比译码）+ **[MacKay 信息论与编码推理](courses/signals-comms/mackay-itila.md)**（手写算术编码与 LDPC 因子图置信传播译码）。
4. **现代控制与机器人分支**：[Control Bootcamp & MIT 6.302](courses/control-robotics/brunton-control-6302.md)（打通经典频域环路整形与现代状态空间 LQR/Kalman）→ **[MIT 6.832 欠驱动机器人 (Russ Tedrake)](courses/control-robotics/mit-6832.md)**（在开源 Drake 引擎里实现倒立摆摆起、李雅普诺夫稳定域验证与轨迹优化）→ **[ETHZ 自主移动机器人 & ROS 2](courses/control-robotics/ethz-amr-ros2.md)**（里程计、EKF/粒子滤波 SLAM 与运动规划）。

### Track D：嵌入式系统、信息物理系统与电力电子 (Embedded / CPS / Power Electronics)

适合想亲手造出物理世界可靠运转的飞控、电机驱动、电源变换器与物联网终端的工程师：

1. **彻底剥离黑盒库函数的裸机功底**：强烈建议先刷 **[Stanford CS 107E](courses/embedded/stanford-cs107e.md)**——不靠任何操作系统、不调任何臃肿的官方 HAL 库，直接翻芯片手册写链接脚本、配寄存器、写中断驱动与图形终端；再配合 **[UT Austin EE 319K](courses/embedded/utaustin-ee319k.md)** 掌握 ARM Cortex-M 上的 ADC/DAC 采样、定时器中断与实时多任务调度。
2. **硬实时与形式化系统视角**：进修 **[UCB EECS 149 信息物理系统](courses/embedded/ucb-eecs149.md)**，理解连续物理动力学与离散软件状态机耦合时的延迟抖动、优先级反转（Priority Inversion）与时序逻辑形式化验证。
3. **能量转换与硬件制板闭环**：配合 **[KiCad PCB 与桌面硬件指南](tools/pcb-bench-embedded.md)** 掌握四层板原理图、功率回路布局与信号完整性；深入 **[CU Boulder ECEN 5797 电力电子学 (Robert Erickson)](courses/em-rf-power/cuboulder-power-electronics.md)**，在 `LTspice` 里完成 Buck / Boost / Flyback 开关电源的伏秒平衡推导、状态空间平均小信号建模与闭环补偿器设计。
