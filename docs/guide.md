# 如何使用本书

电子与计算机工程（EE / ECE）与纯计算机科学有一个本质区别：**它的物理跨度极大**。往微观走是量子隧穿、能带物理与 130 nm 晶体管版图；往架构走是乱序流水线、缓存一致性与编译器；往场与波走是麦克斯韦方程、毫米波天线与多天线信道；往能量与运动走是千瓦级碳化硅逆变器与四旋翼飞行控制。

全书收录了 **17 个章节、95 门公开课与 14 篇工具指南**——**请绝对不要试图按目录顺序从第一页刷到最后一页**。哪怕在 MIT 或 UC Berkeley 本部，也没有任何一个本科生会把所有分支的课全上完。高效自学的核心是：**打牢最小公共底盘，然后根据你的阶段和目标，挑一条主线直接扎到底。**

> 页面中的所有勾选框均支持浏览器本地自动记忆进度（`localStorage`），你可以把自己的目标路线当成长期打卡清单。

---

## 一、最小公共底盘（所有方向的共同起点）

无论你将来画模拟芯片、写 RISC-V 处理器、调嵌入式电机还是做雷达信号处理，下面这 **5 门底盘课 + 3 篇基础工具** 都是绕不开的共同语言，建议在进入任何专精分支前优先攻克（约需 1.5–2 个学期业余时间）：

- [ ] **工具先行（1 个周末）**：通读 [WSL2、容器与 Git/Makefile 工作流](tools/env-git-makefile.md) 与 [SPICE 仿真进阶](tools/spice-simulation.md)，在本机装好 Python 科学计算栈、`LTspice`/`ngspice` 与 `Verilator`。
- [ ] **线性代数与最小二乘直觉**：[MIT 18.06 · 线性代数](courses/math-physics/mit-1806.md)（或结合 [UCB EECS 16A/B](courses/circuits/ucb-ee16ab.md) 边做传感成像实验边补矩阵投影与特征值）。
- [ ] **微分方程与极零点物理图像**：[MIT 18.03 · 常微分方程](courses/math-physics/mit-1803.md)（彻底搞懂一阶时间常数 $\tau$、二阶阻尼比 $\zeta$、品质因数 $Q$ 与拉普拉斯域极点位置的关系）。
- [ ] **电路理论与第一次看波形**：[MIT 6.002 · 电路与电子学导论](courses/circuits/mit-6002.md)（建立集总电路抽象、戴维南等效、MOS 开关反相器与小信号线性化思维）。
- [ ] **频域与线性时不变系统**：[MIT RES.6-007 & UCB EE 120 · 信号与系统](courses/signals-dsp/mit-res6007.md)（把卷积、傅里叶谱、采样混叠与滤波器频率响应刻进直觉）。
- [ ] **从门电路到处理器指令集**：[ETHZ DDCA · 数字设计与计算机体系结构](courses/digital-arch/ethz-ddca.md) 或 [UCB CS 61C](courses/digital-arch/ucb-cs61c.md)（亲手打通布尔逻辑、Verilog 状态机与五级流水线 RISC-V CPU）。

---

## 二、四类人群的定制选课处方

### 处方 A：大一 / 大二电子、微电子、自动化或通信科班生（系统重塑内功）

国内不少高校低年级把《高等数学》《电路》《模电》《数电》《信号》拆成互不相干的做题课，到了大三进实验室仍然不会画四层板、不会看时序报告、也不会调运放稳定性。建议按学期用书中的标杆课做“平行替代实验”：

| 阶段 | 建议主攻课程组合 | 阶段标志性交付物（做完才算过关） |
| :--- | :--- | :--- |
| **大一下 / 大二上** | [MIT 6.002](courses/circuits/mit-6002.md) + [UCB EECS 16A/B](courses/circuits/ucb-ee16ab.md) + [HDLBits](courses/digital-arch/hdlbits.md) | 独立用 Python + SPICE 复现声源定位/触摸屏测量模型，刷通 HDLBits 全部状态机练习 |
| **大二下** | [UCLA Razavi 微电子](courses/analog-ic/ucla-razavi-electronics.md) + [UCB CS 61C](courses/digital-arch/ucb-cs61c.md) + [MIT RES.6-007 / EE 120](courses/signals-dsp/mit-res6007.md) | 在 `Logisim` 与 Verilog 中各搭出一颗 RV32I 流水线核，并用 `ngspice` 调通带负载单级与两级运放 |
| **大二暑期（分流点）** | 从 [路线图](roadmap.md) 四大专精主线中选定 **1 条**，同时按 [KiCad 四层板指南](tools/pcb-bench-embedded.md) 或 [SKY130 模拟流](tools/analog-spice-sky130.md) 做一个完整闭环小项目 | 拿回一块自己画并焊接调通的 STM32/传感器四层板，或完成一个通过 DRC/LVS 的开源 PDK 模块 |

### 处方 B：CS / 物理 / 机械背景跨专业转芯片架构、嵌入式或机器人硬件

你的优势是编程或数理功底好，短板是缺乏底层时序硬件思维与物理非理想约束直觉。千万不要一上来啃厚重的器件物理，推荐走**自顶向下、以软带硬**的切入路线：

- **转数字芯片 / 体系结构 / AI 硬件加速**：
  1. [CMU 15-213 (CS:APP)](courses/hw-sw-codesign/cmu-15213-csapp.md) $\to$ [UCB CS 61C](courses/digital-arch/ucb-cs61c.md) $\to$ [HDLBits](courses/digital-arch/hdlbits.md)
  2. [Cornell ECE 4750](courses/digital-arch/cornell-ece4750.md) 或 [一生一芯 (YSYX)](courses/vlsi-fpga/ysyx-oscpu.md)（用你擅长的 C++/Python 写差分测试参考模型去验证 RTL！）
  3. 进阶分化：走敏捷造芯看 [UCB Chisel & Chipyard](courses/vlsi-fpga/ucb-chisel-chipyard.md)；走 AI 算力芯片看 [Stanford CS 149](courses/hw-sw-codesign/stanford-cs149-parallel.md) + [MIT 6.5940 TinyML](courses/hw-sw-codesign/mit-65940-tinyml.md) + [Gemmini 脉动阵列](courses/hw-sw-codesign/ai-accelerator-gemmini-mlc.md)。
- **转嵌入式系统 / 机器人控制**：
  1. [Stanford CS 107E 裸机树莓派](courses/embedded/stanford-cs107e.md) $\to$ [FreeRTOS & Zephyr 内核实战](courses/embedded/freertos-zephyr-rtos.md) $\to$ [Bootlin Embedded Linux 驱动](courses/embedded/bootlin-embedded-linux.md)
  2. 控制与感知线：[Steve Brunton 状态空间控制](courses/control-systems/brunton-control-bootcamp.md) $\to$ [PMSM 电机 FOC 矢量控制](courses/robotics-perception/foc-motor-control.md) $\to$ [CMU 16-745 最优控制与 MPC](courses/control-systems/cmu-16745-optimal-control.md) / [Stachniss SLAM](courses/robotics-perception/stachniss-slam.md)。

### 处方 C：剩余 4–6 个月备战秋招 / 实习（导向明确的作品集突击）

工业界硬件与芯片岗面试极看重**你亲手做过什么闭环设计、遇到过什么真实时序/噪声/不收敛/炸管问题、怎么定位解决的**。时间紧迫时，按目标岗位抓最硬的 3 门课 + 1 个开源工具作品：

| 目标岗位方向 | 4–6 个月高性价比突击包 | 简历硬核作品集建议 |
| :--- | :--- | :--- |
| **数字 IC 前端 / 验证工程师** | [HDLBits](courses/digital-arch/hdlbits.md) + [Cornell ECE 4750](courses/digital-arch/cornell-ece4750.md) + [ZipCPU 形式化验证](courses/eda-verification/zipcpu-formal-verification.md) + [UCSD STA 时序收敛](courses/eda-verification/ucsd-sta-physical-design.md) | 带 AXI4 总线与写回 Cache 的 RISC-V 核，配齐 `Cocotb` 随机测试与 `SymbiYosys` 形式化无死锁证明，跑通 `OpenROAD` GDSII 时序签核 |
| **模拟 / 混合信号 IC 设计工程师** | [Caltech Hajimiri](courses/analog-ic/caltech-hajimiri-analog.md) + [Stanford EE 214B (`gm/Id`)](courses/analog-ic/stanford-ee214b.md) +（二选一）[EE 315 ADC](courses/mixed-signal-ic/stanford-ee315-adc.md) 或 [PMIC LDO/Bandgap](courses/mixed-signal-ic/tamu-pmic-ldo-dcdc.md) | 基于 `SKY130` 开源工艺的折叠共源共栅运放 + 带隙基准或 10-bit SAR ADC，附 45-corner PVT、蒙特卡洛失配与版图后仿报告 |
| **嵌入式固件 / BSP 驱动工程师** | [Miro Samek 现代固件状态机](courses/embedded/quantumleaps-modern-embedded.md) + [FreeRTOS/Zephyr](courses/embedded/freertos-zephyr-rtos.md) + [MIT 6.1810 (`xv6`)](courses/hw-sw-codesign/mit-61810-xv6.md) + [Bootlin Linux 驱动](courses/embedded/bootlin-embedded-linux.md) | 在 Linux 内核下编写带 DMA 与设备树绑定的 SPI/I2C 传感器驱动，或在 Cortex-M RTOS 上实现零拷贝通信与低延迟电机 FOC 闭环 |
| **板级硬件 / 开关电源工程师** | [TI Precision Labs 运放](courses/circuits/ti-precision-labs-opamps.md) + [CU Boulder ECEN 5797 电力电子](courses/power-energy/cuboulder-ecen5797.md) + [Phil's Lab 四层板](courses/pcb-highspeed-hw/philslab-kicad-stm32.md) + [Bogatin SI/PI](courses/pcb-highspeed-hw/bogatin-feranec-sipi.md) | 一块四层混合信号采集板或低压同步 Buck 实验板，附完整 `LTspice` 环路相位裕度仿真、BOM 选型热阻核算与实测纹波波形对比 |

### 处方 D：本科生进组做科研（EDA / 芯片架构 / 信号通信 / 机器人控制）

科研最忌讳“把所有基础课刷到完美才敢读论文”，也忌讳“一点物理与数学底子都没有就直接改深度学习脚本刷榜”。推荐节奏是：

1. 先用 **6–8 周**打穿目标领域的 **1 门核心基础课 + 1 门进阶方法课**（例如做 Analog/Digital EDA 先过完 [Stanford EE 214B](courses/analog-ic/stanford-ee214b.md) 或 [UCSD STA](courses/eda-verification/ucsd-sta-physical-design.md) + [Rutenbar VLSI CAD](courses/eda-verification/rutenbar-vlsi-cad.md) + [Stanford EE 364A 凸优化](courses/math-physics/stanford-ee364a.md)）。
2. 立刻结合 [EE 顶会顶刊检索与 LaTeX/CircuiTikZ 论文绘图](tools/research-latex-circuitikz.md)，精读该方向最近三年 `ISSCC / JSSC / DAC / ICCAD / TPEL / TGRS / RSS` 的 10–15 篇代表作，在开源基准（如 `OpenROAD`、`SKY130`、`Ramulator 2.0`、`Drake`）上复现一篇强基线。

---

## 三、避免半途而废的三个实用建议

1. **先看章节导读页再开课**：点击左侧边栏任何一个章节标题（如 [模拟集成电路核心](courses/analog-ic/index.md) 或 [数字逻辑与体系结构](courses/digital-arch/index.md)），都会打开该章节的横向选课对比表。同方向的 5–7 门课是给你**对比挑 1–2 门最对胃口的来刷**，或者卡壳时换一位老师的讲法交叉印证，绝不是让你把同质内容重复听五遍。
2. **不跑实验等于没学**：看十个小时名校视频带来的“我都听懂了”往往只是幻觉。哪怕时间再紧，也请至少完成该课最核心的 2–3 个仿真或代码 Project，并把网表、RTL、测试脚本和波形截图整理进你自己的 GitHub 仓库。
3. **纯软件基础请与 `csdiy.wiki` 联动**：本指南聚焦 EE/ECE 硬件、芯片、场波、信号、控制与软硬协同交界区；如果你需要系统补充数据结构与算法、编译器前端、数据库或分布式软件系统，直接配合 [CS自学指南 (`csdiy.wiki`)](https://csdiy.wiki/) 阅读即可，两套体系在 `CS:APP`、`CS 61C` 与 `MIT 6.1810` 处无缝咬合。
