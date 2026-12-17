# Fast RTL Simulation (`Verilator` + `Surfer`/`GTKWave`) & `Cocotb` Python Verification

In far too many university digital logic and computer architecture courses, simulating a 30-line synchronous counter or ALU requires installing a 50 GB proprietary FPGA IDE, writing a brittle Verilog testbench full of `#10 a = 1; #10 b = 0;` delays, waiting 60 seconds per GUI recompile, and squinting at green waveform lines to eyeball correctness by hand.

Manual waveform eyeballing collapses completely the moment you design a five-stage pipelined RISC-V processor (such as [Cornell ECE 4750](../courses/digital-arch/cornell-ece4750.md) or [YSYX](../courses/vlsi-fpga/ysyx-oscpu.md)), an AXI DMA engine, or a streaming DSP accelerator—**no human eye can spot a single dropped packet during a rare backpressure stall at clock cycle 184,392**. Modern open-source silicon groups and agile chip verification teams converge on a far faster loop: **compiled multithreaded C++ simulation (`Verilator`) + compressed `.fst` waveform viewing (`Surfer`) + automated Python coroutine testbenches (`Cocotb` + `pytest`) checked against golden reference models**.

---

## 1. Why `Verilator` + `Surfer` Outclasses Legacy Event-Driven GUI Simulators

Traditional event-driven Verilog simulators schedule fine-grained `#3.5` gate-delay queues at the cost of heavy runtime overhead. **[Verilator](https://www.veripool.org/verilator/)** takes a fundamentally different compiler architecture:

1. **Cycle-Accurate Compilation to Optimized Multithreaded C++**: `Verilator` statically schedules synthesizable SystemVerilog into cache-friendly C++ classes compiled with `g++ -O3`. It routinely simulates hundreds of thousands to millions of RISC-V processor cycles per second—one to two orders of magnitude faster than interpreted Verilog simulators—fast enough to boot Linux or run CoreMark directly on your RTL.
2. **Ruthless Zero-Second Static Linting (`--lint-only -Wall`)**: Before writing a single line of testbench stimulus, run static lint analysis on every `.sv` module:
   ```bash
   verilator --lint-only -Wall -Wextra rtl/axis_mac.sv
   ```
   In under 100 milliseconds, `Verilator` catches **unintended transparent latches (`LATCH`)** from incomplete `always_comb` branches, **blocking assignments inside sequential blocks (`BLKSEQ`)**, **silent bit-width truncations (`WIDTHTRUNC`)**, and undriven nets. Enforcing a strict **zero-warning `-Wall` policy** eliminates 80% of midnight FPGA debugging mysteries immediately.
3. **Compressed `.fst` Waveforms + `Surfer`**: Never dump legacy ASCII `.vcd` (Value Change Dump) traces during million-cycle runs—a multi-gigabyte `.vcd` will choke your disk and freeze your viewer. Pass **`--trace-fst`** (Fast Signal Trace binary compression, shrinking trace files by `20x–50x`) and inspect waveforms instantaneously in **[Surfer](https://surfer-project.org/)** (a fast, keyboard-driven Rust waveform viewer) or **[GTKWave](https://gtkwave.sourceforge.net/)**.

```bash
# Ubuntu 24.04 / WSL2 one-command installation
sudo apt update && sudo apt install -y verilator iverilog gtkwave
pip install cocotb cocotb-bus pytest numpy
# Install Surfer (or download prebuilt binaries from surfer-project.org)
cargo install --locked surfer
```

---

## 2. `Cocotb` Python Verification vs. Traditional SystemVerilog Testbenches

Large commercial SoC teams rely heavily on SystemVerilog **UVM (Universal Verification Methodology)**, whose thousands of lines of factory boilerplate (`uvm_component`, `uvm_sequence`, `uvm_driver`) overwhelm solo designers and module-level block verification.

**[Cocotb](https://www.cocotb.org/) (Coroutine-based Cosimulation Testbench)** attaches a live Python interpreter directly to your compiled RTL via standard VPI/VHPI interfaces:

| Verification Dimension | Hand-Written Verilog Testbench | `Cocotb` + `pytest` Python Workflow |
| --- | --- | --- |
| **Stimulus Generation** | Hardcoded hex vectors or basic `$urandom` | Full Python ecosystem: randomized valid/ready backpressure stalls, real network pcaps, audio frames, or synthetic images |
| **Golden Reference Model** | Re-implementing floating/fixed-point FFTs, AES, or matrix math in Verilog is painful and error-prone | **10 lines of `NumPy` / `SciPy` compute exact expected outputs**, asserting cycle-by-cycle equality and halting on the exact first bit mismatch |
| **Concurrent Bus Agents** | Verbose `fork ... join` blocks and clunky file I/O | Clean Python `async def` coroutines (`await RisingEdge(clk)`) decoupling upstream drivers, backpressure responders, and scoreboards |

---

## 3. End-to-End Runnable Example: Verifying a Streaming Valid/Ready MAC Pipeline

Below is a complete, runnable hardware verification setup demonstrating how to torture-test a streaming pipeline stage under randomized upstream bubbles and downstream backpressure.

### 1. Synthesizable SystemVerilog DUT (`rtl/axis_fir_tap.sv`)

This AXI-Stream style `valid/ready` multiply-accumulate unit computes $y = a \cdot x + b$ with zero bubble latency—a classic structure where subtle handshake bugs drop or duplicate samples whenever `m_ready` deasserts:

```systemverilog
module axis_linear_mac #(
    parameter int WIDTH = 16
) (
    input  logic                    clk,
    input  logic                    rst_n,
    // Upstream sink handshake
    input  logic                    s_valid,
    output logic                    s_ready,
    input  logic signed [WIDTH-1:0] s_x,
    input  logic signed [WIDTH-1:0] s_a,
    input  logic signed [WIDTH-1:0] s_b,
    // Downstream source handshake
    output logic                    m_valid,
    input  logic                    m_ready,
    output logic signed [2*WIDTH:0] m_y
);
    // Accept new input whenever output buffer is empty OR downstream consumes current word this cycle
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

### 2. `Cocotb` Randomized Backpressure & Golden-Model Scoreboard (`test_axis_mac.py`)

Notice how three independent `async` coroutines simultaneously toggle the clock, inject randomized `m_ready` downstream stalls, drive random signed operands, and compare every transferred result against exact Python arithmetic:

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
    """Randomly toggle m_ready every cycle to stress pipeline stall transitions."""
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

    # Concurrent scoreboard monitor coroutine
    async def monitor_outputs():
        received = 0
        while received < num_transactions:
            await ReadOnly()
            if int(dut.m_valid.value) == 1 and int(dut.m_ready.value) == 1:
                got = dut.m_y.value.signed_integer
                exp = expected_queue.popleft()
                assert got == exp, f"Mismatch at item {received}: RTL={got}, Golden={exp}"
                received += 1
            await RisingEdge(dut.clk)

    monitor_task = cocotb.start_soon(monitor_outputs())

    # Upstream transaction driver with random idle bubbles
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
            # Hold stimulus steady until s_valid && s_ready completes on a rising edge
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

### 3. Avoiding Delta-Cycle Race Conditions: `RisingEdge` vs. `ReadOnly`

!!! warning "Understand VPI Simulation Phases in Cocotb"
    Immediately after `await RisingEdge(dut.clk)` resumes, RTL non-blocking `always_ff` updates (`<=`) for that clock edge **have not yet settled**—this is the exact window to drive new synchronous inputs (`dut.s_valid.value = 1`), mimicking an upstream flip-flop's clock-to-Q propagation.
    Whenever you need to **sample settled combinational handshake flags (`s_valid && s_ready` or `m_valid && m_ready`)** on the current cycle, call `await ReadOnly()` first to advance to the end of all delta cycles (where signal writes are disallowed and all values are stable), then call `await RisingEdge(dut.clk)` before driving the next cycle.

Compile with `Verilator`, execute all 500 randomized transactions, and emit compressed `.fst` traces in a single command (see [WSL2 & Git/Makefile Workflows](env-git-makefile.md) for clean `Makefile` wrapping):

```bash
SIM=verilator EXTRA_ARGS="--trace-fst -Wall" \
TOPLEVEL=axis_linear_mac VERILOG_SOURCES=rtl/axis_fir_tap.sv \
MODULE=test_axis_mac make -f $(cocotb-config --makefiles)/Makefile.sim
```

Once randomized simulation passes cleanly, take one step further for tricky control blocks (FIFOs, skid buffers, bus arbiters): prove mathematically that zero bug states exist across all possible input sequences using [Hardware Formal Verification (`SymbiYosys`)](formal-symbiyosys.md).

---

## Official Documentation & Primary References

- **Verilator User's Guide & Warning Reference**: [verilator.org/guide/latest](https://verilator.org/guide/latest/)
- **Cocotb Official Documentation**: [docs.cocotb.org](https://docs.cocotb.org/)
- **Surfer Modern Waveform Viewer**: [surfer-project.org](https://surfer-project.org/)
- **cocotbext-axi (Ready-Made AXI4 / AXI-Lite / AXI-Stream Bus Agents)**: [github.com/alexforencich/cocotbext-axi](https://github.com/alexforencich/cocotbext-axi)
