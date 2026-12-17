# Open Digital ASIC Flow & Affordable Silicon: `Yosys`, `OpenROAD`/`LibreLane` STA & `TinyTapeout`

Passing functional simulation in [Verilator and Cocotb](digital-verilator-cocotb.md) is only the halfway mark to manufacturing a real integrated circuit. On physical silicon, wires cease to be zero-delay abstractions: resistive metal tracks and coupling capacitances dominate path delay, thousands of simultaneously switching flip-flops pull transient current spikes across resistive power grids (IR drop), and clock edges arrive at distant corners of the die tens to hundreds of picoseconds apart (clock skew).

Historically, physical RTL-to-GDSII implementation was locked behind million-dollar commercial EDA toolchains (Design Compiler, Innovus/ICC2, PrimeTime). Today, **[The OpenROAD Project](https://theopenroadproject.org/)** and **`LibreLane` (the modular Nix/Docker successor to OpenLane 2)** let any independent learner take synthesizable SystemVerilog all the way to multi-corner Static Timing Analysis (STA) closure and DRC/LVS-clean **`GDSII` layout** on a laptop—and fabricate actual 130 nm silicon on a student budget through **[TinyTapeout](https://tinytapeout.com/)**.

---

## 1. Inside the Six-Stage Open-Source RTL-to-GDSII Pipeline

A standard-cell ASIC backend flow executes six tightly coupled physical transformations (paired closely with [UCSD CSE 241A Static Timing & Physical Design](../courses/eda-verification/ucsd-sta-physical-design.md) and [TinyTapeout & LibreLane](../courses/vlsi-fpga/tinytapeout-openlane.md)):

1. **Logic Synthesis (`Yosys` + `ABC`)**:
   Parses behavioral SystemVerilog alongside foundry Liberty timing/power characterizations (`.lib`, such as `sky130_fd_sc_hd` or IHP `sg13g2_stdcell`), mapping logic equations onto concrete NAND/NOR/AOI standard cells, adders, and D flip-flops. Always run `yosys -p "read_verilog -sv rtl/top.sv; synth -top top; stat"` early to inspect gate count and logic depth before entering physical design.
2. **Floorplanning & Power Delivery Network (`OpenROAD` Floorplan + PDN)**:
   Establishes die/core dimensions and **core utilization** (keep initial utilization around `40%–55%` so later timing-repair buffers have room to breathe!), places boundary I/O pins, inserts substrate tap cells (preventing CMOS latch-up) and decoupling capacitor fillers, and weaves upper-metal `VDD/VSS` power straps to bound dynamic IR drop.
3. **Global & Detailed Placement (`RePlAce` / `OpenDP`)**:
   Solves electrostatics-inspired analytical density optimization to spread tens of thousands of cells smoothly across legal standard-cell rows while performing initial gate sizing and high-fanout buffering.
4. **Clock Tree Synthesis (`TritonCTS`)**:
   Builds a balanced buffer tree from the root clock port to every sequential flip-flop sink based on actual placed coordinates, minimizing **clock skew** across the die.
5. **Global/Detailed Routing & Antenna Repair (`FastRoute` / `TritonRoute`)**:
   Routes every net across multi-layer metal tracks obeying foundry spacing rules. Long intermediate metal wires that could accumulate plasma charge during fabrication and puncture thin MOSFET gate oxides (**Antenna Violations**) are automatically repaired via upper-layer jumpers or reverse-biased antenna protection diodes.
6. **Parasitic Extraction, Multi-Corner STA & Physical Signoff (`OpenSTA` + `Magic`/`KLayout` + `netgen`)**:
   Extracts 3D interconnect RC parasitics into `.spef` files, verifies setup and hold timing across all PVT corners in `OpenSTA`, checks geometric DRC rules and LVS netlist equivalence, and streams out final manufacturing **`GDSII`**.

---

## 2. Static Timing Analysis (`OpenSTA`) Fundamental Inequalities & Closure Playbook

Digital timing signoff hinges on two numbers reported by **`OpenSTA`**: **WNS (Worst Negative Slack)** and **TNS (Total Negative Slack)**. **Both Setup WNS and Hold WNS must be $\ge 0$ across every signoff corner.**

Let $T_{\text{clk}}$ denote the clock period and $\Delta t_{\text{skew}} = t_{\text{clk,capt}} - t_{\text{clk,launch}}$ denote clock arrival skew between capture and launch flip-flops:

### 1. Setup Timing Check (Max-Path Delay — Governs Maximum $f_{\max}$)
$$\text{Slack}_{\text{setup}} = (T_{\text{clk}} + \Delta t_{\text{skew}}) - \left(t_{cq,\max} + t_{\text{logic,max}} + t_{\text{wire,max}} + t_{\text{setup}}\right) \ge 0$$

- **Worst-Case Corner**: Slow process, high temperature, low supply voltage (**`SS, 125°C, 1.62 V`** on SKY130), where MOSFET drive current drops and cell propagation delays peak.
- **How to Fix Setup Violations**: Relax `CLOCK_PERIOD` if frequency headroom permits; **refactor deep combinational RTL paths by inserting pipeline registers** (e.g., splitting a single-cycle 32-bit divider or Wallace multiplier across two clock stages); or switch `Yosys` synthesis strategy from area-optimized to delay-optimized.

### 2. Hold Timing Check (Min-Path Delay — Fatal Regardless of Clock Frequency!)
$$\text{Slack}_{\text{hold}} = \left(t_{cq,\min} + t_{\text{logic,min}} + t_{\text{wire,min}}\right) - (\Delta t_{\text{skew}} + t_{\text{hold}}) \ge 0$$

!!! danger "Why Hold Violations Kill Fabricated Chips Permanently"
    Look closely at the hold inequality above: **the clock period $T_{\text{clk}}$ does not appear anywhere in the equation!**
    If a fabricated chip suffers a **setup violation** at `50 MHz`, slowing your bench clock generator down to `25 MHz` lets the chip boot and run cleanly. If a short register-to-register path suffers a **hold violation** at the fast-cold-high-voltage corner (**`FF, -40°C, 1.98 V`**)—meaning newly launched data races ahead and overwrites the downstream flip-flop on the *very same clock edge*—**slowing the clock down to `1 Hz` will not save the chip!** Always confirm `LibreLane` inserts sufficient hold-fixing delay buffers so `hold_wns >= 0.0` across all `ff` and `tt` corners before tapeout.

---

## 3. Minimal Runnable `LibreLane` Configuration & SDC Timing File

With `LibreLane` installed (or inside the [IIC-OSIC-TOOLS container](env-git-makefile.md)), any clean SystemVerilog block requires only a **`config.json`** and a standard **`.sdc` (Synopsys Design Constraints)** file:

```json
{
  "DESIGN_NAME": "axis_linear_mac",
  "VERILOG_FILES": ["dir::rtl/axis_fir_tap.sv"],
  "CLOCK_PORT": "clk",
  "CLOCK_PERIOD": 20.0,
  "FP_CORE_UTIL": 45,
  "PL_TARGET_DENSITY_PCT": 55,
  "PNR_SDC_FILE": "dir::constraints/base.sdc",
  "SIGNOFF_SDC_FILE": "dir::constraints/base.sdc"
}
```

Pair it with `constraints/base.sdc` defining a `50 MHz` (`20 ns`) clock, realistic clock jitter uncertainty, and boundary I/O budgets:

```tcl
# Define 20 ns (50 MHz) master clock with 250 ps jitter/skew uncertainty margin
create_clock -name clk -period 20.0 [get_ports clk]
set_clock_uncertainty 0.25 [get_clocks clk]

# Constrain synchronous external input arrival and output required windows (20% of period)
set clk_input [get_ports clk]
set non_clk_inputs [lsearch -inline -all -not -exact [all_inputs] $clk_input]
set_input_delay  4.0 -clock [get_clocks clk] $non_clk_inputs
set_output_delay 4.0 -clock [get_clocks clk] [all_outputs]
set_load 0.05 [all_outputs]
```

Run the complete synthesis-through-signoff flow in one command and inspect your multi-layer GDSII silicon layout in `KLayout`:

```bash
librelane --pdk sky130A config.json
# Inspect the resulting DRC/LVS-clean GDSII layout:
klayout runs/*/final/gds/axis_linear_mac.gds
```

---

## 4. Real Fabricated Silicon on a Student Budget: `TinyTapeout`

Buying a dedicated Multi-Project Wafer (MPW) shuttle seat normally costs tens of thousands of USD. Created by Matt Venn, **[TinyTapeout](https://tinytapeout.com/)** subdivides an open-PDK shuttle die into hundreds of standardized user tiles (roughly $160 \times 100\,\mu\text{m}$ per single tile—fitting ~1,000 standard logic gates, enough for a compact RISC-V / 8-bit CPU, SPI/UART peripherals, audio synthesizers, or quantized neural-network MAC engines) multiplexed onto package pins:

1. **Zero-Install Cloud GDS Build**: Fork the official GitHub template, drop in your verified SystemVerilog files, and push—**GitHub Actions automatically runs `LibreLane`, checks STA/DRC, and renders an interactive browser 3D silicon layout preview**.
2. **Real Packaged ASIC Delivered to Your Desk**: `TinyTapeout` runs frequent shuttles on both **`SkyWater SKY130`** and **`IHP SG13G2`** (including mixed-signal analog + digital tiles!). For roughly USD 50 to USD 200 depending on shuttle options, you receive a complete plug-and-play carrier PCB carrying your fabricated silicon die alongside an onboard RP2040 controller and logic-analyzer header pins for real hardware bring-up.

---

## Official Documentation & Primary References

- **The OpenROAD Project Documentation**: [openroad.readthedocs.io](https://openroad.readthedocs.io/)
- **LibreLane (OpenLane 2) Digital ASIC Flow Docs**: [librelane.readthedocs.io](https://librelane.readthedocs.io/)
- **Yosys Open Synthesis Suite Manual**: [yosyshq.readthedocs.io](https://yosyshq.readthedocs.io/)
- **OpenSTA Static Timing Engine**: [github.com/parallaxsw/OpenSTA](https://github.com/parallaxsw/OpenSTA)
- **TinyTapeout Shuttle Portal & Guides**: [tinytapeout.com](https://tinytapeout.com/)
