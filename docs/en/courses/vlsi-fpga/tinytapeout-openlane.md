# TinyTapeout & LibreLane: Open-Source RTL-to-GDSII Silicon Tapeout

> - **Community & Leads**: Open-Source Silicon Community (TinyTapeout & Zero to ASIC Course) / Matt Venn & The OpenROAD Project contributors
> - **Prerequisites**: Synthesizable Verilog / SystemVerilog design and self-checking verification with `Verilator` or `cocotb`
> - **Lab & Physical Implementation Stack**: `Yosys` (logic synthesis), `LibreLane` / `OpenROAD` (automated floorplan, CTS & place-and-route), `OpenSTA` (multi-corner static timing signoff), `Magic` / `KLayout` (GDSII layout & DRC/LVS verification), `SkyWater SKY130` & `IHP SG13G2` manufacturable open PDKs
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 50–80 hours (running the local 130 nm RTL-to-GDSII physical signoff flow, post-route SDF gate-level simulation, and optionally taping out a custom ASIC tile)

## Why Open Silicon Transformed ECE Self-Education

For four decades, pushing an RTL module all the way to **manufactured foundry silicon (GDSII photomask tapeout)** was locked behind six-figure proprietary EDA licenses, restrictive foundry NDAs, and tens of thousands of dollars in Multi-Project Wafer (MPW) shuttle fees. Independent learners had to stop at FPGA bitstreams and treat physical ASIC backend implementation as an inaccessible black box.

The open-sourcing of real, manufacturable foundry Process Design Kits—**Google / SkyWater `SKY130` (130 nm CMOS)** and **IHP `SG13G2` (130 nm SiGe BiCMOS)**—paired with the **Yosys + OpenROAD** autonomous physical design engine (orchestrated via **`LibreLane`**, the modernized Python-based successor to OpenLane) and Matt Venn's **TinyTapeout** shuttle program, tore that wall down. Today, anyone can execute a complete, foundry-clean **RTL-to-GDSII physical signoff flow** locally on a laptop for **USD 0**—and optionally spend roughly **USD 50 to USD 150** for a shuttle slot to receive a physical development PCB carrying an actual silicon die etched with their custom circuit!

## Inside the Seven-Stage Open RTL-to-GDSII Physical Flow

Walking your SystemVerilog module through **LibreLane** and the TinyTapeout / Zero to ASIC guides exposes every physical transformation between behavioral code and nanometer metal polygons:

1. **Logic Synthesis & Technology Mapping (`Yosys` + `ABC`)**: Elaborating behavioral SystemVerilog and mapping boolean logic networks onto physical foundry standard cells (e.g., `sky130_fd_sc_hd` NAND, NOR, AOI21, muxes, and resettable D flip-flops).
2. **Floorplanning & Power Distribution Network (`OpenROAD`)**: Sizing core utilization (typically 50%–65% to leave routing headroom), snapping boundary I/O pins, and weaving multi-layer metal power rings and straps (`VPWR` / `VGND`) to bound resistive IR voltage drop.
3. **Global & Detailed Placement**: Analytically distributing and legally snapping thousands of standard cells onto powered site rows while inserting substrate tap cells (preventing CMOS latch-up) and decoupling capacitors (decaps).
4. **Clock-Tree Synthesis (`TritonCTS`) & Automated Hold Repair**: Synthesizing balanced clock buffer trees to minimize skew across all sequential sinks, followed immediately by automated delay-buffer insertion along fast contamination paths (`t_CD`) to eliminate hold-time violations under real clock-tree skew.
5. **Global & Detailed Multi-Layer Routing (`FastRoute` & `TritonRoute`)**: Routing thousands of nets across 5+ stacked metal layers (`met1`–`met5`) and vias while automatically inserting **antenna protection diodes** so plasma-etching charge accumulation during wafer fabrication cannot rupture thin MOSFET gate oxides.
6. **Parasitic RC Extraction & Multi-Corner Timing Signoff (`OpenSTA`)**: Extracting distributed metal wire resistance and coupling capacitance (`.spef`) and proving nonnegative setup and hold slack across extreme Process-Voltage-Temperature (PVT) corners—**Slow-Slow (100°C, low $V_{DD}$)** for setup and **Fast-Fast (-40°C, high $V_{DD}$)** for hold.
7. **Physical Verification (`Magic` & `KLayout` DRC / LVS)**: Proving **zero Design Rule Check (DRC)** geometric width/spacing/density violations and **clean Layout-Versus-Schematic (LVS)** transistor-netlist equivalence before streaming out the final `.gds` / `.oas` mask file!

## Standard TinyTapeout ASIC Wrapper & `LibreLane` Flow Configuration

Every TinyTapeout user project conforms to a clean, standardized 24-data-pin top-level SystemVerilog interface (`8` dedicated inputs, `8` dedicated outputs, `8` bidirectional tristate I/Os, clock, and active-low reset) multiplexed onto the package pads. Below is a tapeout-safe wrapper enforcing **2-FF off-chip input synchronization and explicit deterministic hardware resets**, paired with a `LibreLane` configuration JSON:

```systemverilog
// TinyTapeout standardized ASIC top-level wrapper (SkyWater SKY130 & IHP SG13G2 compatible)
`default_nettype none
module tt_um_eediy_alu_demo (
    input  wire [7:0] ui_in,    // 8 dedicated off-chip inputs
    output wire [7:0] uo_out,   // 8 dedicated off-chip outputs
    input  wire [7:0] uio_in,   // 8 bidirectional I/Os: input path
    output wire [7:0] uio_out,  // 8 bidirectional I/Os: output driver path
    output wire [7:0] uio_oe,   // 8 bidirectional I/Os: direction enable (1=output, 0=input)
    input  wire       ena,      // Tile enable asserted when your project is active on die
    input  wire       clk,      // System clock (e.g., 50 MHz -> 20.0 ns period)
    input  wire       rst_n     // External active-low hardware reset
);
    // ASIC Rule 1: Synchronize asynchronous off-chip pin inputs via 2-FF stages
    logic [7:0] cmd_sync_s1, cmd_sync_s2;
    logic [7:0] acc_reg;

    // ASIC Rule 2: NEVER assume registers power up to zero! Reset every state bit explicitly!
    always_ff @(posedge clk) begin
        if (!rst_n) begin
            cmd_sync_s1 <= 8'h00;
            cmd_sync_s2 <= 8'h00;
            acc_reg     <= 8'h00;
        end else begin
            cmd_sync_s1 <= ui_in;
            cmd_sync_s2 <= cmd_sync_s1;
            acc_reg     <= acc_reg + cmd_sync_s2;
        end
    end

    // ASIC Rule 3: Tie every unused output and tristate enable deterministically (zero X-states!)
    assign uo_out  = acc_reg;
    assign uio_out = 8'h00;
    assign uio_oe  = 8'h00;
    wire _unused_ok = &{ena, uio_in, 1'b0};
endmodule
```

```json
{
  "DESIGN_NAME": "tt_um_eediy_alu_demo",
  "VERILOG_FILES": ["dir::src/tt_um_eediy_alu_demo.sv"],
  "CLOCK_PORT": "clk",
  "CLOCK_PERIOD": 20.0,
  "FP_CORE_UTIL": 55,
  "PL_TARGET_DENSITY_PCT": 60,
  "RUN_LINTER": true,
  "QUIT_ON_SYNTH_CHECKS": true,
  "QUIT_ON_TIMING_VIOLATIONS": true,
  "QUIT_ON_MAGIC_DRC": true,
  "QUIT_ON_LVS_ERROR": true
}
```

## Silicon Has No `Ctrl+Z`: Three Non-Negotiable Pre-Tapeout Signoff Rules

!!! danger "Three Mistakes That Permanently Brick First-Time ASIC Tapeouts"
    1. **Unreset Flip-Flops & `X`-State Lockup (Mandatory Gate-Level Simulation!)**: FPGAs initialize flip-flops to `0` during bitstream configuration, breeding dangerous habits. **Real CMOS ASIC flip-flops power up into random `0`/`1` states (`X` in simulation)!** If a feedback accumulator, ring counter, or valid bit lacks an explicit reset path from `rst_n`, `X` propagates permanently around the loop. Always run **post-route Gate-Level Simulation (`GLS`)** on the synthesized standard-cell netlist with back-annotated `.sdf` timing in `cocotb` + `Icarus Verilog` / `Verilator` before signing off GDSII!
    2. **Microarchitectural Economy Under Strict Area & Pin Budgets**: Fitting a RISC-V CPU, synth, or DSP accelerator inside a $160 \times 100\,\mu\text{m}^2$ TinyTapeout tile (~1,000 flip-flops) teaches unforgettable hardware frugality: replacing 32-bit single-cycle multipliers with bit-serial shift-add units, sharing adders across states, and streaming instructions/data off-chip over QSPI PSRAM rather than burning die area on register arrays.
    3. **Ban Internal Tristates & Constrain Every I/O Pin**: Use pure standard-cell multiplexers inside the core (reserving tristate drivers strictly for top-level I/O pad wrappers), pass all external pins through 2-FF synchronizers, and define realistic `set_input_delay` / `set_output_delay` margins in your `.sdc` timing constraints.

## Public Resources & Open-Silicon Toolchains

- **TinyTapeout Official Portal (free digital design workshops, zero-install GitHub Actions GDSII flow, interactive 3D GDS viewer & shuttle schedule)**: <https://tinytapeout.com/>
- **Zero to ASIC Course (Matt Venn's open-silicon deep dives & tapeout interviews)**: <https://zerotoasiccourse.com/>
- **LibreLane Modern Open-Source RTL-to-GDSII ASIC Flow**: <https://github.com/librelane/librelane>
- **The OpenROAD Project Autonomous Digital Backend Engine**: <https://theopenroadproject.org/>
- **Yosys Open Synthesis Suite**: <https://yosyshq.net/yosys/> · **KLayout GDSII/OASIS Viewer & DRC Engine**: <https://www.klayout.de/>
- **Open-Source Manufacturable Foundry PDKs**: SkyWater SKY130 (<https://github.com/google/skywater-pdk>) · IHP 130 nm SG13G2 (<https://github.com/IHP-GmbH/IHP-Open-PDK>)
