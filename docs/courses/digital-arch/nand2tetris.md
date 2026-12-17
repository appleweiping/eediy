# Nand2Tetris：从与非门到现代计算机（Part I & II）

> - **开课院校 / 授课教师**：耶路撒冷希伯来大学 / Noam Nisan & Shimon Schocken
> - **先修要求**：掌握至少一门通用编程语言（Python / C++ / Rust / Java 均可，用于编写汇编器、虚拟机翻译器与编译器）
> - **实验与仿真工具栈**：Nand2Tetris 官方硬件仿真器 / Web IDE、CPU Emulator、VM Emulator 及自选宿主编程语言
> - **课程难度**：🌟🌟🌟
> - **预计学时**：70–100 小时（Part I 硬件层 6 个项目 + Part II 软件工具链与 OS 层 6 个项目）

## 课程定位与核心价值

计算机与电子工程初学者脑海里往往横亘着一道深渊：一边是数字电路课里的布尔代数、卡诺图与寄存器，另一边是高级语言里的对象、递归调用、堆内存分配与屏幕像素渲染——两者之间仿佛隔着黑魔法。**Nand2Tetris**（教材名 *The Elements of Computing Systems*）用 12 个环环相扣的工程项目，带你亲手用唯一给定的原语——**二输入与非门（NAND Gate）**——在零黑盒的前提下造出一台能运行俄罗斯方块等交互游戏的完整 16 位计算机 **Hack** 及其整套系统软件栈。

这门课最大的魅力在于**极致克制的抽象分层（Modularity & Abstraction）**：每一周你用上一周造好的模块搭建更高一层的系统，一旦某层接口契约（Contract）通过官方测试脚本验证，你就可以放心站在这一层肩膀上继续向上攀登，彻底祛除对计算机底层的一切神秘感。

## 十二个项目的全栈通关蓝图

### Part I：硬件架构层（Project 1 – Project 6）

1. **布尔逻辑门（Project 1）**：仅从 `Nand` 出发，用课程极简 HDL 拼出 `Not`、`And`、`Or`、`Xor`、多路选择器 `Mux`/`DMux` 及其 16 位总线阵列版本。
2. **布尔算术与 ALU（Project 2）**：搭建半加器、全加器、16 位行波进位加法器，最终完成仅靠 6 个控制位（清零、取反、选择加/与、输出取反）就能组合出 18 种算术逻辑运算的极简 **Hack ALU**（设计极其优雅，堪称硬件极简主义教科书）。
3. **时序逻辑与存储（Project 3）**：以内置时钟触发器 `DFF` 为基元，加入使能反馈环构造 1-bit `Bit` 寄存器，再按树状地址译码层级扩展出 `RAM8` → `RAM64` → `RAM512` → `RAM4K` → `RAM16K` 以及程序计数器 `PC`。
4. **机器语言编程（Project 4）**：直接用 Hack 汇编（仅包含 `@value` A-指令和 `dest=comp;jump` C-指令）手写乘法程序以及轮询键盘内存映射 I/O（`KBD`、`SCREEN`）的屏幕交互程序。
5. **计算机体系结构集成（Project 5）**：设计单周期 **Hack CPU** 控制译码逻辑，将指令 ROM、CPU 与数据 RAM / 内存映射屏幕键盘组装为顶层 `Computer.hdl`，加载机器码跑通完整程序！
6. **汇编器（Project 6）**：切换到你熟悉的宿主语言（推荐 Python 或 Rust），编写两遍扫描（Two-Pass）汇编器，维护符号表并将 `.asm` 源码编译成二进制机器码 `.hack`。

### Part II：编译器、虚拟机与操作系统层（Project 7 – Project 12）

7. **堆栈虚拟机（Project 7 & 8）**：实现类似 JVM / WebAssembly 思想的基于栈的中间语言（VM Language）到 Hack 汇编的后端翻译器，亲手攻克函数调用帧（Call Frame：`LCL`、`ARG`、`THIS`、`THAT` 现场保存与返回地址跳转）。
8. **高级语言与编译器前端/后端（Project 9 – 11）**：先用类 Java 的面向对象语言 **Jack** 写一个小应用熟悉语法，再手写词法分析器（Tokenizer）、递归下降语法分析器（Recursive Descent Parser）与基于符号表的 VM 代码生成器。
9. **微型操作系统标准库（Project 12）**：用 Jack 语言从零实现 `Math`（移位加减实现乘除与开方）、`Memory`（基于空闲链表的 `alloc`/`deAlloc` 堆分配器）、`Screen`（Bresenham 直线圆绘制算法与位掩码像素操作）、`Output`（位图字体渲染）与 `Keyboard` 驱动。

## 硬件工程师视角的关键提醒：它刻意简化了什么？

!!! warning "切勿把 Nand2Tetris HDL 当作工业级可综合 Verilog！"
    Nand2Tetris 为了让学习者在 100 小时内打通“逻辑门→编译器→OS”全栈，在硬件物理层做了几项非常关键的**教学抽象与简化**。作为 EE / IC 方向的学习者，你必须清醒认识它与真实硅片设计的边界：

    - **零门延迟与理想单拍时序**：它的仿真器没有毛刺（Glitch）、传播延迟、建立/保持时间（Setup/Hold）违例或时钟偏斜（Clock Skew）。真实电路中那颗 16 位行波进位加法器和大扇出组合译码路径直接决定最高主频上限。
    - **纯结构化连线 HDL**：课程自带的 `.hdl` 只允许实例化子模块并连线（连行为级 `if/case` 和显式时钟边沿列表都没有），也不存在多驱动三态总线冲突、`X`/`Z` 态传播与跨时钟域亚稳态问题。
    - **哈佛结构单周期无流水线**：Hack 采用指令 ROM 与数据 RAM 分离的 16 位单周期架构，没有字节寻址、没有流水线数据旁路、也没有 Cache 与中断控制器（键盘完全靠轮询内存地址 `24576`）。

**最佳定位与进阶路线**：把 Nand2Tetris 当作你整个数字系统与计算机体系结构版图的**全景沙盘（Panoramic Map）**。刷完它获得无与伦比的全栈直觉后，立刻衔接 **HDLBits** 掌握真正的工业级 Verilog 时序建模，并进入 **ETHZ DDCA**、**UCB CS 61C** 或 **Cornell ECE 4750** 攻克真实 RISC-V 流水线与 Cache 微架构。

## 公开资源与参考仓库

- **Nand2Tetris 官方网站（含完整开源软件套件、测试脚本与前 6 章免费教材 PDF）**：<https://www.nand2tetris.org/>
- **官方现代浏览器端 Web IDE（免安装 Java 环境直接仿真评分）**：<https://nand2tetris.github.io/web-ide/>
- **Coursera 公开课入口**：Part I (<https://www.coursera.org/learn/build-a-computer>) · Part II (<https://www.coursera.org/learn/nand2tetris2>)
- **全栈 12 个项目完整参考实现仓库**：<https://github.com/appleweiping/nand2tetris>
