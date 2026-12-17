# 中科院「一生一芯」(OSCPU YSYX) & 南京大学 NVBoard：全栈 RISC-V 处理器与 SoC 实战

> - **开课机构 / 核心导师**：中国科学院计算技术研究所、南京大学等联合发起 / 包云岗研究员 & 余子濠博士团队
> - **先修要求**：扎实掌握 C 语言指针/结构体与 Linux 命令行基础、基本数字逻辑与 Verilog / Chisel 语法（建议先完成 HDLBits 核心题集与 ETHZ DDCA / UCB CS 61C）
> - **实验与仿真工具栈**：C/C++、Verilog / SystemVerilog（或 Chisel）、`Verilator`、`NVBoard`（南大开源虚拟 FPGA 开发板）、`NEMU` & `AbstractMachine (AM)`、`DPI-C` `DiffTest` 差分验证框架、`ysyxSoC`（AXI4 真实外设级片上系统）
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：200–350 小时（预学习/B 阶段单周期与虚拟外设 → A/进阶阶段流水线、AXI4 总线、Cache、接入 `ysyxSoC` 启动 RT-Thread / Linux 并可衔接流片考核）

## 项目定位：国内最硬核的“不给保姆框架、逼你自建造芯基础设施”全栈试炼

在绝大多数国内外高校的体系结构实验课里，助教都会提前替你写好完美的指令存储器模型、理想单拍总线、自动化评分脚本甚至半成品 CPU 框架——学生只需要像做填空题一样补齐几十行旁路多路器就能拿满分。但一旦离开课程脚手架让你从空白目录出发写一颗能挂在真实 AXI4 总线上、从片外 SPI Flash 取指执行（XIP）、初始化 SDRAM 并完整启动操作系统与图形应用（如仙剑奇侠传/红白机模拟器）的 RISC-V SoC，99% 的学习者会在面对第 5,000 万个时钟周期的程序跑飞时束手无策。

由中科院计算所包云岗团队联合南京大学余子濠博士（南大《计算机系统基础》PA 核心设计者）共同打造的**「一生一芯」（One Student One Chip, YSYX）**完全开源教学计划，正是为了填平“课堂填空题”与“独立全栈芯片工程师”之间的鸿沟。它最宝贵的教学哲学只有八个字：**基础设施决定走多远**——在写复杂微架构之前，你必须亲手构建指令集黄金模拟器（`NEMU`）、裸机运行时抽象层（`AbstractMachine`）、虚拟板级外设（`NVBoard`）以及工业界芯片验证的核心重器——**`DiffTest`（差分测试）**！

## 全栈造芯四大技术支柱深度拆解

### 1. 软硬协同的左右互搏：`NEMU` + `AbstractMachine (AM)` + `NPC`

一生一芯巧妙融合了南京大学 ICS PA 的软件系统栈与硬件 RTL 处理器（New Processor Core, **`NPC`**）：

- 你首先用 C 语言编写一个功能完备的 RISC-V 指令集模拟器 **`NEMU`**（支持 `RV32E`/`RV32I` 或 `RV64IM` 及特权态 CSR `mtvec`/`mepc`/`mcause`/`mstatus` 异常中断机制）；
- 借助硬件抽象层 **`AbstractMachine (AM)`**，同一份裸机测试集、字符终端、图形基准测试（CoreMark / Dhrystone）乃至微型操作系统（Nanos-lite / RT-Thread）既能直接编译运行在 `NEMU` 上，也能无缝交叉编译到你用 Verilog/Chisel 编写的硬件处理器 **`NPC`** 上！

### 2. 南大开源 `NVBoard`：零硬件成本、MHz 级帧率的虚拟 FPGA 交互实验室

买过实体 FPGA 开发板的同学都深有体会：每次改一行显存控制器或 PS/2 键盘状态机代码，等 Vivado 综合实现烧录动辄五到十分钟。南京大学开源的 **`NVBoard`（NJU Virtual Board）** 基于 `SDL2` 与 C++ 将拨码开关、LED 流水灯、八段数码管、UART 串口终端、PS/2 键盘以及 **640×480 VGA 实时显示屏**直接绑定到 `Verilator` 编译出的 RTL 顶层管脚上！你可以在笔记本电脑上以每秒数百万周期的仿真速度，一边在虚拟键盘上敲命令操作你自己写的 CPU，一边在报错瞬间随时导出异常前后 1,000 拍的 `.fst` 波形解剖硬件 Bug。

### 3. 处理器验证的定海神针：`DPI-C` + `DiffTest` 逐指令差分验证

当你的流水线 CPU 在启动操作系统过程中执行到第 3,800 万条指令突然跳进非法地址死循环时，翻看几十 GB 的波形图无异于海底捞针。一生一芯手把手教你用 SystemVerilog **`DPI-C`** 接口与动态链接库 `dlopen` 实现工业级 **`DiffTest` 协同仿真引擎**：

- `Verilator` 驱动你的硬件 RTL `NPC` 每退休提交（Commit）一条指令，C++ 仿真外壳就调用 `ref_difftest_exec(1)` 让黄金参考模型 `NEMU`（或官方 `Spike`）同步前进一步；
- 紧接着在同拍自动比对两者的 **32/16 个通用寄存器堆（GPRs）、程序计数器 `PC` 与关键特权 `CSR` 寄存器**；
- **只要硬件旁路、Cache 写回或总线握手出现哪怕 1 比特偏差，仿真器会在错误诞生的那一条指令当场停机报警**，配合你自建的指令环形缓冲区（`iringbuf`）和 ELF 函数调用追踪器（`ftrace`），十分钟内即可精准定位病灶！

```cpp
// 一生一芯核心验证范式：Verilator C++ 主循环中基于 dlopen 的 DiffTest 逐指令对拍核心逻辑
void difftest_step_and_check(const CpuArchState &dut_state, paddr_t committed_pc) {
    CpuArchState ref_state{};
    // 1. 若刚退休的指令访问了非幂等外设 MMIO (如读取硬件定时器 CLINT mtime 或串口状态)，
    //    调用 ref_difftest_skip() 将 DUT 结果直接同步给 REF，避免伪失配报错
    if (dut_state.is_mmio_access) {
        ref_difftest_regcpy(&dut_state, DIFFTEST_TO_REF);
        return;
    }

    // 2. 驱动黄金参考模型 (NEMU / Spike .so 动态库) 精确单步执行 1 条指令
    ref_difftest_exec(1);
    ref_difftest_regcpy(&ref_state, DIFFTEST_TO_DUT);

    // 3. 逐寄存器严苛比对：一旦失配，立即转储最近 16 条指令环形日志 (iringbuf) 并冻结波形！
    if (ref_state.pc != dut_state.next_pc ||
        memcmp(ref_state.gpr, dut_state.gpr, sizeof(dut_state.gpr)) != 0) {
        dump_iringbuf_and_ftrace(committed_pc);
        fprintf(stderr, "[DiffTest FAIL] at PC=0x%08x: REF next_pc=0x%08x vs DUT=0x%08x\n",
                committed_pc, ref_state.pc, dut_state.next_pc);
        sim_abort_and_flush_fst(); // 精准保留崩溃现场前后的 FST 波形窗口
    }
}
```

### 4. 从理想内存走向真实硅片总线：AXI4 仲裁、Cache 与 `ysyxSoC`

通过单周期与基础流水线关卡后，你将彻底拔掉“单拍魔法内存”，把处理器接入由包云岗团队按真实流片标准构建的 **`ysyxSoC` 全功能片上系统**（内含标准 **AXI4 / APB 总线交叉开关 Xbar**、16550 UART、SPI Master 控制器、支持 XIP 就地取指的 SPI Flash 模型、PSRAM / SDRAM 颗粒模型与 VGA 帧缓冲）：

- 亲手实现支持突发传输（Burst `ARLEN`/`RLAST`）的 **AXI4 总线主从接口与多通道仲裁器**，严守通道间无死锁握手规范；
- 为克服 SPI Flash 串行取指高达数十拍的恐怖延迟，设计支持直接映射/组相联与 `fence.i` 一致性冲刷的 **I-Cache**、写回式 **D-Cache** 以及动态分支预测器，用真实的指令吞吐率（IPC）与开源综合工具（`Yosys` + `OpenSTA`）评估面积与最高主频收益！

## 自学者通关避坑铁律（血泪经验总结）

!!! danger "一生一芯最致命的翻车原因：跳过基础设施直接猛写 RTL！"
    历届中途卡死放弃的自学者，90% 都犯了同一个错误：觉得写 `sdb` 简易调试器、表达式求值、`iringbuf`（指令环形缓存）、`mtrace`（访存日志）、`ftrace`（函数调用栈缩进日志）和 `dtrace`（外设访问日志）“太像软件活、浪费时间”，恨不得第一天就开写五级超标量流水线和 AXI4 总线。

    **请牢记**：没有 `DiffTest` + 四大 Trace 护航，当你接入 `ysyxSoC` 跑 RT-Thread 遇到栈溢出或总线跨 4KB 边界突发读写错位时，你将面对上亿周期的黑盒彻底崩溃。**前期每花 1 小时打磨验证基础设施，后期至少替你省下 20 小时的通宵盲看波形！**

!!! tip "独立自学者如何高效利用一生一芯公开资料？"
    一生一芯全部讲义文档、视频录像、实验框架仓库（`ysyx-workbench`、`ysyxSoC`、`nvboard`）均在 GitHub 与官网 **100% 永久免费公开**，不报名官方流片考核也完全可以独立自学通关：

    1. 严格阅读讲义中的 **“提问的智慧”与“STFW / RTFM（读手册查芯片规格书）”** 训练——比如配置 UART16550 分频寄存器或 SDRAM 行列预充电状态机时，养成直接翻阅官方英文 Datasheet 时序图的职业习惯；
    2. 语言路线自由选择：想深耕传统工业前端岗可全程用 **SystemVerilog** 实现 `NPC`；想走敏捷芯片与体系结构科研路线，官方同样完整支持用 **Chisel** 完成全部阶段（可与下一节 [UCB Chisel & Chipyard](ucb-chisel-chipyard.md) 完美联动）。

### 一生一芯各阶段里程碑核查清单

- **基础设施与单周期里程碑**：在 `NEMU` 与 `Verilator` 侧均跑通指令环形缓冲区、访存地址越界断言与函数调用栈反解，开启 `DiffTest` 后一次性无失配跑完 `riscv-tests` 与 `AbstractMachine` 全部算术分支测试集，并能在 `NVBoard` 虚拟屏幕上流畅运行打字小游戏或流水灯；
- **总线与外设 SoC 接入里程碑**：严格对照 AMBA AXI4 官方协议手册核查读写通道握手机制——确保 `VALID` 一旦拉高在握手成功前绝不撤回、`READY` 可等待 `VALID` 但 `VALID` 绝不等待 `READY`，处理好非对齐半字/字节写选通掩码（`WSTRB`）以及芯片外设地址空间高低位路由；
- **缓存一致性与系统启动里程碑**：引入指令缓存（I-Cache）与数据缓存（D-Cache）后，重点验证自修改代码与加载新程序场景下的 `fence.i` 指令——必须先将 D-Cache 中修改过的脏缓存行完整写回下级存储，再使 I-Cache 对应有效位失效，最终在 `ysyxSoC` 环境下稳定引导进入实时操作系统命令行并跑出真实主频与面积综合报告。

## 公开资源与开源仓库入口

- **「一生一芯」官方主站与全套阶段讲义文档（最权威的实验手册与学习指南）**：<https://ysyx.oscpu.org/>
- **一生一芯统一实验工作台框架仓库（`ysyx-workbench`，集成 NEMU / AM / NPC 骨架）**：<https://github.com/OSCPU/ysyx-workbench>
- **真实外设级片上系统集成环境（`ysyxSoC`，含 AXI4 Xbar / SPI Flash / SDRAM / UART 模型）**：<https://github.com/OSCPU/ysyxSoC>
- **南京大学 `NVBoard` 开源虚拟 FPGA 开发板仓库（基于 Verilator + SDL2）**：<https://github.com/NJU-ProjectN/nvboard>
- **南大 `NEMU` 指令集模拟器与 `AbstractMachine` 独立上游仓库**：<https://github.com/NJU-ProjectN/nemu> · <https://github.com/NJU-ProjectN/abstract-machine>
