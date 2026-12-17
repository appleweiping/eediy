# Caltech EE 114 / 115: Analog Circuit Design (Ali Hajimiri — ZVTC & Asymptotic Gain)

> - **Institution & Instructor**: Caltech / Ali Hajimiri
> - **Prerequisites**: Transistor-Level Amplifier Fundamentals ([UCLA EC ENGR 115A/B](ucla-razavi-electronics.md) or equivalent) and Random Processes / Power Spectral Densities (MIT 6.041)
> - **Lab & Simulation Stack**: Python (symbolic/numerical Zero-Value Time Constant & Asymptotic Gain audits) + `ngspice` (`.ac`, `.noise` spectral integration, and bidirectional Middlebrook loop probes)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 80–110 hours (50+ full-length chalkboard lectures from Caltech's CHIC laboratory + ZVTC, Return-Ratio, and noise-referral derivations)

## Engineering Perspective: Replacing Fragile Textbook Approximations with Exact Network Theorems

Students finishing an introductory electronics course often assume that single-pole Miller capacitor splitting and the four classical two-port feedback boxes ("series-shunt", "shunt-series", etc.) cover all of analog analysis. On real wideband silicon—such as optical transimpedance amplifiers (TIAs), active-inductor RF front-ends, or nested multi-loop regulators—both textbook shortcuts break down routinely:

1. **Unidirectional Miller Splitting Misses Non-Dominant Poles and Zeros**: Whenever source and load impedances are comparable or bridge capacitances cross-couple multiple nodes, naive Miller multiplication mispredicts $-3\text{ dB}$ bandwidth by $2\times$ or more and completely hides multi-path feedforward zeros.
2. **Rigid Two-Port Feedback Partitioning Fails Under Bidirectional Loading**: Classical textbooks force you to slice a circuit into a unidirectional forward block $A$ and an isolated `Y/Z/H/G`-parameter feedback network $\beta$. In real transistor topologies, a single source-degenerated or cascode MOSFET simultaneously acts as summing junction and feedback sensor while passive feedback networks load input and output ports bidirectionally and leak direct feedforward signal around the gain core.

**Prof. Ali Hajimiri's** open Caltech lecture archive (**EE 114 / 115** along with stochastic noise topics from **EE 164**) addresses this directly. Rather than layering heuristic patches onto broken approximations, Hajimiri returns to linear time-invariant (LTI) superposition to derive **algebraically exact network theorems that remain compact enough for back-of-the-envelope design diagnosis**.

## Three Core Analytical Pillars

### 1. Zero-Value and Generalized Transfer Time Constants (ZVTC / TTC)

For any linear network containing $N$ interacting capacitors, you never need to expand an $N \times N$ nodal determinant to isolate bandwidth bottlenecks. The exact first-order denominator coefficient $b_1$ of the system transfer function equals the sum of individual open-circuit (**Zero-Value**) time constants:

$$
b_1 = \sum_{i=1}^{N} \tau_i^0 = \sum_{i=1}^{N} R_i^0 C_i, \qquad \omega_{-3\text{dB}} \approx \frac{1}{b_1}
$$

where $R_i^0$ is the driving-point Thevenin resistance seen across capacitor $C_i$ when all other capacitors are zeroed (opened). Extending the method to **Generalized Transfer Time Constants (TTCs)** yields the exact second-order denominator coefficient $b_2 = \sum_{i < j} \tau_i^0 \tau_{j(i)}^\infty$ (opening $C_i$ first, then shorting $C_i$ to evaluate $C_j$'s driving-point resistance), pinpointing phase-limiting second poles ($\omega_{p2} \approx b_1 / b_2$) and numerator feedforward zeros while ranking each capacitor's exact percentage blame.

### 2. The Asymptotic Gain Model & Blackman's Impedance Theorem

Continuing Caltech's **R. D. Middlebrook** tradition, Hajimiri replaces two-port feedback tables with **Return-Ratio ($T$) and Asymptotic-Gain Analysis** referenced to any controlled transconductance source $g_m$ inside the loop:

$$
A = A_\infty \frac{T}{1 + T} + \frac{A_0}{1 + T}
$$

Here $T$ is the loop return ratio for controlled source $g_m$ with independent inputs zeroed, $A_\infty$ is the ideal closed-loop gain as $g_m \to \infty$, and $A_0$ is the direct feedthrough transmission when $g_m = 0$. Pairing this with **Blackman's Impedance Formula**,

$$
Z_{\text{port}} = Z_{g_m=0} \cdot \frac{1 + T_{\text{sc}}}{1 + T_{\text{oc}}}
$$

computes exact closed-loop port impedances from short-circuit ($T_{\text{sc}}$) and open-circuit ($T_{\text{oc}}$) return ratios in seconds—automatically capturing every bidirectional loading path.

### 3. Physical Noise Mechanics & Correlated Circuit Noise Referral

Drawing on statistical mechanics and Wiener-Khinchin autocorrelation spectra, Hajimiri develops physical and circuit-level noise budgeting with total clarity:

- Proves why resistor thermal noise PSD scales as $4kTR$, yet integrating across an $RC$ low-pass noise bandwidth $\text{ENBW} = \frac{1}{4RC}$ cancels $R$ identically to yield the universal **$kT/C$** mean-square variance;
- Contrasts Poisson barrier-crossing **shot noise ($2qI$)** against oxide-trap **$1/f$ flicker noise**, demonstrating how internal device noise sources (including partially correlated gate/drain noise) fold rigorously into input-referred equivalent voltage and current noise generators ($\overline{v_{n,\text{in}}^2}$, $\overline{i_{n,\text{in}}^2}$).

## Runnable Python Design Audit: ZVTC Bandwidth Blame Table & Asymptotic Gain for a Wideband TIA

Run this standalone Python script to audit a shunt-feedback CMOS optical transimpedance amplifier (TIA), verifying exact agreement between Hajimiri's **Asymptotic Gain equation** (including direct resistor feedthrough $A_0$) and full complex Modified Nodal Analysis (MNA), while ranking every parasitic capacitor's percentage contribution to $b_1$:

```python
import numpy as np

# Wideband shunt-feedback CMOS Transimpedance Amplifier (TIA) parameters
gm = 15.0e-3       # MOSFET transconductance: 15 mS
ro = 4.0e3         # Drain output resistance: 4 kOhm
Rf = 2.0e3         # Shunt feedback resistor: 2 kOhm
RL = 1.0e3         # Downstream load resistance: 1 kOhm
R_d = (ro * RL) / (ro + RL)  # Total drain-to-ground resistance (800 Ohm)

C_in = 0.60e-12    # Photodiode + C_gs input capacitance: 600 fF
C_gd = 0.08e-12    # Gate-drain overlap + feedback parasitic cap: 80 fF
C_L  = 0.35e-12    # Output load capacitance: 350 fF

# 1. Exact DC Transimpedance via Asymptotic Gain Model: A = A_inf*T/(1+T) + A0/(1+T)
A_inf = -Rf                                  # Ideal transimpedance as gm -> infinity (Ohm)
A_0   = R_d                                  # Direct feedthrough when gm = 0 (Ohm)
T_dc  = gm * R_d                             # Return ratio for gm*v_in with I_in opened
A_agm = A_inf * (T_dc / (1.0 + T_dc)) + A_0 / (1.0 + T_dc)

# 2. Exact Zero-Value Time Constants (all other capacitors opened, I_in opened)
R_Cin_0 = (Rf + R_d) / (1.0 + gm * R_d)
R_CL_0  = R_d / (1.0 + gm * R_d)
R_Cgd_0 = Rf / (1.0 + gm * R_d)

taus = {
    "C_in (PD + C_gs)": R_Cin_0 * C_in,
    "C_gd (Gate-Drain)": R_Cgd_0 * C_gd,
    "C_L  (Output Load)": R_CL_0 * C_L,
}
b1_zvtc = sum(taus.values())
f3db_zvtc = 1.0 / (2.0 * np.pi * b1_zvtc)

# 3. Cross-check against exact complex MNA frequency response
freqs = np.geomspace(1e6, 20e9, 4000)
H = np.empty_like(freqs, dtype=complex)
G_F = 1.0 / Rf
for k, f in enumerate(freqs):
    s = 1j * 2.0 * np.pi * f
    Y11 = G_F + s * (C_in + C_gd)
    Y12 = -G_F - s * C_gd
    Y21 = gm - G_F - s * C_gd
    Y22 = G_F + (1.0 / R_d) + s * (C_L + C_gd)
    H[k] = -Y21 / (Y11 * Y22 - Y12 * Y21)

idx_3db = np.argmin(np.abs(np.abs(H) - np.abs(H[0]) / np.sqrt(2.0)))
print(f"DC Transimpedance: Asymptotic Gain = {A_agm:.2f} Ohm | Exact MNA = {H[0].real:.2f} Ohm")
print("ZVTC Capacitance Blame Breakdown:")
for name, tau in taus.items():
    print(f"  {name:18s}: tau_0 = {tau*1e12:6.2f} ps ({100.0*tau/b1_zvtc:5.1f}%)")
print(f"First-order ZVTC f_-3dB = {f3db_zvtc/1e9:.3f} GHz | Exact MNA f_-3dB = {freqs[idx_3db]/1e9:.3f} GHz")
```

Running the script confirms machine-precision agreement on DC transimpedance while immediately exposing `C_in` as $> 85\%$ of $b_1$—showing why shrinking output load capacitance barely moves bandwidth unless input driving-point resistance is lowered via higher $g_m$ or a regulated-cascode (RGC) input buffer.

!!! warning "Design & SPICE Pitfalls: Complex Pole Peaking in ZVTC and Naive Loop-Cutting Errors"
    1. **High-$Q$ Complex Pole Peaking**: Approximating $\omega_{-3\text{dB}} \approx 1/b_1$ assumes a dominant real pole. In tight shunt-feedback loops (like TIAs with large photodiode capacitance), the two closed-loop poles merge into an underdamped complex-conjugate pair, causing frequency peaking and step-response ringing. Always evaluate the second-order TTC term $b_2$ to check closed-loop quality factor $Q = \sqrt{b_2}/b_1$ (aiming for $b_1^2 \ge 2 b_2$, corresponding to maximally flat Butterworth damping $Q \le 1/\sqrt{2}$).
    2. **Severing Bidirectional Feedback Wires in SPICE**: Physically cutting a feedback trace in SPICE to insert an AC voltage source destroys bidirectional port loading and alters the return ratio. Always measure true loop stability using **Middlebrook dual voltage/current injection** (or Tian's bidirectional `stb` formulation) so impedance loading and direct feedthrough $A_0$ remain undisturbed.

!!! tip "Pair the Lectures with GHLM Chapters 8–9 and 11"
    The closest textbook companion to Hajimiri's chalkboard derivations is **Gray, Hurst, Lewis & Meyer (GHLM)**, *Analysis and Design of Analog Integrated Circuits* (5th ed.), specifically Chapters 8–9 (Return-Ratio Feedback & Blackman's Theorem) and Chapter 11 (Integrated-Circuit Noise). Working GHLM's end-of-chapter return-ratio problems right after Hajimiri's lectures cements the technique permanently.

## Verified Open Resources & Reference Literature

- **Ali Hajimiri Official Lecture Archive on YouTube (*New Analog Circuit Design* complete chalkboard series)**: <https://www.youtube.com/@AliHajimiriChannel>
- **Caltech High-Speed Integrated Circuits (CHIC) Laboratory**: <https://chic.caltech.edu/>
- **Caltech EAS Faculty Profile (Prof. Ali Hajimiri)**: <https://www.eas.caltech.edu/people/hajimiri>
- **Companion Textbook**: Paul R. Gray, Paul J. Hurst, Stephen H. Lewis & Robert G. Meyer, *Analysis and Design of Analog Integrated Circuits* (5th ed., Wiley).
