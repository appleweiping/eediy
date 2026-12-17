# 数字 RTL 极速仿真与 `Cocotb` Python 敏捷验证

在国内许多高校的《数字逻辑》与《计算机组成原理》实验课上，学生为了看一个 30 行同步计数器或流水线加法器的波形，往往要被迫安装四五十 GB 的商业 FPGA IDE，手写一段充斥着 `#10 a = 1; #10 b = 0;` 的原始 Verilog Testbench，每次改一行代码点击“Run Behavioral Simulation”都要干等一分钟，最后还要在密密麻麻的红绿波形线里靠肉眼数格子来判断结果对不对。

这种低效的工作方式在设计五级流水线 RISC-V 处理器（如 [Cornell ECE 4750](../courses/digital-arch/cornell-ece4750.md) 或 [一生一芯 YSYX](../courses/vlsi-fpga/ysyx-oscpu.md)）、DMA 控制器或 DSP 滤波器时会彻底失灵——**人眼不可能在十万个时钟周期里盯出某一次罕见的总线反压（Backpressure）丢数 Bug**。现代开源硬件社区与芯片设计团队的前端敏捷验证标准答案是：**`Verilator` 编译级 C++ 极速仿真 + `Surfer`（`.fst` 压缩波形）+ `Cocotb` Python 协程与黄金模型（Golden Model）自动化自检**。

---

## 一、 为什么用 `Verilator` + `Surfer` 替代传统事件驱动仿真器？

传统的 Verilog 仿真器（如早期的解释型仿真器或重型 GUI 内置仿真器）采用细粒度事件队列调度，支持非综合的 `#3.5` 门延迟语法，代价是运行极慢。而 **[Verilator](https://www.veripool.org/verilator/)** 走了一条截然不同的工程路线：

1. **直接编译为多线程优化的周期精确 C++ 模型**：`Verilator` 将你的可综合 SystemVerilog 代码静态调度并转译为紧凑的 C++ 类，经 `g++ -O3` 编译后，单核每秒即可跑完数十万至数百万个处理器时钟周期，比传统解释型仿真快出一个到两个数量级，甚至能直接在仿真出的 RISC-V 核上启动 Linux 内核或跑 CoreMark 基准测试。
2. **严苛到像素级的静态 Linter（零成本抓出 80% 低级硬件 Bug）**：写完任何 `.sv` 模块的第一秒，无需写任何测试台，先跑一条静态检查命令：
   ```bash
   verilator --lint-only -Wall -Wextra rtl/axis_mac.sv
   ```
   它会立刻帮你揪出：**分支未写全意外推断出的透明锁存器（`LATCH`）**、**时序块误用阻塞赋值（`BLKSEQ`）**、**32 位信号赋给 16 位端口的隐式高位截断（`WIDTHTRUNC`）** 以及未驱动悬空线网。养成 **“`-Wall` 零警告才准进仿真”** 的洁癖，能省下后面上板调几个通宵的冤枉时间。
3. **用 `.fst` 格式配合 `Surfer` 秒开 GB 级波形**：千万不要在跑长仿真时导出古老的纯文本 `.vcd`（Value Change Dump）格式——几百万周期轻松膨胀到 10 GB！一律在 `Verilator` 中开启 **`--trace-fst`**（Fast Signal Trace 二进制高压缩格式，体积缩小 `20~50` 倍），并用基于 Rust 编写的现代跨平台波形查看器 **[Surfer](https://surfer-project.org/)**（或经典的 [GTKWave](https://gtkwave.sourceforge.net/)）秒开定位。

```bash
# Ubuntu 24.04 / WSL2 一键安装极速验证工具链
sudo apt update && sudo apt install -y verilator iverilog gtkwave
pip install cocotb cocotb-bus pytest numpy
# 安装现代波形查看器 Surfer (也可直接下载官方预编译二进制包)
cargo install --locked surfer
```

---

## 二、 `Cocotb` Python 敏捷验证 vs. 传统 SystemVerilog Testbench

在芯片工业界，超大型 SoC 验证广泛使用基于 SystemVerilog 的 **UVM（Universal Verification Methodology）**，但 UVM 动辄几千行的样板工厂类（Factory / Sequence / Driver / Scoreboard）对个人学习者和中小型模块验证而言负担极重。

**[Cocotb](https://www.cocotb.org/)（Coroutine-based Cosimulation Testbench）** 通过标准 VPI/VHPI 仿真接口，将你的 RTL 模块直接挂载进 Python 进程中：

| 验证维度 | 传统手写 Verilog Testbench | `Cocotb` + `pytest` 现代验证流 |
| --- | --- | --- |
| **测试激励生成** | 只能写死固定向量或用简陋的 `$urandom` | 直接调用全套 Python 生态：随机生成带随机气泡与反压（Valid/Ready Stall）的数据包、真实图像像素或音频采样 |
| **黄金参考模型（Golden Model）** | 很难在 Verilog 里手写浮点 FFT、矩阵乘法或加密标准来对标 | **10 行 `NumPy` / `SciPy` / `PyCryptodome` 代码直接算出精确预期输出**，逐拍自动 `assert` 比对，错一比特立刻抛异常停机！ |
| **并发协议驱动** | `fork ... join` 语法繁琐，字符串与文件解析极其痛苦 | 使用原生 Python `async def` 与 `await RisingEdge(clk)` 协程，发送端、接收端反压协程与监控计分板（Scoreboard）清晰解耦 |

---

## 三、 完整可运行实战：带 Valid/Ready 握手的流水线乘累加器验证

下面给出一个从 **可综合 SystemVerilog 模块 -> Python 协程随机反压验证台 -> 一键运行命令** 的完整自包含工程案例。

### 1. 被测硬件模块 `rtl/axis_fir_tap.sv`

这是一个典型的带 AXI-Stream 风格 `valid/ready` 双向握手的流式线性变换单元（计算 $y = a \cdot x + b$），最容易在下游 `m_ready` 突然拉低反压时发生丢数或重复采样 Bug：

```systemverilog
module axis_linear_mac #(
    parameter int WIDTH = 16
) (
    input  logic                    clk,
    input  logic                    rst_n,
    // 上游输入握手接口
    input  logic                    s_valid,
    output logic                    s_ready,
    input  logic signed [WIDTH-1:0] s_x,
    input  logic signed [WIDTH-1:0] s_a,
    input  logic signed [WIDTH-1:0] s_b,
    // 下游输出握手接口
    output logic                    m_valid,
    input  logic                    m_ready,
    output logic signed [2*WIDTH:0] m_y
);
    // 当输出寄存器为空，或下游本拍正好取走数据时，允许接收新数据（零气泡单级流水）
    assign s_ready = !m_valid || m_ready;

    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            m_valid <= 1'b0;
            m_y     <= '0;
        end else if (s_ready) begin
            m_valid <= s_valid;
            if (s_valid) begin
                m_y <= (2*WIDTH+1)'(s_x * s_a) + (2*WIDTH+1)'(s_b);
            end
        end
    end
endmodule
```

### 2. `Cocotb` 随机反压与黄金模型自检脚本 `test_axis_mac.py`

注意我们如何在 Python 中开启**上游随机断流（气泡）+ 下游随机反压（Stall）**，同时与 Python 精确整数黄金模型做 500 笔交易的逐笔自动化核对：

```python
import random
from collections import deque
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, ReadOnly

async def reset_dut(dut):
    dut.rst_n.value = 0
    dut.s_valid.value = 0
    dut.m_ready.value = 0
    dut.s_x.value = 0
    dut.s_a.value = 0
    dut.s_b.value = 0
    for _ in range(4):
        await RisingEdge(dut.clk)
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

async def random_backpressure_driver(dut):
    """在每个时钟沿随机翻转下游 m_ready，专门拷打流水线握手停顿边界！"""
    while True:
        dut.m_ready.value = random.choice([0, 1, 1])
        await RisingEdge(dut.clk)

@cocotb.test()
async def test_randomized_handshake_mac(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset_dut(dut)
    cocotb.start_soon(random_backpressure_driver(dut))

    expected_queue = deque()
    num_transactions = 500

    # 启动独立接收校验协程（Scoreboard Monitor）
    async def monitor_outputs():
        received = 0
        while received < num_transactions:
            await ReadOnly()
            if int(dut.m_valid.value) == 1 and int(dut.m_ready.value) == 1:
                got = dut.m_y.value.signed_integer
                exp = expected_queue.popleft()
                assert got == exp, f"第 {received} 笔数据不匹配: RTL={got}, Golden={exp}"
                received += 1
            await RisingEdge(dut.clk)

    monitor_task = cocotb.start_soon(monitor_outputs())

    # 主驱动协程：随机插入上游空闲气泡并压入随机有符号测试向量
    sent = 0
    while sent < num_transactions:
        if random.random() < 0.75:
            x = random.randint(-32768, 32767)
            a = random.randint(-32768, 32767)
            b = random.randint(-32768, 32767)
            dut.s_valid.value = 1
            dut.s_x.value = x
            dut.s_a.value = a
            dut.s_b.value = b
            # 等待握手真正成交的那一拍上升沿 (s_valid && s_ready)
            while True:
                await ReadOnly()
                handshake_ok = (int(dut.s_valid.value) == 1 and int(dut.s_ready.value) == 1)
                await RisingEdge(dut.clk)
                if handshake_ok:
                    expected_queue.append(x * a + b)
                    sent += 1
                    break
        else:
            dut.s_valid.value = 0
            await RisingEdge(dut.clk)

    dut.s_valid.value = 0
    await monitor_task
```

### 3. `Cocotb` 时序采样的第一避坑指南：`RisingEdge` 与 `ReadOnly`

!!! warning "理解 Cocotb 里的仿真时间步相位，避免读到旧值或竞争冒险"
    在 `await RisingEdge(dut.clk)` 刚刚返回的那一瞬间，RTL 内部的 `always_ff` 非阻塞赋值（`<=`）**尚未完成更新**——此时你可以安全地写入下一拍的输入驱动信号（如 `dut.s_valid.value = 1`），模拟真实上级触发器的输出。
    但如果你要**采样本拍组合逻辑稳定后的握手成交条件（如 `m_valid && m_ready`）**，请先 `await ReadOnly()` 进入当前仿真时间步的只读稳定相位（此时所有组合逻辑与非阻塞更新均已尘埃落定，且禁止再写入信号），采样完毕后再 `await RisingEdge(dut.clk)` 推进到下一拍。

使用 `cocotb-test` 或 Cocotb 2.0 内置 Python Runner，一条命令即可编译 `Verilator`、跑完 500 组随机反压测试并生成 `.fst` 波形文件（完整 `Makefile` 组织详见 [WSL2 与 Git/Makefile 工作流](env-git-makefile.md)）：

```bash
SIM=verilator EXTRA_ARGS="--trace-fst -Wall" \
TOPLEVEL=axis_linear_mac VERILOG_SOURCES=rtl/axis_fir_tap.sv \
MODULE=test_axis_mac make -f $(cocotb-config --makefiles)/Makefile.sim
```

当终端打印出绿色的 `PASS` 时，你对这个模块在任意恶劣总线拥塞下不丢数、不错位才真正拥有了工业级的工程信心；若想进一步从数学上证明它在无穷周期内绝无漏洞，下一步请直接衔接 [硬件形式化验证 (SymbiYosys + SVA)](formal-symbiyosys.md)。

---

## 四、 `Verilator` + `Cocotb` 进阶调试技巧与常见陷阱排查

当你的数字系统规模从几十行算术单元扩展到几千行带缓存与外设总线的处理器核时，掌握以下四个工程实战技巧能让验证效率再上一个台阶：

1. **为什么 `Verilator` 抓不出未初始化寄存器的 `X` 态传播？**
   与传统四值逻辑（`0, 1, X, Z`）解释型仿真器不同，`Verilator` 为了压榨极致的原生 C++ 整数运算速度，默认是**二值逻辑仿真器**（所有未复位寄存器在 C++ 内存里默认是 `0` 或确定的伪随机初值）！这意味着如果你忘了给某个关键控制状态机写复位分支，在 `Verilator` 默认配置下它可能碰巧从 `0` 开始跑通了，一上真实芯片或综合后门级网表却因为随机上电初态直接死锁。**解决方案**：编译测试时务必加上 **`--x-assign unique --x-initial unique`**，并在 `pytest` 中用不同随机种子（`+verilator+seed+12345`）跑多轮回归——只要电路输出依赖任何未初始化的寄存器比特，不同种子跑出来的结果就会立刻分叉报警！
2. **定位组合逻辑环路（`UNOPTFLAT` 警告千万别一关了之）**：
   初学者写无流水线的单周期总线仲裁或握手透传时，经常不小心把 `s_ready` 和 `m_valid` 在模块内外互相组合逻辑交叉依赖，`Verilator` 会报出醒目的 `%Warning-UNOPTFLAT: Signal unoptimizable: Circular combinational logic`。**绝不要用 `/* verilator lint_off UNOPTFLAT */` 掩耳盗铃**——真实硬件上的组合逻辑环路要么变成高频自激环形振荡器发烫，要么让静态时序分析（STA）彻底崩溃！看到该警告必须立刻切入寄存器或弹性缓冲器斩断组合反馈环。
3. **结构体与枚举信号在波形查看器中直接显示名字**：
   在 SystemVerilog 中大量使用 `typedef enum logic [2:0] {IDLE, FETCH, EXEC} state_t;` 和 `typedef struct packed` 不仅让代码清晰百倍，配合 `Verilator` 的 `--trace-fst --trace-structs` 参数后，在 **`Surfer`** 波形窗口里不再需要对着 `3'b010` 查表猜状态，状态机波形条上会直接清晰显示出可读的英文枚举状态名！
4. **Python 与 C++ 联合加速大吞吐测试**：
   `Cocotb` 在每拍时钟沿跨 Python-C VPI 边界交互成百上千次时，主要耗时其实在 Python 协程调度本身。如果后续你需要给自定义图像处理加速器或 RISC-V 核一次性灌入一整帧 `1080p` 图像跑数千万周期性能测试，可以用 `Cocotb` 先完成模块级细粒度随机协议拷打，在全系统性能级仿真时则用 50 行原生 C++ `main.cpp` 直接实例化 `Vtop` 类并挂载虚拟内存数组，即可把单核仿真帧率推满至每秒数百万拍。

---

## 核心参考资料与官方文档

- **Verilator 官方用户手册与警告码词典**：[verilator.org/guide/latest](https://verilator.org/guide/latest/)
- **Cocotb Python 硬件协程验证官方文档**：[docs.cocotb.org](https://docs.cocotb.org/)
- **Surfer 现代跨平台波形查看器**：[surfer-project.org](https://surfer-project.org/)
- **cocotbext-axi（开源 AXI4 / AXI-Lite / AXI-Stream 总线验证组件库）**：[github.com/alexforencich/cocotbext-axi](https://github.com/alexforencich/cocotbext-axi)
