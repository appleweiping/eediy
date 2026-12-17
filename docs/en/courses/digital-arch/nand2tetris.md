# Nand2Tetris: Build a Modern Computer from First Principles (Parts I & II)

> - **Institution & Instructors**: Hebrew University of Jerusalem / Noam Nisan & Shimon Schocken
> - **Prerequisites**: Comfort with at least one general-purpose programming language (Python, Rust, C++, or Java for Part I's assembler and Part II's VM translator & compiler)
> - **Lab & Simulation Stack**: Official Nand2Tetris Hardware Simulator / Browser Web IDE, CPU Emulator, VM Emulator, plus your chosen host programming language
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 70–100 hours (6 hardware projects in Part I + 6 systems/compiler/OS projects in Part II)

## Why This Course Matters

Most learners experience hardware and software as two disconnected universes: boolean truth tables and flip-flops on one side, recursive functions, heap allocation, and 2D graphics on the other. **Nand2Tetris** (based on Nisan and Schocken's *The Elements of Computing Systems*) erases that boundary across twelve tightly scoped projects. Starting from a single primitive—a **2-input `NAND` gate**—you construct an entire 16-bit general-purpose computer (**Hack**), its assembler, a stack-based virtual machine, an object-oriented compiler, and a basic operating system library capable of running interactive games like Tetris.

Its enduring pedagogical triumph is **ruthless modularity**. Every week defines a crisp interface specification and an automated `.tst`/`.cmp` verification script. Once you prove that Week $k$'s module satisfies its functional contract, you treat it as a trusted black-box building block for Week $k+1$.

## The 12-Project Full-Stack Blueprint

### Part I: Hardware Architecture (Projects 1 – 6)

1. **Elementary Logic Gates (Project 1)**: Synthesize `Not`, `And`, `Or`, `Xor`, `Mux`, `DMux`, and their 16-bit bus variants exclusively out of `Nand` gates.
2. **Boolean Arithmetic & the Hack ALU (Project 2)**: Build half/full adders, a 16-bit ripple-carry adder, and the remarkably elegant **Hack ALU**, which computes 18 distinct arithmetic-logic operations purely by sequencing six 1-bit control flags (`zx`, `nx`, `zy`, `ny`, `f`, `no`) over zeroing, bitwise negation, addition, and bitwise AND.
3. **Sequential Memory Hierarchy (Project 3)**: Combine the built-in clocked `DFF` primitive with a 2-to-1 feedback mux to form a load-enabled 1-bit register (`Bit`), then recursively tree-decode buses from `RAM8` up to `RAM16K` alongside a 16-bit Program Counter (`PC` with priority reset, load, and increment).
4. **Machine-Language Programming (Project 4)**: Hand-code Hack assembly (`@value` A-instructions and `dest=comp;jump` C-instructions) to implement integer multiplication and an interactive keyboard-driven screen fill via memory-mapped I/O (`SCREEN` at `0x4000`, `KBD` at `0x6000`).
5. **The Hack CPU & Computer Integration (Project 5)**: Design instruction decode and jump-condition control logic for the single-cycle **Hack CPU**, wire it to instruction ROM and data memory in `Computer.hdl`, and boot real machine-code binaries.
6. **Two-Pass Assembler (Project 6)**: Write a host-language assembler that resolves label symbols and variable allocations on pass one and emits raw 16-bit binary `.hack` instructions on pass two.

### Part II: Virtual Machine, Compiler & OS (Projects 7 – 12)

7. **Stack Virtual Machine Translator (Projects 7 & 8)**: Lower a JVM/Wasm-style intermediate stack language (`push`/`pop` segments, arithmetic, `call`/`function`/`return` stack-frame preservation of `LCL`, `ARG`, `THIS`, `THAT`) down to bare Hack assembly.
8. **The Jack Compiler (Projects 9 – 11)**: Write a small game in the Java-like **Jack** language to learn its semantics, then engineer a lexical tokenizer, a recursive-descent parser, and a symbol-table-driven VM code generator supporting methods, constructors, fields, and arrays.
9. **Operating System Standard Library (Project 12)**: Implement `Math` (shift-and-add $O(w)$ multiply/divide and binary-search `sqrt`), `Memory` (linked-list heap `alloc`/`deAlloc`), `Screen` (Bresenham line/circle rasterization with sub-word bitmasking), `Output` (bitmap font blitting), `String`, and `Keyboard`.

## Crucial Engineering Perspective: What Nand2Tetris Intentionally Simplifies

!!! warning "Do Not Confuse Nand2Tetris HDL with Industrial Synthesizable Verilog"
    To make a 12-week gate-to-Tetris journey tractable, Nand2Tetris deliberately abstracts away physical electronics and modern microarchitectural realities. Every ECE learner should explicitly note what is hidden under the hood:

    - **Zero Gate Delay & Idealized Tick/Tock Clocking**: There are no propagation delays, glitches, setup/hold violations ($t_{su}$ / $t_h$), fan-out limits, or clock skew. In real silicon, a 16-bit ripple-carry adder chained directly into jump logic determines your critical timing path.
    - **Purely Structural Netlist HDL**: The custom `.hdl` language supports only structural pin wiring—no behavioral state machines, no multi-clock domains, no `X` (unknown) or `Z` (high-impedance) logic states, and no cycle-accurate bus handshakes.
    - **Single-Cycle Harvard Architecture Without Pipelining or Interrupts**: Hack uses separate 16-bit word-addressed instruction ROM and data RAM, executes everything in one idealized cycle (no 5-stage pipeline hazards or caches), and polls the keyboard instead of handling hardware interrupts.

**How to Use It Best**: Treat Nand2Tetris as your panoramic mental map of how computing layers stack together. Once finished, pivot immediately to **HDLBits** for real clocked Verilog RTL, followed by **ETHZ DDCA**, **UCB CS 61C**, or **Cornell ECE 4750** for pipelined RISC-V processors and real memory hierarchies.

## Public Resources & Reference Repositories

- **Official Nand2Tetris Portal (software suite, test scripts, lecture slides, and Chapters 1–6 free PDFs)**: <https://www.nand2tetris.org/>
- **Official Browser-Based Web IDE (zero-install HDL & CPU simulation)**: <https://nand2tetris.github.io/web-ide/>
- **Coursera Offerings**: Part I (<https://www.coursera.org/learn/build-a-computer>) · Part II (<https://www.coursera.org/learn/nand2tetris2>)
- **Complete 12-Project Reference Implementation Repository**: <https://github.com/appleweiping/nand2tetris>
