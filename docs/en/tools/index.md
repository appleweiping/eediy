# Essential Toolchains & Open Silicon Overview

In PKU's `csdiy.wiki`, MIT's *Missing Semester* (Shell, Git, Vim, Make, containers) is treated as prerequisite zero for every computer science student. For an **independent EE / ECE (Electrical and Computer Engineering) learner**, command-line fluency and Git version control are equally foundational—yet hardware engineering poses an additional practical hurdle: **how do you escape campus-locked commercial EDA licenses and expensive laboratory racks so you can execute the complete loop—from analytical derivation and circuit/RTL simulation to physical layout signoff and real bench measurement—on a personal computer and a modest home desk?**

Traditional undergraduate labs often train students to click through menus inside proprietary software suites without explaining netlist internals, SPICE convergence physics, Synopsys Design Constraints (SDC), or scripted regression testing. The moment your university VPN or floating license expires, your workflow stops working. This chapter documents **13 practical toolchain and research-workflow guides** actively adopted across open-source silicon communities (FOSSi Foundation, TinyTapeout, SkyWater/IHP MPW shuttles), agile hardware startups, and academic research groups—built entirely around zero-license open/free software and affordable benchtop instruments.

---

## Complete Comparison of All 13 Tool & Workflow Guides

The table below maps every guide in this chapter against legacy campus software, our open/free reference stack, and the concrete engineering artifacts you will produce:

| Guide | Legacy Proprietary Suite | EEDIY Open / Free Standard Stack | Concrete Deliverables & Verification Skills |
| --- | --- | --- | --- |
| **[1. WSL2, Containers & Git/Makefile Workflows](env-git-makefile.md)** | Manual zip backups & shared lab workstations | `WSL2` (Ubuntu 24.04) + `IIC-OSIC-TOOLS` Docker + `Git` + `GNU Make` | Containerized open-PDK setup, hardware-specific `.gitignore` rules, deterministic `Makefile` regression targets, and CI automation |
| **[2. Advanced SPICE Simulation & Convergence](spice-simulation.md)** | Point-and-click HSPICE / PSpice menus | `ngspice` + `LTspice` + `Xyce` + Python batch runners | Deep command of `.op/.ac/.tran/.noise/.four`, fixing `Timestep too small` and singular matrices, scripted PVT corner & Monte Carlo sweeps |
| **[3. Open Analog IC Flow (SKY130 + xschem)](analog-spice-sky130.md)** | Cadence Virtuoso + Spectre + Calibre | `xschem` + `ngspice` + `SkyWater SKY130` / `IHP SG13G2` + `Magic` / `KLayout` + `netgen` | Foundry 130 nm CMOS/BiCMOS $g_m/I_D$ sizing, common-centroid physical layout, DRC/LVS verification, and RC parasitic extraction (PEX) |
| **[4. Fast RTL Simulation & Cocotb Verification](digital-verilator-cocotb.md)** | ModelSim / Questa / VCS manual waveform stimulus | `Verilator` + `Cocotb` + `pytest` + `Surfer` / `GTKWave` | Multithreaded compiled C++ cycle-accurate simulation, strict `-Wall` static linting, Python `async/await` coroutines against golden models |
| **[5. Hardware Formal Verification (SymbiYosys)](formal-symbiyosys.md)** | JasperGold / VC Formal | `SymbiYosys` (`sby`) + `Yosys` + `Z3` / `Bitwuzla` | Writing `assert`/`assume`/`cover` properties, Bounded Model Checking (BMC), and $k$-induction to mathematically prove skid-buffers & FIFOs bug-free |
| **[6. Open Digital ASIC Flow & TinyTapeout](digital-rtl-openroad.md)** | Synopsys Design Compiler + ICC2 + PrimeTime | `Yosys` + `OpenROAD` (`LibreLane`) + `OpenSTA` + `TinyTapeout` | Full RTL-to-GDSII synthesis, SDC timing constraints, floorplanning, PDN, CTS, multi-corner STA closure, and affordable real-silicon fabrication |
| **[7. FPGA Selection, Tcl Scripting & Open Flows](fpga-toolchains.md)** | GUI-locked Vivado / Quartus `.xpr` projects | Vivado Non-Project `Tcl` + `oss-cad-suite` (`Yosys` + `nextpnr`) + `PYNQ` | Rational FPGA board selection by track, Git-friendly batch Tcl builds, 3-second open iCE40/ECP5 bitstreams, and ARM+FPGA AXI DMA co-design |
| **[8. KiCad 4-Layer PCB & SMT Assembly Flow](pcb-bench-embedded.md)** | Altium Designer / OrCAD Allegro | `KiCad 8/9` + `kicad-cli` + JLCPCB / PCBWay DFM rules | 4-layer controlled-impedance stackups ($50\,\Omega$ / $90\,\Omega$), return-current integrity, hot-loop minimization, and turnkey Gerber/BOM/CPL SMT exports |
| **[9. Datasheet Dissection & Practical BOM Selection](datasheet-bom.md)** | Ad-hoc part picking & ignoring thermal/errata limits | LCSC / DigiKey / Mouser parametric search + structured 10-minute datasheet audit | Separating Absolute Max from Recommended Operating ranges, thermal budget $R_{\theta JA}$, op-amp/MOSFET/inductor/MLCC traps, and Silicon Errata sheets |
| **[10. Budget Home Bench & Instrument Debugging](bench-debugging.md)** | USD 20,000 lab racks without systematic bring-up discipline | Current-limited PSU + entry DSO / `ADALM2000` + `PulseView` logic analyzer + `NanoVNA` | Safe current-limited board bring-up SOP, 10x probe compensation & spring-tip ground loops, SPI/I2C/UART decoding, and NanoVNA SOLT calibration |
| **[11. Open 3D EM, RF Network & Magnetics Simulation](open-em-rf-femm.md)** | Ansys HFSS / Maxwell + Keysight ADS | `openEMS` (3D FDTD) + `scikit-rf` + `FEMM` (`pyfemm`) + `ParaView` | Python-scripted 3D FDTD antenna/microstrip modeling, Touchstone `.s2p` Smith-chart matching & stability $K$-factor, 2D inductor air-gap fringing magnetics |
| **[12. Scientific Python, SDR & Robotics Stack](scientific-sdr-robotics.md)** | Proprietary MATLAB & Simulink toolboxes | `NumPy/SciPy` + `CVXPY` + `python-control` + `GNU Radio`/`PySDR` + `Drake`/`MuJoCo`/`ROS 2` | Convex optimization & filter synthesis, live over-the-air IQ radio demodulation with RTL-SDR, multibody trajectory optimization, and ROS 2 SLAM |
| **[13. EE Literature & LaTeX/CircuiTikZ Figures](research-latex-circuitikz.md)** | Word docs with blurry bitmap screenshots | IEEE Xplore / Zotero + `LaTeX` (`IEEEtran`) + `CircuiTikZ` + `pgfplots` + `WaveDrom` | Navigating `ISSCC/JSSC/DAC/IEDM/TPEL`, 3-pass hardware paper reading with FoM auditing, and publication-grade vector schematics, plots, and timing diagrams |

---

## Recommended Setup Order by Specialization Track

Resist the urge to install every simulator and container on day one—**install toolchains incrementally right when a course lab demands them**. Follow the track progression that matches your current focus:

### 1. Analog, Mixed-Signal & RF Integrated Circuits
- **Week 1 Foundation**: Configure your environment with **[WSL2, Containers & Git/Makefile Workflows](env-git-makefile.md)**, then study **[Advanced SPICE Simulation & Convergence](spice-simulation.md)** so you can debug operating points, loop stability, and transient convergence in `LTspice` and `ngspice` alongside introductory circuit courses.
- **Foundry CMOS Transition**: Move into **[Open Analog IC Flow (SKY130 + xschem)](analog-spice-sky130.md)** using `IIC-OSIC-TOOLS` or `volare` to design with real 130 nm `SkyWater SKY130` and `IHP SG13G2` BSIM4/PSP device models, $g_m/I_D$ lookup tables, multi-corner PVT sweeps, and `Magic`/`KLayout` PEX extraction.
- **RF & Research Delivery**: Add **[Open 3D EM, RF Network & Magnetics Simulation](open-em-rf-femm.md)** (`scikit-rf` and `openEMS`) for microwave matching and passives, and adopt **[EE Literature & LaTeX/CircuiTikZ Figures](research-latex-circuitikz.md)** when reading `ISSCC`/`JSSC` papers and typesetting vector schematics.

### 2. Digital Logic, Computer Architecture & VLSI / FPGA Systems
- **Week 1 Foundation**: Pair **[WSL2, Containers & Git/Makefile Workflows](env-git-makefile.md)** with **[Fast RTL Simulation & Cocotb Verification](digital-verilator-cocotb.md)** so every SystemVerilog module you write passes `verilator --lint-only -Wall` and automated Python `Cocotb` + `pytest` checks with `Surfer` `.fst` waveform inspection.
- **Pipeline & Protocol Correctness**: Spend a weekend on **[Hardware Formal Verification (SymbiYosys)](formal-symbiyosys.md)**. Proving a 40-line skid-buffer or arbiter with BMC and $k$-induction eliminates subtle stall/flush deadlocks far faster than staring at million-cycle waveforms.
- **Hardware Deployment & Tapeout**: Use **[FPGA Selection, Tcl Scripting & Open Flows](fpga-toolchains.md)** for scripted Vivado or `Yosys/nextpnr` board deployment and `PYNQ` SoC acceleration, and follow **[Open Digital ASIC Flow & TinyTapeout](digital-rtl-openroad.md)** to close static timing in `OpenSTA` and fabricate real GDSII silicon.

### 3. Embedded Systems, High-Speed PCB & Power Electronics
- **Component & Circuit Preparation**: Read **[Datasheet Dissection & Practical BOM Selection](datasheet-bom.md)** before choosing any regulator, MOSFET, op-amp, or MCU, and verify switching loops and analog front-ends using **[Advanced SPICE Simulation & Convergence](spice-simulation.md)** (plus `FEMM` magnetics in **[Open 3D EM, RF Network & Magnetics Simulation](open-em-rf-femm.md)**).
- **4-Layer Fabrication & Turnkey SMT**: Follow **[KiCad 4-Layer PCB & SMT Assembly Flow](pcb-bench-embedded.md)** to design continuous reference planes, controlled-impedance traces, clean DRC rules, and automated `kicad-cli` Gerber/BOM/CPL outputs.
- **Physical Bring-Up & Measurement**: Execute **[Budget Home Bench & Instrument Debugging](bench-debugging.md)** step by step—current-limited first power-on, spring-tip oscilloscope probing, and `PulseView` SPI/I2C/UART protocol capture.

### 4. Signal Processing, Wireless Communications, Control & Robotics
- **Computational Core**: Start with **[WSL2, Containers & Git/Makefile Workflows](env-git-makefile.md)** and **[Scientific Python, SDR & Robotics Stack](scientific-sdr-robotics.md)** (`NumPy/SciPy`, `CVXPY`, `python-control`) to replace proprietary MATLAB toolboxes with clean, reproducible Python scripts.
- **Hardware-in-the-Loop & Physical Engines**: Connect over-the-air RF physics using an `RTL-SDR` and `NanoVNA` (combining **[Budget Home Bench](bench-debugging.md)** and **[Open 3D EM & RF Network Simulation](open-em-rf-femm.md)**), or validate nonlinear underactuated controllers and LiDAR SLAM stacks inside `Drake`, `MuJoCo`, and `ROS 2`, documenting experiments with **[EE Literature & LaTeX/CircuiTikZ Figures](research-latex-circuitikz.md)**.

---

## Three Engineering Habits That Compound Over Years

!!! tip "Core Workflow Principles Across Every Hardware Subfield"
    1. **Plain-Text & Script-Driven Everything**: Avoid locking critical design intent inside opaque binary GUI project files. Whether it is an `ngspice` `.spice` deck, a `Cocotb` Python testbench, a Non-Project Vivado `build.tcl` script, or KiCad's text-based S-expression `.kicad_sch` files driven by `kicad-cli`, **plain text lets you audit every change via `git diff`, sweep parameters from Python, and reproduce builds deterministically on any machine**.
    2. **Estimate -> Simulate -> Build -> Close the Loop on the Bench**: Never launch a simulation without a back-of-the-envelope analytical estimate (otherwise you cannot tell when a simulator converges to physical nonsense), and never spin a PCB without SPICE/thermal verification. When bench oscilloscope traces disagree with simulation, **that discrepancy—lead inductance, MLCC DC-bias derating, or probe ground-loop ringing—is where real hardware intuition is forged**.
    3. **Turn Every Painful Bug into an Automated Regression Gate**: Whenever a corner-case FIFO stall, a slow-hot `SS 125°C` phase-margin drop, or a footprint pinout error costs you an afternoon, codify the check into a `Makefile` target (`make lint`, `make formal`, `make drc`). Over four years of self-study, a GitHub portfolio of self-verifying hardware repositories speaks far louder than listing commercial EDA names on a resume.
