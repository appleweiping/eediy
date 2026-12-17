# How to Use This Book

Electrical & Computer Engineering spans more orders of physical magnitude than almost any other engineering discipline: quantum tunneling and 130 nm transistor layout at the nanometer scale, out-of-order superscalar pipelines and cache coherence at the architectural scale, millimeter-wave phased arrays and MIMO channels across electromagnetic fields, and kilowatt silicon-carbide inverters and quadrotor flight controllers at the electromechanical scale.

This guide covers **17 chapters, 95 vetted open courses, and 14 practical toolchain guides** — **do not try to study it linearly from top to bottom**. Not even an undergraduate at MIT or UC Berkeley takes every track in the department. Effective self-learning follows a two-step rule: **complete the minimum shared foundation, then pick one specialization spine and drive it all the way to closed-loop projects.**

> Every interactive task checkbox in this guide automatically saves its state in your browser (`localStorage`), so you can track your personal progress across semesters.

---

## 1. The Minimum Shared Foundation (Start Here)

Whether you eventually design analog ADCs, build RISC-V SoCs, write RTOS motor-control firmware, or process radar signals, these **5 foundational courses + 3 core tool guides** form the shared vocabulary of ECE (roughly 1.5–2 semesters of steady part-time study):

- [ ] **Tooling First (One Weekend)**: Walk through [WSL2, Containers & Git/Makefile Workflows](tools/env-git-makefile.md) and [SPICE Simulation & Convergence Debugging](tools/spice-simulation.md) so Python, `ngspice`/`LTspice`, and `Verilator` run cleanly on your machine.
- [ ] **Linear Algebra & Least-Squares Geometry**: [MIT 18.06 · Linear Algebra](courses/math-physics/mit-1806.md) (or pair it with [UCB EECS 16A/B](courses/circuits/ucb-ee16ab.md) to learn projections and SVD through imaging and acoustic localization labs).
- [ ] **Differential Equations & Pole-Zero Intuition**: [MIT 18.03 · Differential Equations](courses/math-physics/mit-1803.md) (master time constants $\tau$, damping ratio $\zeta$, quality factor $Q$, and $s$-plane pole geometry).
- [ ] **Lumped Circuits & Your First Waveforms**: [MIT 6.002 · Circuits and Electronics](courses/circuits/mit-6002.md) (lumped-matter discipline, Thévenin equivalents, MOS switch logic, transient response, and small-signal linearization).
- [ ] **Frequency Domain & LTI Systems**: [MIT RES.6-007 & UCB EE 120 · Signals & Systems](courses/signals-dsp/mit-res6007.md) (convolution, Fourier spectra, sampling/aliasing, and transfer functions).
- [ ] **From Logic Gates to RISC-V Pipelines**: [ETHZ DDCA · Digital Design & Architecture](courses/digital-arch/ethz-ddca.md) or [UCB CS 61C](courses/digital-arch/ucb-cs61c.md) (combinational/sequential logic, SystemVerilog FSMs, and a working 5-stage pipelined RISC-V CPU).

---

## 2. Tailored Prescriptions for Four Reader Profiles

### Profile A: 1st / 2nd-Year EE & ECE Undergraduates (Building Real Engineering Depth)

Many university curricula teach Calculus, Circuits, Analog Electronics, Digital Logic, and Signals as disconnected exam-prep silos, leaving juniors unable to route a 4-layer PCB, read a timing-slack report, or stabilize a ringing amplifier. Use these courses as hands-on parallel replacements:

| Stage | Recommended Course Pairing | Milestone Deliverable (Proof of Mastery) |
| :--- | :--- | :--- |
| **Year 1 Spring / Year 2 Fall** | [MIT 6.002](courses/circuits/mit-6002.md) + [UCB EECS 16A/B](courses/circuits/ucb-ee16ab.md) + [HDLBits](courses/digital-arch/hdlbits.md) | Reproduce acoustic localization & capacitive touch labs in Python/SPICE; finish all FSM & pipelining problems on HDLBits |
| **Year 2 Spring** | [UCLA Razavi Electronics](courses/analog-ic/ucla-razavi-electronics.md) + [UCB CS 61C](courses/digital-arch/ucb-cs61c.md) + [MIT RES.6-007 / EE 120](courses/signals-dsp/mit-res6007.md) | Build a pipelined RV32I core in both Logisim and Verilog; bias and frequency-compensate a two-stage CMOS op-amp in `ngspice` |
| **Year 2 Summer (Specialization)** | Pick **one** of the 4 tracks on the [Roadmap](roadmap.md), paired with either [KiCad 4-Layer PCB](tools/pcb-bench-embedded.md) or [Open SKY130 Analog Flow](tools/analog-spice-sky130.md) | Assemble and bring up your own 4-layer mixed-signal STM32 board, or pass DRC/LVS on an open-PDK circuit block |

### Profile B: CS, Physics, or Mechanical Engineers Crossing Over into Silicon or Robotics Hardware

Your strength is software engineering or mathematical physics; your blind spot is cycle-accurate hardware concurrency and physical parasitics. Avoid bogging down in heavy device physics first — use a **top-down, software-bridged entry path**:

- **Crossing into Digital Silicon, Computer Architecture, or AI Accelerators**:
  1. [CMU 15-213 (CS:APP)](courses/hw-sw-codesign/cmu-15213-csapp.md) $\to$ [UCB CS 61C](courses/digital-arch/ucb-cs61c.md) $\to$ [HDLBits](courses/digital-arch/hdlbits.md)
  2. [Cornell ECE 4750](courses/digital-arch/cornell-ece4750.md) or [OSCPU YSYX / NVBoard](courses/vlsi-fpga/ysyx-oscpu.md) (use your C++/Python skills to build golden ISA reference simulators and `Cocotb` differential testbenches against your RTL!)
  3. Specialize: Agile SoC generation via [UCB Chisel & Chipyard](courses/vlsi-fpga/ucb-chisel-chipyard.md), or AI silicon via [Stanford CS 149](courses/hw-sw-codesign/stanford-cs149-parallel.md) + [MIT 6.5940 TinyML](courses/hw-sw-codesign/mit-65940-tinyml.md) + [Gemmini & Apache TVM](courses/hw-sw-codesign/ai-accelerator-gemmini-mlc.md).
- **Crossing into Embedded Firmware, Motion Control, or Robotics**:
  1. [Stanford CS 107E Bare-Metal Pi](courses/embedded/stanford-cs107e.md) $\to$ [FreeRTOS & Zephyr Internals](courses/embedded/freertos-zephyr-rtos.md) $\to$ [Bootlin Embedded Linux Drivers](courses/embedded/bootlin-embedded-linux.md)
  2. Control & Perception: [Steve Brunton State-Space Control](courses/control-systems/brunton-control-bootcamp.md) $\to$ [PMSM/BLDC Motor FOC](courses/robotics-perception/foc-motor-control.md) $\to$ [CMU 16-745 Optimal Control & MPC](courses/control-systems/cmu-16745-optimal-control.md) / [Stachniss SLAM](courses/robotics-perception/stachniss-slam.md).

### Profile C: 4–6 Month Targeted Portfolio Sprint for Industry Internships & Full-Time Roles

Hardware and silicon interviewers care far less about how many MOOC videos you watched and far more about **one closed-loop design where you debugged real timing violations, loop instability, or bus deadlocks**:

| Target Role | High-ROI 4–6 Month Focus | Portfolio Artifact That Stands Out |
| :--- | :--- | :--- |
| **Digital RTL Design / Verification Engineer** | [HDLBits](courses/digital-arch/hdlbits.md) + [Cornell ECE 4750](courses/digital-arch/cornell-ece4750.md) + [ZipCPU Formal Verification](courses/eda-verification/zipcpu-formal-verification.md) + [UCSD Static Timing & Physical Design](courses/eda-verification/ucsd-sta-physical-design.md) | Pipelined RISC-V core with AXI4 + write-back cache, verified with randomized `Cocotb` tests, `SymbiYosys` deadlock-freedom proofs, and `OpenROAD` GDSII timing signoff |
| **Analog / Mixed-Signal IC Designer** | [Caltech Hajimiri](courses/analog-ic/caltech-hajimiri-analog.md) + [Stanford EE 214B (`gm/Id`)](courses/analog-ic/stanford-ee214b.md) + (pick one) [EE 315 ADC](courses/mixed-signal-ic/stanford-ee315-adc.md) or [PMIC LDO/Bandgap](courses/mixed-signal-ic/tamu-pmic-ldo-dcdc.md) | `SKY130` folded-cascode OTA + curvature-compensated bandgap or 10-bit SAR ADC with 45-corner PVT, Monte Carlo mismatch, and PEX post-layout simulation report |
| **Embedded Firmware / Linux BSP Engineer** | [Miro Samek Modern Firmware](courses/embedded/quantumleaps-modern-embedded.md) + [FreeRTOS/Zephyr](courses/embedded/freertos-zephyr-rtos.md) + [MIT 6.1810 (`xv6`)](courses/hw-sw-codesign/mit-61810-xv6.md) + [Bootlin Linux Drivers](courses/embedded/bootlin-embedded-linux.md) | Custom Linux kernel SPI/I2C character/IIO driver with Device Tree & DMA, or zero-copy Cortex-M RTOS firmware running closed-loop FOC motor control |
| **Board-Level Hardware / Power Electronics Engineer** | [TI Precision Labs Op-Amps](courses/circuits/ti-precision-labs-opamps.md) + [CU Boulder ECEN 5797 Power](courses/power-energy/cuboulder-ecen5797.md) + [Phil's Lab 4-Layer KiCad](courses/pcb-highspeed-hw/philslab-kicad-stm32.md) + [Bogatin SI/PI](courses/pcb-highspeed-hw/bogatin-feranec-sipi.md) | 4-layer mixed-signal DAQ or low-voltage synchronous Buck PCB with `LTspice` Type-III loop-gain phase-margin plots, thermal BOM audit, and measured bench waveforms |

### Profile D: Undergraduates Entering Academic Research Labs (EDA / IC / Architecture / Robotics / DSP)

Avoid two opposite traps in undergraduate research: waiting two years to "finish every prerequisite" before reading papers, or tweaking deep-learning scripts with zero domain physics. Instead:

1. Spend **6–8 weeks** completing **1 core domain course + 1 mathematical/algorithmic course** (e.g., for Analog/Digital EDA: [Stanford EE 214B](courses/analog-ic/stanford-ee214b.md) or [UCSD STA](courses/eda-verification/ucsd-sta-physical-design.md) + [Rutenbar VLSI CAD](courses/eda-verification/rutenbar-vlsi-cad.md) + [Stanford EE 364A Convex Optimization](courses/math-physics/stanford-ee364a.md)).
2. Immediately pair that foundation with [EE Literature Search & LaTeX/CircuiTikZ Figures](tools/research-latex-circuitikz.md): read 10–15 flagship papers from recent `ISSCC / JSSC / DAC / ICCAD / TPEL / RSS` proceedings and reproduce one strong baseline on an open benchmark (`OpenROAD`, `SKY130`, `Ramulator 2.0`, or `Drake`).

---

## 3. Three Practical Habits That Prevent Burnout

1. **Always read the Chapter Overview Index first**: Clicking any chapter folder in the left sidebar (such as [Core Analog ICs](courses/analog-ic/index.md) or [Digital Logic & Architecture](courses/digital-arch/index.md)) opens a side-by-side comparison table. Having 5–7 courses in a chapter lets you **pick the 1–2 best suited to your background** or cross-reference an alternate instructor when stuck — never watch five redundant introductory lectures back-to-back.
2. **No waveform or passing testbench means zero retention**: Watching lectures creates an illusion of competence that evaporates the first time SPICE fails to converge or Verilator flags a latch. Publish your netlists, RTL, scripts, and plots in your own GitHub repository as you go.
3. **Pair with `csdiy.wiki` for pure software foundations**: EEDIY focuses on hardware, silicon, electromagnetics, signals, control, and the hardware/software boundary. For pure algorithms, compilers, databases, or distributed software systems, pair this guide directly with [csdiy.wiki](https://csdiy.wiki/en/) — the two roadmaps interlock seamlessly at `CS:APP`, `CS 61C`, and `MIT 6.1810`.
