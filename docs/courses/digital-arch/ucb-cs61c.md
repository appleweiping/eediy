# UCB CS 61C：计算机体系结构核心思想（Great Ideas in Computer Architecture）

> - **开课院校 / 授课教师**：加州大学伯克利分校（UC Berkeley） / Dan Garcia, Bora Nikolić & Krste Asanović
> - **先修要求**：基础编程与数据结构知识；无需前置 C 语言或数字电路经验（课程从底层内存视角重讲 C 语言）
> - **实验与仿真工具栈**：C (`GCC` / `Valgrind` / `CGDB`)、`Venus` RISC-V 指令集仿真器、`Logisim-evolution`、x86 AVX2 SIMD Intrinsics & OpenMP
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：100–130 小时（完整讲座 + 10 个循序渐进的 Lab + 4 个高强度工程 Project）

## 课程定位与核心价值

作为 **RISC-V 开源指令集架构的发源地**，UC Berkeley 的 **CS 61C**（历年主讲阵容常年由 RISC-V 首席架构师 Krste Asanović、数字超大规模集成电路权威 Bora Nikolić 与资深计算机教育家 Dan Garcia 领衔）是全球系统软件与硬件微架构交叉领域的代表性基石课程。

如果说很多传统《计算机组成原理》课程把知识拆散成“背诵补码与 IEEE 754 浮点位域公式”加“对着静态课本框图画连线”，CS 61C 则用四个环环相扣的重型工程项目（Projects），迫使学习者把**底层 C 指针与堆内存 → 编译、汇编、链接重定位与加载（CALL: Compiler, Assembler, Linker, Loader） → 手写 RISC-V 机器汇编 → 流水线 CPU 数据通路与控制冒险电路 → 多级 Cache 分块与 SIMD/多核并行加速**作为一台连续运转的完整机器亲手打通。

## 核心知识体系：六大体系结构思想

1. **字节级内存视角下的 C 语言与数值编码**：剥离一切高级语言的对象与垃圾回收抽象，直面指针算术、结构体内存对齐、栈帧（Stack Frame）与堆块（Heap Allocation）的物理布局，在 `Valgrind --leak-check=full` 的严苛检查下消灭每一字节的野指针与内存泄漏；同时彻底吃透补码溢出与 IEEE 754 浮点数的非规格化数（Denormals）、`NaN` 传播与大数吃小数舍入损耗。
2. **RISC-V ISA 与函数调用约定（Calling Convention）**：在伯克利自研的 `Venus` 调试仿真器上手写复杂的嵌套函数与矩阵推理汇编，用血泪教训分清**调用者保存寄存器（Caller-Saved：`t0–t6`, `a0–a7`）**与**被调用者保存寄存器（Callee-Saved：`s0–s11`, `sp`, `ra`）**的责任边界——只要漏在函数入口压栈保护一个 `ra` 或 `s0`，多层递归返回时程序计数器 `PC` 立刻跑飞。
3. **同步数字逻辑与流水线 RISC-V 处理器**：从触发器建立/保持时间、状态机一路构建出 ALU、32×32 寄存器堆（`x0` 硬连线恒零）、立即数符号扩展器（ImmGen）与控制译码器，并将单周期数据通路切分为两级与多级流水线，直面跳转指令引发的流水线冲刷（Branch Flush 插入 `nop` 气泡）与写回数据转发。
4. **存储层次局部性、数据级与线程级并行（Cache Blocking + SIMD + OpenMP）**：精细拆解直接映射与组相联 Cache 的 `Tag / Index / Offset` 地址映射规律，亲手验证为什么渐近时间复杂度同为 $O(N^3)$ 的双精度矩阵乘法，仅通过循环重排、**L1/L2 缓存分块（Cache Tiling / Blocking）**并叠加 **256 位 AVX2 SIMD 向量内联函数**与 **OpenMP 多核并行**，就能在现代商用 CPU 上跑出三四十倍的实测吞吐量提升。

## 四大标志性工程项目拆解

- **Project 1（`snek` / 底层 C 内存操作实战）**：使用纯 C 语言实现动态二维网格与堆上结构体链表逻辑，所有测试用例均挂载 `Valgrind` 内存错误检测，锤炼扎实的指针解引用与内存生命周期管理功底。
- **Project 2（`CS61Classify` — 纯 RISC-V 汇编手写神经网络推理引擎）**：不借助任何 C 代码，直接用 `RV32I` 汇编从零写出 `relu`、`argmax`、向量点积 `dot`、矩阵乘法 `matmul` 以及二进制模型权重文件读写；官方测试脚本内置了专门的**调用约定破坏器（Calling Convention Checker）**，会在每次 `jal` 子函数调用返回时把所有 `t` 寄存器和未规定保存的 `a` 寄存器强制涂抹成随机垃圾值，逼你写出滴水不漏的栈帧保护代码。
- **Project 3（`CS61CPU` — 用 `Logisim-evolution` 搭建流水线 RISC-V CPU）**：整门课程软硬交汇的核心实战环节。你在开源数字电路原理图仿真器 `Logisim-evolution` 中亲手连接出能真实加载并执行 `RV32I` 编译产物的流水线处理器，完整实现全部算术访存指令、条件分支比较器、立即数拼装与控制逻辑。
- **Project 4（`NumC` — 高性能并行 C 矩阵计算加速库，部分近年学期调整为轻量化并行优化实验）**：开发一个暴露给 Python 调用的高性能 C 扩展矩阵库，综合运用寄存器累加循环展开、Cache 分块、AVX2 `_mm256_fmadd_pd` 融合乘加向量指令与 `#pragma omp parallel for`，挑战极致算力利用率。

## 硬核代码切片：RISC-V 栈帧保护契约与 Cache 分块 SIMD 内核

在 Project 2 与 Project 4 中，下面这两段分别代表底层汇编纪律与硬件感知 C 优化的核心范式：

```asm
# Project 2 (RV32I Calling Convention 铁律)：任何调用其他子函数的非叶函数，
# 必须在序言 (Prologue) 分配 16 字节对齐栈帧并保存 ra 及本函数需跨调用存活的 s 寄存器
matmul_row_loop:
    addi sp, sp, -16        # 分配栈空间
    sw   ra, 12(sp)         # 保存返回地址 ra (跨 jal 调用必被覆盖！)
    sw   s0, 8(sp)          # 保存被调用者保护寄存器 s0..s1
    sw   s1, 4(sp)

    mv   s0, a0             # 将跨调用仍需使用的矩阵指针安全存入 s0
    jal  ra, dot_product    # 调用点积函数（此时 t0-t6, a1-a7 随时可能被子函数合法改写）
    sw   a0, 0(s0)          # 使用完好存活的 s0 写回结果

    lw   s1, 4(sp)          # 尾声 (Epilogue) 严格按逆序恢复现场
    lw   s0, 8(sp)
    lw   ra, 12(sp)
    addi sp, sp, 16
    ret
```

```c
// Project 4 (NumC 性能优化核心)：分块尺寸 BLK 紧贴 L1 Data Cache 容量，叠加 AVX2 4 路双精度 FMA
for (int ii = 0; ii < n; ii += BLK) {
    for (int kk = 0; kk < n; kk += BLK) {
        for (int jj = 0; jj < n; jj += BLK) {
            for (int i = ii; i < ii + BLK; ++i) {
                for (int k = kk; k < kk + BLK; ++k) {
                    __m256d a_vec = _mm256_set1_pd(A[i * n + k]); // 广播标量 A[i,k]
                    for (int j = jj; j < jj + BLK; j += 4) {
                        __m256d c_vec = _mm256_loadu_pd(&C[i * n + j]);
                        __m256d b_vec = _mm256_loadu_pd(&B[k * n + j]);
                        c_vec = _mm256_fmadd_pd(a_vec, b_vec, c_vec); // 单拍完成 4 组乘加
                        _mm256_storeu_pd(&C[i * n + j], c_vec);
                    }
                }
            }
        }
    }
}
```

## 自学者学期归档选择与踩坑指南

!!! tip "关于伯克利官方仓库权限锁死与公开归档版本的选择"
    伯克利近年学期的官方 GitHub 模板仓库（如 `61c-teach` 组织下的当季 Project 框架）经常在学期结束后转为私有，或依赖校内 Gradescope 私有评分脚本。**自学者推荐直接采用社区保留最完整、自带全套本地 Python/Bash 单元测试的经典学期归档（如 Summer 2020 / Fall 2020 版本，含完整四大 Project 与 `NumC`）**，搭配下方列出的社区备份仓库与 Wayback Machine 网页快照，即可在本地 100% 独立完成自动判分。

!!! warning "Logisim 图形化原理图与真实工业 RTL 的衔接建议"
    `CS61CPU` 采用 `Logisim-evolution` 画图连线造 CPU，优势在于**高阻态红线、位宽冲突橙线与高低电平绿线一目了然**，极利于建立第一次流水线空间直觉；但图形界面大量使用同名隧道标签（Tunnel）容易掩盖拼写笔误，且工业界绝不会靠画原理图去流片。建议在 `CS61CPU` 中严格按流水线级数给隧道加前缀（如 `IF_pc`、`ID_inst`、`EX_alu_out`），跑通后立即前往 **[ETHZ DDCA](ethz-ddca.md)** 或 **[Cornell ECE 4750](cornell-ece4750.md)** 用可综合 Verilog 重写一遍五级旁路流水线。

- **推荐配套教材**：David Patterson & John Hennessy 经典教材 *Computer Organization and Design: The Hardware/Software Interface (RISC-V Edition)*，配合 Kernighan & Ritchie 的 *The C Programming Language (2nd Edition)* 前六章。

### 四大工程项目本地排障与通关检查清单

- **Project 1（C 内存安全）**：凡是涉及动态扩容字符串或二维结构体指针释放的逻辑，每写完一个函数立刻运行 `valgrind --leak-check=full --track-origins=yes`，把所有的未初始化栈变量读取与悬垂指针访问消灭在萌芽阶段，切忌攒到上千行代码再统一排查；
- **Project 2（RISC-V 汇编神经网络）**：在 `Venus` 中开启调用约定检查插件，逐函数核对入口栈指针减少量与出口增加量是否严格相等；特别留意循环体内部每次调用外部子程序之前，循环计数器与数组基地址必须存放在 `s0–s11` 而绝不能留在 `t0–t6` 或参数寄存器 `a0–a7` 中；
- **Project 3（Logisim 流水线 CPU）**：遇到分支跳转指令（如 `beq`、`jalr`）后紧跟的指令被错误执行时，重点检查流水线冲刷拍是否正确将指令寄存器替换为无副作用的空操作 `addi x0, x0, 0`（机器码 `0x00000013`，绝不能直接清成全零 `0x00000000` 非法指令！），并核实 `SW` 访存指令的字节写掩码与半字/字节符号扩展移位对齐；
- **Project 4（`NumC` 矩阵加速）**：性能优化必须遵循“先单线程算法局部性、后向量化、最后多线程”的科学次序——先调优循环分块尺寸使 L1 数据缓存缺失率降到最低，再引入四路展开的 AVX2 向量乘加指令，最后在最外层粒度够大的循环上加 OpenMP 并行，防止线程创建同步开销反噬小矩阵性能。

## 公开资源与社区归档链接

- **UCB CS 61C 官方课程主页（最新学期讲义 PDF、实验手册与 RISC-V 绿卡速查表）**：<https://cs61c.org/>（历年旧学期讲义快照可通过 <https://web.archive.org/web/*/https://cs61c.org/> 查阅）
- **Venus RISC-V 浏览器端交互汇编仿真器与可视化栈帧/内存单步调试器**：<https://venus.cs61c.org/>
- **Logisim-evolution 开源数字逻辑原理图仿真器**：<https://github.com/logisim-evolution/logisim-evolution>
- **社区经典完整学期框架与四大 Project（含 `NumC`）备份仓库**：<https://github.com/PKUFlyingPig/CS61C-summer20>
- **课程实验与四大项目完整参考实现仓库**：<https://github.com/appleweiping/cs61c>
