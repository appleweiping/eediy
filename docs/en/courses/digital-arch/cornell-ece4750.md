# Cornell ECE 4750: Computer Architecture

> - **Institution & Instructors**: Cornell University / Christopher Batten
> - **Prerequisites**: Solid digital logic, Verilog basics, C programming, and single-cycle CPU organization (complete ETHZ DDCA or UCB CS 61C first)
> - **Lab & Simulation Stack**: Synthesizable Verilog RTL, `PyMTL3` (Python hardware modeling & verification framework), `Verilator`, `pytest`, RISC-V cross-toolchain
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 130–160 hours (rigorous microarchitecture lectures + 4–5 industrial-grade multicore/cache/on-chip-network RTL projects)

## Why This Course Is the Gateway to Real Silicon Engineering

Finishing a textbook 5-stage RISC-V pipeline in an introductory course often creates a dangerous illusion of mastery—until you face real SoC design constraints:

1. **Memory Never Responds in One Fixed Cycle**: The moment instruction fetch and data loads take anywhere from 1 cycle (L1 hit) to 40+ cycles (cache miss, bank conflict, or bus arbitration), brittle ad-hoc pipeline `stall` wires deadlock or silently corrupt in-flight instructions.
2. **Multicore Concurrency & Coherence**: Connect four cores across an on-chip ring network to a shared banked cache, introduce atomic memory operations (`AMO`), and suddenly protocol livelock and race conditions lurk behind every state transition.
3. **Verification Scale**: Eyeballing 30 cycles of waveforms cannot catch a forwarding-under-backpressure bug that only manifests once every 50,000 cycles under randomized memory stalls.

Christopher Batten's **Cornell ECE 4750** bridges the gap between classroom diagrams and industrial chip design. It pairs deep quantitative computer architecture with a disciplined **multi-level modeling (Functional, Cycle-Level, and Synthesizable RTL) and automated verification methodology** used across top processor design teams.

## Core Engineering Methodology

### 1. Latency-Insensitive `val/rdy` Microprotocols

Every module boundary in ECE 4750 communicates through disciplined valid/ready (`val/rdy`, analogous to AXI-Stream) stream handshakes: a transaction transfers on `posedge clk` if and only if `val && rdy` are both asserted. You learn to enforce strict **combinational loop avoidance** (never combinational-couple `rdy` back to `val` carelessly) and deploy normal, pipe, and bypass queues to absorb arbitrary multi-cycle downstream backpressure cleanly.

### 2. Orthogonal Datapath vs. Control Separation

Monolithic behavioral Verilog spaghetti is forbidden. Every hardware block—from iterative multipliers and the 5-stage `TinyRV2` processor down to the write-back set-associative cache—is partitioned into a structural **Datapath** (MUXes, register files, SRAM macros, pipeline registers) and a table/FSM-driven **Control Unit**, priming your RTL for clean downstream ASIC synthesis and PPA analysis.

### 3. Agile Hardware Verification with `PyMTL3 + Verilator + pytest`

Cornell's open-source **PyMTL3** framework turns hardware verification into a superpower:

- **Unified Golden Reference & Random Backpressure Fuzzing**: Write concise Functional-Level (FL) and Cycle-Level (CL) models in Python, then wrap your hand-coded **Verilog RTL** via `Verilator` under the exact same `pytest` harness. Automated test sources and sinks inject randomized stall delays on every memory and network channel—exposing subtle pipeline interlock bugs within seconds.
- **Cycle-Accurate ASCII Line Tracing**: Before drowning in 200-signal `.vcd` dumps, every module implements a 1-line per-cycle text trace (`0042: F 00000208 | D lw x2,0(x1) | X # | M * | W`). You spot the exact cycle and interface where a bubble, squash, or deadlock occurs in your terminal, then open `GTKWave` surgically on that 10-cycle window.

## The Four-Project Multicore SoC Progression

1. **Lab 1 (Variable-Latency Iterative Multiplier)**: Master `val/rdy` streaming interfaces, datapath/control partitioning, line tracing, and parameterized `pytest` corner-case suites.
2. **Lab 2 (Pipelined `TinyRV2` RISC-V Processor)**: Build a full 5-stage bypassed RISC-V core tolerant of arbitrary variable-latency instruction/data memory stalls and external coprocessor/accelerator queues.
3. **Lab 3 (Blocking Set-Associative Write-Back Cache)**: Interface against realistic **synchronous 1-cycle-read-latency SRAM macros** (handling the notorious 1-cycle address-to-data pipeline offset without losing hits!), dirty victim write-back evictions, LRU replacement, and multi-word cache-line refills.
4. **Lab 4 (Quad-Core Processor with Ring Network & Banked Cache)**: Integrate four pipelined RISC-V cores, private instruction caches, a packetized **multi-node Ring On-Chip Network**, and a multi-banked shared data cache—evaluating real IPC and multicore parallel speedup on compiled C/RISC-V benchmarks.

## Companion Textbook & Survival Advice

- **Primary Textbook**: John L. Hennessy & David A. Patterson, *Computer Architecture: A Quantitative Approach (6th Edition)*—focus especially on Appendix C (Pipelining), Chapter 2 (Memory Hierarchy), and Chapter 5 (Thread-Level Parallelism & Snooping/Directory Coherence).
- **Hard-Earned Advice**: Do **not** touch your keyboard on Lab 3 (Cache) or Lab 4 (Multicore) until you have sketched the exact datapath schematic, synchronous SRAM read-latch timing diagram, and complete FSM transition table on paper. Patching cache FSM bugs one waveform at a time without an architectural invariant is guaranteed misery.

## Public Resources & Verified Links

- **Cornell ECE 4750 Official Course Portal (exceptionally detailed illustrated lecture PDFs, lab manuals & readings)**: <https://www.csl.cornell.edu/courses/ece4750/>
- **PyMTL3 Open-Source Hardware Modeling & Verification Framework**: <https://github.com/pymtl/pymtl3>
- **Verilator High-Performance Verilog Simulator**: <https://www.veripool.org/verilator/>
