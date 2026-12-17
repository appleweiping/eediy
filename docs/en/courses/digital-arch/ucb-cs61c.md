# UCB CS 61C: Great Ideas in Computer Architecture

> - **Institution & Instructors**: University of California, Berkeley / Dan Garcia, Bora Nikolić & Krste Asanović
> - **Prerequisites**: Introductory programming and data structures; no prior C or digital logic background required
> - **Lab & Simulation Stack**: C (`GCC`, `CGDB`, `Valgrind`), `Venus` RISC-V ISA Simulator, `Logisim-evolution`, x86 AVX2 SIMD Intrinsics & OpenMP
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 100–130 hours (full lecture sequence + 10 weekly labs + 4 heavyweight engineering projects)

## Why This Course Matters

Taught at the **birthplace of the open RISC-V instruction set**—and regularly co-instructed by RISC-V chief architect Krste Asanović alongside digital VLSI authority Bora Nikolić and veteran educator Dan Garcia—UC Berkeley's **CS 61C** is a foundational systems-and-architecture benchmark worldwide.

Where traditional computer organization classes compartmentalize C pointers, assembly syntax, processor schematics, and cache formulas into disconnected textbook worksheets, CS 61C compels you to build and measure the **entire hardware/software stack as one continuous machine**: from raw heap bytes and Compiler-Assembler-Linker-Loader (`CALL`) relocation tables down through a working pipelined RISC-V datapath, and back up to cache-blocked, SIMD-vectorized, multicore C code.

## Technical Spine: The Six Great Ideas

1. **Byte-Level C Memory Layout & Number Representation**: Stripping away high-level runtime abstractions to master manual stack frames versus heap allocations, struct alignment, pointer arithmetic, two's complement overflow, and IEEE 754 floating-point edge cases (denormals, `NaN` propagation, catastrophic cancellation)—enforced under strict zero-leak `Valgrind` checks.
2. **RISC-V ISA & Calling Convention Discipline**: Authoring non-trivial nested procedures in `RV32I` assembly inside Berkeley's interactive `Venus` debugger. You internalize the strict contract separating caller-saved volatile registers (`t0–t6`, `a0–a7`) from callee-saved preserved registers (`s0–s11`, `sp`, `ra`) when automated calling-convention fuzzers deliberately overwrite every unpreserved register across every `jal` call.
3. **Synchronous Digital Logic & Pipelined RISC-V Datapaths**: Constructing flip-flop state registers, 32×32 register files (`x0` hardwired to zero), immediate sign-extension generators (`ImmGen`), and ALUs, then pipelining instruction execution across stages while resolving control hazards (branch flush / `nop` bubble insertion) and data hazards.
4. **Memory Hierarchy Locality, Data-Level & Thread-Level Parallelism**: Dissecting direct-mapped and set-associative `Tag / Index / Offset` address fields, quantifying temporal versus spatial locality, and combining **L1/L2 cache blocking (tiling)** with **256-bit AVX2 SIMD intrinsics** and **OpenMP** multithreading to unlock 30×–45× real-hardware speedups on dense matrix workloads.

## The Four Flagship Engineering Projects

- **Project 1 (`snek` / Low-Level C Memory Engineering)**: Implement a dynamic grid application manipulating heap-allocated structs and pointer chains under `Valgrind --leak-check=full` grading with zero tolerance for invalid reads or leaked blocks.
- **Project 2 (`CS61Classify` — Handwritten Neural Network Inference in Pure RISC-V Assembly)**: Write `relu`, `argmax`, vector `dot`, dense `matmul`, and binary weight file I/O exclusively in `RV32I` assembly, verified against randomized register-clobbering calling-convention checks.
- **Project 3 (`CS61CPU` — Pipelined RISC-V Processor in `Logisim-evolution`)**: The central hardware milestone of the course. You design, wire, and debug a complete `RV32I` pipelined CPU schematic inside `Logisim-evolution`—implementing arithmetic/memory instructions, branch comparators, immediate muxing, pipeline stage registers, and control ROM/logic capable of executing compiled RISC-V ELF binaries.
- **Project 4 (`NumC` — High-Performance Parallel Matrix Engine, featured in classic archived offerings)**: Engineer a C extension library for Python that accelerates dense matrix multiplication and matrix exponentiation via register blocking, cache tiling, AVX2 `_mm256_fmadd_pd` fused multiply-add intrinsics, and OpenMP thread pools.

## Core Code Patterns: RISC-V Stack Frame Preservation & Cache-Blocked AVX2 Kernel

Two code idioms capture the exact low-level rigor that CS 61C drills into every student—bulletproof assembly stack prologues/epilogues in Project 2 and hardware-aware cache tiling in Project 4:

```asm
# Project 2 (RV32I Calling Convention): Any non-leaf function executing 'jal' MUST
# allocate a 16-byte-aligned stack frame to save 'ra' and any 's' registers it touches.
matmul_row_step:
    addi sp, sp, -16        # Reserve stack frame
    sw   ra, 12(sp)         # Preserve return address (clobbered by inner jal!)
    sw   s0, 8(sp)          # Preserve callee-saved registers s0..s1
    sw   s1, 4(sp)

    mv   s0, a0             # Stash output pointer safely in callee-saved s0
    jal  ra, dot_product    # Volatile t0-t6 and a1-a7 may be destroyed across call
    sw   a0, 0(s0)          # Safely write result using intact s0

    lw   s1, 4(sp)          # Epilogue restores registers in reverse order
    lw   s0, 8(sp)
    lw   ra, 12(sp)
    addi sp, sp, 16
    ret
```

```c
// Project 4 (NumC optimization): Tile size BLK sized to L1 data cache + 4-wide AVX2 FMA
for (int ii = 0; ii < n; ii += BLK) {
    for (int kk = 0; kk < n; kk += BLK) {
        for (int jj = 0; jj < n; jj += BLK) {
            for (int i = ii; i < ii + BLK; ++i) {
                for (int k = kk; k < kk + BLK; ++k) {
                    __m256d a_vec = _mm256_set1_pd(A[i * n + k]); // Broadcast scalar A[i,k]
                    for (int j = jj; j < jj + BLK; j += 4) {
                        __m256d c_vec = _mm256_loadu_pd(&C[i * n + j]);
                        __m256d b_vec = _mm256_loadu_pd(&B[k * n + j]);
                        c_vec = _mm256_fmadd_pd(a_vec, b_vec, c_vec); // 4 FP64 MACs in parallel
                        _mm256_storeu_pd(&C[i * n + j], c_vec);
                    }
                }
            }
        }
    }
}
```

## Navigating Public Archives & Transitioning to Real RTL

!!! tip "How Self-Learners Bypass Closed Gradescope Repos Using Community Archives"
    Recent Berkeley semester starter repositories under `61c-teach` frequently lock behind campus authentication after finals or rely on private Gradescope autograders. **For self-study, pair the latest public lecture PDFs on `cs61c.org` with fully self-contained public semester archives—most notably Summer 2020 / Fall 2020—which preserve all four flagship projects (including `NumC`) alongside local Python/Bash test harnesses**, backed up in the community repositories and Wayback snapshots linked below.

!!! warning "Bridging from `Logisim-evolution` Schematics to Industrial Verilog"
    Wiring `CS61CPU` visually in `Logisim-evolution` builds strong spatial intuition—seeing bright green high wires or red bus-contention errors makes pipeline control tangible. However, graphical schematics rely heavily on named tunnels that silently mask bit-width typos, and real silicon is never designed by drawing gates with a mouse. Prefix every Logisim tunnel strictly by pipeline stage (`IF_pc`, `ID_inst`, `EX_alu_out`), and once `CS61CPU` passes all tests, re-implement that exact 5-stage pipeline in synthesizable Verilog via **[ETHZ DDCA](ethz-ddca.md)** or **[Cornell ECE 4750](cornell-ece4750.md)**.

- **Companion Textbooks**: David Patterson & John Hennessy, *Computer Organization and Design: RISC-V Edition*, paired with Brian Kernighan & Dennis Ritchie, *The C Programming Language (2nd Edition)*.

## Public Resources & Community Archives

- **Official UCB CS 61C Course Portal (current lecture slides, lab guides & RISC-V reference card)**: <https://cs61c.org/> (historical semester snapshots accessible via Wayback Machine: <https://web.archive.org/web/*/https://cs61c.org/>)
- **Venus Web-Based RISC-V ISA Simulator & Visual Stack/Memory Debugger**: <https://venus.cs61c.org/>
- **Logisim-evolution Open-Source Digital Schematic Simulator**: <https://github.com/logisim-evolution/logisim-evolution>
- **Community Self-Contained Summer 2020 Starter & Full 4-Project Archive (includes `NumC`)**: <https://github.com/PKUFlyingPig/CS61C-summer20>
- **Labs & Four Projects Complete Reference Implementation Repository**: <https://github.com/appleweiping/cs61c>
