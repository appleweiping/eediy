# ETHZ DDCA: Digital Design and Computer Architecture

> - **Institution & Instructors**: ETH Zürich / Onur Mutlu & Frank K. Gürkaynak
> - **Prerequisites**: No prior hardware background required; basic binary arithmetic and introductory programming in any high-level language
> - **Lab & Simulation Stack**: Synthesizable Verilog HDL, Xilinx Vivado / `Verilator` + `Surfer` / `GTKWave` (Digilent Basys 3 Artix-7 FPGA board optional; 95%+ completable purely in open-source simulation)
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 90–120 hours (26 full-length lecture recordings + 9–10 progressive Verilog and assembly labs)

## Why This Course Matters

Few introductory hardware courses anywhere in the world bridge the expanse from **MOSFET switches and CMOS gate timing all the way up to out-of-order superscalar execution, dynamic branch predictors, and physical DRAM row-buffer internals** with as much clarity and engineering energy as ETH Zürich's **Digital Design and Computer Architecture (DDCA)**.

Its strength comes from the interplay between two instructors who bring sharply complementary perspectives to the lecture hall:

- **Onur Mutlu**—a leading computer architect known for foundational work on DRAM security (RowHammer), memory controllers, and processing-in-memory—teaches every mechanism from first principles. He systematically separates the programmer-visible architectural contract (ISA) from hardware implementation tradeoffs (microarchitecture), connecting undergraduate pipeline and cache fundamentals directly to real-world silicon bottlenecks and hardware security vulnerabilities.
- **Frank K. Gürkaynak** (*KGF*, who has overseen dozens of student and research ASIC tapeouts at ETH Zürich's Microelectronics Design Center) delivers the Verilog RTL and digital timing lectures with battle-tested silicon pragmatism. He refuses to let students treat Verilog like a C script: every `always @(*)` or `always @(posedge clk)` construct is dissected in terms of the exact multiplexers, adders, flip-flops—or accidental inferred latches—that a logic synthesis tool will actually emit.

## Core Technical Arc

1. **CMOS Combinational/Sequential Timing & Metastability**: Starting from PMOS pull-up and NMOS pull-down transistor networks, the course builds crisp intuition for propagation delay ($t_{\text{pd}}$) vs. contamination delay ($t_{\text{cd}}$), D flip-flop setup ($t_{\text{su}}$) and hold ($t_{\text{h}}$) windows, maximum clock frequency ($T_{\text{clk}} \ge t_{\text{pcq}} + t_{\text{pd}} + t_{\text{su}}$), and why asynchronous off-chip inputs violate dynamic discipline and require multi-stage flip-flop synchronizers to bound **metastability** failure rates.
2. **Synthesizable Verilog RTL Discipline**: Clean partitioning of combinational datapaths (`=`) from clocked state registers (`<=`), hierarchical module parameterization, and latch-free two-process finite state machine (Mealy vs. Moore) idioms.
3. **Single-Cycle → Multi-Cycle → 5-Stage Pipelined MIPS / RISC-V**: Exposes why single-cycle CPUs are crippled by critical memory-load paths and why multi-cycle microcoded FSMs suffer control explosion, motivating a full 5-stage pipeline equipped with **`EX/MEM` and `MEM/WB` data-forwarding networks**, load-use hazard interlocks (`stall` + bubble insertion), and **dynamic branch prediction** (Branch Target Buffers, 2-bit saturating counters, and two-level global/local history predictors).
4. **Caches & Physical DRAM Subsystem Internals**: Goes well beyond textbook SRAM tag/index/offset arithmetic to open up actual DRAM chips—channels, ranks, banks, subarrays, sense-amplifier row buffers, destructive charge-sharing reads, precharge/activate timing (`tRCD`, `tRAS`, `tRP`), periodic refresh overhead, and **RowHammer** bit-flip physics.

## Silicon-First Verilog Pattern: Eliminating Inferred Latches in Pipeline Forwarding

One of Frank Gürkaynak's central lessons is that every combinational block must assign deterministic default values on entry so synthesis can never infer an unintended level-sensitive latch. Here is that exact idiom applied to a 5-stage RISC-V ALU source forwarding controller:

```verilog
// ETHZ DDCA synthesis idiom: latch-free combinational forwarding unit
module hazard_forward_unit (
    input  wire [4:0] rs1_ex,
    input  wire [4:0] rd_mem,
    input  wire       regwrite_mem,
    input  wire [4:0] rd_wb,
    input  wire       regwrite_wb,
    output reg  [1:0] forward_a_sel
);
    // Golden Rule: assign a default output on line 1 of always @(*) so every
    // path is covered and synthesis emits a pure 3:1 MUX with zero latches!
    always @(*) begin
        forward_a_sel = 2'b00; // Default: use register operand latched in ID/EX

        // Priority matters: EX/MEM holds the younger instruction's result and
        // must override MEM/WB when both target rs1_ex (and neither is x0).
        if (regwrite_mem && (rd_mem != 5'd0) && (rd_mem == rs1_ex)) begin
            forward_a_sel = 2'b10; // Forward latest ALU result from EX/MEM
        end else if (regwrite_wb && (rd_wb != 5'd0) && (rd_wb == rs1_ex)) begin
            forward_a_sel = 2'b01; // Forward writeback bus result from MEM/WB
        end
    end
endmodule
```

## Open-Source Boardless Lab Workflow

The official ETHZ lab series targets Xilinx Vivado and a Digilent Basys 3 FPGA board—progressing through combinational seven-segment decoders, arithmetic-logic units, tail-light FSM controllers, assembly benchmark programming, and ultimately a working pipelined processor with performance optimization extensions.

!!! tip "Millisecond Open-Source Simulation Workflow (`Verilator` + `Surfer`)"
    You do **not** need a USD 160 FPGA board or a 60 GB Vivado installation to complete DDCA's core engineering labs. Aside from thin top-level board pin constraint wrappers (`.xdc`), every RTL module compiles in milliseconds with open-source tools:

    1. **Lint ruthlessly before simulating**: Run `verilator --lint-only -Wall module.v` on every file. Eliminating `WIDTHTRUNC`, `UNDRIVEN`, and `LATCH` warnings at compile time saves hours of blind waveform debugging.
    2. **Write self-checking C++ or `cocotb` testbenches**: Drive back-to-back hazard sequences (such as `lw x1, 0(x2)` immediately followed by `add x3, x1, x1`) and dump `.fst` traces for cycle-accurate inspection in `Surfer` or `GTKWave`.
    3. **Never debug RTL via blinking LEDs**: Even if you own an Artix-7 or affordable Gowin FPGA board, synthesize a bitstream *only after* behavioral simulation passes 100% of assertions.

## Common Pitfalls & Textbook Pairing

- **Primary Textbook**: Pair lectures directly with Sarah L. Harris & David Money Harris, *Digital Design and Computer Architecture* (**RISC-V Edition** alongside the older **MIPS Edition**—comparing both side by side makes it immediately obvious why RISC-V discarded MIPS's troublesome branch delay slot and pinned the sign bit of every immediate format to `inst[31]` to take sign extension off the critical decode path). Yale Patt & Sanjay Patel's *Introduction to Computing Systems* is also useful if you want extra grounding at the ISA/assembly boundary.
- **Divided-Clock Anti-Pattern**: Beginners building human-visible LED FSMs often wire the MSB of a counter directly into another flip-flop's `clk` pin. Never fabricate logic-divided clocks inside an FPGA/ASIC—clock the entire design off one clean global system `clk` and gate slow state transitions using a single-cycle synchronous enable pulse (`if (tick_en)`).
- **Pacing Strategy**: Mutlu links dozens of recent ISCA/MICRO papers at the end of his slide decks. Keep your first-pass momentum focused squarely on the 26 lectures, timing problem sets, and Verilog labs; save those research papers for **[ETHZ Graduate Computer Architecture](ethz-ca-mutlu.md)**.

## Public Resources & Reference Repositories

- **ETHZ SAFARI Official Course Portal (complete slide PDFs, lab manuals & reading lists across semesters)**: <https://safari.ethz.ch/ddca/> (including recent full archives such as <https://safari.ethz.ch/ddca/spring2025/>)
- **Onur Mutlu Official Lecture Recordings**: <https://www.youtube.com/@OnurMutluLectures>
- **Study Notes & Verilog Lab Reference Repository**: <https://github.com/appleweiping/ethz-ddca>
- **Open-Source RTL Simulator & Waveform Viewers**: Verilator (<https://www.veripool.org/verilator/>) · Surfer (<https://surfer-project.org/>) · GTKWave (<https://gtkwave.sourceforge.net/>)
