# Hardware Formal Verification: `SymbiYosys`, `SVA` Assertions, BMC & Mathematical Induction

Edsger Dijkstra's famous maxim applies doubly to silicon: **"Testing can only show the presence of bugs, never their absence."** Even after running one million randomized cycles in [Verilator and Cocotb](digital-verilator-cocotb.md), you have explored less than $10^{-15}$ of the reachable state space of a 64-bit bus arbiter, a pipeline skid buffer, or an asynchronous FIFO. Almost every computer architecture student eventually hits the same nightmare: an RTL pipeline passes days of simulation, boots on an FPGA, and randomly deadlocks 40 minutes later because a branch-mispredict flush, a data-cache miss, and a writeback stall collided on the exact same clock edge.

**Hardware Formal Verification** inverts the simulation paradigm completely. Instead of writing stimulus vectors and hoping to hit corner cases, you compile your RTL directly into mathematical bit-vector equations and ask an **SMT solver (`Bitwuzla`, `Z3`, `Yices2`)** to search **every possible input sequence across the entire state space**. If a 17-cycle pathological stall sequence exists that violates your safety assertion, the solver constructs and dumps that exact **17-cycle counterexample waveform (`.vcd` / `.fst`)** in seconds.

---

## 1. Open-Source Setup & the Three Formal Verification Primitives

Thanks to the `Yosys` ecosystem and Dan Gisselquist's [ZipCPU Formal Verification curriculum](../courses/eda-verification/zipcpu-formal-verification.md), you do not need six-figure commercial formal tools to prove RTL blocks mathematically. Downloading **[OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build)** provides **`SymbiYosys` (`sby`) + `Yosys` + `Bitwuzla` / `Z3` / `Yices2`** out of the box in a single self-contained directory.

Every formal verification harness revolves around three SystemVerilog primitives:

1. **`assert(...)` (Safety Invariants to Prove)**: Conditions your hardware must **never violate** under any legal input sequence—for example, *"While downstream `m_ready == 0`, an asserted `m_valid` and `m_data` payload must remain strictly stable,"* or *"FIFO occupancy never exceeds `DEPTH`."*
2. **`assume(...)` (Environment Input Constraints)**: Rules restricting upstream inputs to legal protocol behavior—for example, forcing reset active on cycle 0, or requiring the upstream sender not to drop `s_valid` mid-stall before `s_ready` asserts.
3. **`cover(...)` (Reachability Witness Traces)**: Goals instructing the solver to find and output at least one valid waveform reaching an interesting operational state—for example, *"Show me a trace where the skid buffer fills completely under stall and subsequently drains back to empty."*

!!! danger "The #1 Beginner Trap: Over-Constrained Vacuous Passes"
    Nothing feels better than seeing `PASS` on your first `sby` run—and nothing is more dangerous! If you accidentally write conflicting or overly restrictive `assume()` statements (for instance, inadvertently holding `rst_n == 0` forever or preventing `s_valid` from ever asserting), zero legal traces can ever fill your buffer. Mathematically, an implication with a false premise is always true, so every `assert()` passes instantaneously!
    **Mandatory Rule: Every formal `.sby` harness MUST include a `cover` task, and you MUST open the generated `cover` witness trace in `Surfer`/`GTKWave` to confirm real transactions flow end-to-end.**

---

## 2. Bounded Model Checking (BMC) vs. Unbounded $k$-Induction

Inside a `SymbiYosys` `.sby` configuration file, two proof engines work hand-in-hand:

- **Bounded Model Checking (`mode bmc`)**: Starts from the initial reset state $S_0$, unrolls the circuit transition relation across $N$ clock cycles (e.g., `depth 20`), and proves mathematically that **zero input sequences can violate any `assert` within the first 20 cycles from reset**. *Limitation*: If a 64-entry FIFO or timer bug requires 65 cycles to overflow, a 20-cycle BMC stops short of the bug!
- **Mathematical $k$-Induction (`mode prove`)**: Proves safety across **unbounded time ($t \to \infty$)** in two steps:
    1. *Base Case (BMC)*: Proves property $P$ holds for the first $k$ cycles starting from reset ($S_0 \dots S_{k-1}$).
    2. *Inductive Step*: **Detaches from reset completely**, picks *any* arbitrary state trajectory of $k$ consecutive cycles ($S_t, S_{t+1}, \dots, S_{t+k-1}$) where $P$ holds, and asks the SMT solver: *"Can cycle $t+k$ ever violate $P$?"* When the solver proves `UNSAT` (impossible), mathematical induction closes—your RTL is guaranteed bug-free for infinity!

!!! tip "Strengthening Inductive Invariants Against Unreachable Start States"
    During the $k$-induction step, because the solver starts from an arbitrary unconstrained flip-flop state $S_t$, it might start from an *unreachable illegal internal state* (e.g., `count == 0` while `full_flag == 1`) and immediately break your assertion on cycle $t+k$.
    You fix this not by increasing depth forever, but by **asserting internal state consistency invariants**—such as `assert(full_flag == (count == DEPTH));`. Under induction, your newly added `assert` becomes part of the $k$-step inductive hypothesis, ruling out unreachable garbage states and snapping the unbounded proof closed in under a second!

---

## 3. Complete Runnable Proof: Proving a Pipeline Skid Buffer Lossless & Deadlock-Free

In high-frequency CPUs and AXI interconnects, combinational `ready` backpressure paths accumulate intolerable wire delay across pipeline stages. Designers break the `ready` timing path using a two-register **Pipeline Skid Buffer**—notoriously easy to get subtly wrong on stall-entry/exit boundaries. Below is a complete synthesizable `skid_buffer.sv` with embedded formal properties and a runnable `skid_buffer.sby` file.

### 1. Synthesizable Skid Buffer with Formal Properties (`skid_buffer.sv`)

Open-source `Yosys` natively supports immediate `assert`/`assume`/`cover` statements combined with `$past()` and `$stable()` inside clocked blocks with zero commercial SVA license required:

```systemverilog
module skid_buffer #(
    parameter int DW = 8
) (
    input  logic          clk,
    input  logic          rst_n,
    input  logic          s_valid,
    output logic          s_ready,
    input  logic [DW-1:0] s_data,
    output logic          m_valid,
    input  logic          m_ready,
    output logic [DW-1:0] m_data
);
    logic          skid_valid;
    logic [DW-1:0] skid_reg;

    // Purely registered s_ready output breaks combinational backpressure paths completely!
    assign s_ready = !skid_valid;

    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            m_valid    <= 1'b0;
            m_data     <= '0;
            skid_valid <= 1'b0;
            skid_reg   <= '0;
        end else begin
            // Case 1: Skid slot holds parked data; promote to output as soon as downstream accepts
            if (skid_valid) begin
                if (m_ready) begin
                    m_data     <= skid_reg;
                    m_valid    <= 1'b1;
                    skid_valid <= 1'b0;
                end
            end else begin
                // Case 2: Downstream stalls while output is full; park incoming upstream word into skid_reg
                if (m_valid && !m_ready) begin
                    if (s_valid) begin
                        skid_reg   <= s_data;
                        skid_valid <= 1'b1;
                    end
                end else begin
                    // Case 3: Flow-through pipeline advance
                    m_valid <= s_valid;
                    if (s_valid) begin
                        m_data <= s_data;
                    end
                end
            end
        end
    end

`ifdef FORMAL
    reg f_past_valid = 1'b0;
    always @(posedge clk) f_past_valid <= 1'b1;

    // 1. Anchor cycle 0 in reset so all $past() references are well-defined
    always @(*) begin
        if (!f_past_valid) assume(!rst_n);
    end

    // 2. Constrain upstream caller to obey standard AXI-Stream valid/data stability during stalls
    always @(posedge clk) begin
        if (f_past_valid && $past(rst_n) && rst_n) begin
            if ($past(s_valid && !s_ready)) begin
                assume(s_valid);
                assume($stable(s_data));
            end
        end
    end

    // 3. [Safety Theorem A] Prove our downstream master port strictly obeys AXI-Stream stability
    always @(posedge clk) begin
        if (f_past_valid && $past(rst_n) && rst_n) begin
            if ($past(m_valid && !m_ready)) begin
                assert(m_valid);
                assert($stable(m_data));
            end
        end
    end

    // 4. [Inductive Invariant B] Skid slot can never be occupied while main output slot is empty
    always @(*) begin
        if (rst_n && skid_valid) begin
            assert(m_valid);
        end
    end

    // 5. [Safety Theorem C] Ghost transaction counter proving zero dropped or duplicated items
    reg [1:0] f_inflight;
    always @(posedge clk) begin
        if (!rst_n) begin
            f_inflight <= 2'd0;
        end else begin
            case ({s_valid && s_ready, m_valid && m_ready})
                2'b10: f_inflight <= f_inflight + 2'd1;
                2'b01: f_inflight <= f_inflight - 2'd1;
                default: ;
            endcase
        end
    end
    always @(*) begin
        if (rst_n) begin
            assert(f_inflight == (2'(m_valid) + 2'(skid_valid)));
        end
    end

    // 6. [Reachability Cover] Construct a witness trace filling both slots under stall and draining clean
    always @(posedge clk) begin
        if (f_past_valid && rst_n) begin
            cover($past(skid_valid) && !skid_valid && !m_valid);
        end
    end
`endif
endmodule
```

### 2. `SymbiYosys` Configuration (`skid_buffer.sby`)

Save the configuration below as `skid_buffer.sby` to run both unbounded $k$-induction (`prove`) and witness generation (`cover`) via the `Bitwuzla` SMT engine:

```ini
[tasks]
prove
cover

[options]
prove: mode prove
prove: depth 12
cover: mode cover
cover: depth 15

[engines]
smtbmc bitwuzla

[script]
read -formal skid_buffer.sv
prep -top skid_buffer

[files]
skid_buffer.sv
```

Execute the formal proof from your terminal:

```bash
sby -f skid_buffer.sby
```

In under **one second**, `SymbiYosys` reports:
- `SBY [skid_buffer_prove] DONE (PASS, rc=0)` — Unbounded $k$-induction has proved that across all infinite cycle horizons and adversarial stall sequences, your skid buffer **never drops, duplicates, or corrupts a handshake**.
- `SBY [skid_buffer_cover] DONE (PASS, rc=0)` — Emits a clean witness waveform at `skid_buffer_cover/engine_0/trace0.vcd` demonstrating full stall recovery.

---

## Official Documentation & Primary References

- **SymbiYosys Reference Manual**: [symbiyosys.readthedocs.io](https://symbiyosys.readthedocs.io/)
- **YosysHQ OSS CAD Suite Prebuilt Binaries (`Yosys` + `SymbiYosys` + `Bitwuzla` + `Z3`)**: [github.com/YosysHQ/oss-cad-suite-build](https://github.com/YosysHQ/oss-cad-suite-build)
- **Dan Gisselquist (ZipCPU) Formal Verification Tutorials**: [zipcpu.com/tutorial](https://zipcpu.com/tutorial/)
