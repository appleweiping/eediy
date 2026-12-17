# Foreword

<p align="center">
  <img class="ee-hero-banner" src="assets/images/eediy-hero.svg" alt="EEDIY · ECE Self-Learning Guide" width="720">
</p>

**🚀 Release Highlights: Expanded to 17 core engineering chapters, 95 vetted open university & open-hardware courses, and 14 practical toolchain guides with isolated bilingual search, featuring the new [Persona Study Guide](guide.md), [Mixed-Signal ICs](courses/mixed-signal-ic/index.md), [EDA & Formal Verification](courses/eda-verification/index.md), [High-Speed PCB SI/PI](courses/pcb-highspeed-hw/index.md), and [Motor FOC & Wide-Bandgap Power](courses/power-energy/index.md).**

**EEDIY** is an open-source self-learning roadmap and laboratory handbook for **Electrical & Computer Engineering (EE / ECE)**, written for anyone who refuses to reduce circuits, silicon, signals, and control systems to rote formula memorization.

Anyone who has studied Computer Science with Peking University's [CS Self-Learning Guide (`csdiy.wiki`)](https://csdiy.wiki/) knows how empowering open engineering education can be: with nothing more than a laptop, you can build an interpreter and a pipelined RISC-V processor in UC Berkeley's CS 61 series, hack page tables and device drivers into MIT 6.1810's `xv6` kernel, or write a relational storage engine in CMU 15-445 — complete with public handouts, starter code, and automated test suites.

Yet for decades, trying to self-study Electrical & Computer Engineering felt entirely different.

---

## Why Self-Studying EE Used to Hit a Brick Wall

For many undergraduates, the first two years of EE feel split between **abstract chalkboard algebra** and **inaccessible physical hardware**.

You spend weeks memorizing mesh-current matrices, small-signal hybrid-$\pi$ equations, and Laplace transform tables, only to watch reality push back the moment you build something: a hand-calculated amplifier bias point misses `130 nm` BSIM4 simulation by a factor of two; an op-amp driving a meter of coaxial cable bursts into megahertz oscillation; a Verilog state machine that passes every sunny-day waveform check locks up on a real FPGA board after three seconds due to an unsynchronized clock-domain crossing.

Worse still was the **toolchain and bench barrier**. Traditionally, learning analog IC design meant logging into a university server running proprietary Cadence Virtuoso licenses and NDA-locked foundry PDKs; learning digital synthesis and place-and-route meant expensive Synopsys or Cadence suites; running RF, electromagnetics, or motor-control labs meant waiting in line for shared vector network analyzers and benchtop scopes. Outside campus labs, online lecture videos too easily degenerated into passive spectating without a single waveform or netlist.

Two developments changed everything. First, a wave of remarkably transparent engineering courses began publishing not just lecture videos, but complete design methodologies and reproducible project harnesses — from building acoustic localization arrays via least squares in [UCB EECS 16A/B](courses/circuits/ucb-ee16ab.md), to cycle-accurate differential testing of custom RISC-V SoCs in [Cornell ECE 4750](courses/digital-arch/cornell-ece4750.md) and [OSCPU YSYX](courses/vlsi-fpga/ysyx-oscpu.md), to replacing obsolete hand square-law equations with lookup-table $g_m/I_D$ sizing in [Stanford EE 214B](courses/analog-ic/stanford-ee214b.md). Second, **the open-source silicon and low-cost bench revolution** finally tore down the licensing wall:

- **Analog & Mixed-Signal Silicon**: Using manufacturable open PDKs such as Google/SkyWater **SKY130 (130 nm CMOS)** and IHP **SG13G2 (130 nm SiGe BiCMOS)** paired with [`xschem` + `ngspice` + `KLayout`](tools/analog-spice-sky130.md), you can run schematic capture, 45-corner PVT sweeps, Monte Carlo mismatch analysis, layout DRC/LVS, and parasitic-extracted post-layout simulation directly on your laptop.
- **Digital Architecture, Formal Verification & Real Tapeout**: [`Verilator` + `Cocotb`](tools/digital-verilator-cocotb.md) bring modern Python unit-testing ergonomics to RTL simulation; [`SymbiYosys`](tools/formal-symbiyosys.md) mathematically proves bus handshakes and FIFOs free of deadlock via $k$-induction; and [`Yosys` + `OpenROAD` + `TinyTapeout`](tools/digital-rtl-openroad.md) let individual learners tape out real GDSII silicon on multi-project wafers for roughly USD 50–150 and receive a physical PCB with their own chip mounted.
- **High-Speed PCBs, RF, Signals & Robotics**: [`KiCad`](tools/pcb-bench-embedded.md) paired with low-cost 4-layer impedance-controlled PCB prototyping, a USD 15 logic analyzer, a [`NanoVNA` vector network analyzer](tools/bench-debugging.md), [`RTL-SDR` / `PlutoSDR`](tools/scientific-sdr-robotics.md), and open 3D electromagnetic/magnetics solvers ([`openEMS` / `scikit-rf` / `FEMM`](tools/open-em-rf-femm.md)) bring over 90% of core undergraduate and graduate hardware labs onto a dorm desk.

---

## What This Guide Covers & Three Curation Rules

The internet does not need another unvetted bookmark dump of 400 MOOC links. What self-learners actually need is **opinionated filtering, prerequisite clarity, and a working open-source lab recipe for every course**. This book is organized into five parts:

1. **[How to Use This Book](guide.md)**: Concrete, semester-by-semester course prescriptions tailored to four reader profiles — early EE/ECE undergrads, CS/physics crossover learners, 4–6 month hardware/IC interview preparation, and undergraduates entering research labs.
2. **[EE Learning Roadmap](roadmap.md)**: A full dependency graph linking the shared math/circuit/signal foundation to four deep specialization tracks so you never stall on missing prerequisites.
3. **[Essential Tools & Open Silicon (14 Guides)](tools/index.md)**: Practical manuals covering WSL2/containerized EDA workflows, SPICE convergence debugging, open analog/digital tapeout flows, Python `Cocotb` & `SymbiYosys` formal verification, 10-minute IC datasheet dissection, oscilloscope ground-loop debugging, open 3D EM simulation, and `ISSCC/DAC/JSSC` literature workflows with `LaTeX + CircuiTikZ + WaveDrom`.
4. **[Recommended Books](books.md)**: Candid reviews of textbooks and engineering handbooks across all 17 subfields that prioritize physical intuition over dry symbol manipulation.
5. **17 Core Chapters & 95 Vetted Open Courses**: Clicking any chapter title in the left sidebar opens a **comparative chapter guide** contrasting the courses in that domain so you can pick the best 1–2 without redundant overlap. Every included course satisfies three rules:
   - **Zero empty syllabus shells**: Any famous university course whose lectures, notes, and lab handouts are locked behind campus SSO is excluded. All 95 courses provide complete public lectures or comprehensive notes plus actionable problem sets or projects.
   - **Physical intuition paired with closed-loop verification**: We prioritize instructors who connect equations directly to waveforms, layout parasitics, timing slack, and stability margins (such as Razavi, Hajimiri, Murmann, Mutlu, Oppenheim, Boyd, Tedrake, and Erickson).
   - **Open-source lab replacements & resilient archives**: Whenever an original course relied on proprietary campus software or discontinued lab kits, the page details a tested open-source simulation or low-cost hardware path, backed by official links, archive mirrors, and verified open-source reference repositories.

!!! tip "Isolated Bilingual Search & Community Contributions"
    Use the translation menu in the top-right header to switch directly between the **English** and **简体中文** version of whichever page you are currently reading (each language maintains an isolated search index with zero duplicate clutter). Found a broken link, built a clean lab repository, or want to suggest an open course? Visit [github.com/appleweiping/eediy](https://github.com/appleweiping/eediy) to open an Issue, submit a PR, or join GitHub Discussions.
