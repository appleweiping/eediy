# Nand2Tetris：从与非门到现代计算机（Part I & II）

> - **开课院校 / 授课教师**：耶路撒冷希伯来大学（Hebrew University of Jerusalem） / Noam Nisan & Shimon Schocken
> - **先修要求**：掌握至少一门通用高级编程语言（推荐 Python、Rust、C++ 或 Java，用于后半程手写汇编器、虚拟机翻译器与编译器）
> - **实验与仿真工具栈**：Nand2Tetris 官方现代浏览器端 Web IDE（或桌面 Java 仿真套件：Hardware Simulator、CPU Emulator、VM Emulator）
> - **课程难度**：🌟🌟🌟
> - **预计学时**：70–100 小时（Part I 硬件架构层 6 个项目 + Part II 编译系统与微型 OS 层 6 个项目）

## 课程定位与核心价值

计算机与电子工程初学者脑海里往往横亘着一道巨大的认知断层：一边是数字电路课里的布尔真值表、多路器与触发器，另一边是高级语言里的对象实例、递归调用栈、堆内存动态分配与屏幕像素渲染——两者之间仿佛隔着层层黑箱。**Nand2Tetris**（配套经典教材 *The Elements of Computing Systems, 2nd Edition*）用 12 个环环相扣、粒度精准的工程项目，带你仅凭唯一给定的原始零件——**二输入与非门（2-Input `NAND` Gate）与基础时钟触发器 `DFF`**——在零魔法假设的前提下，亲手造出一台能流畅运行俄罗斯方块等交互游戏的 16 位通用计算机 **Hack** 及其完整系统软件栈。

这门课在工程教学设计上最值得称道的地方在于**极致克制的模块化抽象契约（Modularity & Interface Contracts）**：每一周你都用前一周亲手造好并通过测试的模块搭建更高一层的子系统；同时官方为每一层都提供了独立的黄金仿真器与自动化比对脚本（`.tst` / `.cmp`），即便某一周卡壳，也不会阻断你理解并推进下一层的架构设计。

## 十二个项目的全栈通关蓝图

### Part I：硬件体系结构层（Project 1 – Project 6）

1. **基础布尔逻辑门（Project 1）**：仅从原语 `Nand(a=..., b=..., out=...)` 出发，用结构化网表拼出 `Not`、`And`、`Or`、`Xor`、多路选择器 `Mux`/`DMux` 以及 16 位宽总线与多路树状选择阵列（`Mux4Way16`、`Mux8Way16`）。
2. **布尔算术与极简 Hack ALU（Project 2）**：搭建半加器、全加器与 16 位加法器 `Add16`，进而实现堪称硬件极简主义范本的 **Hack ALU**——仅靠 6 根单比特控制线对输入做条件置零、按位取反、选择加法或按位与、输出取反，便在纯组合逻辑中优雅派生出 `0`、`1`、`-1`、`x+1`、`x-y`、`!x` 等 **18 种算术与逻辑运算**，同时输出零标志 `zr` 与负数标志 `ng`。
3. **时序存储层次（Project 3）**：以时钟原语 `DFF` 加一个二选一使能反馈多路器构造 1-bit 寄存器 `Bit`，横向并联为 16 位 `Register`，再通过递归地址译码与多路汇聚逐级搭建 `RAM8` → `RAM64` → `RAM512` → `RAM4K` → `RAM16K`，以及支持复位（`reset`）、跳转加载（`load`）与自增（`inc`）三级优先级的程序计数器 `PC`。
4. **裸机汇编与内存映射 I/O（Project 4）**：直接用 Hack 机器汇编（仅包含加载 15 位常量的 `@value` A-指令与 `dest=comp;jump` C-指令）手写整数乘法循环，以及实时轮询键盘映射寄存器（`KBD = 0x6000`）并向显存位图区（`SCREEN = 0x4000`）填充像素的交互程序。
5. **Hack CPU 与整机顶层集成（Project 5）**：拆解 16 位指令编码字段，设计单周期 **Hack CPU** 的指令译码与条件跳转判定逻辑，在顶层 `Computer.hdl` 中将指令只读存储器 `ROM32K`、CPU 与数据存储及外设地址译码模块 `Memory` 闭环咬合，上电跑通真实二进制游戏ROM！
6. **两遍扫描汇编器（Project 6）**：切换到 Python 或 Rust，手写支持预定义寄存器符号、跳转标签 `(LOOP)` 与自动分配变量地址的 **Two-Pass Assembler**，将文本 `.asm` 翻译成纯 `0/1` 机器码 `.hack`。

### Part II：虚拟机、编译器与微型操作系统层（Project 7 – Project 12）

7. **堆栈式虚拟机翻译器（Project 7 & 8）**：实现类似 JVM / WebAssembly 架构的栈式中间表示（VM Language）向 Hack 汇编的后端代码生成，重点攻克多函数嵌套调用与递归时的**栈帧现场保护协议（Call Frame：保存调用方 `RETURN_ADDR`、`LCL`、`ARG`、`THIS`、`THAT` 并切换栈基址，返回时精准恢复栈指针 `SP`）**。
8. **面向对象高级语言 Jack 编译器（Project 9 – 11）**：先用类 Java 的无类型高级语言 **Jack** 写一个小游戏熟悉语言运行时，随后从零手写词法分析器（Tokenizer）、LL(1) 递归下降语法分析器（Recursive Descent Parser）以及维护类级/子程序级双层符号表的 VM 代码生成器。
9. **微型操作系统标准库（Project 12）**：用 Jack 语言实现底层运行时库 `Sys`/`Math`（仅靠加法与位掩码移位在 $O(16)$ 步内完成乘除法与二分平方根）、`Memory`（基于空闲块单向链表的 `alloc`/`deAlloc` 动态堆内存分配器）、`Screen`（Bresenham 直线/圆光栅化与单字内比特掩码改写）、`Output`（字符点阵光栅渲染）与 `Keyboard` 驱动。

## Hack CPU 指令译码与跳转控制在结构化 HDL 中的映射

很多初学者做 Project 5 时会被 C-指令控制位绕晕。Hack 指令集之所以能用几十个门就译码完毕，是因为 `instruction[15]` 直接充当了 **A-指令（`0vvvvvvvvvvvvvvv`）与 C-指令（`111accccccdddjjj`）的总开关**，每一个比特位都直连具体硬件开关：

```text
// Project 5 核心译码直觉（Nand2Tetris 结构化 HDL 关键控制切片）：
// instruction[15] == 0 为 A-指令（将 15 位立即数装入 A 寄存器）
// instruction[15] == 1 为 C-指令：
//   - a 位 (instruction[12]) 决定 ALU 第二操作数取自 A 寄存器还是数据内存 M[A]
//   - c1..c6 (instruction[11..6]) 直连 Hack ALU 的 zx, nx, zy, ny, f, no 六根控制线
//   - d1, d2, d3 (instruction[5..3]) 分别作为 A 寄存器、D 寄存器、内存 writeM 的写使能
//   - j1, j2, j3 (instruction[2..0]) 分别对应 <0 (ng), ==0 (zr), >0 (!ng & !zr) 的跳转条件

// 示例：严格仅在 C-指令下才允许跳转条件触发 PC 加载 A 寄存器地址
Not(in=ng, out=notNg);
Not(in=zr, out=notZr);
And(a=notNg, b=notZr, out=pos);           // ALU 输出严格大于 0
And(a=instruction[2], b=ng,  out=jlt);    // j1 && (out < 0)
And(a=instruction[1], b=zr,  out=jeq);    // j2 && (out == 0)
And(a=instruction[0], b=pos, out=jgt);    // j3 && (out > 0)
Or(a=jlt, b=jeq, out=jle);
Or(a=jle, b=jgt, out=jmpCond);
And(a=instruction[15], b=jmpCond, out=pcLoad); // 铁律：A-指令绝不可误触发跳转！
PC(in=aRegOut, load=pcLoad, inc=true, reset=reset, out[0..14]=pc);
```

## 硬件工程师视角的关键提醒：它刻意简化了什么？

!!! warning "切勿把 Nand2Tetris HDL 当作工业级可综合 Verilog！"
    Nand2Tetris 为了让学习者在百小时内跑完“与非门 → 编译器 → OS”全链路，在底层物理电子与微架构层面做了非常大胆的**教学理想化裁剪**。作为 EE / 芯片方向的学习者，你必须清醒标定它与真实硅片工程的边界：

    - **零门延迟与理想化单拍时序**：它的仿真器不存在传播延迟、组合毛刺（Glitch）、建立/保持时间违例（Setup/Hold Violations）或时钟树偏斜。真实硅片上，那颗未做超前进位优化的 16 位行波进位加法器串接跳转逻辑会直接卡死芯片最高主频。
    - **纯结构化网表连线语言**：课程专用 `.hdl` 仅支持子模块例化与端口连线，没有行为级状态机语法、没有多时钟域亚稳态、也没有未初始化 `X` 态与高阻 `Z` 态调试。
    - **无流水线、无字节寻址、无硬件中断**：Hack 是指令 `ROM` 与数据 `RAM` 完全物理分离的 16 位字寻址单周期哈佛架构，没有五级流水线数据冒险与旁路、没有高速缓存 Cache，外设交互全靠 CPU 死循环轮询而非异步中断陷阱（Trap/Interrupt）。

**最佳进阶衔接路线**：把 Nand2Tetris 当作你整个数字系统与计算机体系结构版图的**全景沙盘**。通关并收获透彻的软硬件协同直觉后，立刻前往 **[HDLBits](hdlbits.md)** 训练真正的时钟边沿 Verilog RTL 编码，并切入 **[ETHZ DDCA](ethz-ddca.md)**、**[UCB CS 61C](ucb-cs61c.md)** 或 **[Cornell ECE 4750](cornell-ece4750.md)** 攻克真实的 RISC-V 流水线与多级缓存微架构。

### 十二项目核心调试检查清单（高频卡点排障指南）

- **Project 2 & 5（ALU 与 CPU 控制译码）**：当 `CPU.tst` 在某拍发生寄存器意外改写时，第一时间核查 `A` 寄存器的加载使能信号是否遗漏了 `(!instruction[15]) || (instruction[15] && instruction[5])` 的完整或门组合，并确认 `A-指令` 执行期间内存写使能 `writeM` 与程序计数器条件跳转 `pcLoad` 被严格门控锁定为 `0`；
- **Project 7 & 8（VM 函数调用栈帧恢复）**：递归测试（如 `FibonacciElement`）崩溃时，务必在 `CPU Emulator` 中单步追踪 `return` 指令序列——当被调用函数参数个数为 `0`（零参数函数）时，返回地址槽位 `*(FRAME - 5)` 恰好与 `ARG` 指向的返回值写入槽位重叠！必须先把返回地址暂存进临时寄存器 `R13/R14`，最后再将返回值写回 `*ARG`，否则零参数函数一旦返回就会跳回错误地址陷入死循环；
- **Project 11 & 12（Jack 方法调用与屏幕位掩码）**：编译成员方法（`method`）时切记隐式将对象自身引用作为第 `0` 号参数压栈并在函数入口弹出绑定至 `pointer 0 (THIS)`；编写 `Screen.drawPixel` 时先算清 `16` 位字内比特偏移掩码，用按位或置白、按位与取反清黑，切勿整字覆盖相邻像素。

## 公开资源与参考仓库

- **Nand2Tetris 官方网站（含全套开源软件套件、自动化测试脚本、讲义与前 6 章免费教材 PDF）**：<https://www.nand2tetris.org/>
- **官方现代浏览器端 Web IDE（免配置本地 Java 环境，直接在线编写 HDL、单步仿真与自动判分）**：<https://nand2tetris.github.io/web-ide/>
- **Coursera 完整视频公开课入口**：Part I 硬件篇 (<https://www.coursera.org/learn/build-a-computer>) · Part II 编译与系统篇 (<https://www.coursera.org/learn/nand2tetris2>)
- **全栈 12 个项目完整代码与测试参考实现仓库**：<https://github.com/appleweiping/nand2tetris>
