# Preface

<p align="center">
  <img class="ee-home-mark" src="../assets/images/eediy-mark.png" alt="EEDIY Logo" width="220" height="220">
</p>

Anyone who has studied Computer Science online knows PKU's [CS Self-Learning Guide (csdiy.wiki)](https://csdiy.wiki/): a sharp, opinionated roadmap that lets anyone with a laptop work through the best systems, compiler, AI, and graphics labs from MIT, Stanford, CMU, and UC Berkeley. Yet **Electrical & Computer Engineering (EE / ECE)** has rarely had an equivalent self-study roadmap that actually works outside a university campus.

Historically, the barrier was **toolchains and lab hardware**. Learning analog IC design meant logging into campus servers running $100k Cadence Virtuoso seats and NDA-locked foundry PDKs; learning digital ASIC design required Synopsys VCS and Design Compiler; learning RF, power, and embedded systems demanded racks of benchtop oscilloscopes, vector network analyzers, and custom lab kits. Without access to those rooms, online EE courses too often degenerated into passively watching videos without building or verifying anything.

**Over the past few years, the open-source silicon and simulation ecosystem has demolished that barrier:**

- **Analog & Mixed-Signal IC Design**: With Google and SkyWater's open-source **SKY130 (130 nm CMOS) manufacturing PDK**, paired with [`xschem` + `ngspice`](tools/analog-spice-sky130.md) and modern **$g_m/I_D$ lookup-table sizing**, you can design, bias, and verify folded-cascode OTAs, bandgap references, and dynamic comparators across 45 PVT corners and Pelgrom mismatch right on a personal laptop.
- **Digital Systems, Architecture & Real Silicon Tape-Out**: [`Verilator` + `GTKWave`](tools/digital-rtl-openroad.md) compile SystemVerilog into multithreaded C++ cycle-accurate models faster than many legacy commercial simulators, while **`Yosys` + `OpenROAD` + `KLayout`** and **TinyTapeout** let an independent learner take RTL all the way to GDSII signoff and receive fabricated silicon chips for the cost of a textbook.
- **PCB, Embedded, SDR & Robotics Labs**: [`KiCad`](tools/pcb-bench-embedded.md) handles production multi-layer PCBs; paired with sub-$50 USB logic analyzers, NanoVNA vector network analyzers, RTL-SDR dongles, and [`Python` / `GNU Radio` / `ROS 2` / `Drake`](tools/scientific-sdr-robotics.md), nearly every core undergraduate EE lab can be closed end-to-end on a home desk.

---

## Our Course Curation Rules

The web does not need another link dump of 300 unvetted MOOCs. EEDIY enforces three strict rules:

1. **Zero Dead Catalog Shells**: No matter how famous a university course number is, if its lecture notes, videos, and labs are locked behind campus Canvas or CalNet logins, it does not get a page here. Every single one of the **38 curated courses** provides **open lecture videos or complete written notes plus runnable problem sets, simulations, or hardware/software labs**.
2. **Physical Intuition First**: The fastest way to burn out in EE is drowning in three pages of KVL algebra without seeing the circuit's dominant time constant or signal flow. We prioritize master teachers known for physical clarity: **Behzad Razavi (UCLA)** and **Ali Hajimiri (Caltech)** in analog/RF circuits, **Boris Murmann (Stanford)** in nanoscale $g_m/I_D$ IC design, **Alan Oppenheim (MIT)** and **Miki Lustig (UC Berkeley)** in signals and DSP, **Onur Mutlu (ETH Zurich)** and **Christopher Batten (Cornell)** in computer architecture, **Russ Tedrake (MIT)** in robotics, and **Robert Erickson (CU Boulder)** in power electronics.
3. **Open-Source Lab Replacements Included**: Whenever an original university course relies on proprietary campus EDA tools or retired lab boards, each course guide lays out a concrete open-source simulation or low-cost hardware path—alongside tested open-source reference implementations for core courses.

---

## How to Use This Guide

Every course page opens with a `csdiy.wiki`-style quick card listing **Institution & Instructors, Hard Prerequisites, Lab & Simulation Stack, Difficulty Rating (🌟), and Estimated Workload**:

- **Step 1 — Set up your simulation & EDA workbench**: Spend your first weekend working through **[Essential Tools & Open Silicon](tools/index.md)** so `LTspice` / `ngspice`, `Verilator` + `GTKWave`, and the `Python` scientific stack are running locally. Studying EE without inspecting waveforms is like studying programming without compiling code.
- **Step 2 — Complete the shared core, then pick one or two tracks**: EE spans quantum device physics to kW power converters and multi-core processors—**do not try to take all 38 courses linearly**. Use the **[EE Learning Roadmap](roadmap.md)** to build the common math, circuit, signal, and digital foundation, then dive deep into 1–2 specialization tracks.
- **Step 3 — Pair lectures with one definitive textbook**: Video lectures build intuition; classic reference texts supply rigorous derivations and design tables. Check **[Recommended Books](books.md)** before picking a companion text.

!!! tip "Bilingual Edition / 中英双语切换"
    Use the language selector in the top header bar to switch any page between **English** and **[简体中文](../index.md)**. Source files live at [github.com/appleweiping/eediy](https://github.com/appleweiping/eediy); issues and pull requests with new lab repositories or errata are welcome.
