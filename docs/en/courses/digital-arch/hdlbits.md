# HDLBits & Verilator: Interactive Verilog RTL Practice

> - **Institution & Instructors**: University of Toronto spin-out platform / Henry Wong
> - **Prerequisites**: Boolean algebra and introductory combinational/sequential logic concepts (pairs seamlessly alongside ETHZ DDCA or MIT 6.004)
> - **Lab & Simulation Stack**: HDLBits online wave-judged synthesis & simulation engine (Quartus + ModelSim backend), paired locally with `Verilator` + `GTKWave` / `Surfer`
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 35–55 hours (180+ progressive Verilog design & verification problems + local testbench practice)

## Why Software Programmers Struggle with RTL—and How HDLBits Fixes It

Engineers coming from C, Python, or Rust almost universally bring a **sequential instruction mindset** to their first Verilog modules: treating `for` loops as temporal iterations, reading `if-else` trees like branching control flow, and mixing blocking (`=`) with non-blocking (`<=`) assignments inside the same `always` block. Feed that code into a real ASIC or FPGA synthesis tool and you get combinational feedback loops, accidental transparent latches, and simulation-synthesis mismatches.

Created by Henry Wong at the University of Toronto, **HDLBits** is the sharpest **RTL muscle-memory gym** on the web. Across **180+ curated problems**, every submission is compiled and simulated cycle-by-cycle against a golden reference circuit. Whenever your design diverges, HDLBits renders aligned **`Yours` vs. `Ref` timing waveforms** right in the browser—training the single most important reflex in digital engineering: diagnosing off-by-one clock-edge sampling bugs directly from signal traces.

## Progression Through the Problem Sets

1. **Verilog Language & Vector Idioms**: Bit concatenation `{a, b}`, replication `{4{sign}}`, indexed part-select `[base +: width]` (indispensable for byte lanes and barrel shifters), `generate` spatial hardware instantiation, and latch-free `always @(*)` combinational blocks.
2. **Combinational Logic & Arithmetic**: Multiplexers, priority encoders with `casez` wildcards, ripple-carry and carry-select adders, 100-digit BCD arithmetic, and Karnaugh-map minimization with don't-cares.
3. **Counters, Shift Registers & Cellular Automata**: Synchronous vs. asynchronous resets, multi-decade BCD counters (culminating in the notorious 12-hour `Count clock` with `12 -> 01` rollover and `AM/PM` toggling—an unforgiving test of enable-chain corner cases), Galois LFSRs, and the 16×16 `Conwaylife` toroidal 2D cellular automaton.
4. **Finite State Machines & Serial Protocols (The Crown Jewel)**:
   - Concrete mastery of **Moore** (outputs depend solely on state registers) vs. **Mealy** (outputs depend on current state *and* live inputs—one cycle faster response at the cost of combinational input-to-output timing paths);
   - **The Lemmings Suite (`Lemmings1` – `Lemmings4`)**: Layered orthogonal state machines combining walking, bump-reversal, falling, digging, and splat-counter preemption without degenerating into unmaintainable spaghetti states;
   - **Real Wire Protocols**: PS/2 3-byte mouse packet framing, UART serial start/data/parity/stop-bit datapaths, and HDLC synchronous bit-destuffing and flag detection.
5. **Verification & Bug Hunting**: Reading timing waveforms to reverse-engineer RTL specifications, writing stimulus testbenches, and isolating defects inside broken modules.

## Moving Beyond the Browser: Local `Verilator + GTKWave` Engineering Workflow

!!! important "Writing RTL Is Only Half the Job—Self-Checking Verification Is the Real Craft"
    On HDLBits, the golden testbench is written for you. In real FPGA and silicon teams, **verification consumes 60–70% of total engineering effort**. Starting from the multi-state FSM and serial protocol problems, replicate your solutions locally under an industrial open-source simulation flow:

```bash
# 1. Strict static linting — zero tolerance for implicit nets, width truncation, or latches
verilator --lint-only -Wall uart_rx.sv

# 2. Compile into a fast C++ binary (or drive from Python via cocotb) with FST waveform tracing
verilator --cc --exe --build --trace-fst -Wall uart_rx.sv tb_uart_rx.cpp
./obj_dir/Vuart_rx

# 3. Inspect state transitions and counter alignment in GTKWave or Surfer
gtkwave dump.fst
```

### Three Non-Negotiable RTL Habits Forged Here

- **Never Use `#delay` or Logic-Divided Clocks in Synthesizable Code**: `#10` delays are ignored by synthesis, and driving flip-flop `clk` pins from LUT/gate outputs creates uncontrolled clock skew. Keep a single clean system clock and gate state updates with single-cycle synchronous clock-enable (`ce`) pulses.
- **Two-Block FSM Hygiene**: Separate state storage (`always @(posedge clk)`) cleanly from next-state combinational decode (`always @(*)`). Make `next_state = state;` the very first line of every combinational FSM block so no branch can ever infer an unintended latch.
- **Read Signals Just *Before* the Rising Clock Edge**: Beginners routinely misread waveforms by looking at the value a signal transitions *to* at `posedge clk`. Under non-blocking assignment (`<=`) semantics, every flip-flop samples the stable value present **immediately prior** to the active clock edge.

## Public Resources & Tooling Links

- **HDLBits Problem Sets Hub**: <https://hdlbits.01xz.net/wiki/Problem_sets>
- **Verilator Open-Source Verilog/SystemVerilog Simulator & Linter**: <https://www.veripool.org/verilator/>
- **GTKWave Waveform Viewer**: <https://gtkwave.sourceforge.net/>
- **Surfer Modern Waveform Viewer**: <https://surfer-project.org/>
- **Recommended Companion Book**: Stuart Sutherland, *Verilog and SystemVerilog Gotchas: 101 Common Coding Errors and How to Avoid Them*
