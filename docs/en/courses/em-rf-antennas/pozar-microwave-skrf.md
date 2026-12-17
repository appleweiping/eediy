# Pozar Microwave Engineering: Transmission Lines, Smith Chart & `scikit-rf` Networks

> - **Core Textbook & Open Stack**: University of Massachusetts Amherst (David M. Pozar, *Microwave Engineering*, 4th Edition) + Open-Source Python **`scikit-rf`** & **`NanoVNA`** Measurement Stack
> - **Prerequisites**: Telegrapher's Wave Equations & Basic Guided Waves ([MIT 6.013](mit-6013.md)), Complex Matrix Algebra, Two-Port Linear Circuit Networks
> - **Lab & Measurement Stack**: Python (**`scikit-rf`**, `NumPy`, `Matplotlib`), `SimNEC` (`SimSmith`) interactive Smith chart workbench, `KiCad` PCB transmission-line calculator, USD 60 pocket **`NanoVNA`** (SOLT calibration & `.s1p/.s2p` Touchstone capture)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 75–95 hours (Pozar Chapters 2–8 derivations & design problems + Python `scikit-rf` matching, Wilkinson divider & microstrip filter synthesis + `NanoVNA` bench measurements)

## Course Positioning: Thinking in Scattering Waves ($[S]$-Parameters) Across RF and High-Speed Hardware

At kilohertz frequencies, characterizing a two-port circuit via impedance $[Z]$ or admittance $[Y]$ matrices is effortless: leave a port **open-circuited** to measure $Z_{11}$, or clamp it **short-circuited** to measure $Y_{11}$. Attempt that at `10 GHz` and both theory and hardware fight back: fringing radiation capacitance and via inductance make broadband ideal opens and zero-inductance shorts physically impossible to build, while presenting a total-reflection open or short to a wideband microwave transistor frequently triggers violent parasitic oscillation!

**David M. Pozar's *Microwave Engineering*** (UMass Amherst) sits on the desk of virtually every RF front-end, millimeter-wave radar, and high-speed SerDes signal-integrity engineer because it systematically rewires your circuit intuition around **incident normalized voltage waves $a_j = V_j^+ / \sqrt{Z_0}$ and reflected/transmitted waves $b_i = V_i^- / \sqrt{Z_0}$ via the Scattering Matrix $[S]$**:

$$[b] = [S][a], \qquad S_{ij} = \left.\frac{V_i^-}{V_j^+}\right|_{V_k^+ = 0\;(k \neq j)}$$

Every unexcited port is terminated cleanly in a non-reflecting matched load $Z_0 = 50\ \Omega$. From this foundation, Pozar develops **quasi-TEM microstrip synthesis, Smith chart lumped and distributed-stub matching, multi-port reciprocity and unitary losslessness theorems, Wilkinson power dividers, $90^\circ$ quadrature hybrids, directional couplers, and microstrip stepped-impedance and coupled-line bandpass filters** via Richard's transformation and Kuroda's identities.

Even better for independent learners, you no longer need a five-figure Keysight ADS license to design and cascade microwave networks: Python's mature **`scikit-rf` (`skrf`)** library natively parses and exports industry-standard Touchstone `.s1p / .s2p / .s4p` files, cascades arbitrary multi-port topologies, renders publication-grade Smith charts, performs time-domain reflectometry (TDR) gating, and handles VNA fixture de-embedding.

## Core Syllabus: Scattering Theorems to Microstrip Passive Synthesis

| Chapter Block | Key Theorems, Equations & Synthesis Methods | Hardware Insight & Design Deliverable |
| :--- | :--- | :--- |
| **Transmission Lines & Planar Microstrip (Ch. 2–3)** | Input impedance $Z_{\text{in}}(l) = Z_0 \frac{Z_L + jZ_0\tan(\beta l)}{Z_0 + jZ_L\tan(\beta l)}$, $\lambda/4$ transformer $Z_T = \sqrt{Z_0 Z_L}$, Hammerstad effective permittivity $\varepsilon_{\text{eff}}$ & guided wavelength $\lambda_g = \lambda_0 / \sqrt{\varepsilon_{\text{eff}}}$ | Sizing exact $50\ \Omega$ and $70.7\ \Omega$ microstrip widths on 4-layer FR-4 or Rogers RO4350B substrates |
| **Multi-Port Microwave Networks & $[S]$ Matrices (Ch. 4)** | **Reciprocity ($[S]^T = [S]$)** for passive non-ferrite media, **Lossless Unitary Condition ($[S]^H [S] = [I]$)**, $[ABCD]$ cascade conversion & Mason signal-flow graphs | Proving algebraically why **no lossless, reciprocal 3-port network can ever be simultaneously matched at all three ports**—and why a 4th port (coupler) or lossy resistor (Wilkinson) is mandatory! |
| **Impedance Matching & Broadband Transformers (Ch. 5)** | Smith chart forbidden regions, open/short single-stub microstrip tuning, multi-section binomial (maximally flat) & **Chebyshev (equiripple wideband) $\lambda/4$ transformers** | Quantifying fractional bandwidth vs. board footprint between narrowband lumped L-sections and multi-stage distributed tapers |
| **Dividers, Couplers & Microstrip Filters (Ch. 7–8)** | **Even-Odd Mode Decomposition of the Wilkinson Power Divider** ($\sqrt{2}Z_0 = 70.7\ \Omega$ quarter-wave arms + $2Z_0 = 100\ \Omega$ isolation resistor), branch-line $90^\circ$ hybrids, insertion-loss low-pass prototypes mapped to stepped-impedance & coupled-line filters | Deriving simultaneous 3-port matching ($S_{11}=S_{22}=S_{33}=0$) and infinite port-2-to-3 isolation ($S_{32}=0$) on a single page via electric/magnetic symmetry walls |

## Three Real-World Microwave Layout & VNA Measurement Pitfalls

!!! warning "Three Practical Traps Between Textbook Smith Charts and Real Copper"
    1. **Open-circuited microstrip stub fringing extension ($\Delta l$) and radiation**: On paper, an open-circuited shunt stub avoids drilling a grounding via. On a physical gigahertz PCB, however, electric field lines fringe outward past the truncated copper tip, adding fringing capacitance that **electrically lengthens the stub by $\Delta l \approx 0.3\text{–}0.5 h$** (where $h$ is substrate thickness) and shifts your notch frequency noticeably low! Above `5–10 GHz`, straight open stubs also radiate; microwave layouts replace them with low-impedance fan-shaped **radial stubs**.
    2. **Reading Smith-chart phase on a VNA without Reference-Plane Port Extension / De-embedding**: An SOLT calibration places the measurement reference plane at your SMA cable tips, whereas the chip pin or antenna feed sits `15 mm` down a `50 Ohm` PCB trace. While a lossless `50 Ohm` feedline preserves $|\Gamma|$ (VSWR circle radius), at `2.45 GHz` it **rotates reflection phase clockwise by $2\beta l \approx 155^\circ$**! Soldering matching inductors/capacitors calculated from un-rotated SMA-connector impedance lands in the totally wrong Smith-chart quadrant. Always apply VNA electrical delay (port extension) or an on-board TRL/SOL test coupon to shift the reference plane right onto the matching pads.
    3. **Non-causal or truncated Touchstone `.s2p/.s4p` files crashing SPICE transient runs**: Feeding a frequency-swept `.s4p` interconnect model that lacks a clean `0 Hz` DC point—or violates passivity ($\sigma_{\max}(S) > 1$ due to VNA calibration noise)—into a time-domain simulator produces non-causal pre-ringing or numerical divergence. Checking passivity and DC extrapolation in `scikit-rf` is routine industry hygiene.

Run this self-contained Python script (pure `NumPy` wave-matrix math requiring zero external licenses, directly mirroring **`scikit-rf`** network synthesis) executing **Pozar Section 7.3's Even-Odd Mode broadband S-parameter analysis of a `2.45 GHz` Wilkinson Power Divider** across `1.0–4.0 GHz`:

```python
import numpy as np

# Exact broadband Even-Odd Mode S-parameter synthesis of a 2.45 GHz Wilkinson Microstrip Power Divider
freqs = np.linspace(1.0e9, 4.0e9, 301)
f0 = 2.45e9
Z0 = 50.0
Z_arm = np.sqrt(2.0) * Z0   # Quarter-wave transformer branch impedance: 70.71 Ohm
R_iso = 2.0 * Z0            # Shunt isolation resistor across ports 2 and 3: 100.0 Ohm

theta = 0.5 * np.pi * (freqs / f0)  # Electrical length theta(f) = pi/2 at f0
j_tan = 1j * np.tan(theta)

# 1. Even-Mode Excitation (V2 = +V3 -> magnetic open-circuit symmetry plane; R_iso carries zero current, port 1 splits into 2*Z0 = 100 Ohm)
Zin_even_p2 = Z_arm * (2.0 * Z0 + Z_arm * j_tan) / (Z_arm + 2.0 * Z0 * j_tan)
Gamma_even = (Zin_even_p2 - Z0) / (Zin_even_p2 + Z0)

# Input port 1 sees two identical 70.71 Ohm arms in parallel, each terminated in Z0 = 50 Ohm
Zin_branch_p1 = Z_arm * (Z0 + Z_arm * j_tan) / (Z_arm + Z0 * j_tan)
Zin_p1 = 0.5 * Zin_branch_p1
S11 = (Zin_p1 - Z0) / (Zin_p1 + Z0)

# 2. Odd-Mode Excitation (V2 = -V3 -> electric short-circuit symmetry plane; port 1 shorted, R_iso/2 = 50 Ohm shunts port 2 to ground)
Z_stub_odd = Z_arm * j_tan
Zin_odd_p2 = (Z_stub_odd * (0.5 * R_iso)) / (Z_stub_odd + 0.5 * R_iso)
Gamma_odd = (Zin_odd_p2 - Z0) / (Zin_odd_p2 + Z0)

# 3. Superpose Even and Odd modes to recover full 3-port S22, isolation S32, and power-split transmission S21
S22 = 0.5 * (Gamma_even + Gamma_odd)
S32 = 0.5 * (Gamma_even - Gamma_odd)
cos_th, sin_th = np.cos(theta), np.sin(theta)
A, B = cos_th, 1j * Z_arm * sin_th
C, D = 1j * sin_th / Z_arm, cos_th
S21 = (2.0 * np.sqrt(2.0 * Z0 * Z0) / (A * Z0 + B + C * (2.0 * Z0) * Z0 + D * (2.0 * Z0))) / np.sqrt(2.0)

idx0 = np.argmin(np.abs(freqs - f0))
bw_20db = freqs[20.0 * np.log10(np.abs(S11) + 1e-15) < -20.0]
print(f"Center {f0/1e9:.2f} GHz: S11 = {20*np.log10(abs(S11[idx0])+1e-15):.1f} dB | "
      f"Split S21 = {20*np.log10(abs(S21[idx0])):.3f} dB (ideal -3.010 dB) | "
      f"Isolation S32 = {20*np.log10(abs(S32[idx0])+1e-15):.1f} dB")
print(f"S11 < -20 dB Fractional Bandwidth: {(bw_20db[-1] - bw_20db[0])/1e6:.0f} MHz ({(bw_20db[-1] - bw_20db[0])/f0*100:.1f}%)")
```

## Three-Stage Self-Study & `NanoVNA` Bench Roadmap

1. **Weeks 1–3 (Transmission Lines, Smith Charts & $[S]$-Matrix Theorems)**: Read Pozar Chapters 2, 4, and 5 (skimming waveguide modes in Chapter 3 if you just completed [MIT 6.013](mit-6013.md), while focusing closely on planar microstrip and coplanar waveguide formulas). Solve 6 single-stub and lumped L-network problems on printed paper Smith charts first, then verify every trajectory in **`SimNEC`** and Python **`scikit-rf`** (`Network.plot_s_smith()`).
2. **Weeks 4–6 (Power Dividers, Directional Couplers & Microstrip Filter Synthesis)**: Study Chapters 7 and 8. Use `scikit-rf`'s `DefinedGammaZ0` media classes (or free `Qucs-S`) to synthesize a 5th-order Chebyshev stepped-impedance microstrip low-pass filter and a coupled-line bandpass filter, exporting standard `.s2p` Touchstone files to inspect group-delay ripple near band edges.
3. **Weeks 7–8 (`KiCad` 4-Layer RF Test Coupon + `NanoVNA` SOLT Verification)**: Lay out a compact $50\text{ mm} \times 50\text{ mm}$ controlled-impedance 4-layer PCB in [KiCad](../../tools/pcb-bench-embedded.md) containing a thru calibration trace, a `2.45 GHz` Wilkinson divider (with one 0402 `100 Ohm` resistor), and a stepped-impedance filter fitted with edge-launch SMA jacks (fabrication costs roughly USD 5–10 at prototype fabs). Perform a full 2-port **Short-Open-Load-Thru (SOLT)** calibration on a pocket **`NanoVNA-H4` or `LiteVNA 64`**, capture live `.s2p` files via `NanoVNA-Saver`, and overlay measured versus `scikit-rf` curves in Python.

## Curated Textbooks & Open-Source Microwave Toolkits

- **Primary Textbook**: David M. Pozar, *Microwave Engineering* (4th Edition, Wiley, 2011)—clear, design-driven derivations linking wave theory directly to realizable planar circuits.
- **Advanced Filter Synthesis Companion**: Jia-Sheng Hong, *Microstrip Filters for RF/Microwave Applications* (2nd Edition, Wiley).
- **Open-Source RF Synthesis & Vector Network Measurement Stack**:
    - Python RF/Microwave network analysis library: [`scikit-rf` Official Documentation (`scikit-rf.readthedocs.io`)](https://scikit-rf.readthedocs.io/) and [scikit-rf/scikit-rf GitHub](https://github.com/scikit-rf/scikit-rf)
    - Interactive Smith Chart & transmission-line workbench: [SimNEC / SimSmith by Ward Harriman (AE6TY)](https://www.ae6ty.com/smith_charts/)
    - Pocket Vector Network Analyzer ecosystem: [NanoVNA Official Portal](https://nanovna.com/) and [NanoVNA-Saver Calibration & `.s2p` Export Suite](https://github.com/NanoVNA-Saver/nanovna-saver)
    - Open-source RF schematic & S-parameter simulator: [Qucs-S Circuit & RF Simulator](https://ra3xdh.github.io/)
