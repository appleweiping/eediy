# Core Analog Integrated Circuits: From Square-Law Intuition and Exact Network Theorems to `gm/Id` Tapeout Sizing

Analog integrated circuit (IC) design has a reputation for steep learning curves, not because the underlying calculus is unusually hard, but because **three structural gaps separate introductory university electronics from real sub-micron silicon engineering**:

1. **The Device-Model Gap**: Undergraduate textbooks lean heavily on the long-channel square-law equation $I_D = \frac{1}{2}\mu_n C_{\text{ox}}\frac{W}{L}(V_{GS}-V_{th})^2$. Below $180\text{ nm}$ (whether in open-source `SkyWater SKY130` or commercial $65\text{ nm}/28\text{ nm}$ CMOS), tight supply headroom pushes signal-path transistors into moderate or weak inversion while short-channel velocity saturation and Drain-Induced Barrier Lowering (DIBL) reshape high-field behavior. Plugging square-law hand dimensions into BSIM4 SPICE routinely misses target gain, bias voltage, and bandwidth by $2\times$ to $4\times$.
2. **The Network-Analysis Gap**: Introductory courses rely on unidirectional Miller approximations and rigid two-port feedback tables ("series-shunt", "shunt-series"). When confronted with wideband multi-loop amplifiers featuring bidirectional impedance loading and local capacitive feedforward, rigid two-port partitioning fails to separate forward gain from feedback loading and routinely misses phase-killing Right-Half-Plane (RHP) zeros or closely spaced non-dominant pole doublets.
3. **The Subsystem-Context Gap**: Textbook homework stops at single-ended 5-transistor op-amps driving static capacitive loads. Production mixed-signal ICs (SAR/pipelined/Delta-Sigma ADCs, PLLs, wireline front-ends, and PMICs) use **fully differential topologies** requiring dedicated Common-Mode Feedback (CMFB) loop stabilization, non-overlapping bottom-plate switched-capacitor charge transfer, two-phase $kT/C$ noise budgeting, Pelgrom mismatch calibration, and PVT-stable on-chip bandgap references.

This chapter organizes five complementary open university courses into a cohesive engineering sequence: **topological inspection $\rightarrow$ MOS device electrostatics $\rightarrow$ exact linear network & noise theorems $\rightarrow$ pre-computed $g_m/I_D$ lookup-table synthesis $\rightarrow$ differential switched-capacitor mixed-signal subsystems**.

## Comparative Overview of the Five Core Courses

| Course | Core Design Paradigm & Engineering Focus | Analytical & Device Toolkit | Simulation & Silicon Practice | Recommended Role |
| :--- | :--- | :--- | :--- | :--- |
| [UCLA EC ENGR 115A/B](ucla-razavi-electronics.md) (Behzad Razavi) | **Analysis by Inspection**: Reading looking-in node impedances and signal-current paths directly off transistor schematics without determinant algebra | First-order small-signal intuition, half-circuit symmetry, Miller pole splitting | `LTspice` / `ngspice` single-stage & two-stage op-amp AC/transient verification | **Mandatory starting point** |
| [MIT 6.012](mit-6012.md) (Clifton Fonstad) | **Device Electrostatics & Short-Channel Physics**: Explaining why square-law breaks down via subthreshold slope limits, velocity saturation, and dynamic capacitance partitioning | Energy-band diagrams, 1D Poisson charge balance, surface potential $\phi_s$, drift-diffusion | Python surface-potential solver + `ngspice` long- vs. short-channel sweeps | **Device-physics foundation** |
| [Caltech EE 114 / 115](caltech-hajimiri-analog.md) (Ali Hajimiri) | **Exact Linear Network & Noise Analysis**: Replacing fragile Miller/two-port approximations with exact, design-oriented symbolic theorems | Zero-Value & Transfer Time Constants (ZVTC/TTC), Return Ratio & Asymptotic Gain Model, Blackman's theorem, Wiener-Khinchin noise PSDs | Python ZVTC bandwidth blame-ranking + `ngspice` `.noise` & loop-stability probes | **Rigorous network & noise mastery** |
| [Stanford EE 214B](stanford-ee214b.md) (Boris Murmann) | **Systematic $g_m/I_D$ Lookup-Table Sizing**: Eliminating blind SPICE tweaking so first-pass dimensions match BSIM4 simulation within $< 5\%$ | Width-invariant normalized FoMs ($g_m/I_D$, $f_T$, $g_m/g_{ds}$, $J_D = I_D/W$) | Python BSIM4 lookup-table synthesizer + `xschem` + `ngspice` + `SkyWater SKY130` | **Modern nanoscale sizing core** |
| [UCB EE 140 / 240B](ucb-ee140-240.md) (Elad Alon / Bernhard Boser) | **Closed-Loop Mixed-Signal Subsystems**: Deriving OTA, CMFB, bandgap, and dynamic-comparator specs top-down from switched-capacitor settling and SNR budgets | Charge-redistribution conservation, optimal feedback factor $\beta$ sizing, two-phase $kT/C$ noise, Pelgrom mismatch scaling | `SKY130` differential `2×` switched-capacitor MDAC, bandgap & calibrated StrongARM latch | **Tapeout-grade subsystem capstone** |

## How Square-Law Intuition, Network Theorems, and `gm/Id` Tables Fit Together

A common misconception among beginners is assuming that pre-computed $g_m/I_D$ lookup tables make Razavi's hand inspection or Hajimiri's symbolic network theorems obsolete. In daily industrial IC design, the exact opposite is true—the three layers serve distinct stages of every block design:

- **Topological Diagnosis Uses Inspection and Symbolic Network Theorems**: Deciding between a telescopic and a folded-cascode OTA under a $1.8\text{ V}$ supply, locating which $C_{gd}$ creates an RHP feedforward zero, or proving why current-mirror active loads degrade input-referred thermal noise by $(g_{m,\text{load}}/g_{m,\text{in}})^2$ requires symbolic clarity. At this architectural stage, Razavi's `-G_m · R_out` inspection and Hajimiri's ZVTC / Asymptotic Gain equations immediately expose structural bottlenecks without referencing device gate overdrive voltages.
- **Physical Transistor Sizing Uses Pre-Computed $g_m/I_D$ Lookup Tables**: Once your symbolic noise and loop-bandwidth equations dictate required transconductance $g_m$, maximum tolerable extrinsic capacitance $C_{dd}$, and minimum intrinsic stage gain $g_m r_o$, you query Murmann's BSIM4 lookup tables in Python to map `(L, gm/Id)` directly to bias current $I_D$ and physical gate width $W = I_D / J_D$.

!!! tip "Adopt the Open-Source `SkyWater SKY130` PDK Early"
    Avoid staying trapped in idealized `Level-1` SPICE models for months. Halfway through UCLA Razavi's sequence, spin up `IIC-OSIC-TOOLS` following [Open Analog IC Flow (SKY130 + xschem)](../../tools/analog-spice-sky130.md). Simulating real $130\text{ nm}$ `sky130_fd_pr__nfet_01v8` transistors, MiM capacitors, and poly resistors across TT/SS/FF process corners builds immediate physical intuition for compliance voltage headroom, body effect, and layout parasitics.

## Two Recommended Study Paths

Depending on your career focus and time budget, choose between the fast two-course sequence and the full tapeout-ready sequence:

### 1. The 2-Course Fast Path (~160–200 Hours — For Embedded, Digital, or Board-Level Hardware Engineers)

- **Sequence**: [UCLA EC ENGR 115A/B](ucla-razavi-electronics.md) (focusing on MOSFET single stages, cascodes, current mirrors, differential pairs, and Miller compensation) $\rightarrow$ [Stanford EE 214B](stanford-ee214b.md) (building a Python $g_m/I_D$ table workflow and sizing a 5-transistor and folded-cascode OTA in `SKY130`).
- **Engineering Outcome**: Fluency in reading internal IC schematics and analog front-end datasheets, quantitative command over noise-bandwidth-power-headroom trade-offs, and practical SPICE sizing capability—providing an ideal springboard into board-level precision front-ends in [High-Speed PCB, Signal Integrity & EMC](../pcb-highspeed-hw/index.md).

### 2. The Full Tapeout Path (~400–520 Hours — For Analog, Mixed-Signal & RFIC Designers)

- **Sequence**:
  1. [UCLA EC ENGR 115A/B](ucla-razavi-electronics.md): Internalize small-signal impedance inspection without redrawing $\pi$-models;
  2. [MIT 6.012](mit-6012.md): Master MOS surface-potential electrostatics, subthreshold diffusion slope limits, and velocity saturation;
  3. [Caltech EE 114 / 115](caltech-hajimiri-analog.md): Apply ZVTC/TTC pole-zero decomposition, exact Return-Ratio feedback, Blackman's impedance theorem, and input-referred noise referral;
  4. [Stanford EE 214B](stanford-ee214b.md): Generate multi-dimensional `SKY130` BSIM4 lookup tables and automate Pareto-optimal OTA sizing in Python;
  5. [UCB EE 140 / 240B](ucb-ee140-240.md): Build and sign off fully differential switched-capacitor MDAC stages with CMFB, parasitic-PNP bandgap references, and offset-calibrated StrongARM dynamic comparators across corners and Monte Carlo mismatch.
- **Next Track**: Graduating from this five-course sequence prepares you directly for every system architecture in [Mixed-Signal ICs: ADC, PLL & PMIC](../mixed-signal-ic/index.md)—covering Nyquist SAR/pipelined ADCs, oversampling Delta-Sigma modulators, charge-pump PLLs, high-speed wireline SerDes, and integrated LDO/DC-DC power converters.
