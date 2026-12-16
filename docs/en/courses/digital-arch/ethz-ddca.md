# ETHZ DDCA: Digital Design and Computer Architecture

> - **Institution & Instructors**: ETH Zürich / Onur Mutlu & Frank K. Gürkaynak
> - **Prerequisites**: No prior hardware background required; basic binary arithmetic and introductory programming in any high-level language
> - **Lab & Simulation Stack**: Verilog HDL, Xilinx Vivado / `Verilator` + `GTKWave` (Basys 3 Artix-7 FPGA board optional; 95% completable purely in simulation)
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 90–120 hours (26 full-length lectures + 9–10 hands-on Verilog labs)

## Why This Course Matters

Few introductory hardware courses anywhere in the world bridge the chasm from **MOSFET switches and CMOS gate timing all the way up to out-of-order superscalar execution, branch predictors, and physical DRAM row-buffer internals** with as much clarity and intellectual energy as ETH Zürich's **Digital Design and Computer Architecture (DDCA)**.

Its magic comes from the interplay between two instructors who bring radically complementary engineering perspectives:

- **Onur Mutlu**—one of the foremost computer architects of his generation and a pioneer in DRAM security (RowHammer) and processing-in-memory—treats every architectural mechanism from first principles. He constantly separates the programmer-visible contract (ISA) from hardware implementation tradeoffs (microarchitecture), connecting undergraduate pipeline and cache fundamentals directly to real-world silicon bottlenecks.
- **Frank K. Gürkaynak** (*KGF*, who has shepherded dozens of student and research ASIC tapeouts at ETH Zürich's Microelectronics Design Center) delivers the Verilog RTL and digital timing lectures with battle-tested silicon pragmatism. He refuses to let students treat Verilog like C: every `always @(*)` or `always @(posedge clk)` block is dissected in terms of the exact multiplexers, adders, flip-flops—or accidental inferred latches—that a synthesis tool will emit.

## Core Technical Arc

1. **CMOS Combinational/Sequential Timing & Metastability**: Starting from PMOS/NMOS pull-up/pull-down networks, the course builds intuition for propagation delay ($t_{pd}$) vs. contamination delay ($t_{cd}$), D flip-flop setup ($t_{su}$) and hold ($t_h$) constraints, maximum clock frequency ($T_{clk} \ge t_{pcq} + t_{pd} + t_{su}$), and why asynchronous inputs violate dynamic discipline and require multi-stage synchronizers to tame **metastability**.
2. **Synthesizable Verilog RTL Discipline**: Clean separation of combinational logic (`=`) and clocked state registers (`<=`), structural hierarchy, parameterized modules, and finite state machine (Mealy vs. Moore) synthesis idioms.
3. **Single-Cycle → Multi-Cycle → 5-Stage Pipelined MIPS / RISC-V**: Exposes why single-cycle CPUs are bottlenecked by critical memory-load paths and why multi-cycle FSMs suffer control complexity, leading naturally to a 5-stage pipeline complete with **data-hazard forwarding networks**, load-use interlocks (stalls), and **dynamic branch prediction** (BTB, 2-bit saturating counters, two-level global/local predictors).
4. **Caches & Physical DRAM Internals**: Goes well beyond textbook tag/index/offset arithmetic to open up actual DRAM banks, sense amplifiers, destructive charge-sharing reads, precharge/activate latency (`tRCD`, `tRP`), refresh overhead, and RowHammer disturbance faults.

## Open-Source Boardless Lab Workflow

The official ETHZ lab manual targets Xilinx Vivado and a Digilent Basys 3 FPGA board—building seven-segment decoders, ALUs, tail-light FSMs, assembly benchmarks, and ultimately a working processor.

!!! tip "Fast Open-Source Simulation Workflow (`Verilator` + `GTKWave`)"
    You do **not** need a physical FPGA board or a 60 GB Vivado installation to extract full value from DDCA's labs. Aside from board-specific pin constraints (`.xdc`) and display wrappers, every core RTL module compiles in milliseconds with open-source tools:
    
    1. Run `verilator --lint-only -Wall` on every Verilog file before simulating. Fixing width mismatches, undriven wires, and latch warnings at lint time saves hours of waveform guesswork.
    2. Write self-checking testbenches in C++ (`Verilator`) or Python (`cocotb`), dumping `.fst` waveforms for inspection in `GTKWave` or `Surfer`.
    3. Only synthesize to an FPGA bitstream *after* cycle-accurate simulation passes 100%—never debug pipeline forwarding bugs by staring at blinking board LEDs.

## Common Pitfalls & Textbook Pairing

- **Essential Textbook**: Pair lectures directly with Sarah L. Harris & David Money Harris, *Digital Design and Computer Architecture* (**RISC-V Edition** or **MIPS Edition**—comparing both makes it immediately obvious why RISC-V eliminated MIPS's notorious branch delay slot and irregular immediate encodings). Yale Patt & Sanjay Patel's *Introduction to Computing Systems* makes an excellent supplementary read on the ISA boundary.
- **Classic RTL Trap**: Leaving an output unassigned along even a single branch of a combinational `if/else` or `case` block forces synthesis to infer a level-sensitive **latch**, introducing glitch transparency and timing loops. Always assign deterministic default values to every combinational output at the very top of `always @(*)`.
- **Pacing Advice**: Mutlu regularly links his group's recent ISCA/MICRO research papers at the end of lectures. Bookmark those papers for a second pass—keep your primary momentum focused on finishing the RTL labs and pipeline timing problem sets.

## Public Resources & Reference Repositories

- **ETHZ SAFARI Official Course Portal (full slide decks, lab manuals, and reading lists)**: <https://safari.ethz.ch/ddca/>
- **Onur Mutlu Official Lecture Recordings**: <https://www.youtube.com/@OnurMutluLectures>
- **Study Notes & Lab Reference Repository**: <https://github.com/appleweiping/ethz-ddca>
- **Open-Source RTL Simulator & Waveform Viewer**: Verilator (<https://www.veripool.org/verilator/>) · GTKWave (<https://gtkwave.sourceforge.net/>)
