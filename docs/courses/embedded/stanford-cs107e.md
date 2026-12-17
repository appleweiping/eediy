# Stanford CS 107E：从零裸机构建计算机系统（Computer Systems from the Ground Up）

> - **开课院校 / 授课教师**：斯坦福大学（Stanford University） / Pat Hanrahan（图灵奖得主） & Julie Zelenski
> - **先修要求**：具备基本编程基础（无需前置 C 语言与嵌入式经验，课程从第一条机器指令上电启动教起）
> - **实验与仿真工具栈**：裸机 C 与 RISC-V / ARM 汇编、GNU 交叉编译工具链（`gcc`/`ld`/`objdump`/`gdb`）、串口 Bootloader、Mango Pi MQ-Pro（全志 D1 RISC-V SoC）或 Raspberry Pi 裸机开发板（部分可在 `QEMU` 仿真）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：90–115 小时（每周一个递增叠加的裸机驱动库模块 + 1 个全裸机交互系统期末大作）

## 课程定位：拒绝 HAL 库“调包侠”，每一行运行在芯片上的代码都由你亲手写下！

当今市面上 90% 的嵌入式入门教程都在把学习者培养成厂商 SDK 的“配置点击工”：打开 STM32CubeMX 勾选几个引脚，调用几行封装了五层的 `HAL_UART_Transmit()`，一旦遇到死机、中断丢包或 DMA 内存踩踏便束手无策。

由图灵奖得主 **Pat Hanrahan** 与斯坦福系统教学传奇名师 **Julie Zelenski** 联手打造的 **CS 107E** 走了一条截然相反的极致硬核路线：**没有操作系统（No OS）、没有标准 C 库（连 `printf` 和 `malloc` 都没有！）、没有任何第三方 HAL 固件包**。你面对的只有一颗上电复位后程序计数器跳向起始地址的裸机处理器（早期采用 ARM 树莓派，近年已全面拥抱开源架构全志 D1 `RV64GC` **Mango Pi** 开发板！）以及一份上千页的原厂芯片数据手册（Datasheet / User Manual）。

在十周时间里，每一周你自己写出的底层驱动都会成为下一周依赖的系统库——如果第 3 周你的 `printf` 格式化输出留有指针越界隐患，第 6 周你写 HDMI 帧缓冲图形控制台时就会亲口尝到自己种下的苦果，并学会如何写出真正坚如磐石的底层代码！

## 从复位第一条指令到图形交互终端的七层攀登

1. **上电启动、交叉编译与链接脚本（Startup Assembly & Linker Scripts）**：读懂 `start.s` 如何初始化栈指针 `sp`、清零 `.bss` 未初始化全局变量段，并用链接器脚本（`memmap.ld`）精确排布 `.text`、`.rodata`、`.data` 与堆起始边界 `_bss_end`。
2. **直读原厂手册编写 GPIO 与硬件定时器驱动**：直接根据芯片手册的内存映射寄存器偏移地址操作位域，深刻理解为什么外设寄存器指针**必须加 `volatile` 修饰符**——否则编译器 `-O2` 优化会把轮询状态寄存器的 `while` 循环直接优化成死循环！
3. **从零手写 `strings`、`printf` 与 UART 串口 Bootloader**：手写变长参数宏 `va_list` 进制转换与内存拷贝，甚至自己实现基于 XMODEM 协议的串口裸机引导加载器来给自己的板子烧录新程序。
4. **堆内存动态分配器与栈回溯调试器（Heap Allocator & Backtrace）**：在裸机物理内存上实现带块头元数据、8 字节对齐与空闲块合并的 `malloc`/`free`，并利用 RISC-V 帧指针（Frame Pointer `fp`/`s0`）遍历调用栈，在没有外部操作系统帮助下打印崩溃现场的源码函数名回溯！
5. **外部引脚边沿中断与 PS/2 键盘环形队列（Interrupts & Ring Buffer）**：配置中断控制器与异常向量表，利用 **11-bit 下降沿时钟中断（而非主循环死等轮询！）** 实时捕获真实 PS/2 机械键盘的扫描码，通过无锁单生产者-单消费者环形缓冲区（Ring Buffer）安全传递给主线程。
6. **双缓冲 HDMI 帧缓冲区与 2D 图形 Shell（HDMI Framebuffer & Console）**：直接操纵显示控制器显存地址，绘制抗锯齿像素、位图字体渲染与平滑无撕裂翻页（Page Flipping），最终跑起一个完全跑在裸硅上的图形化交互终端或 3D/音频硬件应用！

## 裸机工程师必刻在骨子里的避坑准则

!!! warning "CS 107E 教会你的三条真实裸机生存法则"
    - **只修改目标位，绝不粗暴覆盖整个控制寄存器**：许多芯片外设寄存器的高保留位写错值会直接锁死总线。养成标准读-改-写（Read-Modify-Write：`reg = (reg & ~MASK) | val`）或使用硬件原子置位/清零寄存器的习惯。
    - **中断服务程序（ISR）必须短小无阻塞**：绝对禁止在键盘引脚下降沿 ISR 里直接调用耗时的串口 `printf` 或刷屏函数！否则下一个 PS/2 时钟边沿到来时你还在打日志，直接导致整帧扫描码错位乱码。ISR 只负责把数据塞进 `volatile` 环形队列并清除中断挂起标志位（Pending Bit）。
    - **反汇编 `objdump -d` 是你最诚实的挚友**：当裸机程序跑飞（HardFault / Illegal Instruction Trap）又没有花哨 IDE 时，直接对照 `riscv64-unknown-elf-objdump -d` 生成的汇编清单与异常返回地址 `mepc`，三分钟就能抓出空指针解引用或栈溢出踩坏 `ra` 的真凶。

## 低成本硬件准备与开源仿真提示

课程最新版的官方硬件 **Mango Pi MQ-Pro（全志 D1-H RISC-V 开发板）** 在国内电商平台仅售百元人民币左右，性价比极高！再加上一个十几元的 USB-TTL（CP2102/CH340）串口模块和几根杜邦线即可搭建全套实验台；前几周关于汇编启动、链接脚本、`printf` 与堆分配器的核心训练也可以先通过 `QEMU` 的 `virt` 裸机虚拟机配合 `gdb-multiarch` 零硬件起步。

## 公开资源与官方链接

- **Stanford CS 107E 官方课程网站（含最新版 RISC-V 全套讲义、实验手册、裸机指南与全志 D1 手册导读）**：<https://cs107e.github.io/>
- **RISC-V GNU 开源交叉编译工具链仓库**：<https://github.com/riscv-collab/riscv-gnu-toolchain>
- **QEMU 开源全系统与裸机硬件仿真器**：<https://www.qemu.org/>
