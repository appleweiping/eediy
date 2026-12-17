# EE 学习规划与全景路线图

电子与计算机工程的课程先修链条比软件学科更长：微积分与线性代数决定你能不能看懂麦克斯韦方程和状态空间控制；器件物理和集总电路决定你能不能理解晶体管寄生电容；而晶体管开关延迟与互连 RC 又直接决定了数字芯片的静态时序收敛与处理器主频上限。

下面这张全景拓扑图把全书 **17 个专业章节** 浓缩为「数理底盘 $\to$ 核心基础分流 $\to$ 四大专精纵深主线」，帮你一眼看清每一步的前置依赖：

```mermaid
flowchart TD
    subgraph S0["第一层：数理与工程工具底盘"]
        TOOLS["必学工具与开源芯片栈<br/>WSL2 / SPICE / Verilator / KiCad"]
        MATH["数学基石<br/>MIT 18.06 线代 · 18.02 场论 · 18.03 微分方程"]
        PROB["概率与优化<br/>MIT 6.041 概率 · Stanford EE 364A 凸优化"]
        PHYS["电磁与物理基础<br/>MIT 8.02 电磁学"]
    end

    subgraph S1["第二层：EE / ECE 三大公共支柱"]
        CIR["电路与模拟电子入门<br/>MIT 6.002 · UCB EECS 16A/B · MIT 6.101"]
        DIG["数字逻辑与计算机体系结构<br/>ETHZ DDCA · HDLBits · UCB CS 61C"]
        SIG["信号与系统 & 傅里叶分析<br/>MIT RES.6-007 / UCB EE 120 · Stanford EE 261"]
    end

    subgraph T1["主线一：器件、模拟/射频芯片与高速硬件"]
        SEMI["半导体物理、光电与 MEMS<br/>Purdue ECE 606 · UCB EE 130 · UBC 硅光"]
        ANA["模拟集成电路核心<br/>Razavi · Hajimiri · Stanford EE 214B gm/Id"]
        MSIC["混合信号芯片进阶<br/>EE 315 ADC · Delta-Sigma · PLL · SerDes · PMIC"]
        EMRF["电磁场、微波射频与天线<br/>MIT 6.013 · Pozar 微波 · Razavi RFIC · openEMS"]
        PCB["高速 PCB、信号完整性与 EMC<br/>Phil's Lab · Bogatin SI/PI · Ott EMC · 精密 AFE"]
    end

    subgraph T2["主线二：敏捷造芯、FPGA、EDA 与软硬协同"]
        VLSI["现代敏捷造芯、FPGA 与开源流片<br/>一生一芯 YSYX · Chisel/Chipyard · TinyTapeout"]
        EDA["EDA 算法、形式化验证与硬件安全<br/>Rutenbar CAD · UCSD STA · ZipCPU Formal · 模拟综合"]
        HWSW["软硬协同、并行与 AI 芯片加速<br/>CS:APP · MIT 6.1810 xv6 · CS 149 · TinyML · Gemmini"]
    end

    subgraph T3["主线三：信号推断、无线通信与网络"]
        DSP["数字信号处理、统计推断与雷达成像<br/>EE 123 DSP · MIT 6.011 维纳/卡尔曼 · FMCW 雷达"]
        COMM["现代通信、SDR 与无线 Massive MIMO<br/>MIT 6.02 · MacKay 信息论 · PySDR · Tse OFDM · MIMO"]
    end

    subgraph T4["主线四：嵌入式、反馈/最优控制、机器人与电力能源"]
        EMB["嵌入式系统、RTOS 与 Linux 驱动<br/>CS 107E · FreeRTOS/Zephyr · EECS 149 · Bootlin"]
        CTRL["控制理论、最优控制与轨迹规划<br/>MIT 6.302 · Brunton 状态空间 · CMU 16-745 MPC · 欠驱动"]
        ROBO["机器人运动学、SLAM 感知与电机 FOC<br/>Modern Robotics · ROS 2 · Stachniss SLAM · 电机 FOC"]
        PWR["电力电子、宽禁带变换器与电力系统<br/>CU Boulder 5797/5807/5817 · 电机学 · 并网逆变 · 电网潮流"]
    end

    TOOLS --> CIR & DIG & SIG
    MATH --> CIR & SIG & CTRL
    PHYS --> CIR & SEMI & EMRF
    PROB --> DSP & COMM & EDA

    CIR --> SEMI & ANA & PCB & PWR & EMB
    SEMI --> ANA & EMRF
    ANA --> MSIC & EMRF
    CIR & EMRF --> PCB

    DIG --> VLSI & EDA & HWSW & EMB
    VLSI --> EDA & HWSW
    ANA & PROB --> EDA

    SIG --> DSP & COMM & CTRL
    DSP --> COMM & ROBO
    EMB & CTRL --> ROBO & PWR
```

---

## 四大专精主线深度拆解

### 主线一：模拟 / 混合信号 / 射频芯片与高速板级硬件（物理层硬功夫）

这条线和真实物理世界的噪声、非线性、寄生效应正面交锋，经验壁垒极高，越往后越吃香。

1. **打底期**：在学完 [MIT 6.002](courses/circuits/mit-6002.md) 与 [MIT 8.02](courses/math-physics/mit-802.md) 后，先通过 [MIT 6.101](courses/circuits/mit-6101.md) 和 [TI Precision Labs 精密运放实战](courses/circuits/ti-precision-labs-opamps.md) 把分立运放的失调、容性负载自激与电源退耦调顺；同时用 [UCB EE 130 现代集成电路器件](courses/semiconductor-photonics/ucb-ee130-devices.md) 搞懂短沟道效应与 MOS 电容特性。
2. **模拟 IC 核心突破**：先看 [UCLA Razavi 微电子 I/II](courses/analog-ic/ucla-razavi-electronics.md) 建立电流镜、共源共栅、差分对与反馈稳定性的拓扑直觉；紧接着用 [Caltech Hajimiri](courses/analog-ic/caltech-hajimiri-analog.md) 的零值时间常数法（ZVTC）升级多极点电路手算眼力；最后必须进入 [Stanford EE 214B](courses/analog-ic/stanford-ee214b.md)，结合 [开源模拟 IC 全流程 (`SKY130` + `xschem`)](tools/analog-spice-sky130.md) 掌握工业界真正使用的 **$g_m/I_D$ 查表正向设计法**。
3. **混合信号、射频与高速板级分化**：
   - 往**数据转换器与高速接口芯片**走：[Stanford EE 315 (ADC/DAC)](courses/mixed-signal-ic/stanford-ee315-adc.md) $\to$ [Delta-Sigma 转换器](courses/mixed-signal-ic/delsig-oversampling-adc.md) / [锁相环 PLL](courses/mixed-signal-ic/razavi-alon-pll.md) $\to$ [TAMU ECEN 720 高速 SerDes](courses/mixed-signal-ic/tamu-palermo-serdes.md) 或 [电源管理芯片 PMIC](courses/mixed-signal-ic/tamu-pmic-ldo-dcdc.md)。
   - 往**射频微波与天线**走：[MIT 6.013 电磁场应用](courses/em-rf-antennas/mit-6013.md) $\to$ [Pozar 微波工程与 `scikit-rf`](courses/em-rf-antennas/pozar-microwave-skrf.md) $\to$ [UCLA Razavi 射频微电子 (RFIC)](courses/em-rf-antennas/ucla-razavi-rfic.md) / [`openEMS` 天线与相控阵仿真](courses/em-rf-antennas/antenna-openems.md)。
   - 往**单板硬件架构师**走：[Phil's Lab 四层板实战](courses/pcb-highspeed-hw/philslab-kicad-stm32.md) $\to$ [Bogatin 信号与电源完整性 (SI/PI)](courses/pcb-highspeed-hw/bogatin-feranec-sipi.md) $\to$ [Ott 硬件 EMC 与接地防护](courses/pcb-highspeed-hw/emc-grounding-esd.md) $\to$ [ADI 精密微弱信号前端 AFE](courses/pcb-highspeed-hw/precision-afe-daq.md)。

---

### 主线二：计算机体系结构、敏捷造芯、EDA 验证与 AI 算力芯片（数字硅片全栈）

这是计算机工程（CE）与微电子交叉最紧密的方向，也是开源软件与开源芯片工具链最成熟的主战场。

1. **RTL 与微架构底盘**：新手从 [Nand2Tetris](courses/digital-arch/nand2tetris.md) 或 [ETHZ DDCA](courses/digital-arch/ethz-ddca.md) 入门，同时把 [HDLBits](courses/digital-arch/hdlbits.md) 刷熟纠正“拿软件 C 循环思维写硬件电路”的坏习惯；接着用 [UCB CS 61C](courses/digital-arch/ucb-cs61c.md) 和 [Cornell ECE 4750](courses/digital-arch/cornell-ece4750.md) 掌握五级流水线冒险转发、多级 Cache 与多核片上互连验证。
2. **全栈造芯、FPGA 与真实 GDSII 流片**：
   - 想亲手写出能启动操作系统的复杂 RISC-V SoC：直奔 [一生一芯 (YSYX) & 南大 NVBoard](courses/vlsi-fpga/ysyx-oscpu.md)，或体验 [UCB Chisel & Chipyard 敏捷硬件生成](courses/vlsi-fpga/ucb-chisel-chipyard.md)。
   - 想锤炼 FPGA 外设时序与硬件加速：[learn-fpga (FemtoRV)](courses/vlsi-fpga/brunolevy-learn-fpga.md) $\to$ [MIT 6.111 / 6.205](courses/vlsi-fpga/mit-6111.md) $\to$ [Cornell ECE 5760](courses/vlsi-fpga/cornell-ece5760.md)。
   - 想打通数字后端物理实现并拿回真芯片：[TinyTapeout & LibreLane 开源 RTL-to-GDSII](courses/vlsi-fpga/tinytapeout-openlane.md)。
3. **EDA 算法、形式化验证与软硬协同加速（高阶护城河）**：
   - **EDA 与零漏检验证**：[Rutenbar VLSI CAD（逻辑综合与布局布线算法）](courses/eda-verification/rutenbar-vlsi-cad.md) + [UCSD CSE 241A 静态时序分析 STA](courses/eda-verification/ucsd-sta-physical-design.md) + [ZipCPU SystemVerilog 形式化验证](courses/eda-verification/zipcpu-formal-verification.md) +（模拟交叉）[模拟电路自动化综合](courses/eda-verification/analog-eda-sizing-automation.md)。
   - **系统内核与 AI 加速器**：[MIT 6.1810 (`xv6-riscv`)](courses/hw-sw-codesign/mit-61810-xv6.md) + [ETHZ Mutlu 高级体系结构与 DRAM 内存仿真](courses/digital-arch/ethz-ca-mutlu.md) + [Stanford CS 149 并行与 GPU 架构](courses/hw-sw-codesign/stanford-cs149-parallel.md) + [MIT 6.5940 TinyML](courses/hw-sw-codesign/mit-65940-tinyml.md) + [Gemmini 脉动阵列与 MLC 编译](courses/hw-sw-codesign/ai-accelerator-gemmini-mlc.md)。

---

### 主线三：统计信号处理、软件无线电（SDR）、雷达成像与现代无线通信

如果只看课本公式，信号与通信很容易沦为枯燥的积分变换；一旦接上 Python、`PySDR` 和真实 IQ 采样数据，你会发现它是数学美感与工程实用结合得最紧密的学科之一。

1. **频域与离散信号底盘**：[MIT RES.6-007 & UCB EE 120](courses/signals-dsp/mit-res6007.md) $\to$ [Stanford EE 261 傅里叶变换](courses/signals-dsp/stanford-ee261.md) $\to$ [MIT RES.6-008 & UCB EE 123 数字信号处理](courses/signals-dsp/mit-res6008-ee123.md)。
2. **随机推断与雷达/成像纵深**：通过 [MIT 6.041 概率](courses/math-physics/mit-6041.md) 与 [MIT 6.011 统计信号处理](courses/signals-dsp/mit-6011-stat-dsp.md) 掌握功率谱密度、维纳滤波与卡尔曼估计；随后向 [FMCW 毫米波雷达与阵列波束测向](courses/signals-dsp/fmcw-radar-array-dsp.md) 或 [医学 MRI $k$ 空间与压缩感知重建](courses/signals-dsp/medical-imaging-mri-dsp.md) 延伸。
3. **现代数字通信与 5G/6G 无线物理层**：[MIT 6.02 & 6.450 数字通信](courses/communications-wireless/mit-602-6450.md) + [MacKay 信息论与 LDPC 编码](courses/communications-wireless/mackay-itila.md) 建立香农容量标尺；用 [`PySDR` 软件定义无线电实战](courses/communications-wireless/pysdr-lichtman.md) 亲手写出载波 Costas 环与符号定时同步；最后攻克 [Tse 无线衰落信道与 OFDM](courses/communications-wireless/tse-wireless-ofdm.md)、[Björnson Massive MIMO 多天线通信](courses/communications-wireless/bjornson-massive-mimo.md) 及 [Stanford CS 144 网络协议栈](courses/communications-wireless/stanford-cs144-networking.md)。

---

### 主线四：嵌入式实时系统、现代/最优控制、机器人感知与电力能源

这条线让代码真正驱动物理世界的电机、无人机、移动机器人与电能变换网络。

1. **嵌入式固件、RTOS 与 Linux 驱动底座**：从 [Stanford CS 107E 裸机](courses/embedded/stanford-cs107e.md) 或 [UT Austin ECE 319K](courses/embedded/utaustin-ee319k.md) 起步 $\to$ [Miro Samek 事件驱动状态机固件](courses/embedded/quantumleaps-modern-embedded.md) $\to$ [FreeRTOS & Zephyr 实时内核](courses/embedded/freertos-zephyr-rtos.md) $\to$ [UCB EECS 149 信息物理系统](courses/embedded/ucb-eecs149.md) 与 [Bootlin 嵌入式 Linux 内核驱动](courses/embedded/bootlin-embedded-linux.md)。
2. **从频域 PID 到现代轨迹优化 MPC 与具身机器人**：
   - 控制理论进阶链：[Brian Douglas & MIT 6.302 频域控制](courses/control-systems/douglas-mit-6302.md) $\to$ [Steve Brunton 状态空间与 LQR/LQG](courses/control-systems/brunton-control-bootcamp.md) / [Stanford EE 263](courses/control-systems/stanford-ee263-lds.md) $\to$ [CMU 16-745 最优控制与 MPC](courses/control-systems/cmu-16745-optimal-control.md) + [MIT 6.832 欠驱动机器人 (`Drake`)](courses/control-systems/mit-6832-underactuated.md) + [MIT 2.152 非线性与滑模控制](courses/control-systems/mit-2152-nonlinear-control.md)。
   - 机器人全栈闭环：[Modern Robotics 旋量运动学](courses/robotics-perception/lynch-modern-robotics.md) + [ETHZ 移动机器人与 ROS 2](courses/robotics-perception/ethz-amr-ros2.md) + [Stachniss 图优化 SLAM](courses/robotics-perception/stachniss-slam.md) + [UPenn 四旋翼几何飞控](courses/robotics-perception/upenn-quadrotor-autonomy.md) + **连接控制算法与物理转矩的最后一公里** [PMSM/BLDC 电机 FOC 矢量控制](courses/robotics-perception/foc-motor-control.md)。
3. **现代电力电子、宽禁带（SiC/GaN）与智能电网**：
   - 以 [CU Boulder ECEN 5797 开关电源基础](courses/power-energy/cuboulder-ecen5797.md) 为起点（需要电路暂态与经典频域相位裕度先修），进阶至 [ECEN 5807 谐振软开关 LLC 与 SiC/GaN 驱动](courses/power-energy/cuboulder-resonant-wbg.md) 和 [ECEN 5817 数字电源离散控制](courses/power-energy/digital-power-control.md)；向电机与宏观电网延伸则配合 [MIT 6.685 电机学](courses/power-energy/mit-6685-electric-machines.md)、[新能源并网逆变器锁相与阻尼](courses/power-energy/grid-inverter-pll.md) 及 [`pandapower` 现代电力系统潮流与最优潮流](courses/power-energy/power-systems-pandapower.md)。
