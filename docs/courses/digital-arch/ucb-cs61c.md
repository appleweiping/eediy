# UCB CS 61C：计算机体系结构核心思想（Great Ideas in Computer Architecture）

> - **开课院校 / 授课教师**：加州大学伯克利分校（UC Berkeley） / Dan Garcia, Bora Nikolić & Krste Asanović
> - **先修要求**：基础编程与数据结构知识；无需前置 C 语言或数字电路经验（课程从 C 内存布局讲起）
> - **实验与仿真工具栈**：C (GCC / Valgrind / CGDB)、Venus RISC-V 在线/本地指令集仿真器、Logisim-evolution、x86 AVX SIMD & OpenMP
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：100–130 小时（完整讲座 + 10 个 Lab + 4 个重磅工程 Project）

## 课程定位与核心价值

作为 **RISC-V 指令集架构的诞生地**，UC Berkeley 的 **CS 61C**（授课阵容中常年包括 RISC-V 架构之父 Krste Asanović 与数字集成电路权威 Bora Nikolić）是全球系统软件与硬件微架构交叉地带最具统治力的基石课程。

如果说很多国内高校的《计算机组成原理》把知识割裂成“背诵补码与 IEEE 754 浮点公式”加“对着课本静态框图画数据通路”，CS 61C 则用四个极其硬核的大型工程项目（Projects），逼着你把**高级 C 代码 → 编译器与链接器重定位（CALL: Compiler, Assembler, Linker, Loader） → RISC-V 机器码 → 流水线数据通路与冒险旁路门电路 → Cache 局部性分块与多核 SIMD 硬件加速**全部亲手打穿一遍。

## 核心知识体系：六大体系结构思想

1. **底层内存视角下的 C 语言与数值表示**：彻底剥离高级语言的语法糖，直面指针算术、栈帧与堆内存布局（使用 `Valgrind` 严查每一字节的内存泄漏与越界访问），以及 IEEE 754 浮点数非规格化数、舍入误差与大端/小端字节序。
2. **RISC-V ISA 与函数调用约定（Calling Convention）**：在伯克利自研的 `Venus` 仿真器上手写复杂的递归与矩阵运算汇编，深刻体会调用者保存寄存器（Caller-Saved：`t0-t6`, `a0-a7`）与被调用者保存寄存器（Callee-Saved：`s0-s11`, `sp`）的契约边界——但凡漏保护一个 `ra` 或 `s0`，嵌套调用立刻崩溃。
3. **从组合逻辑到流水线 RISC-V CPU**：掌握状态机与单周期数据通路后，将 CPU 切分为两级乃至经典五级流水线，直面跳转冲刷（Branch Flush）与寄存器写回转发（Forwarding）。
4. **存储层次与硬件感知性能优化（Cache Blocking & Parallelism）**：深入直接映射、组相联 Cache 的 Tag / Index / Offset 拆解，理解为什么同样时间复杂度 $O(N^3)$ 的矩阵乘法，仅通过改变循环顺序、实施**缓存分块（Cache Tiling / Blocking）**并叠加 **SIMD 向量内在函数（Intrinsics）+ OpenMP 多线程并行**，就能在真实 CPU 上榨出数十倍的吞吐率飞跃。

## 四大镇课之宝（Projects 拆解）

- **Project 1 (`snek` / C 语言内存实战)**：纯 C 实现动态结构体与字符串/二维游戏逻辑，在 `Valgrind --leak-check=full` 零报错强制约束下练就扎实的指针与堆内存管理基本功。
- **Project 2 (`CS61Classify` — 纯 RISC-V 汇编手写神经网络推理)**：直接用 RISC-V 汇编实现 ReLU、Argmax、矩阵乘法 `matmul` 以及二进制权重文件读取，并用特制的调用约定检查器（Calling Convention Checker）故意破坏临时寄存器来测试你的栈帧保护是否滴水不漏。
- **Project 3 (`CS61CPU` — 用 Logisim 造一颗流水线 RISC-V 处理器)**：全课高潮！在 `Logisim-evolution` 中从 ALU、寄存器堆（RegFile）、立即数生成器（ImmGen）一路搭出能完整执行 `RV32I` 指令集的流水线 CPU，亲手连出控制译码 ROM/PLA 与分支冲刷插入 `nop`（气泡）的硬件通路。
- **Project 4 (`NumC` — 高性能 C 数值计算加速库)**：实现一个类似 NumPy 的 Python C 扩展矩阵库，综合运用循环展开（Loop Unrolling）、L1/L2 Cache 分块、AVX2 256-bit SIMD 指令与 OpenMP 多核并行优化矩阵乘法与幂运算。

## 常见踩坑与高效自学路线

!!! warning "Logisim 图形化连线与真实 HDL 的衔接建议"
    CS 61C 的 `CS61CPU` 采用 `Logisim-evolution` 图形化原理图搭建处理器。它的巨大优势是**数据流与控制线一目了然，红色高阻/冲突线与亮绿色高电平极其直观**，非常适合第一次建立流水线空间直觉；但缺点是当总线增多时，使用隧道标签（Tunnel）容易掩盖拼写错误与位宽错位，且图形原理图无法直接用于工业级 FPGA/ASIC 综合。
    
    **建议做法**：在 `CS61CPU` 中用隧道规范命名每一级流水线信号（例如 `IF_PC`、`ID_inst`、`EX_alu_out`），通关后强烈建议再用 Verilog（参考 **Cornell ECE 4750** 或 **ETHZ DDCA**）把同一颗 RV32I 五级流水线重写一遍，完成从“看得见的数据通路”到“工业级 RTL 代码”的蜕变。

- **配套教材**：David Patterson & John Hennessy 经典教材 *Computer Organization and Design: The Hardware/Software Interface (RISC-V Edition)*（俗称“黑书/算盘书”），配合 Brian Kernighan & Dennis Ritchie 的 *The C Programming Language (K&R)* 前六章。

## 公开资源与参考仓库

- **UCB CS 61C 官方课程门户（含最新学期讲义、实验文档与参考卡）**：<https://cs61c.org/>
- **Venus RISC-V Web 端交互汇编仿真器与单步调试器**：<https://venus.cs61c.org/>
- **Logisim-evolution 开源数字逻辑原理图仿真器**：<https://github.com/logisim-evolution/logisim-evolution>
- **课程实验与四大项目参考仓库**：<https://github.com/appleweiping/cs61c>
