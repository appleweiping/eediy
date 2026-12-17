# Agile Silicon, FPGA & Open Tapeout: Chapter Guide & Course Matrix

If [Digital Logic & Computer Architecture](../digital-arch/index.md) taught you how 5-stage pipelines and caches behave inside clean simulation testbenches, **Agile Silicon, FPGA & Open Tapeout** pushes you across the finish line into physical hardware and production-scale System-on-Chip (SoC) engineering. Here you confront four challenges that separate textbook exercises from real silicon:

1. **Full-Stack SoC Bring-Up & Co-Simulation**: Wiring your RISC-V core across burst-capable AXI4 crossbars, SPI Flash Execute-In-Place (XIP) controllers, and external SDRAM to boot real RTOS and Linux kernels—verified via cycle-by-cycle Differential Testing (`DiffTest`) against golden C++ ISA simulators;
2. **Agile Hardware Construction Languages**: Moving beyond copy-pasted, macro-fragile Verilog into modern hardware generators (**Scala/Chisel + Chipyard**) and formally scheduled guarded atomic actions (**Bluespec SystemVerilog**);
3. **High-Throughput Physical FPGAs & Spatial Computing**: Mastering multi-clock-domain crossings (CDC), synchronous Block RAM read-latency pipelining, 720p HDMI video DSP, and custom fixed-point PDE/ODE hardware accelerators running across dozens of parallel DSP slices;
4. **Open-Source RTL-to-GDSII Foundry Tapeout**: Driving your own SystemVerilog through synthesis, floorplanning, clock-tree synthesis, parasitic RC extraction, multi-corner Static Timing Analysis (STA), DRC/LVS physical verification, and Gate-Level Simulation (`GLS`) on manufacturable 130 nm open PDKs (`SkyWater SKY130` and `IHP SG13G2`).

## Side-by-Side Comparison of All 7 Courses & Open-Silicon Tracks

| Course / Open Project | Institution & Leads | Core Technical Spine | Toolchain & Hardware Stack | Difficulty & Hours | Defining Engineering Strength |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [OSCPU YSYX & NVBoard](ysyx-oscpu.md) | ICT CAS & Nanjing Univ.<br>Yungang Bao & Zihao Yu | Golden ISA sim → RISC-V RTL core → DPI-C `DiffTest` → AXI4 SoC & OS boot | Verilog / Chisel, `Verilator`, `NVBoard` (SDL2), `ysyxSoC` | 🌟🌟🌟🌟🌟<br>200–350h | **Uncompromising full-stack SoC infrastructure**: builds DPI-C differential co-simulation and virtual FPGA I/O from scratch (includes full English parallel workflow) |
| [UCB Chisel & Chipyard](ucb-chisel-chipyard.md) | UC Berkeley & UCSC<br>J. Bachrach & Scott Beamer | Parameterized Scala generators → `DecoupledIO` / FIRRTL → Rocket/BOOM & `RoCC` | Scala `Chisel`, `FIRRTL`/`CIRCT`, `Chipyard`, `Verilator` | 🌟🌟🌟🌟🌟<br>100–140h | **Flagship agile SoC generator ecosystem**: powers Rocket, SonicBOOM, Gemmini, and XiangShan via type-safe hardware metaprogramming |
| [learn-fpga (FemtoRV)](brunolevy-learn-fpga.md) | Inria<br>Bruno Levy | LED blinker → 400-line `FemtoRV32` CPU → SPI Flash XIP → OLED/VGA C raytracing | 100% open FPGA stack: `Yosys` + `nextpnr` on USD 15–150 boards | 🌟🌟🌟<br>40–65h | **Fastest end-to-end FPGA CPU joyride**: 5-second open synthesis fitting a C-raytracing 32-bit RISC-V SoC inside 1,280 LUTs |
| [MIT 6.111 / 6.205](mit-6111.md) | MIT<br>Joe Steinmeyer | Modern SystemVerilog → Python `cocotb` verification → Gray-code CDC → 720p HDMI DSP | SystemVerilog, `cocotb`, `Verilator`, Vivado (Artix-7 / Spartan-7) | 🌟🌟🌟🌟<br>110–140h | **Gold-standard streaming FPGA discipline**: enforces `cocotb` simulation before synthesis, curing CDC metastability and BRAM latency bugs |
| [Cornell ECE 5760](cornell-ece5760.md) | Cornell University<br>Bruce Land & Hunter Adams | Custom fixed-point (`s2.15`/`s7.20`) → hardware PDE/DDS solvers → ARM + AXI SoC | Verilog, `Verilator` + `SDL2` / Quartus, Cyclone V SoC (DE1-SoC / DE10-Nano) | 🌟🌟🌟🌟🌟<br>120–150h | **Masterclass in spatial parallelism**: maps acoustic wave PDEs, chaos integrators, and fractals onto parallel DSP arrays with 100+ open student projects |
| [MIT 6.375 / 6.175](mit-6375.md) | MIT CSAIL<br>Arvind & Krste Asanović | Guarded Atomic Actions (`Bluespec`) → EHR elastic pipelines → MSI coherence & PPA | Open-source `bsc` compiler, `Verilator`, `Yosys` + `OpenROAD` | 🌟🌟🌟🌟🌟<br>120–150h | **Deadlock-free concurrency & ASIC PPA**: static rule-conflict scheduling plus rapid area/frequency exploration across folded and pipelined microarchitectures |
| [TinyTapeout & LibreLane](tinytapeout-openlane.md) | Open-Silicon Community<br>Matt Venn & OpenROAD Team | Synthesis → floorplan/PDN → CTS → routing & multi-corner STA → DRC/LVS & MPW shuttle | `Yosys`, `LibreLane` (`OpenROAD`), `OpenSTA`, `Magic`/`KLayout`, `SKY130`/`SG13G2` | 🌟🌟🌟🌟<br>50–80h | **Real foundry silicon on a laptop**: free local 130 nm GDSII physical signoff and gate-level simulation, plus optional USD 50–150 real chip shuttles |

---

## Decision Matrix: Choosing Your Silicon Specialization

```mermaid
flowchart TD
    Base["Prerequisite: 5-Stage RISC-V & Synthesizable Verilog (Chapter 6)"] --> T1["Track 1: Full-Stack RISC-V CPU & SoC Bring-Up"]
    Base --> T2["Track 2: Modern Agile Hardware Languages"]
    Base --> T3["Track 3: Real-Time Streaming FPGAs & Spatial Accelerators"]
    Base --> T4["Track 4: Physical ASIC Backend & Foundry Tapeout"]

    T1 --> S1["Weekend Sprint: learn-fpga (FemtoRV on Open Toolchain)"]
    S1 --> S2["Deep SoC Infrastructure: OSCPU YSYX + NVBoard + DiffTest"]

    T2 --> A1["Hardware Generators & SoCs: UCB Chisel & Chipyard"]
    T2 --> A2["Rule-Based Concurrency & PPA: MIT 6.375 / 6.175 (Bluespec)"]

    T3 --> F1["Streaming Video, CDC & cocotb: MIT 6.111 / 6.205"]
    F1 --> F2["Fixed-Point PDE/DSP Co-Design: Cornell ECE 5760"]

    T4 --> G1["130 nm RTL-to-GDSII Signoff: TinyTapeout & LibreLane"]
```

### 1. Building a Bootable RISC-V SoC from Scratch

- **Recommended Progression**: Start with **[Bruno Levy's `learn-fpga` (`FemtoRV`)](brunolevy-learn-fpga.md)** for immediate momentum—within a couple of weekends, you will compile a 400-line Verilog RISC-V CPU in 5 seconds using `Yosys + nextpnr` and watch it render 3D C raytracing on an affordable USD 20 `Tang Nano` or `iCE40` board (or in `Verilator`). Next, study **[OSCPU YSYX & NVBoard](ysyx-oscpu.md)** to adopt the single highest-leverage verification technique in processor design: linking your Verilated RTL core via SystemVerilog **DPI-C `DiffTest`** against a golden C++ ISA reference (`Spike` or `NEMU`) while driving virtual VGA and PS/2 peripherals over **`NVBoard`**.

### 2. Chisel vs. Bluespec: Which Agile HDL Should You Invest In?

- **Choose based on the architectural pain point you want to solve**:
  - Pick **[UCB Chisel & Chipyard](ucb-chisel-chipyard.md)** if you want to author **highly parameterized IP generators, systolic AI accelerators (like Gemmini), or custom `RoCC` coprocessors** inside the world's largest open RISC-V SoC ecosystem (Rocket, SonicBOOM, XiangShan). Chisel excels at using Scala metaprogramming to elaborate entire families of bus crossbars and DSP datapaths from a single generator class.
  - Pick **[MIT 6.375 / 6.175](mit-6375.md)** if you want to tame **complex concurrent state machines—out-of-order pipelines, non-blocking caches, and multi-core cache-coherence protocols**. Bluespec's Guarded Atomic Actions (`rule`s) and Ephemeral History Registers (`EHR`s) permanently upgrade how you reason about atomic state transitions and rule conflicts, even if your day job still requires writing SystemVerilog.

### 3. High-Speed FPGA Interfaces, Real-Time Video & Scientific Hardware Acceleration

- **Recommended Pair**: Complete **[MIT 6.111 / 6.205](mit-6111.md)** first to internalize modern `always_ff`/`always_comb` SystemVerilog, Python `cocotb` image/stream testbenches, Gray-coded asynchronous FIFOs, and post-route Worst Negative Slack (`WNS`) timing closure. Follow it directly with **[Cornell ECE 5760](cornell-ece5760.md)** to master custom 18-bit/27-bit fixed-point arithmetic and spatial PDE/DSP parallelization across heterogeneous ARM + FPGA SoCs.

### 4. Closing the Loop to Physical CMOS Gates, Clock Trees & Real GDSII

- **Mandatory Experience for Every Digital Designer**: Even if you plan to stay in front-end architecture or FPGA design, spend two weeks running one of your own Verilog designs through **[TinyTapeout & LibreLane](tinytapeout-openlane.md)**. Seeing an unpipelined 32-bit combinational multiplier fail Slow-Slow corner setup timing in `OpenSTA`, inspecting 5-layer metal routing and antenna diodes in `KLayout`, and catching an unreset flip-flop's `X`-propagation lockup during post-route Gate-Level Simulation (`GLS`) will permanently transform the quality of every line of RTL you write.
