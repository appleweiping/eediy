# Georgia Tech ECE 2040: Linear Circuits 1 & 2

> - **Institution & Instructors**: Georgia Institute of Technology / Bonnie H. Ferri
> - **Prerequisites**: Single-Variable Calculus (MIT 18.01), complex-number arithmetic, and basic introductory electromagnetism
> - **Lab & Simulation Stack**: `LTspice` (paired with Python `NumPy` complex linear solvers to cross-check phasor algebra)
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 50–65 hours across *Linear Circuits 1 (DC)* and *Linear Circuits 2 (AC)* (focused video modules + circuit drills + SPICE verification)

## Building Rock-Solid Circuit Analysis Muscle Memory

**MIT 6.002** and **UC Berkeley EECS 16A/B** shine at systems thinking and abstraction layers, yet many self-learners hit a wall later in **Razavi's Analog IC lectures** or **Power Electronics** for a mundane reason: **shaky analytical fluency**. Hesitating over supernodes when dependent current sources (`g_m v_gs`) appear, fumbling complex phasor divisions, confusing reactive power triangles, or misdrawing Bode phase asymptotes slows advanced design work to a crawl.

Taught by **Prof. Bonnie Ferri** at Georgia Tech (split cleanly online into Coursera's *Linear Circuits 1: DC Analysis* and *Linear Circuits 2: AC Analysis*), **ECE 2040** is the ultimate precision drill camp for linear circuit mechanics. Concise, structured, and ruthlessly practical, it turns schematic analysis from slow algebra into fast visual pattern recognition.

## Core Technical Modules

### Part 1: DC Networks, Dependent Sources, Op-Amps & First-Order Transients

1. **Systematic Nodal and Mesh Analysis (Including Supernodes & Dependent Sources)**
   Drill nodal equations until circuits mixing independent supplies and Voltage-Controlled Current Sources (VCCS) take seconds to set up—essential preparation for transistor small-signal models.
2. **Test-Source Thevenin/Norton Extraction**
   When dependent sources exist inside a block, naive resistor parallel/series reduction fails. Applying an external `v_test` and computing `R_th = v_test / i_test` with independent sources zeroed is the exact technique you will use hundreds of times to derive cascode, source-follower, and feedback output impedances in analog IC design.
3. **Op-Amp Building Blocks & First-Order `RC`/`RL` Switching**
   Compare inverting, non-inverting, summing, difference, and three-op-amp instrumentation amplifier topologies with keen attention to finite input impedance loading, and solve switched first-order step transients directly via initial/final boundary inspection (`x(t) = x(∞) + [x(0⁺) - x(∞)] e^(-t/τ)`).

### Part 2: Sinusoidal Steady-State Phasors, Complex Power & Frequency-Selective Filters

1. **Phasor-Domain Transformation & Conjugate Impedance Matching**
   Lift nodal analysis, superposition, and Thevenin reduction seamlessly into the complex frequency domain (`Z_C = 1/(jωC)`, `Z_L = jωL`), including maximum average power transfer (`Z_L = Z_th*`)—the entry point to RF matching networks.
2. **Instantaneous Power, Complex Power (`S = P + jQ`), and Power Factor Correction**
   Fill an important gap left by electronics-centric courses: real (`W`), reactive (`VAR`), and apparent (`VA`) power budgets, lagging inductive loads, and shunt capacitive power-factor compensation essential for power systems and motor drives.
3. **Transfer Functions, Straight-Line Bode Plots, and Passive/Active Filters**
   Factor rational transfer functions `H(jω)` to sketch magnitude (`±20 dB/dec` per pole/zero) and phase (`±45°/dec`) Bode asymptotes rapidly by hand, then synthesize passive `RLC` and active op-amp low-pass, high-pass, band-pass, and `50/60 Hz` notch filters.

## Verified Open Resources & Textbook Pairing

- **Coursera Course 1 — *Linear Circuits 1: DC Analysis* (Georgia Tech, free audit access to video lectures)**: <https://www.coursera.org/learn/linear-circuits-dcanalysis>
- **Coursera Course 2 — *Linear Circuits 2: AC Analysis***: <https://www.coursera.org/learn/linear-circuits-ac-analysis>
- **Georgia Tech School of Electrical and Computer Engineering**: <https://ece.gatech.edu/>
- **Analog Devices `LTspice` Simulator**: <https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html>
- **Recommended Drill Reference**: Charles K. Alexander & Matthew N. O. Sadiku, *Fundamentals of Electric Circuits*—clear worked examples and deep problem banks for targeted practice on weak spots.

## Self-Study Execution Plan: The Hand-Calculation + `LTspice` Audit Loop

You never need an answer key for linear circuit drills when you have `LTspice` installed:

- **Instant Thevenin Grader**: After deriving a dependent-source network's gain and output resistance on paper, drop the schematic into `LTspice` using `g` (VCCS) or `e` (VCVS) primitives and execute `.tf V(out) Vin`. SPICE prints exact DC gain, input impedance, and output Thevenin resistance in milliseconds.
- **Instant Bode Grader**: Sketch your hand-drawn Bode magnitude and phase asymptotes first, predict the resonant corner peaking `20 log10(Q)` in dB, and then run `.ac dec 100 1 1Meg` to overlay exact simulated curves against your paper sketch. Thirty circuits verified to zero discrepancy will permanently lock in your analytical foundation.
