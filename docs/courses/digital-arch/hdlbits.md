# HDLBits 与 Verilator：Verilog 在线刷题与 RTL 硬件思维训练

> - **开课院校 / 授课教师**：多伦多大学（University of Toronto）衍生公开训练平台 / Henry Wong
> - **先修要求**：基本布尔代数、组合与时序数字逻辑概念（非常适合与 ETHZ DDCA 或 MIT 6.004 第一周起同步并行）
> - **实验与仿真工具栈**：HDLBits 在线波形自动评测系统（后台集成 Quartus 综合 + ModelSim 仿真），强烈建议本地同步配对 `Verilator` + `Surfer` / `GTKWave`
> - **课程难度**：🌟🌟🌟
> - **预计学时**：35–55 小时（180+ 道渐进式可综合 Verilog 实战题 + 本地自校验测试平台构建训练）

## 平台定位：为什么软件背景初学者写 Verilog 总在“制造电路灾难”？

几乎所有习惯了 C、Python 或 Rust 的学习者第一次动手写 Verilog 时，大脑仍深陷在**顺序指令执行（Sequential Execution）**的惯性里：看到 `for` 循环以为电路在随时间一步步迭代，看到 `if-else` 以为是 CPU 分支跳转，随手在同一个 `always` 块里混用阻塞赋值（`=`）与非阻塞赋值（`<=`），甚至企图用分频器的逻辑输出去驱动下游触发器的时钟引脚。这类代码一旦送进真实 FPGA 或 ASIC 综合工具，轻则炸出满屏组合反馈环路（Combinational Loops）和意外透明锁存器（Inferred Latches），重则出现“行为仿真貌似跑通、上板运行随机死机”的严重事故。

由多伦多大学体系结构博士 Henry Wong 打造的 **HDLBits** 是目前公认最高效的 **Verilog RTL 空间并发思维与肌肉记忆训练场**。全站精心编排了 **180 余道**由浅入深的电路设计题：每次提交代码后，服务器后台会调用真实的工业逻辑综合与周期级仿真引擎，将你的电路网表与黄金参考电路（Golden Reference）在边界与随机激励下逐拍比对；一旦某拍输出不一致，网页会直接渲染出对齐的 **`Yours` vs. `Ref` 时序对比波形图（Timing Waveforms）**——逼着你彻底戒掉“靠 `printf` 猜逻辑”的软件习惯，学会像真正的数字芯片工程师一样盯紧时钟上升沿定位哪一根控制线晚了一拍或早了一拍。

## 题库进阶路线与核心硬骨头拆解

1. **Verilog 语言向量切片与空间例化（Verilog Language）**：熟练掌握位拼接 `{a, b}`、符号位扩展重复操作符 `{{16{in[15]}}, in}`、**动态索引部分选择 `[base +: width]` / `[msb -: width]`**（编写总线字节通道掩码与桶形移位器时的利器）、`generate for` 参数化空间硬件复制，以及利用 `always @(*)` 默认值消除隐式锁存器的标准范式。
2. **组合逻辑与高速算术通路（Combinational Logic）**：多路选择器树、带 `casez` 通配符的优先编码器、行波进位与进位选择加法器（Carry-Select Adder）、100 位 BCD 级联加法器，以及含无关项（Don't-Care）的卡诺图逻辑最小化。
3. **时序计数器、移位寄存器与元胞自动机（Sequential Logic）**：同步复位 vs. 异步复位触发器、多级十进制 BCD 使能链计数器（其中经典的 **12 小时制数字钟 `Count clock`** 要求同时处理 `11:59:59 -> 12:00:00` 翻转 AM/PM 与 `12:59:59 -> 01:00:00` 不翻转的嵌套进位边界，是检验多级同步使能链是否严密的试金石）、Galois 线性反馈移位寄存器（LFSR 伪随机序列生成）以及 16×16 环形边界康威生命游戏二维网格并发更新（`Conwaylife`）。
4. **有限状态机与真实串行协议解析（Finite State Machines — 核心重头戏）**：
   - 彻底厘清 **Moore 型**（输出仅由当前状态寄存器决定，时序干净无输入毛刺穿透）与 **Mealy 型**（输出同时取决于当前状态与当前输入，响应提前一拍但可能将输入毛刺直接传向下游）的硬件结构与波形节拍差异；
   - **Lemmings 旅鼠状态机系列（`Lemmings1` – `Lemmings4`）**：在左右行走、撞墙转向、悬空掉落（暂存原方向）、挖掘地面以及超过 20 拍落地摔死（Splat 终态锁定）等多个正交与抢占条件交织下，训练如何合理正交拆分状态寄存器与下落计数器，避免写出上百个状态纠缠不清的脆弱代码；
   - **真实物理层通信控制器**：PS/2 鼠标三字节报文帧同步、UART 串行异步接收器（起始位检测、比特周期计数采样、奇偶校验与停止位容错恢复），以及 HDLC 同步帧标志识别与比特填充（Bit Destuffing）状态机。
5. **读波形排障与测试激励编写（Verification: Reading Simulations & Writing Testbenches）**：根据错误模块波形反推 RTL 缺陷，并练习手写时钟发生器与多拍激励序列。

## 工业级可综合两段式 FSM 与本地 `Verilator` 验证闭环

!!! important "刷通网页题库只是走完 RTL 工程的一半——自建自动化验证平台才是数字 IC 的真正护城河"
    在 HDLBits 网页端，完备的边界激励是出题人替你写好的；而在真实 FPGA 或流片项目中，**验证代码（Testbench & Assertions）的工作量往往占到整个前端工程的 60%–70%**。强烈建议从攻克 `Count clock`、`Lemmings4` 与 `UART` 状态机开始，将代码同步放到本地 `Verilator` 中建立严苛的静态检查与波形回归习惯。

下面给出一个遵循现代可综合规范、零锁存器隐患且采用**单主时钟 + 单拍波特率采样使能（绝不用逻辑分频伪造子时钟！）**的 UART 接收核心 FSM 骨架及本地命令流：

```verilog
// 标准两段式可综合 FSM 骨架：时序状态寄存器与组合下一状态译码严格分离
module uart_byte_fsm (
    input  wire       clk,
    input  wire       rst,        // 同步高有效复位
    input  wire       sample_en,  // 单周期波特率中点采样使能脉冲（严禁用分频信号当 clk！）
    input  wire       rx_sync,    // 已经过两级触发器同步后的串行输入线
    output reg  [7:0] rx_data,
    output reg        rx_done
);
    localparam [1:0] S_IDLE  = 2'd0,
                     S_DATA  = 2'd1,
                     S_STOP  = 2'd2;

    reg [1:0] state, next_state;
    reg [2:0] bit_idx, next_bit_idx;
    reg [7:0] shift_reg, next_shift_reg;

    // 1. 纯组合下一状态与数据通路译码：顶部先赋默认值保持原态，彻底消灭隐式 Latch
    always @(*) begin
        next_state     = state;
        next_bit_idx   = bit_idx;
        next_shift_reg = shift_reg;
        rx_done        = 1'b0;

        if (sample_en) begin
            case (state)
                S_IDLE: begin
                    if (!rx_sync) begin // 检测到低电平起始位
                        next_state   = S_DATA;
                        next_bit_idx = 3'd0;
                    end
                end
                S_DATA: begin
                    next_shift_reg = {rx_sync, shift_reg[7:1]}; // LSB 优先右移装入
                    if (bit_idx == 3'd7) next_state = S_STOP;
                    else                 next_bit_idx = bit_idx + 3'd1;
                end
                S_STOP: begin
                    if (rx_sync) rx_done = 1'b1; // 停止位高电平校验通过，单拍拉高完成脉冲
                    next_state = S_IDLE;
                end
                default: next_state = S_IDLE;
            endcase
        end
    end

    // 2. 纯时序状态更新：仅敏感于主时钟上升沿，一律使用非阻塞赋值 <=
    always @(posedge clk) begin
        if (rst) begin
            state     <= S_IDLE;
            bit_idx   <= 3'd0;
            shift_reg <= 8'd0;
        end else begin
            state     <= next_state;
            bit_idx   <= next_bit_idx;
            shift_reg <= next_shift_reg;
        end
        if (rx_done) rx_data <= shift_reg;
    end
endmodule
```

在本地终端中用三条命令跑通工业级静态检查与高速波形导出：

```bash
# 1. 开启全量警告做严苛静态 Lint（零容忍位宽截断、未声明连线与锁存器）
verilator --lint-only -Wall uart_byte_fsm.v

# 2. 编译 C++ 自校验测试台并开启高压缩 FST 波形追踪
verilator --cc --exe --build --trace-fst -Wall uart_byte_fsm.v tb_uart.cpp
./obj_dir/Vuart_byte_fsm

# 3. 使用现代波形查看器 Surfer 或 GTKWave 检查时钟上升沿建立前瞬间的采样对齐
surfer waveform.fst
```

### 刷完 HDLBits 必须刻入骨髓的三条看波形排障法则

- **永远看时钟上升沿“紧邻左侧”的旧值**：新手对波形错位一拍最经典的误判，就是盯着 `posedge clk` 竖线那一瞬间刚刚跳变上去的新电平。记住非阻塞赋值（`<=`）的物理触发器采样语义——**触发器在 `posedge clk` 锁存进去的，永远是上升沿到来前已经稳定建立的那一拍旧值**！
- **绝不用 `#10` 延迟或逻辑门分频时钟写可综合模块**：`#` 延迟会被综合器直接剥离；分频一律写成主时钟域下的模 $N$ 计数器产生单拍脉冲 `sample_en`。
- **遇到状态机跑飞，先查多条件分支的互斥与抢占优先级**：像 `Lemmings4` 中“落地瞬间既撞墙又满足 20 拍摔死阈值”这类并发边界，用清晰的 `if / else if` 抢占层级表达，远比平铺混杂的状态编码更容易一次写对。

### 推荐高效率二刷与本地验证通关清单

- **第一阶段（基础语法与算术，约 10 小时）**：一口气扫完基础向量、模块例化与组合算术章节，强制自己不写任何多余的临时过程变量，熟练使用部分位选择运算符 `[base +: width]` 与 `generate` 循环生成百位加法链；
- **第二阶段（复杂计数器与移位阵列，约 12 小时）**：重点死磕 12 小时数字钟 `Count clock` 与二维生命游戏 `Conwaylife`。做数字钟时先把秒、分、时每一级的进位使能写成独立的单行 `assign` 布尔线网，确认 `11 -> 12` 与 `12 -> 01` 的跳变时刻绝不发生半拍错位；
- **第三阶段（状态机协议与本地自校验回归，约 20 小时）**：把 `Lemmings4`、PS/2 报文同步、UART 串口接收器以及 HDLC 比特填充剔除四道综合大题全部移植到本地 `Verilator` 工程中，手写覆盖帧错误、半途异步复位以及连续背靠背数据帧的 C++ 随机测试激励，达到零警告、波形一次全绿。

## 公开资源与工具链接

- **HDLBits 官方在线刷题主页与完整题集目录**：<https://hdlbits.01xz.net/wiki/Problem_sets>
- **Verilator 开源高性能 Verilog/SystemVerilog 仿真与静态 Lint 引擎**：<https://www.veripool.org/verilator/>
- **Surfer 现代跨平台开源波形查看器（支持 FSM 状态枚举名自动反标）**：<https://surfer-project.org/>
- **GTKWave 经典数字波形分析工具**：<https://gtkwave.sourceforge.net/>
- **推荐配套避坑参考书**：Stuart Sutherland, *Verilog and SystemVerilog Gotchas: 101 Common Coding Errors and How to Avoid Them*（详尽剖析仿真与综合语义不一致的经典工程陷阱手册）
