# Georgia Tech ECE 2040: Linear Circuits 1 & 2

> - **Institution & Instructors**: Georgia Institute of Technology / Bonnie H. Ferri
> - **Prerequisites**: Single-Variable Calculus (MIT 18.01), complex-number arithmetic, and introductory electromagnetism
> - **Lab & Simulation Stack**: `ngspice` / `LTspice` (using `.tf` Thevenin extraction, `.ac` Bode/phasor verification, and Python complex linear solvers)
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 50–65 hours across *Linear Circuits 1 (DC)* and *Linear Circuits 2 (AC)* (concise lecture modules + 30 hand-solved circuits audited to zero error in SPICE)

## Building Fast, Reliable Circuit-Analysis Muscle Memory

**MIT 6.002** and **UC Berkeley EECS 16A/B** excel at systems thinking and abstraction layers, yet many self-learners hit a wall later in **Razavi's Analog IC Design** or **Power Electronics** for a straightforward reason: **shaky schematic mechanics**:

- Hesitating over supernode equations when Voltage-Controlled Current Sources ($g_m v_{gs}$) appear—or worse, mistakenly turning off dependent sources when computing a Thevenin output resistance;
- Dropping quadrant signs ($\pm 180^\circ$) during complex impedance divisions in AC phasor analysis;
- Struggling with reactive power triangles ($S = P + jQ$) and shunt capacitive Power Factor Correction (PFC), which electronics-oriented intro courses often skip;
- Misdrawing multi-pole/zero Bode magnitude and phase asymptotes by hand.

Taught by **Prof. Bonnie Ferri** at Georgia Tech and offered online in two focused halves (*Linear Circuits 1: DC Analysis* and *Linear Circuits 2: AC Analysis*), **ECE 2040** is a crisp, no-nonsense drill camp for linear circuit mechanics. Each video segment runs 8–15 minutes and targets practical schematic patterns directly, making it ideal either as a 20-hour targeted supplement alongside MIT 6.002 or as a gentle ramp-up before tackling transistor courses.

## Core Technical Modules

### Part 1: DC Networks, Dependent-Source Thevenin Extraction & First-Order Transients

1. **Systematic Nodal and Mesh Analysis (Supernodes & Dependent Sources)**
   Drill nodal equations on circuits mixing independent supplies and all four dependent-source primitives (VCVS, VCCS, CCVS, CCCS), rewriting every controlling variable ($v_x, i_y$) immediately in terms of node voltages.
2. **Test-Source Thevenin & Norton Output-Impedance Extraction**
   Whenever dependent sources reside inside a block, naive series/parallel resistor folding fails. Zeroing all *independent* sources while keeping *dependent* sources active and applying an external probe $v_{\text{test}}$ to compute $R_{\text{th}} = v_{\text{test}} / i_{\text{test}}$ is the exact derivation you will use repeatedly for source-degenerated cascodes ($r_{\text{out}} \approx g_m r_{o1} r_{o2}$) and source followers ($1 / g_m$) in analog IC design.
3. **Op-Amp Building Blocks & First-Order `RC`/`RL` Step Switching**
   Contrast finite input-impedance loading across inverting, non-inverting, difference, and three-op-amp instrumentation amplifiers, and solve switched first-order transients rapidly via boundary inspection: $x(t) = x(\infty) + [x(0^+) - x(\infty)] e^{-t/\tau}$.

### Part 2: Sinusoidal Steady-State Phasors, Complex Power & Frequency-Selective Filters

1. **Phasor-Domain Algebra & Conjugate Power Matching**
   Lift nodal analysis, superposition (remembering never to add complex phasors belonging to different excitation frequencies $\omega_1 \neq \omega_2$ in the frequency domain!), and Thevenin reduction into $\mathbf{V} = \mathbf{I} \cdot Z(j\omega)$, culminating in maximum average power transfer ($Z_L = Z_{\text{th}}^*$).
2. **Instantaneous Power, Complex Power ($S = P + jQ$), and Power Factor Correction (PFC)**
   Master real power ($\text{W}$), magnetizing reactive power ($\text{VAR}$), apparent volt-amperes ($\text{VA}$), lagging power factors $\cos(\theta_v - \theta_i)$, and shunt capacitor sizing to minimize utility line current feeding inductive motor loads.
3. **Factored Transfer Functions, Straight-Line Bode Plots, and Passive/Active Filters**
   Normalize rational transfer functions $H(j\omega)$ into standard corner-frequency factors $(1 + j\omega/\omega_c)$ to sketch magnitude (`±20 dB/dec`) and phase (`±45°/dec`) Bode asymptotes in under a minute, covering low-pass, high-pass, band-pass, and `50/60 Hz` notch filters.

## Common Analytical Pitfalls

!!! warning "Watch Out for Deactivating Dependent Sources and Peak-vs-RMS Complex Power Factors of 2"
    1. **Never zero a dependent source ($g_m v_{gs}$) during Thevenin resistance extraction**: A dependent source represents physical transistor or feedback transconductance inside the network. Whenever your external test source $v_{\text{test}}$ excites the controlling voltage $v_{gs} \neq 0$, the dependent current source actively pushes or pulls current and multiplies effective terminal impedance!
    2. **Mixing peak-amplitude phasors with RMS phasors in $S = P + jQ$**: US textbooks frequently define phasors via peak sinusoidal amplitude $V_m \angle \theta_v$, requiring the $1/2$ factor and current **complex conjugate** in $S = \frac{1}{2}\mathbf{V}_m \mathbf{I}_m^*$; industrial power datasheets define phasors in **RMS**, where $S = \mathbf{V}_{\text{rms}} \mathbf{I}_{\text{rms}}^*$. Always check the amplitude convention first, and never omit the complex conjugate $*$ on $\mathbf{I}$!

!!! tip "Self-Grading Without Paid Quiz Access Using SPICE `.tf` and `.ac`"
    Auditing online courses free of charge never leaves you without an answer key when SPICE is installed: verify every hand-derived dependent-source Thevenin circuit via `.tf` and every phasor or Bode sketch via `.ac` until 25 consecutive problems match to four significant figures.

## Hands-On `ngspice` Audit Lab: Dependent-Source `.tf` Resistance & `60 Hz` PFC Current Reduction

Save this netlist as `gt2040_audit.cir` and execute `ngspice gt2040_audit.cir` to watch `.tf` verify the boosted output resistance $R_{\text{out}} = r_o + R_S + g_m r_o R_S = 121\text{ k}\Omega$ of a source-degenerated transconductance stage, followed by a single-point `60 Hz` `.ac` phasor run confirming shunt Power Factor Correction on an inductive motor load:

```spice
* Georgia Tech ECE 2040 Audit Lab: Dependent-Source Thevenin (.tf) & 60 Hz PFC Phasor Check
* --- Part 1: Source-degenerated VCCS stage (hand derivation: R_out = ro + Rs + gm*ro*Rs = 121 kOhm) ---
Vin in 0 DC 0.0
Rs  src 0 1k
Ro  out src 20k
G1  out src in src 5m
Rload_dummy out 0 1G

* --- Part 2: 60 Hz inductive load (R_m = 10 Ohm + L_m = 30 mH) before and after shunt PFC capacitor ---
Vac_1 bus1 0 AC 120.0 0.0
Rm1   bus1 mid1 10.0
Lm1   mid1 0    30m

Vac_2 bus2 0 AC 120.0 0.0
Rm2   bus2 mid2 10.0
Lm2   mid2 0    30m
* Shunt PFC capacitor C_pfc = L_m / (R_m^2 + (w*L_m)^2) ≈ 131.6 uF cancels lagging reactive current
Cpfc  bus2 0    131.6u

.control
  * 1. Print exact DC small-signal Thevenin output impedance at node V(out)
  tf v(out) Vin
  print output_impedance_at_v(out)

  * 2. Compare 60 Hz line current magnitude and power-factor phase angle before vs after PFC
  ac lin 1 60 60
  let i_uncomp = abs(i(Vac_1))
  let ph_uncomp_deg = 180.0 / pi * phase(-i(Vac_1))
  let i_pfc = abs(i(Vac_2))
  let ph_pfc_deg = 180.0 / pi * phase(-i(Vac_2))
  print i_uncomp ph_uncomp_deg i_pfc ph_pfc_deg
  quit
.endc
.end
```

## Verified Open Resources & Drill Textbook

- **Coursera Course 1 — *Linear Circuits 1: DC Analysis* (Georgia Tech / Bonnie Ferri, free audit access to all lecture videos)**: <https://www.coursera.org/learn/linear-circuits-dcanalysis>
- **Coursera Course 2 — *Linear Circuits 2: AC Analysis***: <https://www.coursera.org/learn/linear-circuits-ac-analysis>
- **Georgia Tech School of Electrical and Computer Engineering**: <https://ece.gatech.edu/>
- **Recommended Problem-Bank Reference**: Charles K. Alexander & Matthew N. O. Sadiku, *Fundamentals of Electric Circuits* (clear worked examples ideal for targeted drills on dependent-source equivalents, complex power, and Bode plots).
- **Free SPICE Simulators**: `ngspice` (<https://ngspice.sourceforge.io/>) and Analog Devices `LTspice` (<https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html>).
