# Digital Logic & Computer Architecture: Chapter Guide & Course Matrix

From continuous, noisy transistor voltages to modern superscalar multicore processors and high-bandwidth DRAM memory controllers executing billions of out-of-order operations per second, **Digital Logic and Computer Architecture** forms the structural bridge between physical electronics and systems software.

In traditional university curricula, this bridge is routinely broken into disconnected fragments: a sophomore logic design class spent minimizing Karnaugh maps by hand, followed by a junior computer organization class memorizing cache equations from static textbook block diagrams. Students graduate unable to write latch-free synthesizable Verilog RTL or trace how a C function's stack frame physically drives forwarding multiplexers across a 5-stage pipeline.

This chapter curates **seven battle-tested open courses and interactive platforms**. Every single one enforces a non-negotiable engineering standard: **you learn computer architecture by building and verifying real, cycle-accurate processors and memory hierarchies that execute compiled machine code**. However, **you should never take all four introductory architecture courses back-to-back**—their middle chapters deliberately overlap. Use the comparison table and learner decision matrix below to pick the exact trajectory that fits your background.

## Side-by-Side Comparison of All 7 Courses

| Course / Platform | Institution & Instructors | Abstraction Span | Core HDL & Tooling Stack | Difficulty & Hours | Defining Engineering Strength |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [ETHZ DDCA](ethz-ddca.md) | ETH Zürich<br>Onur Mutlu & F. Gürkaynak | CMOS gate timing → Verilog RTL → 5-stage pipeline → branch prediction & DRAM | Synthesizable Verilog, Vivado / `Verilator` + `Surfer` | 🌟🌟🌟<br>90–120h | **Most balanced hardware spine**: pairs real ASIC RTL synthesis discipline with cutting-edge memory & microarchitecture |
| [Nand2Tetris](nand2tetris.md) | Hebrew University<br>N. Nisan & S. Schocken | `NAND` gate → 16-bit single-cycle CPU → assembler → VM → compiler → OS | Official Web IDE / Hardware & VM Emulators + Python/Rust | 🌟🌟🌟<br>70–100h | **Frictionless full-stack demystification**: 12 modular projects from logic gates to Tetris, deliberately abstracting away gate timing |
| [HDLBits](hdlbits.md) | U of Toronto spin-out<br>Henry Wong | Combinational/sequential RTL → counters → serial protocol FSMs → testbenches | Online wave-judged engine + local `Verilator` + `GTKWave` | 🌟🌟🌟<br>35–55h | **RTL muscle-memory gym**: 180+ cycle-accurate waveform problems that cure sequential software habits in Verilog |
| [UCB CS 61C](ucb-cs61c.md) | UC Berkeley<br>Dan Garcia, K. Asanović et al. | C memory layout → RISC-V ISA/linker → Logisim pipelined CPU → Cache/SIMD | C (`Valgrind`), `Venus`, `Logisim-evolution`, AVX2/OpenMP | 🌟🌟🌟🌟<br>100–130h | **Definitive HW/SW interface benchmark**: four heavyweight projects uniting C pointers, RISC-V calling conventions, and multicore SIMD |
| [MIT 6.004](mit-6004.md) | MIT<br>C. Terman, D. Sanchez et al. | CMOS noise margins → static/dynamic timing → RISC-V pipeline → MMU & OS traps | `BSim` (OCW 2017) / `Minispec` + RISC-V (6.1910) | 🌟🌟🌟🌟<br>90–110h | **Sharpest physical timing & OS boundary**: derives setup/hold math from analog voltage gain and demystifies page tables & precise exceptions |
| [Cornell ECE 4750](cornell-ece4750.md) | Cornell University<br>Christopher Batten | `val/rdy` streams → 5-stage RISC-V → write-back cache → 4-core ring network | Verilog RTL, `PyMTL3`, `Verilator`, `pytest` | 🌟🌟🌟🌟🌟<br>130–160h | **Gateway to industrial SoC design**: strict datapath/control separation, 1-cycle synchronous SRAM caches, and randomized backpressure fuzzing |
| [ETHZ Graduate CA](ethz-ca-mutlu.md) | ETH Zürich<br>Onur Mutlu | Out-of-order (Tomasulo/ROB) → TAGE/perceptron → prefetching → DRAM & RowHammer | Modern C++20 `Ramulator 2.0` DRAM simulator | 🌟🌟🌟🌟🌟<br>110–140h | **Research microarchitecture & memory wall**: deep dive into commercial OoO engines, DRAM bank scheduling, RowHammer security, and PIM |

---

## Decision Matrix: Which Path Should You Take?

```mermaid
flowchart LR
    A["Complete Hardware Beginner / CS Background"] --> B["Nand2Tetris (Full-Stack Mental Map)"]
    B --> C["UCB CS 61C (C Pointers, RISC-V & Cache Blocking)"]
    D["ECE / Digital IC / FPGA Track"] --> E["ETHZ DDCA + HDLBits (Parallel Verilog & Timing)"]
    E --> F["MIT 6.004 (Static/Dynamic Discipline & MMU Traps)"]
    C --> G["Cornell ECE 4750 (Verilog Multicore, Cache & PyMTL3)"]
    F --> G
    G --> H["ETHZ Graduate CA (OoO Cores & Ramulator 2.0 Memory Research)"]
```

### Track 1: Complete Beginners & Software Engineers Crossing into Hardware

- **Recommended Sequence**: **[Nand2Tetris](nand2tetris.md) → [UCB CS 61C](ucb-cs61c.md)** (add **[HDLBits](hdlbits.md)** afterward if you decide to write real FPGA/ASIC RTL).
- **Why This Works**: Jumping cold into setup-time inequalities and Verilog non-blocking assignment event queues overwhelms many self-learners. **Nand2Tetris** removes physical timing friction so you can build a working 16-bit CPU, assembler, compiler, and micro-OS in 80 hours, giving you complete confidence that no layer of computing is magic. Follow it immediately with **UCB CS 61C** to master the real-world RISC-V ecosystem, `Valgrind`-clean C memory management, pipeline hazards, and 40× matrix speedups via cache tiling and AVX2 vectorization.

### Track 2: Aspiring Verilog RTL Designers, FPGA Engineers & Silicon Builders

- **Recommended Sequence**: **[ETHZ DDCA](ethz-ddca.md) + [HDLBits](hdlbits.md) (side-by-side) → [MIT 6.004](mit-6004.md) (focus on timing & virtual memory/exceptions) → [Cornell ECE 4750](cornell-ece4750.md)**.
- **Why This Works**: If your goal is building real FPGAs or taping out silicon, **skip schematic drawing and idealized zero-delay HDLs** and start developing true clock-edge hardware intuition on day one. Watch **ETHZ DDCA** for Frank Gürkaynak's ASIC synthesis lectures and Onur Mutlu's architectural insights while solving **HDLBits** waveform problems every evening. Next, work through **MIT 6.004**'s static/dynamic timing quizzes ($t_{\text{PD}}$ vs. $t_{\text{CD}}$ and hold violations) and kernel trap lectures. Finally, conquer **Cornell ECE 4750**, writing a 4-core ring-networked RISC-V processor and synchronous-SRAM write-back cache in synthesizable Verilog verified under `PyMTL3` randomized stall injection.

### Track 3: Research Microarchitects & Memory-System Designers

- **Recommended Sequence**: **[Cornell ECE 4750](cornell-ece4750.md) → [ETHZ Graduate CA](ethz-ca-mutlu.md)**, followed directly by **[OSCPU YSYX & NVBoard](../vlsi-fpga/ysyx-oscpu.md)** or **[UCB Chisel & Chipyard](../vlsi-fpga/ucb-chisel-chipyard.md)** in Chapter 7.
- **Why This Works**: Modern architecture research lives far beyond textbook 5-stage in-order pipelines. Performance and energy efficiency today are dominated by **superscalar out-of-order instruction windows (RAT/ROB/LSQ), geometric-history branch predictors (TAGE), multi-level hardware prefetchers, and physical DRAM controller scheduling / Processing-in-Memory (PIM)**. Combining ECE 4750's multi-level RTL/CL methodology with Mutlu's graduate seminar and cycle-accurate **`Ramulator 2.0`** DDR5/HBM experiments equips you directly for ISCA/MICRO/HPCA-caliber research.

---

## Zero-Cost Open-Source Local Tooling Stack

!!! tip "Every Course in This Chapter Runs Locally for USD 0"
    You do **not** need commercial EDA licenses or expensive FPGA development boards to complete any course in Chapter 6. Set up four lightweight open-source tools on Linux, macOS, or Windows WSL2:

    1. **Fast Verilog Linting & Cycle Simulation**: Install `Verilator` (always run `verilator --lint-only -Wall` first to catch implicit nets, width truncations, and accidental latches) paired with the modern `Surfer` or classic `GTKWave` waveform viewer.
    2. **RISC-V Bare-Metal Toolchain**: Use `Venus` in the browser for early assembly debugging alongside `riscv64-unknown-elf-gcc` and `objdump` for inspecting real compiled ELF binaries.
    3. **Agile Python RTL Verification**: Create a Python virtual environment with `pymtl3` and `pytest` for Cornell ECE 4750's line-tracing and randomized backpressure testbenches.
    4. **Cycle-Accurate Memory System Simulation**: Build `Ramulator 2.0` with any C++20 compiler (`g++` or `clang++`) for ETHZ's graduate DRAM scheduling and RowHammer mitigation labs.

Once you can read 5-stage pipeline forwarding waveforms and synchronous cache state machines fluently, continue straight into **[Agile Silicon, FPGA & Open Tapeout](../vlsi-fpga/index.md)**—where you will boot Linux on your own full-stack RISC-V SoC, master Chisel/Chipyard and Bluespec hardware generators, build real-time streaming FPGA systems, and push your own RTL all the way to a manufacturable 130 nm GDSII silicon layout.
