# Miro Samek：现代嵌入式系统编程、主动对象与层次状态机（Modern Embedded Systems Programming）

> - **课程作者 / 开源社区**：Miro Samek 博士（`Quantum Leaps` 创始人、《Practical UML Statecharts in C/C++》作者，曾负责通用电气医疗安全关键嵌入式软件架构）
> - **先修要求**：基本的 C 语言语法与数字二进制概念（无需深厚前置经验，课程第 1 讲直接打开调试器内存窗口带你逐字节看 ARM Cortex-M 怎么执行第一条机器码）
> - **实验与仿真工具栈**：ARM Cortex-M（TI Tiva-C LaunchPad 或任意 STM32 Nucleo 开发板）、`arm-none-eabi-gcc` / IAR 免费版、开源 **`QP/C` (`qpc`) 实时事件驱动与层次状态机框架**
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：65–85 小时（48+ 讲紧凑高清实操视频，每讲 15–25 分钟纯干货无废话 + 配套 GitHub 逐课演进代码仓库与免费电子书）

## 课程定位：专治 `while(1)` + `HAL_Delay()` 面条固件与诡异并发死机的架构解毒剂

走完裸机入门或写过两三个单片机课程设计之后，90% 的初级嵌入式工程师都会一头撞上一堵看不见的架构高墙：当项目只有“读一个传感器、闪一颗灯”时，`while(1)` 超级循环（Superloop）配几个 `delay_ms()` 跑得无比欢快；可一旦产品需求变成**“既要每 2 ms 扫描编码器电机，又要在 OLED 屏幕上响应多级菜单按键长按/短按，同时后台通过串口状态机解析不定长固件升级包并在超时异常时优雅回滚”**——原本清爽的 `main.c` 迅速恶化成充斥着十几个全局布尔标志位（`flag_btn_pressed`、`is_upgrading`、`state == 7`）和层层嵌套 `if-else` 的恐怖面条代码（Spaghetti Code）！

由嵌入式软件架构专家 **Miro Samek** 博士耗时十余年录制并开源在 GitHub 上的 ***Modern Embedded Systems Programming*** 视频课程，在整个工业界嵌入式固件圈享有极高的口碑。它的独门绝技是**“全程打开反汇编窗口（Disassembly）和内存十六进制视图（Memory View）讲架构”**——前半程把你对 C 语言指针、`volatile`、链接器 `.data`/`.bss` 拷贝、栈溢出踩踏与中断竞态的底层盲区清扫得干干净净；后半程则完成一次彻底的**思维范式跃迁：彻底砍掉一切阻塞式 `delay()` 死等，用“事件驱动主动对象（Event-Driven Active Objects）+ 层次状态机（Hierarchical State Machines, HSM）”写出零共享内存锁、可形式化推理的工业级高可靠固件**！

---

## 三阶段进阶阶梯：从单步反汇编直达无锁事件驱动架构

### 第一阶段（Lessons 1–18）：调试器显微镜下的嵌入式 C 与 `.ld` 启动真相

Samek 博士从不让你死记硬背 C 语法规则，而是每次改一行 C 代码就编译单步看 Cortex-M 寄存器 `R0–R15` 和物理 SRAM 地址 `0x20000000` 发生了什么变化：

- **从原始地址强转到 CMSIS 结构体映射**：看懂 `*(uint32_t volatile *)0x400253FC` 如何演进为零运行时开销的结构体指针偏移，以及编译器优化为何会重排非 `volatile` 访存；
- **手写裸机 `Reset_Handler` 与 `.data` / `.bss` 双地址奥秘**：有初值的全局变量（如 `int gain = 42;`）断电不能丢，所以它的初始值必须烧录在只读 **Flash（加载地址 LMA）**里；但运行时代码又要修改它，所以链接器脚本（`AT> FLASH` 语法）把它链接在 **SRAM（运行虚拟地址 VMA）**中！在进入 `main()` 之前，正是你的启动代码把整段 `.data` 从 Flash 逐字搬运到 SRAM，并把 `.bss` 清零；
- **栈指针（SP）越界解剖**：在调试器里亲眼观察递归过深或大局部数组如何让向下生长的硬件栈直接撞穿 `.bss`/`.data` 全局变量区，制造隔半小时才发作的灵异崩溃。

### 第二阶段（Lessons 19–27）：中断竞态（Race Conditions）与 200 行手写抢占式 RTOS（`MiROS`）

在引入别人写的操作系统之前，第 21–26 讲带你**用不到 200 行 C 与十几行 Cortex-M `PendSV` 汇编亲手写出一个完整的抢占式多任务实时内核 `MiROS`**：

- **伪造初始异常栈帧（Fabricating Stack Frames）**：在任务尚未运行前，预先在它的私有栈顶按 ARM 硬件异常压栈格式摆好 `{xPSR, PC=&task_fn, LR, R12, R3..R0}` 与软件保存区 `{R11..R4}`——当 `PendSV_Handler` 切过 `PSP` 栈指针执行 `BX LR` 返回时，CPU 硬件还以为刚从一次普通中断返回，顺理成章跳进新任务第一行代码！
- **揭露顺序阻塞线程（Sequential Blocking Threads）的架构代价**：虽然你亲手写出了 RTOS，但 Samek 随即犀利地指出：一旦十几个线程为了保护共享全局结构体到处加互斥锁（Mutex）和阻塞等待信号量，不仅每个线程都要预留几 KB 独立私有栈吃光单片机宝贵的 SRAM，更会引入死锁、优先级反转与极其脆弱的时序交错。

### 第三阶段（Lessons 28–48+）：事件驱动编程、主动对象（Active Objects）与层次状态机（HSM）

这是整门课含金量最高的架构升华——**好代码的黄金铁律是“永远不要阻塞等待（Never Block!）”**：

- **主动对象（Active Object / Actor 模型）**：每个业务模块都是一个高度自治的“主动对象”，拥有**绝对私有的内部状态变量（严禁任何外部线程或 ISR 直接读写，彻底消灭互斥锁！）**以及一个输入**异步事件队列（Event Queue）**。所有硬件中断和定时器超时都只做一件事：打包一个带时间戳/参数的不可变 `Event` 投递进目标对象的队列，对象按运行至完成（Run-to-Completion, RTC）语义快速处理完当前事件并立即交出 CPU。
- **层次状态机（Hierarchical State Machines, HSM）终结“状态爆炸”**：传统扁平状态机（Flat FSM）一旦遇到“在子模态 A、B、C、D 下按下急停键都要执行相同的断电保护并退回待机态”，就必须在每个子状态里复制粘贴一遍急停转移线（$N$ 个状态 $\times$ $M$ 种公共异常 = 状态转移表爆炸！）。**HSM 引入面向对象式的“状态嵌套与行为继承”**：子状态只需处理自己的专属事件，凡是不关心的公共事件直接 `return SUPER(&ParentState);` 交由父状态统一兜底处理，并且在跨越层级切换时由引擎自动按序执行精确的 `EXIT`（清理硬件外设）与 `ENTRY`（初始化新模态）动作！

---

## 动手代码剖析：零阻塞 C 语言层次状态机（HSM）事件分发与父状态行为继承范式

下面这段可直接用 `gcc hsm_demo.c -o hsm && ./hsm` 编译运行的精简 C 代码，用 55 行展示了 Miro Samek `QP/C` 框架最核心的工程思想——**函数指针表示状态、子状态未处理事件自动上浮委托给父状态（Behavioral Inheritance），且全程无一处阻塞 `delay()` 或混乱的全局标志位**：

```c
// File: hsm_demo.c  ---  Compile & Run: gcc -O2 hsm_demo.c -o hsm && ./hsm
#include <stdint.h>
#include <stdio.h>

typedef enum {
    SIG_ENTRY, SIG_EXIT,
    SIG_ARM_BTN, SIG_TICK_100MS, SIG_FAULT_OVERCURRENT
} Signal;

typedef struct { Signal sig; uint16_t param; } Event;
struct MotorAO;
typedef void (*StateHandler)(struct MotorAO *me, const Event *e);

typedef struct MotorAO {
    StateHandler state;     // Current active leaf state pointer
    uint16_t     pwm_duty;  // Strictly PRIVATE encapsulated state (no global sharing!)
} MotorAO;

static void state_safe_idle(MotorAO *me, const Event *e);
static void state_active_super(MotorAO *me, const Event *e);
static void state_soft_ramp(MotorAO *me, const Event *e);
static void state_closed_loop(MotorAO *me, const Event *e);

static inline void tran(MotorAO *me, StateHandler target) {
    static const Event exit_evt  = { SIG_EXIT,  0 };
    static const Event entry_evt = { SIG_ENTRY, 0 };
    me->state(me, &exit_evt);
    me->state = target;
    me->state(me, &entry_evt);
}

// Idle leaf state
static void state_safe_idle(MotorAO *me, const Event *e) {
    switch (e->sig) {
        case SIG_ENTRY:
            me->pwm_duty = 0;
            printf("[IDLE] Gate drivers disabled, PWM = 0%%\n");
            break;
        case SIG_ARM_BTN:
            tran(me, state_soft_ramp);
            break;
        default: break;
    }
}

// SUPERSTATE: handles emergency faults ONCE for ALL active substates!
static void state_active_super(MotorAO *me, const Event *e) {
    if (e->sig == SIG_FAULT_OVERCURRENT) {
        printf("[SUPER-ACTIVE] Overcurrent %u mA! Emergency trip -> IDLE\n", e->param);
        tran(me, state_safe_idle);
    }
}

// SUBSTATE 1: Soft-start ramp inherits fault handling from state_active_super
static void state_soft_ramp(MotorAO *me, const Event *e) {
    switch (e->sig) {
        case SIG_ENTRY: printf("[RAMP] Starting non-blocking 100ms soft ramp\n"); break;
        case SIG_TICK_100MS:
            me->pwm_duty += 25;
            printf("[RAMP] Duty stepped to %u%%\n", me->pwm_duty);
            if (me->pwm_duty >= 50) tran(me, state_closed_loop);
            break;
        default: state_active_super(me, e); break; // Delegate unhandled events upward!
    }
}

// SUBSTATE 2: Closed-loop run ALSO inherits fault handling without duplicating code!
static void state_closed_loop(MotorAO *me, const Event *e) {
    switch (e->sig) {
        case SIG_ENTRY: printf("[RUN ] Entered closed-loop FOC tracking\n"); break;
        case SIG_EXIT:  printf("[RUN ] Cleanly shutting down FOC integrators\n"); break;
        default: state_active_super(me, e); break; // Delegate to parent superstate!
    }
}

int main(void) {
    MotorAO motor = { .state = state_safe_idle, .pwm_duty = 0 };
    const Event init_e = { SIG_ENTRY, 0 };
    motor.state(&motor, &init_e);

    const Event stream[] = {
        { SIG_ARM_BTN, 0 }, { SIG_TICK_100MS, 0 },
        { SIG_TICK_100MS, 0 }, { SIG_FAULT_OVERCURRENT, 8500 }
    };
    for (unsigned i = 0; i < sizeof(stream)/sizeof(stream[0]); ++i) {
        motor.state(&motor, &stream[i]);
    }
    return 0;
}
```

---

## 现代嵌入式固件避坑铁律

!!! warning "嵌入式面试与量产事故第一重灾区：误以为加了 `volatile` 就等于“线程/中断原子安全”！"
    Miro Samek 在第 19–20 讲通过单步反汇编无情地粉碎了这个流传极广的致命谣言：**C 语言的 `volatile` 仅仅命令编译器“每次读写都必须老老实实发射内存访存指令，不准缓存在寄存器里”，它对硬件原子性（Atomicity）没有任何保护能力！**

    举例来说：在一个 32 位 Cortex-M 单片机上，如果你定义了一个共享的 `volatile uint64_t timestamp_us;` 或包含多个字段的传感器结构体 `{ int16_t roll, pitch; }`，主循环读取它需要连续执行**两条 32 位 `LDR` 指令**。如果刚执行完第一条 `LDR` 读出低 32 位 `0xFFFFFFFF`，恰好定时器中断杀进来把计数器进位改成了 `0x00000001_00000000` 并返回，主循环紧接着执行第二条 `LDR` 读出新的高 32 位 `0x00000001`——拼出来的数值瞬间变成了 `0x00000001_FFFFFFFF`（**数据撕裂 Tearing Bug，整整跳变了 4295 秒！**）。多字共享读取必须包裹在极短的关中断临界区（Critical Section）内，或者干脆采用主动对象事件消息传递架构从根源消灭共享状态！

    此外，在用自定义链接脚本组织裸机/主动对象固件内存布局时，Samek 博士传授了一条极其实用的**硬件栈溢出零成本防线**：不要像默认厂商模板那样把向下生长的栈放在 SRAM 最顶端（溢出会静默踩坏紧邻的 `.bss` 全局变量而不报错！），而是把栈故意放在 **SRAM 最底端起始边界（`0x20000000` 附近）**，让 `.data` 和 `.bss` 放在栈上方——一旦栈空间不够向下越过 `0x20000000` 访问非法未映射地址，Cortex-M 硬件总线会在第一纳秒当场触发确定性的 `HardFault` 异常，把溢出犯罪现场死死钉在调试器里！

---

## 公开资源与免费经典名著

- **Miro Samek 现代嵌入式系统编程官方开源课程总仓（含全套视频目录索引、逐课工程源码与实验指南）**：<https://github.com/QuantumLeaps/modern-embedded-programming-course>
- **配套经典专著官方合法免费 PDF 下载（*Practical UML Statecharts in C/C++, 2nd Edition: Event-Driven Programming for Embedded Systems*）**：<https://www.state-machine.com/psicc2>
- **`QP/C` (`qpc`) 工业级开源实时主动对象与层次状态机框架源码仓库**：<https://github.com/QuantumLeaps/qpc>
