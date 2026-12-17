# Stanford CS 107E：从零裸机构建计算机系统（Computer Systems from the Ground Up）

> - **开课院校 / 授课教师**：斯坦福大学（Stanford University） / Pat Hanrahan（图灵奖得主） & Julie Zelenski
> - **先修要求**：具备基本编程基础（无需前置 C 语言与嵌入式经验，课程从上电复位后的第一条机器指令教起）
> - **实验与仿真工具栈**：裸机 C 与 RISC-V / ARM 汇编、GNU 交叉编译工具链（`gcc`/`ld`/`objdump`/`gdb`）、串口 XMODEM Bootloader、Mango Pi MQ-Pro（全志 D1 `RV64GC` SoC）或 Raspberry Pi 裸机开发板（核心模块支持 `QEMU` 零硬件仿真）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：90–115 小时（每周一个递增叠加的自研裸机底层库模块 + 1 个全裸机图形/硬件交互期末项目）

## 课程定位：拒绝 HAL 库“调包侠”，每一行运行在芯片上的代码都由你亲手写下

市面上绝大多数嵌入式入门教程都在把学习者培养成厂商 SDK 的“图形配置点击工”：打开代码生成器勾选几个引脚，调用几行封装了五层的 `HAL_UART_Transmit()`，却对 CPU 上电后栈指针指向何处、全局变量由谁清零一无所知。一旦遇到链接段越界、编译器 `-O2` 优化吞掉状态轮询或中断踩坏共享内存，立刻束手无策。

由图灵奖得主 **Pat Hanrahan** 与斯坦福系统教学名师 **Julie Zelenski** 联手打造的 **CS 107E** 走了一条截然相反的硬核溯源路线：**没有操作系统（No OS）、没有标准 C 库（连 `printf`、`strlen` 和 `malloc` 都没有！）、没有任何第三方 HAL 固件包**。你面对的只有一颗上电复位后程序计数器（PC）跳向起始物理地址的裸机处理器（早期采用 ARM 树莓派，近年已全面拥抱开源指令集全志 D1 `RV64GC` **Mango Pi MQ-Pro** 开发板）以及一份上千页的原厂芯片手册（User Manual）。

在十周时间里，每一周你自己写出的底层驱动都会打包进你的个人静态库 `libmymango.a` 成为下一周的基石——如果第 3 周你的 `printf` 格式化输出留有缓冲区越界隐患，或者第 4 周你的堆分配器没对齐 8 字节边界，第 6 周你写 HDMI 帧缓冲图形终端时就会亲口尝到自己种下的苦果，并在排障中锤炼出真正扎实的底层代码功底。

---

## 从复位第一条指令到图形交互终端的六层攀登

1. **上电启动汇编、交叉编译与链接脚本（`start.s` & `memmap.ld`）**：读懂处理器复位向量，在进入 C 语言之前用几行汇编初始化栈指针 `sp`、在 `_cstart` 中把未初始化全局变量段 `.bss` 逐字节清零，并亲手编写 GNU `ld` 链接器脚本精确排布 `.text`、`.rodata`、`.data` 与堆起始边界 `__bss_end`。
2. **直读原厂手册编写 GPIO 与硬件定时器驱动**：直接根据芯片手册的内存映射（MMIO）基地址与位域表定义 C 结构体，亲眼验证为什么外设寄存器指针**必须加 `volatile` 修饰符**——否则编译器开启优化后会把轮询硬件就绪标志的 `while` 循环直接提炼成死循环！
3. **从零手写 `strings`、`printf` 与串口 Bootloader**：手写变长参数宏 `va_list` 十六进制/十进制格式化与安全边界字符串拷贝，并实现基于 XMODEM 协议加 CRC 校验的串口裸机引导加载器——用自己写的 Bootloader 给自己的开发板烧录后续实验程序！
4. **裸机堆内存分配器与崩溃栈回溯器（`malloc`/`free` & `backtrace`）**：在裸物理 RAM 上实现带块头元数据、8 字节对齐与相邻空闲块合并（Coalescing）的动态内存分配器；同时顺着 RISC-V 帧指针（`fp`/`s0`）逐级向上遍历调用栈，在没有任何外部 OS 帮助下直接在串口打印出崩溃现场的函数名调用链！
5. **外部引脚边沿中断与无锁环形缓冲区（Interrupts & Ring Buffer）**：配置 PLIC/中断控制器与异常向量表，利用 **11-bit 下降沿时钟中断（彻底告别主循环死等轮询丢键！）** 实时捕获真实 PS/2 键盘扫描码，通过单生产者-单消费者无锁环形队列安全解耦中断服务程序（ISR）与主循环。
6. **双缓冲 HDMI 帧缓冲区与 2D 图形交互终端（Framebuffer & Graphical Shell）**：直接操纵显示控制器物理显存，实现位图字体渲染、2D 几何图元绘制与无撕裂垂直消隐翻页（Page Flipping），最终在裸硅上跑起一个完整的图形化命令终端或硬件仪器应用。

---

## 动手代码剖析：裸机系统的生命起点——链接脚本符号导出、`.bss` 清零与 `volatile` MMIO

很多写了三年单片机的人从来没点开过工程里的 `.ld` 和 `startup.s`。仔细阅读下面这套 CS 107E 风格的极简 RISC-V 裸机启动闭环（`memmap.ld` + `cstart.c`），你将瞬间彻底打通链接器符号地址与 C 语言内存布局之间的任督二脉：

```ld
/* File: memmap.ld  ---  Minimal RISC-V Bare-Metal Linker Script (DRAM @ 0x40000000) */
ENTRY(_start)
SECTIONS {
    . = 0x40000000;
    .text   : { KEEP(*(.text.start)) *(.text*) }
    .rodata : ALIGN(8) { *(.rodata*) }
    .data   : ALIGN(8) { *(.data*) *(.sdata*) }
    .bss    : ALIGN(8) {
        __bss_start = .;
        *(.bss*) *(.sbss*) *(COMMON)
        . = ALIGN(8);
        __bss_end = .;
    }
    __heap_start = .;
}
```

```c
// File: cstart.c  ---  Zeroing .bss & driving memory-mapped GPIO without any libc!
#include <stdint.h>

// Linker-script symbols carry addresses, NOT variable values (&__bss_start)!
extern uint8_t __bss_start[], __bss_end[];

// Allwinner D1 GPIO Port B MMIO register layout (Base: 0x02000030)
typedef struct {
    volatile uint32_t cfg[4];   // 0x00..0x0C: Pin mux function select (4 bits/pin)
    volatile uint32_t dat;      // 0x10: Pin level data register
    volatile uint32_t drv[4];   // 0x14..0x20: Multi-driving capability
    volatile uint32_t pull[2];  // 0x24..0x28: Pull-up / Pull-down control
} d1_gpio_port_t;

#define GPIOB ((d1_gpio_port_t *)0x02000030UL)

extern int main(void);

void _cstart(void) {
    // 1. C standard guarantees globals = 0 ONLY because _cstart zeroes .bss here!
    for (uint8_t *p = __bss_start; p < __bss_end; p++) {
        *p = 0;
    }

    // 2. Surgical Read-Modify-Write: configure PB0 (bits [3:0]) as Output (0x1)
    //    without corrupting PB1..PB7 mux bits in cfg[0]!
    GPIOB->cfg[0] = (GPIOB->cfg[0] & ~0xFu) | 0x1u;
    GPIOB->dat   |= (1u << 0);  // Turn on status LED before jumping to main()

    main();
    while (1) { __asm__ volatile("wfi"); }
}
```

---

## 裸机工程师必刻在骨子里的避坑准则

!!! warning "CS 107E 教会你的三条真实裸机生存法则"
    - **链接器脚本符号本质是“地址标签”而非普通 C 变量**：在 C 代码里引用 `memmap.ld` 导出的 `__bss_start` 时，它的**地址本身**（即 `&__bss_start` 或声明为 `extern uint8_t __bss_start[]`）才是 `.bss` 段的起始字节位置！如果误写成 `extern uint64_t __bss_start; uint64_t addr = __bss_start;`，程序实际上是去读取了 `.bss` 第一个全局变量里存放的未初始化垃圾数值当作指针，瞬间引发非法地址崩溃。
    - **只修改目标位域，绝不粗暴覆盖整个控制寄存器**：许多芯片外设寄存器的高保留位写错值会直接锁死模块。务必养成标准读-改-写（`reg = (reg & ~MASK) | val`）或优先使用芯片硬件原子置位/清零寄存器（`BSRR`）的工程习惯。
    - **中断服务程序（ISR）必须短小无阻塞**：绝对禁止在 PS/2 键盘时钟下降沿 ISR 里直接调用耗时的 115200 波特率串口 `printf` 或刷屏函数！打印十个字符耗时近 1 毫秒，足以让你漏掉后面十几个微秒级时钟边沿导致整帧扫描码彻底错位。ISR 只负责把数据塞进无锁环形队列并清除硬件中断挂起位（Pending Bit）。
    - **反汇编 `objdump -d` 与单元测试优先于盲目连板硬猜**：CS 107E 强制要求为每一个底层模块编写自动化断言测试（先测边界条件如 `snprintf(buf, 0, ...)`、零字节 `malloc(0)`、连续合并释放的空闲内存块，再接入上层系统）。当裸机程序意外触发非法指令或加载未对齐异常（Trap）时，养成第一时间读取 `mepc` 与 `mcause` 寄存器并对照 `riscv64-unknown-elf-objdump -d -S` 源码交错反汇编清单的习惯，排障效率比到处插串口打印高出十倍。

---

## 低成本硬件准备与开源 `QEMU` 起步路线

课程最新版的官方硬件 **Mango Pi MQ-Pro（全志 D1-H RISC-V 开发板）** 在国内电商平台仅售百元人民币左右，加上一个十几元的 USB-TTL（CP2102/CH340）串口模块、一块面包板、一颗标准 PS/2 接口键盘与一根 Mini-HDMI 视频线即可搭建完整桌面裸机实验台。

如果你希望今晚零等待直接动手，建议按以下两步走节奏推进：

1. **前四周纯软件工具链与裸机内存机制热身（零硬件 `QEMU` 即可通关）**：先在 Linux 或 Windows WSL2 中配置好 `riscv64-unknown-elf-gcc` 交叉编译套件，在 `qemu-system-riscv64 -machine virt -nographic -bios none` 上完整跑通启动汇编 `start.s`、自定义链接脚本 `memmap.ld`、变长参数 `printf` 格式化库、帧指针调用栈回溯器 `backtrace()` 以及带空闲块合并的裸机 `malloc`/`free` 堆分配器；
2. **后四周实板外设寄存器与硬实时图形交互攻坚**：切入真实开发板与原厂芯片手册，亲手用逻辑分析仪抓取 UART 波特率时序与 PS/2 键盘 11 位帧波形，攻克外部引脚边沿中断控制器（PLIC）与双缓冲 HDMI 显示引擎，最终独立交付一件完全不依赖任何操作系统、从上电第一条指令起 100% 由你自己掌控的硬核嵌入式交互作品（如裸硅示波器、音频频谱仪或复古硬件游戏机）。

---

## 公开资源与官方链接

- **Stanford CS 107E 官方课程门户（含最新版 RISC-V 全套讲义、实验手册、裸机排障指南与全志 D1 数据手册导读）**：<https://cs107e.github.io/>
- **RISC-V GNU 开源交叉编译工具链官方仓库**：<https://github.com/riscv-collab/riscv-gnu-toolchain>
- **QEMU 开源全系统与裸机硬件仿真器**：<https://www.qemu.org/>
