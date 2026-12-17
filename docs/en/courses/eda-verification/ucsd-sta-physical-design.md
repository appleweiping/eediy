# UCSD CSE 241A & OpenSTA: Static Timing Analysis & Physical Design

> - **Institution & Authors**: UC San Diego / Andrew B. Kahng (Principal Investigator of `The OpenROAD Project`, IEEE Fellow) & Jens Lienig
> - **Prerequisites**: Digital logic & RTL fundamentals, directed acyclic graph (DAG) algorithms (topological sort, shortest/longest paths), and first-order RC transient circuits
> - **Lab & Simulation Stack**: `OpenSTA` (production-grade open static timing engine), `OpenROAD` (`LibreLane`), Synopsys Design Constraints (`.sdc`), `SkyWater SKY130` / `Nangate45` Liberty (`.lib`) & parasitic SPEF files
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 80–100 hours (Kahng & Lienig physical-design chapters + hands-on `OpenSTA` / `OpenROAD` multi-corner timing closure labs)

## Why Behavioral RTL Simulation Lies About Real Silicon Speed

In an ideal RTL simulator like `Verilator`, wires have zero resistance, fanout-of-64 nets transition instantaneously, and every flip-flop across a 10 mm die sees the rising clock edge at the exact same picosecond. On real deep-submicron silicon, **metal interconnect RC delay routinely dominates transistor switching delay**; clock edges arrive at leaf flip-flops separated by tens to hundreds of picoseconds of skew; and IR voltage droop plus random dopant variation shift gate delays dynamically across the die.

Taught at UC San Diego by **Andrew B. Kahng**—architect of the DARPA-backed **`OpenROAD`** autonomous RTL-to-GDSII toolchain—and paired with his classic textbook ***VLSI Physical Design: From Graph Partitioning to Timing Closure*** (co-authored with Jens Lienig, Igor Markov, and Jin Hu), **CSE 241A** bridges the divide between microarchitectural RTL and foundry timing signoff. Even better, **`OpenSTA`** gives independent learners the exact same C++/Tcl graph-timing engine used inside `OpenROAD` and commercial signoff workflows—completely open source and ready to run against real `SkyWater SKY130` standard-cell libraries on a laptop.

---

## Four Core Pillars of Timing Closure & Physical Implementation

### 1. The STA Timing DAG and Setup / Hold Slack Equations

Simulating test vectors can never guarantee that you triggered the single slowest carry-chain sensitization among $2^N$ state transitions. **Static Timing Analysis (STA)** discards input vectors entirely and models the gate-level netlist as a weighted **Timing Directed Acyclic Graph (DAG)**. A single $O(V+E)$ forward topological sweep computes worst/best **Arrival Times (AT)** at every pin; a backward sweep propagates **Required Arrival Times (RAT)** from capture endpoints.

For a synchronous register-to-register path clocked at period $T_{\text{clk}}$ with launch clock network latency $T_{\text{launch}}$, capture clock latency $T_{\text{capture}}$, and clock skew $\delta_{\text{skew}} = T_{\text{capture}} - T_{\text{launch}}$:

- **Setup Slack Constraint (preventing late arrival at the *next* clock edge)**:
  $$\text{Slack}_{\text{setup}} = \big(T_{\text{clk}} + \delta_{\text{skew}} - t_{\text{setup}} - t_{\text{uncertainty}}\big) - \big(t_{\text{cq,max}} + t_{\text{comb,max}}\big) \ge 0$$
  Notice $T_{\text{clk}}$ appears directly: negative setup slack limits $F_{\max}$ and is fixed via deeper pipelining, logic restructuring, Vt swapping (HVT $\rightarrow$ LVT), gate upsizing, or load buffering.
- **Hold Slack Constraint (preventing fast race-through at the *same* clock edge)**:
  $$\text{Slack}_{\text{hold}} = \big(t_{\text{cq,min}} + t_{\text{comb,min}}\big) - \big(\delta_{\text{skew}} + t_{\text{hold}} + t_{\text{uncertainty}}\big) \ge 0$$
  **Non-negotiable silicon rule: $T_{\text{clk}}$ does NOT appear in the hold equation!** If you tape out a chip with a hold violation, slowing the external oscillator from 500 MHz down to 10 kHz will *not* rescue it—data races through on every single active edge and corrupts state immediately. Hold fixing (delay buffer insertion on short paths) must be completed *after* Clock Tree Synthesis (CTS) across all fast corners.

### 2. Liberty NLDM / CCS Models & Elmore vs. Arnoldi RC Interconnect Delay

- **Non-Linear Delay Model (NLDM) & Composite Current Source (CCS)**: Inside a foundry `.lib` file, every cell timing arc stores 2D lookup tables indexed by **input transition time (slew)** and **output capacitive load ($C_{\text{load}}$)** to interpolate propagation delay and output slew. On high-resistance nanoscale wires where near-end wire resistance shields far-end capacitance (**resistive shielding**), modern signoff engines upgrade from lumped $C_{\text{load}}$ NLDM to effective capacitance ($C_{\text{eff}}$) and current-source CCS waveforms.
- **Elmore Delay & Arnoldi Model-Order Reduction (MOR)**: Extracted SPEF parasitics turn each routed net into a distributed RC tree. **Elmore delay** matches the first moment of the impulse response in linear tree-walk time, $\tau_{\text{Elmore}, i} = \sum_k R_{ik} C_k$ (where $R_{ik}$ is the shared upstream path resistance from driver to nodes $i$ and $k$), guiding fast inner-loop placement optimization—and proving mathematically why periodic **repeater buffer insertion** reduces quadratic $O(L^2)$ long-wire delay to linear $O(L)$. For final signoff accuracy, `OpenSTA` employs **Arnoldi Krylov-subspace moment matching** to compute multi-pole step responses and accurate far-end slew degradation.

### 3. Clock Tree Synthesis (CTS) & Useful Skew Optimization

Novices often assume Clock Tree Synthesis must enforce strict zero skew ($\delta_{\text{skew}} = 0$) everywhere. CSE 241A demonstrates why **Useful Skew** is a powerful physical-design lever: if Pipeline Stage 1 misses setup by $-180\text{ ps}$ while Stage 2 has $+650\text{ ps}$ of positive slack, deliberately delaying the clock arrival at the boundary flip-flop by $+220\text{ ps}$ borrows time across the register boundary—closing timing at zero RTL cost, provided hold slack on Stage 2 remains positive!

### 4. Multi-Corner Multi-Mode (MCMM), OCV/POCV & CPPR

Production timing closure requires simultaneous signoff across functional and scan-test modes over dozens of **PVT corners**: slow process / low voltage / high temp (`SS` for setup) alongside fast process / high voltage / cold or temperature-inversion corners (`FF` for hold). You learn how **On-Chip Variation (OCV / statistical POCV)** derates launch versus capture paths differently on the same die, and how **Common Path Pessimism Removal (CPPR)** credits back physically impossible delay differences along clock tree buffers shared upstream of the launch/capture divergence point.

---

## Hands-On Lab: Multi-Corner Timing Signoff Script in `OpenSTA`

Install `OpenSTA` (bundled automatically inside `IIC-OSIC-TOOLS` or `OpenROAD`) and run this standalone Tcl signoff script against any `Yosys`-synthesized gate-level netlist and `SkyWater SKY130` `.lib` files:

```tcl
# File: run_sta.tcl  ---  Execute via: sta -exit run_sta.tcl
# 1. Define Slow (Setup) and Fast (Hold) PVT corners
define_corners ss_corner ff_corner
read_liberty -corner ss_corner sky130_fd_sc_hd__ss_100C_1v60.lib
read_liberty -corner ff_corner sky130_fd_sc_hd__ff_n40C_1v95.lib

# 2. Load synthesized gate-level Verilog netlist & resolve hierarchy
read_verilog riscv_core_synth.v
link_design riscv_core

# 3. Optional post-routing extracted RC parasitics
# read_spef riscv_core.spef

# 4. Apply Synopsys Design Constraints (SDC) for a 100 MHz (10.0 ns) clock
create_clock -name core_clk -period 10.0 [get_ports clk]
set_clock_uncertainty -setup 0.25 [get_clocks core_clk]
set_clock_uncertainty -hold  0.10 [get_clocks core_clk]

# Bound primary I/O external arrival/departure windows & pin capacitances
set data_ins [remove_from_collection [all_inputs] [get_ports clk]]
set_input_delay  -clock core_clk 2.0 $data_ins
set_output_delay -clock core_clk 2.0 [all_outputs]
set_load 0.03 [all_outputs]

# 5. Audit unconstrained pins first, then inspect Setup & Hold critical paths
check_timing -verbose

puts "=== [SETUP SIGNOFF @ SS 100C 1.60V] ==="
report_checks -corner ss_corner -path_delay max \
    -fields {slew cap input_pins net fanout} -digits 3

puts "=== [HOLD SIGNOFF @ FF -40C 1.95V] ==="
report_checks -corner ff_corner -path_delay min \
    -fields {slew cap input_pins net fanout} -digits 3

report_wns
report_tns
```

Inspect the `slew` and `fanout` columns first whenever `WNS < 0`: an undersized `_1` drive-strength gate charging a high-fanout net produces a sluggish 1.5 ns transition slew that inflates downstream cell delays *and* burns massive short-circuit crowbar current.

---

## Real-World `.sdc` & Signoff Pitfalls

!!! warning "Two `.sdc` Constraint Mistakes That Cause Dead Silicon"
    - **Blanket `set_false_path` Between Asynchronous Clock Domains**: Slapping `set_false_path -from clk_a -to clk_b` across a multi-bit Gray-coded async FIFO bus tells the router it has *infinite* time budget—allowing Bit 0 to route in 0.2 ns while Bit 4 detours for 5.0 ns, destroying the single-bit-change Gray-code invariant and corrupting pointers! Always constrain multi-bit CDC buses with bounded `set_max_delay -datapath_only` less than one source clock period.
    - **Celebrating `WNS = 0.00` Without Running `check_timing`**: If a clock-divider register lacks a `create_generated_clock` definition, every downstream flip-flop becomes unconstrained and silently disappears from `report_wns`. Always gate signoff scripts on zero `unconstrained_endpoints` in `check_timing -verbose`.

---

## Public Resources & Verified Links

- **Prof. Andrew B. Kahng's UCSD VLSI CAD Lab & CSE 241A Course Archive**: <https://vlsicad.ucsd.edu/>
- **`OpenSTA` Official Open-Source Static Timing Engine Repository**: <https://github.com/The-OpenROAD-Project/OpenSTA>
- **`The OpenROAD Project` Autonomous RTL-to-GDSII Flow**: <https://github.com/The-OpenROAD-Project/OpenROAD>
- **Companion Textbook Portal (*VLSI Physical Design: From Graph Partitioning to Timing Closure*, 2nd Ed.)**: <https://www.ifte.de/books/pd/index.html>
