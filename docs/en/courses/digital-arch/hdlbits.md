# HDLBits & Verilator: Interactive Verilog RTL Practice

> - **Institution & Instructors**: University of Toronto spin-out platform / Henry Wong
> - **Prerequisites**: Boolean algebra and introductory combinational/sequential logic concepts (pairs seamlessly alongside ETHZ DDCA or MIT 6.004 from week one)
> - **Lab & Simulation Stack**: HDLBits online wave-judged synthesis & simulation engine (Quartus + ModelSim backend), paired locally with `Verilator` + `Surfer` / `GTKWave`
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 35–55 hours (180+ progressive synthesizable Verilog problems + local self-checking testbench practice)

## Why Software Programmers Struggle with RTL—and How HDLBits Cures It

Learners arriving from C, Python, or Rust almost universally bring a **sequential instruction mindset** into their first hardware modules: treating `for` loops as temporal iterations across clock cycles, reading `if-else` trees like CPU branch jumps, mixing blocking (`=`) and non-blocking (`<=`) assignments inside a single `always` block, or wiring counter bits directly into downstream flip-flop `clk` pins. Push that code into an FPGA or ASIC synthesis tool and you immediately trigger combinational feedback loops, accidental transparent latches, and fatal simulation-versus-silicon mismatches.

Created by University of Toronto computer architecture PhD Henry Wong, **HDLBits** is the most effective **Verilog RTL spatial-thinking and muscle-memory gym** available online. Across **180+ carefully sequenced circuit problems**, every submission is synthesized into hardware logic and simulated cycle-by-cycle against a golden reference module. Whenever an output diverges by even half a cycle, HDLBits renders aligned **`Yours` vs. `Ref` timing waveforms** directly in the browser—forcing you to drop `printf` guesswork and build the foundational reflex of every digital IC engineer: reading signals immediately prior to rising clock edges to pinpoint off-by-one cycle bugs.

## Progression Through the 180+ Problem Sets

1. **Verilog Language & Vector Slicing Idioms**: Bit concatenation `{a, b}`, sign-extension replication `{{16{in[15]}}, in}`, **indexed part-select `[base +: width]` / `[msb -: width]`** (indispensable for byte-lane strobes and parameterized barrel shifters), spatial `generate for` hardware instantiation, and latch-free `always @(*)` combinational defaults.
2. **Combinational Logic & Arithmetic Datapaths**: Multiplexer trees, priority encoders using `casez` don't-care wildcards, ripple-carry and carry-select adders, 100-digit cascaded BCD arithmetic, and Karnaugh-map logic minimization with don't-care conditions.
3. **Counters, Shift Registers & Cellular Automata**: Synchronous vs. asynchronous resets, multi-decade BCD enable chains (highlighted by the notoriously tricky 12-hour `Count clock` requiring simultaneous `11:59:59 -> 12:00:00` AM/PM toggling and `12:59:59 -> 01:00:00` rollover without glitching), Galois LFSR pseudo-random generators, and the 16×16 toroidal `Conwaylife` 2D cellular automaton updated entirely in parallel on a single clock tick.
4. **Finite State Machines & Real Serial Protocols (Core Highlights)**:
   - Visceral mastery of **Moore** machines (outputs depend strictly on registered state) vs. **Mealy** machines (outputs depend on current state *and* live inputs—responding one cycle earlier at the cost of combinational input-to-output timing paths);
   - **The Lemmings Suite (`Lemmings1` – `Lemmings4`)**: Factoring orthogonal state machines across walking, bump direction reversal, falling (while remembering previous direction), digging, and >20-cycle terminal splat preemption without exploding into unmaintainable spaghetti states;
   - **Physical Wire Protocol Controllers**: PS/2 3-byte mouse packet synchronization, UART asynchronous serial start/data/parity/stop-bit framing, and HDLC synchronous flag detection and bit destuffing.
5. **Verification, Bug Hunting & Testbench Authoring**: Reverse-engineering circuit behavior from specification waveforms, isolating subtle defects in broken RTL modules, and writing clock/stimulus generators.

## Synthesizable Two-Process FSM Pattern & Local `Verilator` Workflow

!!! important "Passing Browser Tests Is Half the Craft—Building Your Own Verification Harness Is the Rest"
    On HDLBits, the exhaustive testbench is written for you. In real silicon and FPGA teams, **verification consumes 60%–70% of total engineering time**. Starting with the complex counters, `Lemmings4`, and serial protocol problems, replicate and verify your modules locally using `Verilator` and `Surfer`.

Below is a clean, latch-free two-process UART byte receiver FSM demonstrating **single-system-clock design with a 1-cycle mid-bit baud enable pulse (`sample_en`)**—never dividing clocks in logic gates—followed by the 3-step local open-source verification flow:

```verilog
// Clean two-process synthesizable FSM: clocked state storage decoupled from combinational decode
module uart_byte_fsm (
    input  wire       clk,
    input  wire       rst,        // Synchronous active-high reset
    input  wire       sample_en,  // 1-cycle mid-bit baud pulse (never drive clk from a divider!)
    input  wire       rx_sync,    // 2-FF synchronized serial RX input line
    output reg  [7:0] rx_data,
    output reg        rx_done
);
    localparam [1:0] S_IDLE = 2'd0,
                     S_DATA = 2'd1,
                     S_STOP = 2'd2;

    reg [1:0] state, next_state;
    reg [2:0] bit_idx, next_bit_idx;
    reg [7:0] shift_reg, next_shift_reg;

    // 1. Pure combinational next-state & output decode: default assignments first = zero latches
    always @(*) begin
        next_state     = state;
        next_bit_idx   = bit_idx;
        next_shift_reg = shift_reg;
        rx_done        = 1'b0;

        if (sample_en) begin
            case (state)
                S_IDLE: begin
                    if (!rx_sync) begin // Start bit (logic 0) detected
                        next_state   = S_DATA;
                        next_bit_idx = 3'd0;
                    end
                end
                S_DATA: begin
                    next_shift_reg = {rx_sync, shift_reg[7:1]}; // Shift in LSB-first
                    if (bit_idx == 3'd7) next_state = S_STOP;
                    else                 next_bit_idx = bit_idx + 3'd1;
                end
                S_STOP: begin
                    if (rx_sync) rx_done = 1'b1; // Valid high stop bit -> assert 1-cycle done pulse
                    next_state = S_IDLE;
                end
                default: next_state = S_IDLE;
            endcase
        end
    end

    // 2. Pure sequential state registers: single posedge clk, non-blocking assignments (<=) only
    always @(posedge clk) begin
        if (rst) begin
            state     <= S_IDLE;
            bit_idx   <= 3'd0;
            shift_reg <= 8'd0;
        end else begin
            state     <= next_state;
            bit_idx   <= next_bit_idx;
            shift_reg <= next_shift_reg;
        end
        if (rx_done) rx_data <= shift_reg;
    end
endmodule
```

Compile, lint, and inspect compact `.fst` traces locally in seconds:

```bash
# 1. Strict static linting — zero tolerance for implicit wires, width truncation, or latches
verilator --lint-only -Wall uart_byte_fsm.v

# 2. Build fast C++ self-checking simulation binary with FST compressed waveform tracing
verilator --cc --exe --build --trace-fst -Wall uart_byte_fsm.v tb_uart.cpp
./obj_dir/Vuart_byte_fsm

# 3. Inspect state transitions and pre-edge sampling alignment in Surfer or GTKWave
surfer waveform.fst
```

### Three Non-Negotiable Waveform & RTL Rules Forged Here

- **Always Read the Signal Value Immediately *Left* of `posedge clk`**: The single most common beginner waveform mistake is looking at the new value a signal transitions *to* right on the vertical clock line. Under non-blocking (`<=`) flip-flop semantics, every register captures the stable level present **just before** the rising clock edge arrives.
- **Ban `#delay` and Gate-Divided Clocks from Synthesizable Modules**: Synthesis tools strip `#10` delays completely, and driving flip-flop `clk` pins from LUT combinational logic destroys static timing closure. Keep one global clock and gate slower updates with synchronous enable pulses.
- **Encode Preemption Explicitly in Multi-Condition FSMs**: When simultaneous events collide on the same cycle (such as landing on the ground on cycle 21 while hitting an obstacle in `Lemmings4`), express preemption priority cleanly via top-to-bottom `if / else if` hierarchy rather than duplicating entangled states.

## Public Resources & Tooling Links

- **HDLBits Official Problem Sets Hub**: <https://hdlbits.01xz.net/wiki/Problem_sets>
- **Verilator High-Performance Verilog/SystemVerilog Simulator & Linter**: <https://www.veripool.org/verilator/>
- **Surfer Modern Cross-Platform Waveform Viewer**: <https://surfer-project.org/>
- **GTKWave Classic Digital Waveform Analyzer**: <https://gtkwave.sourceforge.net/>
- **Recommended Companion Reference**: Stuart Sutherland, *Verilog and SystemVerilog Gotchas: 101 Common Coding Errors and How to Avoid Them*
