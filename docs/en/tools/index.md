# Essential Toolchains & Open Silicon Overview

In PKU's `csdiy.wiki`, MIT's *Missing Semester* (Shell, Git, Vim, Make, Docker) is treated as course zero for every CS learner. For an **independent EE / ECE engineer**, command-line fluency and Git are equally non-negotiable—but what truly unlocks campus-grade engineering on a personal machine is mastering **four zero-license open-source hardware and simulation stacks**.

Too many university labs trap students inside point-and-click menus of $100k proprietary EDA suites that stop working the day your campus VPN expires. The four toolchains documented in this section are actively used across industry verification teams, academic research labs, and the open-source silicon ecosystem (FOSSi Foundation, TinyTapeout, IHP/SkyWater MPWs):

---

## The Four Pillars at a Glance

| Domain | Legacy Campus Suite | EEDIY Open / Free Standard Stack | What You Can Build & Verify |
| --- | --- | --- | --- |
| **[Analog & Mixed-Signal IC](analog-spice-sky130.md)** | Cadence Virtuoso + Spectre + NDA Foundry PDK | **`LTspice`** (board-level & fast sketching)<br>**`xschem` + `ngspice 42` + `SkyWater SKY130 PDK`** + `Magic` / `KLayout` | Discrete op-amp & converter benches all the way to 130 nm CMOS $g_m/I_D$ lookup-table sizing, AC/noise/transient, 45-corner PVT sweeps, and Pelgrom mismatch Monte Carlo |
| **[Digital RTL & ASIC Flow](digital-rtl-openroad.md)** | Synopsys VCS + Design Compiler + ICC2 | **`Verilator` + `GTKWave` + `CocoTB`** (verification)<br>**`Yosys` + `OpenROAD` (`LibreLane`) + `OpenSTA` + `KLayout`** | Multithreaded cycle-accurate SystemVerilog simulation, pipelined RISC-V verification, and full RTL-to-GDSII signoff ready for TinyTapeout silicon fabrication |
| **[PCB & Budget Home Bench](pcb-bench-embedded.md)** | Altium Designer + $20k Benchtop Rack | **`KiCad 8/9`**<br>**Sub-$100 Home Lab** ($12 USB Logic Analyzer + `PulseView`, ADALM2000 / portable scope, $60 NanoVNA, STM32 / PYNQ-Z2) | Controlled-impedance 4-layer PCBs (JLCPCB/OSH Park DFM), SPI/I2C/UART protocol decoding, live antenna S11 Smith-chart measurements, bare-metal bring-up |
| **[Scientific, SDR & Robotics](scientific-sdr-robotics.md)** | Full MATLAB/Simulink Toolboxes + RF Signal Generators | **`Python`** (`NumPy`, `SciPy`, `CVXPY`, `python-control`)<br>**`GNU Radio` + `PySDR` + RTL-SDR**<br>**`Drake` + `ROS 2` + `MuJoCo`** | Convex filter & array synthesis, over-the-air IQ radio demodulation, LQR/MPC trajectory optimization, and EKF/LiDAR SLAM |

---

## Recommended OS Base: Ubuntu Linux / WSL2 + `IIC-OSIC-TOOLS`

While `LTspice` and `KiCad` run natively on Windows and macOS, **silicon-grade open EDA tools (`xschem`, `ngspice`, `Magic`, `Yosys`, `OpenROAD`, `Verilator`, and `ROS 2`) run cleanest on Ubuntu 22.04 / 24.04 (or Windows 11 WSL2 with built-in WSLg GUI forwarding)**:

1. **Zero-Friction Open PDK Container**: Johannes Kepler University Linz maintains **[IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS)**, an all-in-one Docker image pre-configured with **`SkyWater SKY130` (130 nm CMOS)**, **`GF180MCU` (180 nm)**, and **`IHP SG13G2` (130 nm BiCMOS with high-speed SiGe HBTs for RF!)** alongside `xschem`, `ngspice`, `Yosys`, `OpenROAD`, and `KLayout`.
2. **Script Your Waveforms & Regression Gates**: Drive `ngspice` corner sweeps from Python and `Verilator` testbenches from `CocoTB` + `pytest`. Committing netlists, RTL, and automated regression scripts into Git turns every course assignment into a reproducible engineering portfolio artifact.
