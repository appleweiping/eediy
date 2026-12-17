# ZipCPU SystemVerilog Formal Verification Tutorial (`SymbiYosys`)

> - **Author & Open Curriculum**: Dan Gisselquist (Creator of `ZipCPU`, veteran FPGA & digital ASIC formal-verification engineer)
> - **Prerequisites**: Solid synthesizable Verilog / SystemVerilog RTL skills (FSMs, `VALID`/`READY` pipeline handshakes, synchronous FIFOs)
> - **Lab & Simulation Stack**: `SymbiYosys` (`sby`), `Yosys`, `Z3` / `Bitwuzla` / `Yices2` SMT solvers, `Berkeley ABC`, `Verilator`, `GTKWave` (100% free open-source stack running proofs in seconds)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 55–75 hours (12 progressive slide decks & RTL exercises scaling from counters and arbiters to pipeline skid buffers, CDC handshakes, and deadlock-free AXI-Lite slaves)

## Why One Billion Random Simulation Cycles Still Miss a 7-Cycle Bus Hang

Anyone who has designed an AXI slave, an asynchronous CDC bridge, or a multi-stage backpressured pipeline knows this pain: your randomized `CocoTB` or UVM testbench runs overnight for $10^8$ clock cycles without a single failure—yet 40 minutes after booting real traffic on an FPGA or SoC, the system bus locks up permanently.

The math explains why simulation alone cannot close protocol corners: **a modest peripheral holding just 64 flip-flops and driven by 32 input pins possesses $2^{640}$ possible 20-cycle input trajectories.** Randomized simulation samples an infinitesimally tiny fraction of reachable state interleavings.

Authored openly by **Dan Gisselquist**, the **ZipCPU Formal Verification Tutorial** is the most practical, engineering-focused formal verification curriculum available anywhere online. Instead of abstract modal-logic proofs detached from hardware, Gisselquist shows you how to run **`SymbiYosys`** alongside your everyday RTL coding—using SMT solvers to exhaustively examine *every legal input sequence* in **3 to 15 seconds**, either delivering a mathematical inductive proof of correctness or dumping a **minimal 7-cycle `.vcd` counterexample waveform** directly into `GTKWave`.

---

## Core Technical Mastery: Assertions, `f_past_valid`, $k$-Induction & AXI Proofs

### 1. The Formal Contract Triad: `assume`, `assert`, and `cover`

Rather than driving procedural `#10 clk = ~clk` stimuli, formal verification specifies mathematical boundary contracts directly inside (`ifdef FORMAL`) or bound (`bind`) to your RTL module:

- **`assume(...)` (Constrain the Upstream Environment)**: Restricts the solver exclusively to legal bus inputs—for example, once upstream asserts `i_valid` while `o_ready == 0`, upstream must hold `i_valid` high and `i_data` stable until the handshake completes.
- **`assert(...)` (Prove Module Invariants)**: Challenges the solver to find *any* legal input trace across all $2^N$ combinations that violates your safety specification (e.g., FIFO overflow, dropped items, duplicated packets, or bus protocol violations).
- **`cover(...)` (Prove Reachability & Defeat Vacuous Passes!)**: The single deadliest beginner failure in formal verification is an **over-constrained `assume`**—if two assumptions accidentally contradict each other (or hold `rst` permanently high), the set of valid traces becomes empty and **every `assert` passes in 0.1 seconds ("vacuous pass")**! Gisselquist drills one habit into every engineer: **a formal proof is worthless until `cover()` statements generate concrete waveforms demonstrating full end-to-end bursts, stalls, and wrap-arounds.**

### 2. The Cycle-Zero `$past()` Bug and the `f_past_valid` Guard Idiom

Writing temporal properties naturally requires referencing previous clock ticks via `$past(sig)`, `$rose(sig)`, `$fell(sig)`, or `$stable(sig)`. However, on clock edge 0 of a formal trace, **there is no cycle $-1$**! An unguarded `if ($past(i_req)) assert(o_ack);` allows the SMT solver to choose arbitrary unconstrained garbage for `$past(i_req)` at $t = 0$, triggering bogus failures—or worse, allowing `if ($past(rst))` assumptions to misfire.

The ZipCPU curriculum teaches the universal **`f_past_valid` guard register pattern**:

1. Declare `reg f_past_valid = 1'b0;` and set `f_past_valid <= 1'b1;` unconditionally on every `posedge clk`.
2. When `!f_past_valid`, enforce `assume(rst);` so every BMC trace starts cleanly from hardware reset.
3. Gate *every* `$past()`, `$rose()`, `$fell()`, and `$stable()` expression behind `if (f_past_valid)`.

### 3. Bounded Model Checking (BMC) vs. Unbounded $k$-Induction

- **Bounded Model Checking (BMC)**: Unrolls the circuit from initial reset across $k$ cycles (e.g., $k=20$) and proves no assertion fails within those first $k$ clocks. While fast, 20-step BMC cannot catch a bug that requires a 16-bit counter or deep buffer to fill up first.
- **$k$-Induction (Unbounded All-Time Proof)**: Proves correctness for $t \in [0, \infty)$ in two steps:
  1. **Base Case**: BMC proves all assertions hold for the first $k$ steps starting from reset.
  2. **Inductive Step**: Starting from an **arbitrary unconstrained state** where all assertions hold for $k$ consecutive cycles, prove they must also hold on cycle $k+1$!
- **Strengthening the State Space**: Perfectly bug-free RTL frequently fails raw $k$-induction because the solver picks an **unreachable illegal internal state** at step 1 of the induction window (e.g., two bits high simultaneously in a one-hot FSM, or `r_read_ptr` ahead of `r_write_ptr` while `full == 1`). Inspecting the inductive failure `.vcd` and adding explicit **internal state invariants** (such as `assert($onehot(state))` or `assert(count == (wptr - rptr))`) eliminates unreachable states and closes full unbounded proofs in seconds.

### 4. Proving Pipeline Skid Buffers, CDC Bridges & Deadlock-Free AXI-Lite

The second half of the course tackles real silicon troublemakers:

- **Pipeline Skid Buffers**: Breaking long combinational `READY` backpressure chains without dropping or duplicating words when downstream abruptly stalls;
- **2-FF CDC Handshakes**: Constraining asynchronous launch/capture relationships under formal multi-clock clocks (`$global_clock`);
- **AXI-Lite & AXI4 Slave Verification**: Exposing subtle protocol deadlocks (famously found even in legacy vendor template IPs!) when `AWVALID` and `WVALID` arrive cycles apart under simultaneous `BREADY`/`RREADY` backpressure, by tracking exact outstanding transaction counters (`f_axi_awr_outstanding`, `f_axi_wr_outstanding`).

---

## Hands-On Lab: Unbounded $k$-Induction Proof of a Pipeline Skid Buffer

Save both files below in a folder and execute `sby -f skidbuffer.sby` (available out-of-the-box in `OSS CAD Suite` or `IIC-OSIC-TOOLS`). Within 5 seconds, `Z3` proves unbounded AXI-Stream handshake safety *and* generates a witness `.vcd` trace exercising full stall/drain backpressure:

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

    // 1. Force clean reset at cycle 0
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
            // 4. Assert zero data loss when skid register drains to output
            if ($past(r_valid && i_ready))
                assert(o_valid && (o_data == $past(r_data)));
        end
        // 5. Essential state invariant required to close k-induction:
        // Skid buffer can NEVER hold overflow data while output stage is idle!
        if (!rst && r_valid)
            assert(o_valid);

        // 6. Anti-vacuity cover trace: fill skid under stall, then drain cleanly
        if (f_past_valid && !rst)
            cover($past(r_valid) && !r_valid && o_valid && i_ready);
    end
`endif
endmodule
```

Companion `SymbiYosys` configuration (`skidbuffer.sby`):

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

Comment out invariant `#5` (`if (!rst && r_valid) assert(o_valid);`) and re-run `sby -f skidbuffer.sby prove`: you will watch BMC pass while $k$-induction immediately fails and outputs a `.vcd` trace starting from the unreachable state `(r_valid=1, o_valid=0)`—making inductive invariant strengthening completely intuitive!

---

## Formal Verification Survival Rules

!!! warning "Two Ironclad Rules of Assertion-Based Verification"
    - **Only `assume` Primary Inputs; Only `assert` Internal State & Outputs**: Never write `assume(o_ready)` or `assume(fifo_count <= DEPTH)` on signals generated inside your own DUT! Assuming an internal invariant silently instructs the solver to blindfold itself against every input sequence capable of triggering your bug.
    - **Scale Down Datapath Widths via `chparam` for Control Proofs**: Proving pointer wrap-around and handshake invariants on a `DW=4, DEPTH=8` parameterized FIFO exercises the exact same control corner cases as `DW=512, DEPTH=4096` while slashing SMT memory and runtime from minutes down to 2 seconds.

---

## Public Resources & Verified Links

- **Official ZipCPU Formal Verification Tutorial & Slide Decks**: <https://zipcpu.com/tutorial/>
- **ZipCPU Formally Verified AXI / Wishbone Interconnect & Bus Cores**: <https://github.com/ZipCPU/wb2axip>
- **SymbiYosys (`sby`) Official Open-Source Formal Verification Documentation**: <https://symbiyosys.readthedocs.io/>
