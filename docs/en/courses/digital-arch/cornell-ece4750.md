# Cornell ECE 4750: Computer Architecture

> - **Institution & Instructors**: Cornell University / Christopher Batten
> - **Prerequisites**: Solid digital logic, synthesizable Verilog basics, C programming, and single-cycle/basic pipelined CPU organization (complete ETHZ DDCA or UCB CS 61C first)
> - **Lab & Simulation Stack**: Synthesizable Verilog RTL, `PyMTL3` (Python multi-level hardware modeling & verification framework), `Verilator`, `pytest`, RISC-V cross-compilation toolchain
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 130–160 hours (quantitative microarchitecture lectures + 4–5 industrial-grade processor, write-back cache, and multicore ring-network RTL projects)

## Why This Course Bridges Classroom Diagrams and Industrial SoC Design

Finishing a textbook 5-stage RISC-V pipeline in an introductory class often creates a false sense of security—until you confront real System-on-Chip (SoC) engineering constraints:

1. **Memory Never Responds in One Fixed Cycle**: The instant instruction fetches and data loads fluctuate dynamically between 1 cycle (L1 hit) and 40+ cycles (cache refill, SRAM bank conflict, or bus arbitration), ad-hoc pipeline `stall` wires deadlock, drop transactions, or overwrite forwarded operands.
2. **Synchronous SRAM Caches & Multicore Concurrency**: Interfacing against realistic 1-cycle-read-latency synchronous SRAM macros, managing dirty victim write-backs, contrasting blocking caches against **Miss Status Holding Register (MSHR) non-blocking caches**, and executing atomic memory operations (`AMO`) across four cores over a packetized ring network introduces subtle protocol livelocks at every boundary.
3. **Verification Scale**: Inspecting 30 cycles of waveforms manually will never uncover a backpressure-under-forwarding bug that only triggers once every 50,000 cycles under randomized memory stalls.

Christopher Batten's **Cornell ECE 4750** systematically dismantles all three walls. It pairs deeply illustrated quantitative microarchitecture lectures with an uncompromising **multi-level modeling (Functional-Level, Cycle-Level, and Synthesizable RTL) and randomized backpressure verification methodology** modeled directly on production microprocessor teams.

## Core Silicon Engineering Methodology

### 1. Latency-Insensitive `val/rdy` Microprotocols

Every module boundary in ECE 4750 communicates exclusively via valid/ready (`val/rdy`, identical in semantics to AXI-Stream and Chisel `DecoupledIO`) stream handshakes: a message transfers on `posedge clk` if and only if `val && rdy` are both high. Students enforce strict **combinational loop discipline** (never combinational-couple `val` to `rdy` in a cycle across ports) and deploy standard `Normal`, `Pipe`, and `Bypass` stream queues to slice critical timing paths and absorb arbitrary downstream stalls cleanly.

### 2. Orthogonal Datapath vs. Control Partitioning

Monolithic behavioral Verilog spaghetti is prohibited. Every hardware unit—from variable-latency iterative multipliers and the 5-stage `TinyRV2` RISC-V core down to the set-associative write-back cache—is factored cleanly into a structural **Datapath** (instantiating MUXes, register files, synchronous SRAM macros, and pipeline registers) and a table/FSM-driven **Control Unit**, preparing your RTL directly for downstream ASIC synthesis and PPA evaluation.

### 3. Agile Verification & Line Tracing with `PyMTL3 + Verilator + pytest`

Cornell's open-source **PyMTL3** framework transforms RTL verification workflows:

- **Unified Reference Models & Randomized Stall Fuzzing**: Author concise Functional-Level (FL) and Cycle-Level (CL) golden models in Python, then wrap your hand-written **Verilog RTL** via `Verilator` inside the exact same `pytest` suite. Automated test sources and memory sinks inject aggressive randomized `rdy=0` backpressure delays on every channel—catching pipeline interlock bugs in seconds.
- **Cycle-Accurate Single-Line ASCII Tracing**: Instead of drowning immediately in 250-wire `.vcd` dumps, every module emits a compact 1-line-per-cycle ASCII state summary. You pinpoint the exact cycle where a bubble, branch squash (`~`), or stall (`#`) misbehaves right in your terminal, then open `Surfer` or `GTKWave` surgically on that 10-cycle window.

Below is an idiomatic ECE 4750 latency-insensitive 1-entry `PipeQueue` stage in synthesizable Verilog—sustaining 100% single-cycle throughput without combinational `val -> rdy` loops—paired with a representative multicore terminal line trace:

```verilog
// Cornell ECE 4750 latency-insensitive stream idiom: full-throughput 1-entry Pipe Stage
module stream_pipe_stage #(parameter WIDTH = 32) (
    input  wire             clk,
    input  wire             reset,
    // Upstream receiver port
    input  wire             recv_val,
    output wire             recv_rdy,
    input  wire [WIDTH-1:0] recv_msg,
    // Downstream sender port
    output reg              send_val,
    input  wire             send_rdy,
    output reg  [WIDTH-1:0] send_msg
);
    // Core backpressure equation: upstream can advance whenever this stage is empty
    // (!send_val) OR downstream is consuming the current item this cycle (send_rdy).
    // Crucially, recv_rdy has zero combinational dependency on recv_val!
    assign recv_rdy = !send_val || send_rdy;

    always @(posedge clk) begin
        if (reset) begin
            send_val <= 1'b0;
            send_msg <= {WIDTH{1'b0}};
        end else if (recv_rdy) begin
            send_val <= recv_val;
            if (recv_val) send_msg <= recv_msg;
        end
        // When !recv_rdy (send_val && !send_rdy), stalled payload holds deterministically.
    end
endmodule
```

```text
# Representative ECE 4750 cycle-by-cycle terminal line trace during an L1 D-Cache miss:
# cyc | Fetch    | Decode         | Exec | Mem | WB   | ICache | DCache
  041 | 00000204 | lw   x2, 0(x1) | add  |     |      | [hit]  | [   ]
  042 | 00000208 | add  x3, x2,x4 | lw   | add |      | [hit]  | [miss->EVICT_REFILL]
  043 | #        | #              | #    | #   | add  | [ # ]  | [refill_beat_0     ]
```

## The Four-Project Multicore SoC Progression

1. **Lab 1 (Variable-Latency Iterative Multiplier)**: Practice `val/rdy` microprotocols, datapath/control separation, ASCII line tracing, and parameterized `pytest` corner-case matrices.
2. **Lab 2 (5-Stage Pipelined `TinyRV2` RISC-V Processor)**: Engineer a full bypassed 5-stage RISC-V core resilient to arbitrary variable-latency stalls on both instruction fetch and data memory interfaces as well as streaming coprocessor queues.
3. **Lab 3 (Blocking & Non-Blocking Cache Architecture)**: Build a set-associative write-back, write-allocate cache backed by **synchronous 1-cycle-read-latency SRAM macros** (mastering the notorious 1-cycle address-to-readout phase offset without corrupting hit/miss tag comparisons!), dirty victim write-back evictions, and multi-word burst refills—while studying how **MSHRs** extend the design to hit-under-miss non-blocking concurrency.
4. **Lab 4 (Quad-Core Processor with Ring On-Chip Network & Banked Shared Cache)**: Assemble four pipelined RISC-V cores, four private L1 instruction caches, a packet-switched **multi-node Ring Network** (with credit/virtual-channel deadlock avoidance), and a multi-banked shared data cache—benchmarking real IPC and parallel speedup across compiled multithreaded C workloads.

## Companion Textbook & Hard-Earned Survival Rule

!!! warning "Sketch Every SRAM Timing Edge and FSM State Table on Paper Before Typing Verilog"
    On Lab 3 (Cache) and Lab 4 (Multicore), jumping straight into an editor and patching Verilog one failed waveform at a time almost always ends in a complete rewrite. Before writing a single line of RTL, **draw the complete datapath block diagram, the cycle-by-cycle synchronous SRAM read-data latching timeline, and the full FSM control truth table on paper**.

- **Primary Textbook**: John L. Hennessy & David A. Patterson, *Computer Architecture: A Quantitative Approach (6th Edition)*—focusing on Appendix C (Pipelining), Chapter 2 (Memory Hierarchy & MSHR Non-Blocking Caches), and Chapter 5 (Multicore Coherence & Interconnects).

## Public Resources & Verified Links

- **Cornell ECE 4750 Official Course Portal (full illustrated lecture slide decks, detailed lab specifications & reading guides)**: <https://www.csl.cornell.edu/courses/ece4750/>
- **PyMTL3 Open-Source Multi-Level Hardware Modeling & Verification Repository**: <https://github.com/pymtl/pymtl3>
- **Verilator High-Performance Verilog/SystemVerilog Compiler**: <https://www.veripool.org/verilator/>
