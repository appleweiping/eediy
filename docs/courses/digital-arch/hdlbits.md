# HDLBits 与 Verilator：Verilog 在线刷题与 RTL 硬件思维训练

> - **开课院校 / 授课教师**：多伦多大学（University of Toronto）衍生平台 / Henry Wong
> - **先修要求**：基本布尔代数、组合与时序数字逻辑概念（可与 ETHZ DDCA 或 MIT 6.004 同步并行）
> - **实验与仿真工具栈**：HDLBits 在线波形评测系统（底层基于 Quartus + ModelSim），强烈建议本地配对 `Verilator` + `GTKWave` / `Surfer`
> - **课程难度**：🌟🌟🌟
> - **预计学时**：35–55 小时（180+ 道渐进式 Verilog 实战题 + 本地自建验证平台练习）

## 平台定位：为什么软件程序员初写 Verilog 总在“写灾难”？

很多有 C / Python 背景的学习者第一次写 Verilog 时，大脑仍停留在**顺序指令执行（Sequential Execution）**模式：看到 `for` 循环以为在随时间迭代，看到 `if-else` 以为是分支跳转，随手在同一个 `always` 块里混用 `=` 和 `<=`。结果代码一进综合器，要么炸出满屏组合环路（Combinational Loops）和意外锁存器（Inferred Latches），要么仿真结果和上板行为南辕北辙。

由多伦多大学体系结构博士 Henry Wong 开发的 **HDLBits** 是目前全网最高效的 **Verilog RTL 肌肉记忆训练场**。它包含 **180 余道**由浅入深的硬件电路设计题：提交代码后，后台会自动调用工业级综合与仿真引擎，将你的模块与黄金参考模型（Golden Reference）在全覆盖激励下逐拍比对，一旦出错直接渲染出 **`Yours` vs. `Ref` 对比时序波形图（Timing Diagrams）**——逼着你学会像真正的芯片工程师一样“看波形定位哪一拍采样晚了一周期”。

## 题库进阶路线与核心硬骨头

1. **Verilog 语言机制与向量切片（Verilog Language）**：熟练掌握位拼接 `{a, b}`、重复操作符 `{4{a}}`、向量部分选择 `[msb -: width]`（Indexed Part-Select，写总线字节掩码与移位器极其实用）、参数化模块例化 `generate for`，以及用 `always @(*)` 消灭隐式锁存器的标准范式。
2. **组合逻辑与算术电路（Combinational Logic）**：多路选择器、优先编码器、`casez` 通配符译码、BCD 加法器、百位进位链与卡诺图带无关项（Don't-Care）化简。
3. **时序电路、移位寄存器与计数器（Sequential Logic）**：同步复位 vs. 异步复位触发器、十进制模 N 计数器（如经典的 12 小时制带 AM/PM 翻转数字钟 `Count clock`——检验多级进位使能边界条件的试金石）、线性反馈移位寄存器（LFSR 伪随机序列生成）与康威生命游戏二维元胞自动机（`Conwaylife`）。
4. **有限状态机与协议解析实战（Finite State Machines — 全站精华）**：
   - 清晰辨析 **Moore 型**（输出仅取决于当前状态）与 **Mealy 型**（输出同时取决于当前状态与当前输入，响应快一拍但易传递输入毛刺）状态机；
   - **Lemmings 系列（旅鼠游戏状态机 1–4）**：在行走、转向、掉落、挖掘、摔死等多个正交与抢占条件交织下，训练你如何拆分状态编码与控制优先级而不把状态转移图写成意大利面条；
   - **串行通信协议控制器**：PS/2 鼠标三字节帧同步解析、UART 串行帧起始/数据/奇偶校验/停止位接收器，以及 HDLC 帧标志检测与比特填充剔除。
5. **编写测试平台与找 Bug（Verification: Reading Simulations & Writing Testbenches）**：训练阅读电路故障规范定位 RTL 缺陷，以及手写时钟发生器与测试激励序列。

## 进阶工程实践：跳出网页刷题，搭建本地 `Verilator + GTKWave` 工作流

!!! important "刷完 HDLBits 只是走完 RTL 工程的一半——验证（Verification）才是数字 IC 工程师真正的护城河"
    在网页端刷题时，测试激励都是出题人替你写好的；而在真实项目（如流片或 FPGA 开发）中，**验证代码的工作量往往是 RTL 设计代码的 2–3 倍**。强烈建议从做复杂 FSM 题（如 `Count clock`、`Lemmings4`、串行接收器）开始，在本地同步建立现代开源验证闭环：

```bash
# 1. 使用 Verilator 进行工业级严苛静态 Lint 检查（零容忍位宽不匹配与锁存器）
verilator --lint-only -Wall uart_rx.v

# 2. 编译 C++ 或运行 Cocotb Python 测试平台，开启 FST 高压缩波形追踪
verilator --cc --exe --build --trace-fst -Wall uart_rx.v sim_main.cpp
./obj_dir/Vuart_rx

# 3. 用 GTKWave 或现代 Rust 波形查看器 Surfer 观察状态寄存器与计数器对齐关系
gtkwave waveform.fst
```

### 锤炼出的三条黄金 RTL 铁律

- **打死不靠延迟 `#10` 凑可综合逻辑**：`#` 延迟只存在于测试激励（Testbench）中，综合器会直接无视它。所有硬件节拍推进只能靠时钟边沿与计数器使能（`clk_en`），绝不随意用分频逻辑输出直接驱动其他触发器的 `clk` 端口（会导致严重的时钟树偏斜，FPGA/ASIC 中应一律采用单主时钟 + 单周期脉冲使能 `en`）。
- **两段式或三段式 FSM 洁癖**：将“时序状态寄存器更新（`always @(posedge clk)`）”与“下一状态组合译码逻辑（`always @(*)`）”明确解耦。组合块第一行永远写 `next_state = state;`，彻底杜绝漏分支综合出 Latch 的隐患。
- **看波形永远盯紧时钟上升沿的“建立前瞬间”**：初学者看波形最容易犯的错，是以为时钟上升沿 `posedge clk` 那一瞬间变高的信号在**当前拍**就能被采进去。牢记非阻塞赋值的采样语义——触发器吃进去的是时钟上升沿**到来前一刻**已经稳定的旧值！

## 公开资源与工具链接

- **HDLBits 官方刷题主页与题集目录**：<https://hdlbits.01xz.net/wiki/Problem_sets>
- **Verilator 开源高性能 Verilog/SystemVerilog 仿真与 Lint 引擎**：<https://www.veripool.org/verilator/>
- **GTKWave 经典波形分析工具**：<https://gtkwave.sourceforge.net/>
- **Surfer 现代跨平台波形查看器（支持状态机枚举名映射）**：<https://surfer-project.org/>
- **推荐配套参考书**：Stuart Sutherland, *Verilog and SystemVerilog Gotchas: 101 Common Coding Errors and How to Avoid Them*（避坑圣经）
