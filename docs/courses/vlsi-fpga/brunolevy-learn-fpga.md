# Bruno Levy `learn-fpga`：用纯开源工具链与百元 FPGA 从零手搓 RISC-V SoC

> - **开源作者 / 所属机构**：Bruno Levy（法国国家信息与自动化研究所 Inria 研究主任）
> - **先修要求**：基础数字逻辑、Verilog 基本语法与 C 语言基础（刚刷完 HDLBits 前半程即可无缝衔接）
> - **实验与仿真工具栈**：100% 开源秒级 FPGA 工具栈（`Yosys` + `nextpnr` + `Project IceStorm` / `Project Trellis` / `Project Apicula` + `openFPGALoader` + `Verilator` + `riscv64-unknown-elf-gcc`）
> - **目标低成本开发板**：Lattice `iCEstick` (`iCE40HX1K`)、Radiona `ULX3S` (`ECP5`)、国产矽速 `Sipeed Tang Nano 9K / 20K`（高云 Gowin FPGA）或 Digilent `Arty A7`（纯 `Verilator` 仿真亦可跑通）
> - **课程难度**：🌟🌟🌟
> - **预计学时**：40–65 小时（25+ 节渐进式交互源码教程：从 LED 闪烁一路写到在自研 400 行 Verilog CPU 上跑通 C 语言实时三维光线追踪！）

## 项目定位：告别 60 GB 臃肿商业 IDE，体验“三秒综合上板、亲手点亮自研 CPU”的极致正反馈

很多满怀热情买回第一块 FPGA 开发板的自学者，往往在第一步就被劝退了：花半天下载安装 60 多 GB 的商业闭源套件（Vivado 或 Quartus），面对十几个令人眼花缭乱的 IP 向导弹窗，改一行点灯代码点击综合布局布线要苦等三到五分钟——硬件探索的乐趣在漫长的进度条中被消磨殆尽。

法国 Inria 图形学与几何计算专家 Bruno Levy 在业余痴迷开源硬件后撰写的 **`learn-fpga`（核心子项目 `FemtoRV`）**，是全网最具极客精神、代码可读性极高的 **FPGA 从零造核开源实战教程**。它做到了两件令无数硬件工程师拍案叫绝的事：

1. **全程拥抱全开源、命令行秒级编译的 `OSS CAD Suite` 工具栈**：从 Verilog 源码经 `Yosys` 逻辑综合、`nextpnr` 布局布线到打包烧录进开发板，**全程仅需 3 到 8 秒**，带来媲美写 C 语言 `make && ./run` 的丝滑迭代体验；
2. **极致的硬件极简美学（Minimalist Silicon Craft）**：不借用任何黑盒厂商 IP，在二十余节循序渐进的 Markdown + 源码教程中，带你用**不到 400 行如散文般清晰优美的可综合 Verilog**，从一颗闪烁的 LED 灯一路长成完整的 32 位 RISC-V 处理器家族（**`FemtoRV32`**），外接 SPI OLED 彩屏或 HDMI/VGA，并在仅包含 **1,280 个四输入查找表（LUT4）** 的超迷你 `iCE40HX1K` 芯片上流畅运行用标准 GCC 编译的 **C 语言三维球体光线追踪器（`tinyraytracer`）**！

## 从 Blinker 到 RISC-V SoC 的渐进式进化阶梯

### 第一阶段：从零搭出完整的 `RV32I` 指令集核心（*From Blinker to RISC-V*，共约 25 步）

不同于教科书一上来就扔给你一张密密麻麻的五级流水线全图，Bruno Levy 带你像搭积木一样，**每一步只增加几十行 Verilog 就能立刻在仿真器和真实开发板上看到结果**：

1. **时钟、分频与 UART 串口输出（Step 1 – 6）**：搞懂板载晶振与 PLL 锁相环，手写波特率发生器与 UART 发送移位器，让你的 FPGA 学会向电脑终端打印调试字符；
2. **手工构造硬编码指令 ROM 与 `RV32I` 译码器（Step 7 – 13）**：利用 RISC-V 指令编码高度规整的先天优势，用极简的一热码（One-Hot）布尔表达式在二十行代码内拆解全部 10 种指令格式与 5 种立即数符号扩展拼接；
3. **寄存器堆、共享加减比较 ALU 与单状态机执行环（Step 14 – 20）**：巧妙复用单个 33 位减法器同时搞定 `SUB`、`SLT`/`SLTU` 与六种条件分支比较（`BEQ`/`BNE`/`BLT`/`BGE`/`BLTU`/`BGEU`）——把 LUT 资源压榨到极致；
4. **外设内存映射总线、SPI Flash 就地取指（XIP）与 C 语言工具链闭环（Step 21 – 25）**：编写链接脚本（Linker Script `ld`）与极简启动汇编 `crt0.S`，将超出片上几十 KB BRAM 容量的庞大 C 程序烧进板载几兆字节的廉价 SPI NOR Flash 中，实现硬件状态机自动按需串行拉取指令，接上 SSD1351 SPI OLED 屏幕直接跑起 C 图形渲染与旋转三维网格！

### 第二阶段：`FemtoRV32` 核心动物园——微架构面积与性能（PPA）演进实验场

通关基础教程后，仓库内的 `FemtoRV` 目录为你展示了一套堪称微架构演进标本的 RISC-V 核心家族，每一颗核心都是单个干净独立的 `.v` 文件：

- **`Quark` / `Tachyon`**：极致面积压缩版 `RV32I` 多周期状态机核，专为塞进 1K LUT 迷你 FPGA 设计；
- **`Electron` / `Intermissum` / `Gracilis`**：逐步加入硬件乘除法器扩展（`RV32IM`）、中断陷阱处理（`mstatus`/`mtvec`/`mepc`）以及 **16 位压缩指令集解码器（`RV32IMC`）**——亲眼见证硬件前缀解压模块如何以百余个 LUT 的微小代价换取 25%–30% 的代码体积缩减与 SPI Flash 取指提速；
- **`PetitPipe`**：演进至带单精度硬件浮点单元（**`RV32IMAF` FPU**）与流水线架构，足以在 ECP5（如 `ULX3S`）或 Artix-7 开发板上驱动高分辨率帧缓冲运行复古游戏引擎！

## 极致精简的 Verilog 译码艺术与 4 行全开源上板脚本

阅读 Bruno Levy 的 Verilog 源码是一场视觉享受。下面这段浓缩了 `FemtoRV32` 核心设计哲学的切片，展示了如何利用 RISC-V 符号位恒定在 `instr[31]` 的特性，仅凭极少多路器完成五类立即数译码与单减法器复用比较：

```verilog
// FemtoRV 极简硬件美学示范：充分利用 RISC-V 编码对称性压缩 FPGA LUT 面积
wire isALUreg = (instr[6:0] == 7'b0110011); // rd <- rs1 OP rs2
wire isALUimm = (instr[6:0] == 7'b0010011); // rd <- rs1 OP Iimm
wire isBranch = (instr[6:0] == 7'b1100011); // if (rs1 OP rs2) PC <- PC + Bimm
wire isLoad   = (instr[6:0] == 7'b0000011); // rd <- mem[rs1 + Iimm]
wire isStore  = (instr[6:0] == 7'b0100011); // mem[rs1 + Simm] <- rs2

// 所有符号扩展共享同一个符号位 instr[31]，大幅减少多路器扇出与 LUT 层数！
wire [31:0] Iimm = {{21{instr[31]}}, instr[30:20]};
wire [31:0] Simm = {{21{instr[31]}}, instr[30:25], instr[11:7]};
wire [31:0] Bimm = {{20{instr[31]}}, instr[7], instr[30:25], instr[11:8], 1'b0};
wire [31:0] Uimm = {instr[31], instr[30:12], {12{1'b0}}};

// 仅实例化一个 33 位减法器，同时服务 SUB、SLT、SLTU 以及全部 6 种条件跳转判定！
wire [31:0] aluIn1 = rs1;
wire [31:0] aluIn2 = (isALUreg | isBranch) ? rs2 : Iimm;
wire [32:0] aluMinus = {1'b1, ~aluIn2} + {1'b0, aluIn1} + 33'b1;
wire        LT  = (aluIn1[31] ^ aluIn2[31]) ? aluIn1[31] : aluMinus[32]; // 有符号小于
wire        LTU = aluMinus[32];                                          // 无符号小于 (借位标志)
wire        EQ  = (aluMinus[31:0] == 32'b0);                             // 相等标志
```

配合 `YosysHQ` 打包好的跨平台开源套件 `oss-cad-suite`，从源码直达真实硅片烧录仅需四条透明命令（以开源社区经典的 Lattice iCE40 / 国产高云 Tang Nano 流程为例）：

```bash
# 1. Yosys 开源逻辑综合：将可综合 Verilog 映射为目标 FPGA 的原生 LUT4、进位链与 BRAM 原语
yosys -p "synth_ice40 -top SOC -json soc.json" soc.v femtorv32_quark.v

# 2. nextpnr 时序驱动自动布局布线并自动报告芯片最高合法运行主频 (Fmax)
nextpnr-ice40 --hx1k --package tq144 --json soc.json --pcf icestick.pcf --asc soc.asc

# 3. 打包生成二进制配置比特流并通过通用开源下载器秒级烧录上板！
icepack soc.asc soc.bin
openFPGALoader -b icestick soc.bin
```

## 低成本开源 FPGA 踩坑指南（BRAM 推断与 XIP 性能陷阱）

!!! warning "写错一行复位代码，瞬间撑爆整颗 FPGA 的 LUT 资源！"
    在只有几千个 LUT 的低成本 FPGA 上造 CPU，**寄存器堆（32×32 bit）与片上数据 RAM 必须被 `Yosys` 正确推断为硬件专用嵌入式块存储（Block RAM，如 `SB_RAM40_4K` 或高云 `BSRAM`）**。

    **千万避开的雷区**：硬件物理 BRAM 宏单元**不支持单拍全局清空整块内存的异步/同步复位循环**！如果你在声明 `reg [31:0] mem [0:1023]` 的 `always @(posedge clk)` 块里手欠写了一段 `if (rst) for (i=0; i<1024; i=i+1) mem[i] <= 0;`，`Yosys` 将被迫放弃 BRAM 推断，转而用 **32,768 个离散触发器和海量多路器**去硬拼这块内存——综合耗时瞬间飙升百倍并直接报资源溢出失败！片上 RAM 的初始内容一律通过 `$readmemh("firmware.hex", mem)` 在比特流配置期静态注入。

!!! tip "国产百元级开发板平替选型建议"
    原教程最早针对的 `Lattice iCEstick` 近年价格偏高且容量偏小。国内自学者**强烈推荐选用百元人民币以内的矽速 `Sipeed Tang Nano 9K` 或 `Tang Nano 20K`（国产高云 Gowin FPGA，自带板载 USB 下载器与 HDMI 接口）**，或开源社区口碑极佳的 `ECP5` 开发板（如 `ULX3S` / `Colorlight i5/i9` 魔改板）——`learn-fpga` 仓库内部本身就已经贴心附带了针对 `Tang Nano` 与 `ULX3S` 的移植目录与管脚约束！

### 从零造核到跑通三维图形的实战检查清单

- **资源占用与块存储推断核查**：每次跑完 `Yosys` 逻辑综合，第一时间在终端输出的统计表里检查逻辑查找表（LUT）与块存储（BRAM）消耗量——确认 32 个通用寄存器堆与主数据内存全部落入硬件块存储原语，整颗基础 `RV32I` 核心逻辑占用应稳定在几百到一千余个查找表以内；
- **片外串行闪存就地取指（SPI Flash XIP）边界排障**：当烧录进闪存的 C 语言固件无法启动而片内小汇编测试正常时，先检查闪存分区烧录起始偏移地址（如避开存放 FPGA 自身配置比特流的前段扇区）是否与链接脚本 `FLASH` 段基地址及硬件取指状态机的高位地址偏移严格一致，并核查唤醒闪存脱离深度休眠态的初始化命令字节；
- **裸机 C 栈指针与内存映射外设对齐**：在自写 `crt0.S` 启动代码中务必将栈指针 `sp` 初始化至片上数据 RAM 的合法最高地址末尾；访问串口发送状态位与屏幕控制器时，C 端外设指针必须加上 `volatile` 关键字修饰，防止编译器在开启高阶优化时把硬件状态轮询循环直接当成死代码优化删掉。

## 公开资源与开源工具链入口

- **Bruno Levy `learn-fpga` 官方开源主仓库（含 *From Blinker to RISC-V* 全套教程、`FemtoRV` 核心家族与 C 固件库）**：<https://github.com/BrunoLevy/learn-fpga>
- **YosysHQ `OSS CAD Suite` 一键跨平台开源 FPGA 工具链预编译包（内含 Yosys / nextpnr / Verilator / openFPGALoader / GTKWave）**：<https://github.com/YosysHQ/oss-cad-suite-build>
- **openFPGALoader 通用开源跨平台 FPGA 烧录工具**：<https://github.com/trabucayre/openFPGALoader>
