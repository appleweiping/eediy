# ZipCPU SystemVerilog 形式化验证实战（Formal Verification with SymbiYosys）

> - **课程作者 / 开源社区**：Dan Gisselquist（`ZipCPU` 创始人、资深数字硬件与军工级 FPGA 形式化验证工程师）
> - **先修要求**：扎实掌握 Verilog / SystemVerilog 可综合 RTL 设计（有限状态机、流水线 `VALID`/`READY` 握手与同步 FIFO）
> - **实验与仿真工具栈**：`SymbiYosys` (`sby`)、`Yosys`、`Z3` / `Bitwuzla` / `Yices2` SMT 求解器、`ABC`、`Verilator`、`GTKWave`（全程 100% 开源秒级运行！）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：55–75 小时（12 节递进式公开讲义与配套练习：从组合计数器一路证明到流水线 Skid Buffer、跨时钟域握手与无死锁 AXI-Lite 总线从机）

## 课程定位：为什么跑了十亿周期的随机仿真，依然抓不住让总线锁死的那一拍？

每一个写过 AXI 总线接口、异步 FIFO 或多级流水线背压（Backpressure）的数字工程师都经历过这种噩梦：你在 `Verilator` 或 `CocoTB` 里写了自以为很完备的随机激励测试台，连续跑了一整夜全部绿灯通过；结果代码一烧进 FPGA 上板跑真实业务流量，每隔四十分钟整个片上总线就彻底挂死（Bus Hang），逻辑分析仪连触发现场都抓不到。

原因极其朴素：**对于一个仅有 64 个状态寄存器、每拍接收 32 位输入的普通外设，跑 20 拍的可能路径总数高达 $2^{640}$ 条——哪怕全世界的服务器一起跑动态仿真跑上十亿年，采样覆盖到的状态空间连沧海一粟都算不上。**

由 **Dan Gisselquist** 编写并持续开源维护的 **ZipCPU Formal Verification Tutorial**，是整个开源芯片社区公认最接地气、工程含金量极高的硬件形式化验证实战教程。它不讲学院派玄虚的模态逻辑公理，而是直接教你用开源工具 **`SymbiYosys`** 在短短 **3 到 15 秒钟**内，用 SMT 数学求解器穷尽所有合法输入序列，要么给出 **100% 永不违例的数学归纳证明（Q.E.D.）**，要么直接吐出一份**只有 7 个时钟周期的最短必现 `.vcd` 崩溃反例波形**，让你打开 `GTKWave` 三十秒定位 Bug 根源！

---

## 核心技术精髓：从 `f_past_valid` 到 $k$-归纳与 AXI 无死锁证明

### 1. `assert`、`assume` 与 `cover` 的黄金三角铁律

在形式化验证中，你不再编写给特定输入信号翻转的 `initial begin #10 ... end` 测试脚本，而是直接用三条原语定义数学契约：

- **`assume(...)`（约束外部环境）**：告诉求解器“上游主机必须遵守总线协议”——例如一旦上游拉高 `i_valid` 且本模块 `o_ready == 0`，上游在下一拍绝不允许撤回 `i_valid` 或篡改 `i_data`。
- **`assert(...)`（证明本模块不变量）**：要求求解器在所有满足 `assume` 的输入宇宙中，千方百计寻找哪怕一条能让 `assert` 失败的轨迹——例如证明 FIFO 计数器绝不溢出、握手绝不丢包或重复采样。
- **`cover(...)`（证明状态可达性，破除“空真证明”陷阱！）**：这是无数新手翻车的地方！如果你不小心把两条 `assume` 写成了互相矛盾的条件（例如无意间锁死了复位信号恒为 1），求解器会发现合法输入集合为空集，于是**所有 `assert` 都在 0.1 秒内全部显示 `PASS`（空真通过 Vacuous Pass）**！Dan Gisselquist 反复强调：**没有任何一个形式化验证模块在没写出能成功跑通完整事务并生成波形的 `cover()` 语句前，有资格宣称通过了验证！**

### 2. 初学者必踩第一坑：`$past()` 的零时刻未定义陷阱与 `f_past_valid`

当你想描述“如果上一拍请求有效，这一拍应答必须拉高”时，很自然会写 `if ($past(i_req)) assert(o_ack);`。然而在形式化检验的第 0 拍（初始时刻），根本不存在“第 -1 拍”！在没有守卫的情况下，SMT 求解器有权为第 0 拍的 `$past(...)` 任意捏造一个恶意的布尔值，直接伪造出根本不可能在真实上电复位后发生的假违例！

ZipCPU 教程给出了成为开源芯片行业标准惯用法的 **`f_past_valid` 守卫寄存器范式**：

1. 定义 `reg f_past_valid = 1'b0;`，并在第一个时钟沿无条件置为 `1'b1`；
2. 在 `!f_past_valid`（第 0 拍）时，强制 `assume(i_rst)` 确保电路从确定的复位初态出发；
3. 所有引用 `$past()`、`$rose()`、`$fell()`、`$stable()` 的断言，一律置于 `if (f_past_valid)` 保护之下！

### 3. 有界模型检验（BMC） vs. $k$-归纳法（$k$-Induction）与状态空间加固

- **有界模型检验（BMC, Bounded Model Checking）**：从复位初态出发，穷尽前 $k$（如 $k=20$）拍内的所有输入组合。如果一个 32 位定时器要在第 $2^{32}$ 拍才溢出触发 Bug，20 拍的 BMC 根本够不着它。
- **$k$-归纳法（无界全时间轴证明！）**：就像数学归纳法分两步：
  1. **基础步（Base Case）**：用 BMC 证明从复位态出发的前 $k$ 拍断言恒成立；
  2. **归纳步（Inductive Step）**：**不从复位态出发**，而是让求解器从**任意一个连续 $k$ 拍都满足所有断言的任意状态**出发，证明第 $k+1$ 拍断言必然也成立！
- **为什么明明正确的 RTL 经常过不了归纳步？** 因为求解器在归纳步的第 1 拍可以捏造出一个“虽然前 $k$ 拍没立刻爆炸、但在真实正常运行中永远不可能到达的非法内部状态”（例如独热码状态机同时有两个比特为 1，或者 FIFO 读写指针差值大于实际深度）！教程手把手教你如何看着归纳步失败的 `.vcd` 波形，补充诸如 `assert($onehot(state))` 和 `assert(fill_cnt == wptr - rptr)` 的**内部状态不变量（State Invariants）**，一举完成跨越无穷时钟周期的完整证明。

### 4. 工业高危模块实战：流水线 Skid Buffer、CDC 与无死锁 AXI-Lite

课程后半程直击数字 IC 最容易出事故的三大硬骨头：

- **流水线弹性缓冲器（Skid Buffer）**：为了切断长流水线中 `READY` 背压信号的纯组合逻辑穿透路径（参考前节 STA 时序收敛），必须在级间插入双寄存器 Skid Buffer——形式化证明它在全速吞吐、突然刹停与恢复时既不丢数也不重发；
- **AXI-Lite 总线从机防死锁验证**：很多工程师（甚至部分大厂早期官方参考 IP 代码！）写的 AXI-Lite 从机假设 `AWVALID`（写地址）和 `WVALID`（写数据）总是同一拍到达；一旦主控先发了写地址、隔两拍才发写数据，或者在读响应 `RREADY` 背压时又连续压入新请求，从机计数错乱就会直接把整个 SoC 总线永久挂死！通过形式化统计在途未完成事务数（Outstanding Counters），几秒钟就能把隐藏十年的 AXI 协议漏洞揪个底朝天。

---

## 动手实验：用开源 Verilog + `SymbiYosys` 完整证明一颗流水线 Skid Buffer

Yosys 开源版原生支持可综合 Verilog 内嵌立即断言（`assume` / `assert` / `cover`）。将以下两个文件保存在同一目录，执行 `sby -f skidbuffer.sby`，5 秒内即可完成有界检验、无穷周期 $k$-归纳证明以及满载背压可达性波形生成：

```verilog
// File: skidbuffer.v  ---  Zero-combinational-ready-path pipeline skid buffer
`default_nettype none
module skidbuffer #(parameter DW = 8) (
    input  wire          clk,
    input  wire          rst,
    input  wire          i_valid,
    output wire          o_ready,
    input  wire [DW-1:0] i_data,
    output reg           o_valid,
    input  wire          i_ready,
    output reg  [DW-1:0] o_data
);
    reg          r_valid = 1'b0;
    reg [DW-1:0] r_data  = {DW{1'b0}};

    // Upstream ready whenever overflow skid register is empty
    assign o_ready = !r_valid;

    always @(posedge clk) begin
        if (rst) begin
            r_valid <= 1'b0;
            o_valid <= 1'b0;
        end else begin
            // Spill incoming item into skid register if downstream stalls
            if ((i_valid && o_ready) && (o_valid && !i_ready)) begin
                r_valid <= 1'b1;
                r_data  <= i_data;
            end else if (i_ready) begin
                r_valid <= 1'b0;
            end

            // Drive downstream output stage
            if (!o_valid || i_ready) begin
                o_valid <= r_valid || (i_valid && o_ready);
                if (r_valid)
                    o_data <= r_data;
                else if (i_valid && o_ready)
                    o_data <= i_data;
            end
        end
    end

`ifdef FORMAL
    reg f_past_valid = 1'b0;
    always @(posedge clk) f_past_valid <= 1'b1;

    // 1. Force clean reset on cycle 0
    always @(*) if (!f_past_valid) assume(rst);

    always @(posedge clk) begin
        if (f_past_valid && !$past(rst) && !rst) begin
            // 2. Assume upstream obeys AXI-Stream stability under stall
            if ($past(i_valid && !o_ready)) begin
                assume(i_valid);
                assume($stable(i_data));
            end
            // 3. Assert OUR downstream output obeys AXI-Stream stability!
            if ($past(o_valid && !i_ready)) begin
                assert(o_valid);
                assert($stable(o_data));
            end
            // 4. Assert no data drop when overflow skid drains to output
            if ($past(r_valid && i_ready))
                assert(o_valid && (o_data == $past(r_data)));
        end
        // 5. Key state invariant needed for k-induction:
        // Skid register can NEVER be occupied if output stage is empty!
        if (!rst && r_valid)
            assert(o_valid);

        // 6. Cover full backpressure & recovery cycle (anti-vacuity check!)
        if (f_past_valid && !rst)
            cover($past(r_valid) && !r_valid && o_valid && i_ready);
    end
`endif
endmodule
```

配套的 `skidbuffer.sby` 配置文件仅需十余行：

```ini
[tasks]
prove
cover

[options]
prove: mode prove
prove: depth 12
cover: mode cover
cover: depth 16

[engines]
smtbmc z3

[script]
read -formal skidbuffer.v
prep -top skidbuffer

[files]
skidbuffer.v
```

试着注释掉上面第 5 条状态不变量 `if (!rst && r_valid) assert(o_valid);` 再跑一次 `sby -f skidbuffer.sby prove`，你将立刻亲眼看到 BMC 基础步通过、而 $k$-归纳步报错吐出一条捏造了 `r_valid=1, o_valid=0` 非法初态的 `.vcd` 反例波形——一秒钟就能领悟什么叫“归纳不变量加固”！

---

## 形式化验证避坑准则

!!! warning "写形式化属性时必须死守的两条铁律"
    - **永远只 `assume` 输入端口，永远只 `assert` 内部信号与输出端口**：绝对禁止对本模块自己驱动的寄存器或输出信号写 `assume(o_ready == 1)` 或 `assume(fifo_cnt <= DEPTH)`！一旦你 `assume` 了内部状态，你不是在验证电路没有 Bug，而是在命令求解器“凡是会触发我代码 Bug 的输入激励，一律禁止喂给我的模块”，这会直接制造 100% 虚假的安全感。
    - **对大位宽数据通路做参数缩减证明**：SMT 求解器对控制逻辑极快，但如果你证明一个深度 4096、位宽 512-bit 的 FIFO，状态展开会无谓消耗内存。形式化验证时通过 `.sby` 的 `chparam -set DW 4 -set DEPTH 8` 将位宽缩到 4-bit，控制握手与指针回绕边界的数学完备性与 512-bit 完全等价，而证明耗时能从十分钟骤降到 2 秒！

---

## 公开资源与官方链接

- **ZipCPU SystemVerilog 形式化验证完整公开课主页（含全部讲义幻灯片、练习题与 AXI 总线专题长文）**：<https://zipcpu.com/tutorial/>
- **ZipCPU 形式化验证与 AXI 开源 IP 代码仓库**：<https://github.com/ZipCPU/wb2axip>
- **SymbiYosys (`sby`) 官方开源形式化验证前端文档与源码**：<https://symbiyosys.readthedocs.io/>
