# ETHZ DDCA：数字设计与计算机体系结构

> - **开课院校 / 授课教师**：苏黎世联邦理工学院（ETH Zürich） / Onur Mutlu & Frank K. Gürkaynak
> - **先修要求**：无需硬件先修基础；具备基础二进制运算与任意一门高级语言编程经验即可起步
> - **实验与仿真工具栈**：Verilog HDL、Vivado / Verilator + GTKWave（FPGA 板卡可选 Basys 3，纯仿真可完整通关）
> - **课程难度**：🌟🌟🌟
> - **预计学时**：90–120 小时（26 讲完整视频 + 9–10 个 Verilog 实验）

## 课程定位与核心价值

如果要在全球公开课中挑选一门把**底层晶体管开关、CMOS 组合/时序逻辑、Verilog 硬件描述语言、五级流水线处理器微架构，一直到现代分支预测、高速缓存（Cache）与 DRAM 内存子系统**无缝串联起来的入门神课，苏黎世联邦理工学院的 **Digital Design and Computer Architecture（DDCA）** 几乎没有对手。

这门课之所以在体系结构圈内备受推崇，源于两位授课教授极具互补性的工程视角：

- **Onur Mutlu** 是现代内存系统（RowHammer 漏洞发现者之一、DRAM 控制器与内存内计算领军学者）与微架构领域的顶级研究者。他从第一性原理出发，把冯·诺依曼模型、ISA 与微架构的边界（ISA vs. Microarchitecture）、乱序执行（Out-of-Order Execution，Tomasulo 算法）、SIMD/GPU 并行机制讲得极其透彻，并且每一章都直接延伸到真实芯片的瓶颈与安全攻击面。
- **Frank K. Gürkaynak**（绰号 *KGF*，ETHZ 微电子设计中心负责过数十颗真实教学/科研 ASIC 流片的资深芯片架构师）负责了大量 Verilog RTL 与数字电路工程细节章节。他讲 Verilog 时绝不把它当成“长得像 C 语言的脚本”，而是反复强调你写下的每一行 `always @(*)` 或 `always @(posedge clk)` 综合出来究竟是几选一多路器（MUX）、触发器（Flip-Flop），还是灾难性的锁存器（Inferred Latch）。

## 核心技术脉络与硬核看点

1. **从晶体管到静态时序分析（STA）直觉**：从 PMOS/NMOS 互补对称结构讲到逻辑门传播延迟（$t_{pd}$ / $t_{cd}$）、D 触发器的建立时间（Setup Time, $t_{su}$）与保持时间（Hold Time, $t_{h}$）约束，推导最高时钟频率公式 $T_{clk} \ge t_{pcq} + t_{pd} + t_{su}$，并直面异步输入引发的**亚稳态（Metastability）**与双触发器同步器原理。
2. **可综合 Verilog RTL 规范**：明确区分行为级仿真语法与可综合子集，拆解阻塞赋值（`=`）与非阻塞赋值（`<=`）在仿真事件队列中的本质差异，建立组合逻辑与时序状态严格分离的编码习惯。
3. **单周期 → 多周期 → 五级流水线（MIPS / RISC-V）**：循序渐进地暴露单周期处理器被最长访存路径拖垮时钟周期、多周期控制状态机复杂度膨胀的痛点，进而自然导出五级流水线的数据冒险（Data Hazard，通过 Forwarding 旁路与 Load-Use Stall 解决）与控制冒险（Control Hazard，从静态预测到 BTB、两比特饱和计数器与全局历史分支预测器）。
4. **现代存储层次与 DRAM 解剖**：绝大多数本科计组课讲到 SRAM Cache 映射策略就戛然而止，而 Mutlu 用极高密度的篇幅剖析了真实 DRAM Bank / Row Buffer / Sense Amplifier 的电荷共享读写物理过程、Refresh 刷新开销以及 RowHammer 位翻转物理机制。

## 实验设计与开源无板卡通关指南

官方实验原版使用 Xilinx Vivado 搭配 Digilent Basys 3（Artix-7 FPGA）开发板，涵盖七段数码管译码、ALU 设计、有限状态机（尾灯控制）、汇编编程，直至最终实现并验证一颗能跑通基准程序的微处理器。

!!! tip "自学者本地开源工具链替代方案（无需购买 FPGA 开发板与安装数十 GB 的 Vivado）"
    对于纯自学者，除涉及 Xilinx 原语与板级管脚约束（XDC）的极少数顶层封装外，**95% 的核心 RTL 实验都可以直接用 `Verilator`（或 `Icarus Verilog`）+ `GTKWave` / `Surfer` 在秒级编译速度下完成**：
    
    1. 使用 `verilator --lint-only -Wall` 对每次实验的模块做严苛静态检查，把位宽截断（`WIDTH`）、未驱动信号和隐式锁存器消灭在看波形之前；
    2. 用 C++ 或 `cocotb`（Python）编写自校验测试平台（Self-Checking Testbench），导出 `.fst` 或 `.vcd` 波形在 `GTKWave` 中逐拍核对流水线寄存器与旁路多路器的跳变时序；
    3. 只有在全部仿真断言 100% 通过后，若手头有国产高性价比或主流 Artix-7 开发板，再接入综合器生成比特流上板，避免陷入“改一行代码等五分钟综合看 LED 猜 Bug”的低效泥潭。

## 常见踩坑与配套教材建议

- **教材黄金搭档**：前半部分（数字逻辑至流水线微架构）紧扣 Sarah L. Harris 与 David Money Harris 所著的经典教材 *Digital Design and Computer Architecture*（推荐直接阅读 **RISC-V Edition**，与早期 MIPS 讲义对照毫无障碍，反而能一眼看清 RISC-V 去掉分支延迟槽与扁平化立即数编码的精妙之处）；涉及汇编与机器模型过渡时可辅以 Yale Patt 的 *Introduction to Computing Systems (ICS)*。
- **高频新手陷阱**：在编写流水线控制单元或 FSM 时，若 `case` 语句漏写 `default` 分支，或者在部分 `if` 分支中漏对所有输出信号赋值，综合器会自动推断出电平敏感锁存器（Latch），导致毛刺穿透和静态时序分析环路报错。养成在 `always @(*)` 顶部先给所有组合输出赋默认值的铁律。
- **进度节奏控制**：Mutlu 的课堂拓展极广，常会在一节课末尾串联他团队近年的 ISCA / MICRO 前沿论文。第一遍自学时请抓住核心主干概念与实验落地，前沿论文留作二刷或科研选题索引即可，切忌在第一遍就陷入几十篇延伸阅读而中断实验主线。

## 公开资源与参考仓库

- **ETHZ SAFARI 官方课程主页（含历年全部高清讲义 PDF、实验指导书与阅读清单）**：<https://safari.ethz.ch/ddca/>
- **Onur Mutlu 官方讲座视频频道（完整高清课堂录像）**：<https://www.youtube.com/@OnurMutluLectures>
- **课程笔记与实验参考实现仓库**：<https://github.com/appleweiping/ethz-ddca>
- **轻量开源仿真与波形工具**：Verilator (<https://www.veripool.org/verilator/>) · GTKWave (<https://gtkwave.sourceforge.net/>)
