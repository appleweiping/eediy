# Caltech EE 114 / EE 164: Analog Circuit Design (Ali Hajimiri)

> - **Institution & Instructors**: Caltech / Ali Hajimiri
> - **Prerequisites**: Transistor-level analog fundamentals (UCLA Razavi Electronics I & II or equivalent) and Applied Probability / Random Processes (MIT 6.041)
> - **Lab & Simulation Stack**: `ngspice` / `LTspice` (`.ac` bandwidth decomposition, `.noise` spectral integration, and Middlebrook loop-gain/return-ratio probes)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 80–110 hours (50+ full chalkboard lectures from Caltech's CHIC group + analytical ZVT, noise, and return-ratio derivations)

## Beyond Fragile Textbook Approximations: Master-Class Analog Network Analysis

Introductory analog courses lean heavily on two pedagogical crutches that shatter on complex real-world silicon:

1. **Naive Single-Pole Miller Splitting**: Breaks down badly when driving/load impedances are comparable or when multiple cross-coupled capacitances interact across multi-path wideband stages.
2. **Classic Two-Port Feedback Categorization ("Series-Shunt / Shunt-Series")**: Collapses into guesswork the moment a single transistor acts simultaneously as summing node and feedback sensor, load networks load forward amplifiers bidirectionally, or direct feedforward leakage bypasses the gain core.

**Prof. Ali Hajimiri's** celebrated Caltech lecture series (**EE 114** and advanced noise/high-speed topics from **EE 164**) dismantles those fragile approximations and rebuilds analog analysis from unassailable linear-network first principles—producing design equations that are **simultaneously 100% exact and transparent enough for back-of-the-envelope architectural insight**.

## The Three Master Pillars of Hajimiri's Curriculum

### 1. Zero-Value and Generalized Transfer Time Constants (ZVT / TTC)

Instead of wrestling with `5 × 5` nodal determinants to locate bandwidth bottlenecks, Hajimiri develops the **Zero-Value Time Constant (ZVT)** method and **Generalized Transfer Time Constants (TTCs)**. For any linear network containing `N` coupled reactive elements, the first-order denominator coefficient `b₁` (giving dominant `-3 dB` bandwidth `ω_h ≈ 1 / b₁`) equals the exact sum of open-circuit time constants:

`b₁ = ∑ τ_i⁰ = ∑ R_i⁰ C_i`

where `R_i⁰` is simply the driving-point resistance seen by capacitor `C_i` with all other capacitors zeroed (opened). Extending to second-order products (`b₂`) and numerator transfer constants pinpoints high-frequency non-dominant poles (crucial for loop phase margin) and right/left-half-plane feedforward zeros while ranking every single parasitic capacitor's exact percentage blame for bandwidth loss.

### 2. Rigorous Physical & Circuit Noise Analysis (Thermal, Shot, Flicker & `kT/C`)

Drawing on his pioneering research in phase noise and stochastic circuits, Hajimiri builds noise mastery from statistical mechanics and Wiener-Khinchin autocorrelation spectra:

- Why thermal resistor noise spectral density scales with `4kTR`, yet total integrated mean-square voltage noise across an `RC` low-pass network collapses to **`kT/C` completely independent of `R`** (larger `R` raises spot noise density while shrinking noise bandwidth `1/(4RC)` in exact proportion).
- Microscopic origins and circuit mitigation of Poisson **shot noise (`2qI`)** and oxide-trap **`1/f` flicker noise** (device area `W·L` scaling, PMOS vs. NMOS trap behavior, and correlated/uncorrelated noise referral into input-referred `v_n,in²` and `i_n,in²` generators).

### 3. Return-Ratio Feedback & Blackman's Impedance Theorem (Middlebrook Tradition)

Continuing Caltech's legendary **R. D. Middlebrook** lineage, Hajimiri replaces fragile two-port partitioning with **Return-Ratio (`T`) and Asymptotic-Gain Analysis**:

- Reference any controlled source `g_m` inside a loop to extract return ratio `T`, asymptotic ideal gain `A_∞` (`g_m → ∞`), and direct feedthrough `A_0` (`g_m = 0`), yielding the universally exact closed-loop relation `A = A_∞ [T / (1 + T)] + A_0 / (1 + T)` without ever tearing apart loading networks by hand.
- Apply **Blackman's Impedance Formula** `Z = Z_(g_m=0) · (1 + T_sc) / (1 + T_oc)`—evaluating return ratios under terminal short-circuit and open-circuit conditions—to compute exact closed-loop port impedances in multi-loop transimpedance and active-matching topologies in seconds.

## Verified Open Resources & Classic Textbook Pairing

- **Ali Hajimiri Official Open Lecture Archive on YouTube (*New Analog Circuit Design* complete series)**: <https://www.youtube.com/@AliHajimiriChannel>
- **Caltech High-Speed Integrated Circuits (CHIC) Laboratory**: <https://chic.caltech.edu/>
- **Caltech EAS Faculty Page (Prof. Ali Hajimiri)**: <https://www.eas.caltech.edu/people/hajimiri>
- **Ideal Companion Textbook**: Paul R. Gray, Paul J. Hurst, Stephen H. Lewis & Robert G. Meyer, *Analysis and Design of Analog Integrated Circuits* (5th ed., Wiley—universally known as **GHLM**). Chapters 8–9 (Return-Ratio Feedback & Blackman's Theorem) and Chapter 11 (Noise in Integrated Circuits) align seamlessly with Hajimiri's derivations.

## Self-Study Execution Plan

1. **ZVT Bandwidth Blame-Table Audit**: Pick a cascode wideband transimpedance amplifier (TIA), tabulate `C_gs`, `C_gd`, and `C_db` for every transistor, compute each `R_i⁰ C_i` term by hand, identify the top two culprit capacitances, and verify your predicted `1 / ∑ τ_i⁰` corner against an `ngspice` `.ac` sweep.
2. **Input-Referred Noise Budget Lab**: Run `.noise v(out) vin dec 50 1 100Meg` in `ngspice` on an active-mirror differential stage. Verify mathematically and in simulation why tail-source noise cancels to first order under balanced differential readout while active-load current-mirror noise multiplies by `(g_m,load / g_m,in)²`—proving why low-noise OTAs maximize input-pair `g_m/I_D` while biasing mirror loads at low `g_m/I_D` (large overdrive).
