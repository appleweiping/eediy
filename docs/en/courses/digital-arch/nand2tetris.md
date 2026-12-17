# Nand2Tetris: Build a Modern Computer from First Principles (Parts I & II)

> - **Institution & Instructors**: Hebrew University of Jerusalem / Noam Nisan & Shimon Schocken
> - **Prerequisites**: Comfort with at least one general-purpose programming language (Python, Rust, C++, or Java for writing the assembler, VM translator, and compiler)
> - **Lab & Simulation Stack**: Official Nand2Tetris Browser Web IDE (or desktop Java Hardware Simulator, CPU Emulator, and VM Emulator) plus your host programming language
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 70–100 hours (6 hardware architecture projects in Part I + 6 VM/compiler/OS projects in Part II)

## Why This Course Matters

Many students experience hardware and software as two disconnected worlds: boolean truth tables and flip-flops on one side, recursive functions, heap memory allocators, and 2D raster graphics on the other. **Nand2Tetris** (accompanied by Nisan and Schocken's textbook *The Elements of Computing Systems, 2nd Edition*) erases that divide across twelve tightly engineered projects. Starting from a single given primitive—a **2-input `NAND` gate** plus a basic clocked `DFF`—you build a complete 16-bit general-purpose computer (**Hack**), its two-pass assembler, a stack-based virtual machine translator, an object-oriented compiler, and a compact operating system standard library capable of running interactive games like Pong and Tetris.

Its pedagogical strength lies in **strict modular abstraction contracts**. Every project specifies exact pin or language interfaces alongside automated `.tst` / `.cmp` verification scripts. Once Week $k$'s module passes its contract tests, you rely on it cleanly as a trusted building block for Week $k+1$—And even if you ever stumble on one layer, the official suite provides golden built-in chips and emulators so your progress up the stack never stalls.

## The 12-Project Full-Stack Blueprint

### Part I: Hardware Architecture (Projects 1 – 6)

1. **Elementary Logic Gates (Project 1)**: Construct `Not`, `And`, `Or`, `Xor`, `Mux`, `DMux`, and their 16-bit bus and multi-way variants (`Mux4Way16`, `Mux8Way16`) exclusively from structural `Nand` wiring.
2. **Boolean Arithmetic & the Minimalist Hack ALU (Project 2)**: Build half adders, full adders, a 16-bit ripple-carry `Add16`, and the remarkably compact **Hack ALU**—which synthesizes **18 distinct arithmetic and bitwise functions** (`0`, `1`, `-1`, `x+1`, `D-A`, `!D`, etc.) purely by sequencing six 1-bit control flags (`zx`, `nx`, `zy`, `ny`, `f`, `no`) across conditional zeroing, bitwise negation, addition, and bitwise AND, while emitting `zr` (zero) and `ng` (negative) status flags.
3. **Sequential Memory Hierarchy (Project 3)**: Pair the clocked `DFF` primitive with a 2:1 enable feedback mux to create a 1-bit loadable register (`Bit`), array 16 of them into `Register`, and recursively tree-decode addresses from `RAM8` up through `RAM64`, `RAM512`, `RAM4K`, and `RAM16K`, alongside a 16-bit Program Counter (`PC` with priority `reset > load > inc`).
4. **Bare-Metal Assembly & Memory-Mapped I/O (Project 4)**: Hand-write Hack machine assembly (`@value` A-instructions and `dest=comp;jump` C-instructions) to implement integer multiplication and an interactive loop polling the memory-mapped keyboard register (`KBD` at `0x6000`) to paint bitmaps into video RAM (`SCREEN` at `0x4000`).
5. **The Hack CPU & Top-Level Computer Integration (Project 5)**: Decode the 16-bit instruction format into datapath mux selects, register write enables, and conditional jump triggers inside `CPU.hdl`, integrate `ROM32K`, `CPU`, and `Memory` inside `Computer.hdl`, and execute compiled `.hack` game binaries.
6. **Two-Pass Assembler (Project 6)**: Switch to Python, Rust, or C++ and write a two-pass assembler that records `(LABEL)` instruction addresses on pass one, allocates RAM slots for user variables starting at address `16` on pass two, and emits 16-bit binary machine code.

### Part II: Virtual Machine, Compiler & Micro-OS (Projects 7 – 12)

7. **Stack Virtual Machine Translator (Projects 7 & 8)**: Translate a JVM/WebAssembly-style intermediate stack language (`push`/`pop` across `local`, `argument`, `this`, `that`, `temp`, `pointer`, `static` segments, plus `function`, `call`, and `return`) into bare Hack assembly—mastering exact **activation stack frame layout** (saving `RETURN_ADDR`, `LCL`, `ARG`, `THIS`, `THAT` and restoring caller `SP` cleanly across nested recursion).
8. **Object-Oriented Jack Compiler (Projects 9 – 11)**: Write a small interactive application in the Java-like **Jack** language, then engineer a lexical tokenizer, an LL(1) recursive-descent parser, and a two-tier symbol-table VM code generator supporting constructors, methods (`this` pointer binding), fields, and arrays.
9. **Operating System Standard Library (Project 12)**: Implement the runtime OS services in Jack: `Math` ($O(16)$ shift-and-add multiplication/division without hardware multipliers, plus binary-search `sqrt`), `Memory` (free-list heap `alloc`/`deAlloc`), `Screen` (Bresenham line/circle rasterization using bitwise word masking), `Output` (8×11 bitmap font rendering), `String`, and `Keyboard`.

## Structural Instruction Decode Inside `CPU.hdl`

Students tackling Project 5 often overcomplicate instruction decoding. Hack's 16-bit encoding is specifically crafted so `instruction[15]` acts as the master switch between **A-instructions (`0vvvvvvvvvvvvvvv`)** and **C-instructions (`111accccccdddjjj`)**, mapping bit fields straight onto hardware control wires:

```text
// Project 5 Hack CPU structural control slice (.hdl):
// instruction[15] == 0 -> A-instruction (load 15-bit constant into A register)
// instruction[15] == 1 -> C-instruction:
//   instruction[12]    (a-bit)  selects A register vs. M[A] RAM read data into ALU Y input
//   instruction[11..6] (c1..c6) drive Hack ALU control pins (zx, nx, zy, ny, f, no)
//   instruction[5..3]  (d1..d3) gate write-enables for A-reg, D-reg, and data RAM writeM
//   instruction[2..0]  (j1..j3) test ALU flags for < 0 (ng), == 0 (zr), and > 0 (!ng & !zr)

Not(in=ng, out=notNg);
Not(in=zr, out=notZr);
And(a=notNg, b=notZr, out=pos);             // Strictly positive ALU output (> 0)
And(a=instruction[2], b=ng,  out=jlt);      // j1 & (ALU < 0)
And(a=instruction[1], b=zr,  out=jeq);      // j2 & (ALU == 0)
And(a=instruction[0], b=pos, out=jgt);      // j3 & (ALU > 0)
Or(a=jlt, b=jeq, out=jle);
Or(a=jle, b=jgt, out=jmpMatch);
And(a=instruction[15], b=jmpMatch, out=pcLoad); // Critical guard: never jump on an A-instruction!
PC(in=aRegOut, load=pcLoad, inc=true, reset=reset, out[0..14]=pc);
```

## Crucial Silicon Perspective: What Nand2Tetris Intentionally Abstracts Away

!!! warning "Do Not Confuse Nand2Tetris `.hdl` with Industrial Synthesizable Verilog"
    To make an end-to-end gate-to-Tetris journey achievable in 100 hours, Nand2Tetris deliberately removes physical electronics and modern microarchitectural hazards. Keep three boundaries crystal clear as an ECE learner:

    - **Zero Gate Delay & Idealized Tick/Tock Timing**: The simulator models zero propagation delay, no combinational glitches, no setup/hold windows ($t_{\text{su}}$ / $t_{\text{h}}$), and no clock skew. On real silicon, chaining a 16-bit ripple-carry ALU directly into PC jump decode in one clock cycle severely limits maximum clock frequency.
    - **Purely Structural Netlist HDL**: Nand2Tetris `.hdl` permits only static pin wiring of sub-chips—no behavioral `always` blocks, no FSM `case` synthesis, no unknown (`X`) reset states, and no multi-clock domain crossings.
    - **Single-Cycle Word-Addressed Harvard Machine**: Hack separates instruction ROM from data RAM, lacks byte addressing, executes every instruction in one idealized cycle (no 5-stage pipeline forwarding or caches), and relies on software polling rather than hardware interrupt traps.

**Recommended Next Step**: Use Nand2Tetris as your panoramic mental scaffold. The moment you finish, move immediately to **[HDLBits](hdlbits.md)** to build real clocked Verilog RTL habits, then tackle **[ETHZ DDCA](ethz-ddca.md)**, **[UCB CS 61C](ucb-cs61c.md)**, or **[Cornell ECE 4750](cornell-ece4750.md)** for pipelined RISC-V cores and realistic memory systems.

## Public Resources & Reference Repositories

- **Official Nand2Tetris Portal (open-source software suite, test scripts, slides & Chapters 1–6 free textbook PDFs)**: <https://www.nand2tetris.org/>
- **Official Browser-Based Web IDE (zero-install HDL simulation, waveform inspection & grading)**: <https://nand2tetris.github.io/web-ide/>
- **Coursera Video Courses**: Part I Hardware (<https://www.coursera.org/learn/build-a-computer>) · Part II Compiler & OS (<https://www.coursera.org/learn/nand2tetris2>)
- **Complete 12-Project Reference Implementation Repository**: <https://github.com/appleweiping/nand2tetris>
