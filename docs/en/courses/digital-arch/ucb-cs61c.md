# UCB CS 61C: Great Ideas in Computer Architecture

> - **Institution & Instructors**: UC Berkeley / Dan Garcia, Bora Nikolić & Krste Asanović
> - **Prerequisites**: Introductory programming and data structures; no prior C or digital logic experience required
> - **Lab & Simulation Stack**: C (`GCC`, `CGDB`, `Valgrind`), `Venus` RISC-V ISA Simulator, `Logisim-evolution`, x86 AVX2 SIMD Intrinsics & OpenMP
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 100–130 hours (full lecture series + 10 labs + 4 flagship engineering projects)

## Why This Course Matters

Taught at the **birthplace of the RISC-V instruction set**—often co-instructed by RISC-V chief architect Krste Asanović and digital VLSI authority Bora Nikolić—UC Berkeley's **CS 61C** is the gold-standard systems-and-architecture foundation course worldwide.

Where traditional computer organization courses compartmentalize C pointers, assembly syntax, processor schematics, and cache equations into isolated paper exercises, CS 61C forces you to experience the entire **hardware/software stack as one continuous machine**: from raw heap bytes and Compiler-Assembler-Linker-Loader (`CALL`) relocation tables down through a working pipelined RISC-V datapath, and back up to cache-blocked, SIMD-vectorized, multicore C code.

## Technical Spine: The Six Great Ideas

1. **C Memory Layout & Number Representation**: Manual stack vs. heap management, pointer arithmetic, structs, bit-level manipulation, two's complement overflow, and IEEE 754 floating-point corner cases (denormals, NaNs, rounding loss)—enforced ruthlessly via `Valgrind`.
2. **RISC-V ISA & Calling Convention**: Writing non-trivial nested procedures in `RV32I` assembly inside Berkeley's `Venus` simulator. You learn the visceral difference between caller-saved (`t0–t6`, `a0–a7`) and callee-saved (`s0–s11`, `sp`, `ra`) registers when randomized calling-convention fuzzers deliberately clobber every unpreserved volatile register across function calls.
3. **Synchronous Digital Logic & Pipelined RISC-V Datapaths**: Building state elements, register files, immediate generators, and ALUs, then pipelining execution across stages while resolving control hazards (branch flush / `nop` injection) and data hazards (forwarding).
4. **Memory Hierarchy, Cache Blocking & Data/Thread Parallelism**: Dissecting direct-mapped and set-associative tag/index/offset fields, understanding spatial vs. temporal locality, and combining **cache blocking (tiling)** with **AVX SIMD intrinsics** and **OpenMP** thread-level parallelism to achieve 30×–50× speedups on real matrix workloads.

## The Four Flagship Engineering Projects

- **Project 1 (`snek` / Low-Level C Memory Mastery)**: Build a dynamic C application manipulating heap-allocated structures and pointers under zero-leak, zero-invalid-read `Valgrind` grading.
- **Project 2 (`CS61Classify` — Handwritten Neural Network Inference in RISC-V Assembly)**: Implement `relu`, `argmax`, `dot`, `matmul`, and binary weight file I/O purely in `RV32I` assembly, tested under automated register-clobbering calling-convention checks.
- **Project 3 (`CS61CPU` — Pipelined RISC-V Processor in Logisim)**: Design and wire a complete `RV32I` pipelined CPU inside `Logisim-evolution`—constructing the ALU, 32×32 Register File, Immediate Generator, branch comparator, control logic, and pipeline stage registers capable of running real compiled RISC-V binaries.
- **Project 4 (`NumC` — High-Performance Parallel Matrix Engine)**: Engineer a C extension module for Python that crushes naive matrix multiplication and matrix power benchmarks via loop unrolling, L1/L2 cache blocking, 256-bit AVX2 vectorization, and OpenMP multithreading.

## Engineering Commentary & Bridge to Real Silicon

!!! warning "Transitioning from Logisim Schematics to Industrial RTL"
    Building `CS61CPU` visually in `Logisim-evolution` gives unmatched spatial intuition—seeing a red bus contention wire or tracing a 32-bit immediate through multiplexers makes pipeline control tangible. However, large graphical schematics rely heavily on named tunnels that can hide bit-width typos, and nobody tapes out modern CPUs by drawing gate schematics.
    
    **Best Practice**: Enforce strict stage-prefixed naming on all Logisim tunnels (`IF_pc`, `ID_inst`, `EX_alu_res`), and once `CS61CPU` passes all RISC-V tests, re-implement that exact 5-stage pipeline in synthesizable Verilog/SystemVerilog (via **ETHZ DDCA** or **Cornell ECE 4750**) with full `EX->EX` and `MEM->EX` forwarding.

- **Core Textbooks**: David Patterson & John Hennessy, *Computer Organization and Design: RISC-V Edition*, paired with Kernighan & Ritchie, *The C Programming Language (2nd Edition)*.

## Public Resources & Reference Repositories

- **Official UCB CS 61C Course Website (lectures, lab specs, project guides & RISC-V green card)**: <https://cs61c.org/>
- **Venus Web-Based RISC-V Simulator & Debugger**: <https://venus.cs61c.org/>
- **Logisim-evolution Open-Source Schematic Simulator**: <https://github.com/logisim-evolution/logisim-evolution>
- **Labs & Four Projects Reference Repository**: <https://github.com/appleweiping/cs61c>
