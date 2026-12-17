# 硬件形式化验证入门：`SymbiYosys`、`SVA` 断言、有界模型检验（BMC）与数学归纳证明

正如计算机科学家 Dijkstra 的名言：“**测试只能证明 Bug 的存在，绝不能证明 Bug 的不存在。**”哪怕你在 [Verilator 与 Cocotb](digital-verilator-cocotb.md) 中跑了一百万拍随机激励全部通过，对于一个 64 位地址总线仲裁器、跨级流水线弹性缓冲器（Skid Buffer）或同步/异步 FIFO 而言，你覆盖到的状态空间也许还不到 $10^{-15}$。许多处理器设计者都有过类似的惨痛经历：仿真跑了三天没问题，上 FPGA 跑真实负载半小时后流水线突然卡死——只因为在“分支预测冲刷（Flush）+ 缓存未命中（Cache Miss）+ 写回反压（Stall）”三个低概率事件在同一拍同时撞上时，握手控制信号漏掉了一个括号。

**硬件形式化验证（Formal Verification）**彻底颠覆了“喂激励看结果”的仿真思维：你不再编写任何一条具体测试向量，而是直接把你的 RTL 电路转化为布尔与位向量数学公式，交给底层的 **SMT 定理求解器（如 `Z3`、`Bitwuzla`、`Yices2`）**去穷举搜索**所有可能的输入组合**。一旦存在哪怕一条长达 17 拍的诡异输入序列能让你声明的安全不变量失效，求解器会在几秒钟内直接把这 17 拍**精确反例波形（Counterexample `.vcd`/`.fst`）**拍在你面前！

---

## 一、 开源形式化验证栈一键安装与三大断言原语

得益于 `Yosys` 生态与 [ZipCPU Formal Verification 课程](../courses/eda-verification/zipcpu-formal-verification.md) 的推广，个人电脑完全不需要昂贵的商业形式化工具（如 JasperGold），安装 **[OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build)** 即可获得开箱即用的 **`SymbiYosys` (`sby`) + `Yosys` + `Bitwuzla`/`Z3`/`Yices2`** 全套引擎。

形式化验证的语言核心只有三个 SystemVerilog 原语：

1. **`assert(...)`（安全断言 / 你要证明的定理）**：电路在任何合法输入下都**绝对不允许违背**的铁律。例如：“当 FIFO 已满且未同时读出时，写指针绝不能越界覆盖旧数据”；“当下游 `m_ready == 0` 反压期间，已发出的 `m_valid` 与 `m_data` 必须保持纹丝不动”。
2. **`assume(...)`（环境假设 / 对上游输入的约束）**：告诉求解器“外部世界不会乱来”的边界条件。例如：要求复位信号在初始第 0 拍必须有效；或者约束上游发送端也必须遵守 AXI 握手协议（一旦拉高 `s_valid` 且 `s_ready == 0`，下一拍不得撤回 `s_valid`）。
3. **`cover(...)`（可达性覆盖 / 防止虚假通过的救命符）**：让求解器故意去寻找一条能够使某个关键业务状态成真的合法波形（Witness Trace），例如：“请给我构造一条先把缓冲区塞满、再排空、再满载吞吐的波形”。

!!! danger "形式化验证第一大陷阱：过度约束导致的“空洞通过（Vacuous Pass）”"
    新手第一次跑 `sby` 看到 `PASS` 最容易犯的致命错误，是不小心写了一条互相矛盾或过严的 `assume`（比如不小心把 `assume(!rst_n)` 写成了永久生效）！既然在你的假设下芯片永远处于复位态，那么“FIFO 绝不会上溢”这个 `assert` 自然在数学上恒真——求解器会秒报 `PASS`，而你的电路其实一行有效逻辑都没跑过！
    **工程铁律：每一个包含 `assert` 的形式化工程，必须同时编写 `cover` 目标并亲眼在波形器里检查 `cover` 生成的示例波形！**只有 `cover` 能跑通正常收发且 `assert` 无违例，证明才真正有效。

---

## 二、 有界模型检验（BMC）vs. 数学 $k$-归纳法（$k$-Induction）

`SymbiYosys` 的 `.sby` 配置文件中最核心的两种证明模式是 `mode bmc` 与 `mode prove`：

- **有界模型检验（Bounded Model Checking, `bmc`）**：从初始复位状态 $S_0$ 出发，将电路在时间轴上展开 $N$ 拍（例如 `depth 20`），用 SMT 求解器严格证明**前 20 个时钟周期内不存在任何输入序列能触发断言失败**。问题在于：如果一个 64 深度的计数器或深 FIFO 要到第 65 拍才会溢出，`depth 20` 的 BMC 就会漏过去！
- **无界数学归纳证明（$k$-Induction, `prove`）**：要想证明电路在 **$t \to \infty$（哪怕运行一百年）都绝对安全**，必须结合数学归纳法：
    1. **归纳基础（Base Case，即 BMC）**：证明从复位态出发连续前 $k$ 拍全都满足断言 $P$。
    2. **归纳递推步（Inductive Step）**：求解器**完全抛开复位起点**，随机任选宇宙中任意一个连续 $k$ 拍（$S_t, S_{t+1}, \dots, S_{t+k-1}$）都满足断言 $P$ 的状态序列，询问：**“第 $t+k$ 拍有没有可能突然违背 $P$？”** 如果不可能，数学归纳闭环达成，电路在无穷时间轴上获得 100% 完备安全证明！

!!! tip "为什么归纳步有时会报出“伪反例（Unreachable Inductive Counterexample）”？"
    在归纳步中，由于求解器可以挑选任意未从复位出发的随机内部寄存器组合作为起点 $S_t$，它可能会挑出一个“真实运行永远不可能进入的非法内部状态”（例如：`count == 0` 但 `full_flag == 1`），然后下一拍立刻把你的断言搞崩。
    解决方法非常简单：**补写一条内部状态一致性断言（Inductive Invariant）**，例如 `assert(full_flag == (count == DEPTH));`。在归纳假设里这条新断言会自动封死非法孤立状态，帮归纳证明瞬间收敛！

---

## 三、 完整可运行实战：数学证明流水线弹性缓冲器（Skid Buffer）绝对不丢数

在高速处理器与 AXI 总线设计中，为了切断组合逻辑反压信号 `ready` 的超长关键路径，必须插入**双寄存器弹性缓冲器（Skid Buffer）**——它是公认手写最容易出极隐蔽边界 Bug 的模块之一。下面我们直接写出内嵌形式化断言的 `skid_buffer.sv` 与 `skid_buffer.sby`。

### 1. 含 `ifdef FORMAL` 验证属性的 `skid_buffer.sv`

注意开源 `Yosys` 原生支持在 `always @(posedge clk)` 中使用零成本的即时断言（Immediate Assertions）结合 `$past()` 历史采样函数，无需任何商业 SVA 许可证：

```systemverilog
module skid_buffer #(
    parameter int DW = 8
) (
    input  logic          clk,
    input  logic          rst_n,
    input  logic          s_valid,
    output logic          s_ready,
    input  logic [DW-1:0] s_data,
    output logic          m_valid,
    input  logic          m_ready,
    output logic [DW-1:0] m_data
);
    logic          skid_valid;
    logic [DW-1:0] skid_reg;

    // 只要备用缓冲槽 skid_valid 还没被占用，上游就可以全速灌入（s_ready 纯寄存器输出，彻底斩断组合反压路径！）
    assign s_ready = !skid_valid;

    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            m_valid    <= 1'b0;
            m_data     <= '0;
            skid_valid <= 1'b0;
            skid_reg   <= '0;
        end else begin
            // 情况 1：备用槽已有暂存数据，且下游本拍终于取走主输出 -> 备用槽晋升为主输出
            if (skid_valid) begin
                if (m_ready) begin
                    m_data     <= skid_reg;
                    m_valid    <= 1'b1;
                    skid_valid <= 1'b0;
                end
            end else begin
                // 情况 2：主输出正忙且下游反压 (m_valid && !m_ready)，此时上游刚好又塞进一拍 -> 紧急刹停进 skid_reg！
                if (m_valid && !m_ready) begin
                    if (s_valid) begin
                        skid_reg   <= s_data;
                        skid_valid <= 1'b1;
                    end
                end else begin
                    // 情况 3：主通道畅通，直通锁存上游输入
                    m_valid <= s_valid;
                    if (s_valid) begin
                        m_data <= s_data;
                    end
                end
            end
        end
    end

`ifdef FORMAL
    reg f_past_valid = 1'b0;
    always @(posedge clk) f_past_valid <= 1'b1;

    // 1. 强制初始第 0 拍必须处于复位状态，确保 $past() 历史引用安全
    always @(*) begin
        if (!f_past_valid) assume(!rst_n);
    end

    // 2. 约束上游激励必须遵守标准 AXI 流握手规则（被反压时不得擅自撤回 valid 或篡改 data）
    always @(posedge clk) begin
        if (f_past_valid && $past(rst_n) && rst_n) begin
            if ($past(s_valid && !s_ready)) begin
                assume(s_valid);
                assume($stable(s_data));
            end
        end
    end

    // 3. 【核心安全定理 A】我们的输出端也必须严格遵守 AXI 流稳定性协议！
    always @(posedge clk) begin
        if (f_past_valid && $past(rst_n) && rst_n) begin
            if ($past(m_valid && !m_ready)) begin
                assert(m_valid);
                assert($stable(m_data));
            end
        end
    end

    // 4. 【核心归纳不变量 B】如果备用槽有数据，主输出槽必定也必须是满的（封死非法孤立归纳态！）
    always @(*) begin
        if (rst_n && skid_valid) begin
            assert(m_valid);
        end
    end

    // 5. 【核心安全定理 C：幽灵记账法证明绝不丢数、绝不窜改顺序】
    reg [1:0] f_inflight;
    always @(posedge clk) begin
        if (!rst_n) begin
            f_inflight <= 2'd0;
        end else begin
            case ({s_valid && s_ready, m_valid && m_ready})
                2'b10: f_inflight <= f_inflight + 2'd1;
                2'b01: f_inflight <= f_inflight - 2'd1;
                default: ;
            endcase
        end
    end
    always @(*) begin
        if (rst_n) begin
            assert(f_inflight == (2'(m_valid) + 2'(skid_valid)));
        end
    end

    // 6. 【可达性 Cover 验证】要求求解器构造一条“从空 -> 双槽塞满刹车 -> 完全排空”的真实运行波形
    always @(posedge clk) begin
        if (f_past_valid && rst_n) begin
            cover($past(skid_valid) && !skid_valid && !m_valid);
        end
    end
`endif
endmodule
```

### 2. `SymbiYosys` 配置文件 `skid_buffer.sby`

将以下内容保存为 `skid_buffer.sby`，同时定义无界归纳证明任务（`prove`）和可达性波形生成任务（`cover`）：

```ini
[tasks]
prove
cover

[options]
prove: mode prove
prove: depth 12
cover: mode cover
cover: depth 15

[engines]
smtbmc bitwuzla

[script]
read -formal skid_buffer.sv
prep -top skid_buffer

[files]
skid_buffer.sv
```

在终端执行一条命令：

```bash
sby -f skid_buffer.sby
```

不到 **1 秒钟**，终端便会输出两行令人安心的汇报：
- `SBY [skid_buffer_prove] DONE (PASS, rc=0)` —— 数学归纳法已经为你证明，无论运行多少亿年、下游反压如何剧烈抖动，这个 Skid Buffer **永远不会违背握手稳定性，且进出事务计数绝对守恒**！
- `SBY [skid_buffer_cover] DONE (PASS, rc=0)` —— 同时在 `skid_buffer_cover/engine_0/trace0.vcd` 下生成了一条清晰的“塞满刹车再排空”示例波形，用 `surfer` 打开一眼即可确认设计完全按预期运转。

---

## 四、 形式化验证的适用边界与工程落地策略

虽然形式化验证在抓控制路径边界漏洞上威力惊人，但它并不是用来取代所有动态仿真的万能银弹——懂得**“什么模块该上 `SymbiYosys`、什么模块该交给 `Cocotb`”**，才是成熟数字芯片工程师的标志：

1. **最适合形式化验证的黄金靶标（控制密集型模块）**：
   流水线弹性缓冲器（Skid Buffer）、同步与跨时钟域异步格雷码 FIFO、多主设备总线轮询仲裁器（Round-Robin Arbiter）、缓存一致性状态机、处理器流水线数据旁路转发（Forwarding）与停顿冲刷（Stall / Flush）控制逻辑。这些模块数据位宽可以参数化缩小（例如把 `DATA_WIDTH` 从 64 位缩小到 4 位，控制路径死锁逻辑完全等价，而状态空间指数级缩小！），SMT 求解器往往在几秒到几十秒内就能给出 100% 穷举数学证明。
2. **不适合直接硬跑无界归纳的模块（复杂算术数据通路）**：
   像 64 位浮点乘法器、大点数 FFT 蝶形网络或密码学哈希压缩函数，其布尔进位链组合爆炸会让通用 SMT 求解器卡死超时。工程上的标准做法是**分而治之（Divide and Conquer）**：把重型算术单元抽象为黑盒或极简流水延迟级，用 `SymbiYosys` 严格证明外围控制握手与流水线寄存器绝不丢拍错位，再用 [Verilator + Cocotb](digital-verilator-cocotb.md) 对接 Python 浮点黄金模型大批量校验算术精度。

---

## 核心参考资料与官方文档

- **SymbiYosys 官方用户手册与 `.sby` 语法参考**：[symbiyosys.readthedocs.io](https://symbiyosys.readthedocs.io/)
- **OSS CAD Suite 每日构建二进制包（含 Yosys / SymbiYosys / Bitwuzla / Z3）**：[github.com/YosysHQ/oss-cad-suite-build](https://github.com/YosysHQ/oss-cad-suite-build)
- **Dan Gisselquist (ZipCPU) 开源硬件形式化验证系列教程**：[zipcpu.com/tutorial](https://zipcpu.com/tutorial/)
