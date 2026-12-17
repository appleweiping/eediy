# Zero to ASIC & TinyTapeout: Open-Source RTL-to-GDSII Silicon Flow

> - **Institution & Instructors**: Open-Source Silicon Community (Zero to ASIC Course & TinyTapeout) / Matt Venn & OpenROAD contributors
> - **Prerequisites**: Synthesizable Verilog / SystemVerilog design and cycle-accurate verification with `Verilator` or `cocotb`
> - **Lab & Simulation Stack**: `Yosys` (synthesis), `OpenROAD` / `LibreLane` (automated P&R), `OpenSTA` (multi-corner static timing signoff), `Magic` / `KLayout` (layout & DRC/LVS), `SkyWater SKY130` & `IHP SG13G2` Open PDKs
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 50–80 hours (mastering the local RTL-to-GDSII physical flow, gate-level post-P&R verification, and taping out a real custom ASIC tile)

## Why Open Silicon Changed ECE Education Forever

For four decades, taking an RTL design all the way to **manufactured foundry silicon (GDSII tapeout)** was locked behind six-figure proprietary EDA licenses, strict foundry NDAs, and tens of thousands of dollars in Multi-Project Wafer (MPW) shuttle fees. Self-learners had to stop at FPGA bitstreams and guess what happened inside real ASIC backend flows.

The release of manufacturable open-source Process Design Kits—**Google / SkyWater `SKY130` (130 nm CMOS)** and **IHP `SG13G2` (130 nm SiGe BiCMOS)**—combined with the **Yosys + OpenROAD** physical implementation stack and Matt Venn's **TinyTapeout** shuttle program, shattered that barrier. Today, any self-learner can run a complete, industrial-style **RTL-to-GDSII physical signoff flow** on a laptop for free—and optionally pay the price of a textbook to receive an actual PCB carrying a real silicon die with their custom design etched in nanometer aluminum and copper layers.

## Inside the Complete Open-Source RTL-to-GDSII Pipeline

Guided by **LibreLane** (the modernized successor to OpenLane orchestrating OpenROAD) and the TinyTapeout / Zero to ASIC curriculum, you walk your SystemVerilog design through every physical transformation required by a semiconductor foundry:

1. **Logic Synthesis (`Yosys` + `ABC`)**: Elaborating behavioral RTL and technology-mapping boolean networks onto physical standard cells (e.g., `sky130_fd_sc_hd` NAND/NOR/AOI gates, muxes, and D flip-flops).
2. **Floorplanning & Power Distribution Network (`OpenROAD`)**: Defining die/core utilization ratios, placing boundary I/O pins, and synthesizing multi-layer metal power rings and straps (`VPWR`/`VGND`) to bound IR voltage drop.
3. **Global & Detailed Placement**: Legally snapping thousands of standard cells onto site rows, inserting substrate tap cells and decoupling capacitors (decaps), and minimizing wirelength and routing congestion.
4. **Clock-Tree Synthesis (`TritonCTS`) & Hold Repair**: Building balanced clock buffer trees to minimize clock skew across all sequential elements, followed immediately by automated buffer insertion along fast contamination paths to eliminate hold-time violations.
5. **Global & Detailed Routing (`FastRoute` & `TritonRoute`)**: Routing signal nets across 5+ stacked metal layers and vias while inserting **antenna diodes** so plasma-etching charge accumulation during fabrication does not rupture delicate MOSFET gate oxides.
6. **Parasitic RC Extraction & Multi-Corner Timing Signoff (`OpenSTA`)**: Extracting distributed wire resistance/capacitance (`.spef`) and proving nonnegative timing slack across extreme Process-Voltage-Temperature (PVT) corners—**Slow-Slow / high-temp / low-$V_{DD}$** for setup and **Fast-Fast / cold / high-$V_{DD}$** for hold.
7. **Physical Verification (`Magic` & `KLayout` DRC / LVS)**: Proving **zero Design Rule Check (DRC)** geometric spacing/width violations and **clean Layout-Versus-Schematic (LVS)** netlist equivalence before streaming out the final `.gds` / `.oas` photomask file!

## Silicon Has No `Ctrl+Z`: Critical Pre-Tapeout Discipline

!!! danger "Three Mistakes That Kill First-Time ASIC Tapeouts"
    1. **Assuming Registers Power Up Initialized to `0`**: Unlike FPGAs—whose configuration SRAM resets flip-flops to zero on boot—**real CMOS ASIC flip-flops power up into random `0`/`1` states (`X` in simulation)!** Any state machine, ring counter, or valid pipeline bit missing an explicit hardware reset path can lock up permanently on silicon. Always run **Gate-Level Simulation (GLS)** on the post-route standard-cell netlist with SDF timing annotations to prove deterministic reset recovery!
    2. **Respecting Area & Pin Budgets Through Microarchitecture**: Fitting a RISC-V CPU, synth, or neural accelerator inside a $160 \times 100\,\mu\text{m}^2$ TinyTapeout tile (~1,000 flip-flops) teaches visceral hardware economy: bit-serial ALUs instead of 32-bit combinational multipliers, external QSPI PSRAM streaming instead of giant register arrays, and resource sharing.
    3. **Synchronizing All Off-Chip Inputs**: Every external pin enters your tile asynchronously relative to your internal clock tree. Pass asynchronous inputs through 2-FF synchronizers and constrain I/O paths cleanly in your `.sdc` timing file.

## Public Resources & Open-Silicon Toolchains

- **TinyTapeout Official Portal (free digital design workshops, browser/GitHub Actions GDSII flow, 3D GDS viewer & shuttle schedule)**: <https://tinytapeout.com/>
- **Zero to ASIC Course (Matt Venn's open-silicon deep dives & engineering interviews)**: <https://zerotoasiccourse.com/>
- **The OpenROAD Project (autonomous RTL-to-GDSII digital backend engine)**: <https://theopenroadproject.org/>
- **LibreLane Open-Source ASIC Flow**: <https://github.com/librelane/librelane>
- **Yosys Open Synthesis Suite**: <https://yosyshq.net/yosys/> · **KLayout GDSII Viewer & DRC Engine**: <https://www.klayout.de/>
- **Open-Source Foundry PDKs**: SkyWater SKY130 (<https://github.com/google/skywater-pdk>) · IHP SG13G2 (<https://github.com/IHP-GmbH/IHP-Open-PDK>)
