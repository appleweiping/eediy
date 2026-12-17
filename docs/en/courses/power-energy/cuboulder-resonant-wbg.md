# CU Boulder ECEN 5807: Resonant Soft-Switching (LLC) & Wide-Bandgap (SiC/GaN) Converters

> - **Institution & Curriculum**: University of Colorado Boulder (Robert W. Erickson, CoPEC Advanced Converter Course ECEN 5807 / *Fundamentals of Power Electronics* 3rd Edition Chapters 4 & 20–22)
> - **Prerequisites**: Hard-Switched PWM Topologies, Losses & Transformer Magnetics ([CU Boulder ECEN 5797](cuboulder-ecen5797.md)), AC Resonant Two-Port Networks, PCB Loop Inductance Fundamentals
> - **Lab & Simulation Stack**: Python (`NumPy` / `Matplotlib` LLC First Harmonic Approximation FHA gain-curve & ZVS boundary synthesizer), `LTspice` (with Wolfspeed / Infineon / EPC **SiC MOSFET & eGaN HEMT** nonlinear capacitance SPICE models)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 80–105 hours (Erickson resonant/soft-switching chapters + Python LLC tank & capacitive-fault boundary solver + `LTspice` wide-bandgap Double-Pulse Test & closed-loop half-bridge LLC PFM simulations)

## Course Positioning: Breaking the Hard-Switching Frequency Wall with LLC Tanks and SiC/GaN

In traditional hard-switched PWM converters ([ECEN 5797](cuboulder-ecen5797.md)), shrinking bulky inductors, transformers, and capacitors requires raising switching frequency $f_s$. Yet pushing a `400 V` silicon MOSFET hard-switched bridge from `65 kHz` to `500 kHz` causes efficiency to plummet and heatsinks to overheat: every hard turn-on event not only incurs V-I overlap loss, it dumps the entire electrostatic energy stored in the switch's output capacitance ($\frac{1}{2} C_{\text{oss}} V_{\text{dc}}^2$) straight through its own channel as heat while absorbing brutal **body-diode reverse-recovery charge ($Q_{rr}$)** from the complementary FET! Multiplying fixed per-cycle switching energy by $500{,}000$ cycles/second ($P_{\text{sw}} \propto f_s$) erects a hard frequency ceiling.

CU Boulder's **ECEN 5807** advanced power curriculum alongside modern **Wide-Bandgap (WBG: Silicon Carbide SiC and Gallium Nitride GaN)** engineering shatters that ceiling simultaneously through circuit topology and semiconductor physics:

1. **Topological Breakthrough — The LLC Resonant Soft-Switching Converter**: Replacing fixed-frequency PWM chopping with Pulse-Frequency Modulation (PFM) driving a three-element resonant tank ($L_r$, magnetizing inductance $L_m$, and $C_r$) shapes lagging inductive tank current that automatically discharges the incoming MOSFET's $C_{\text{oss}}$ down to `0 V` *during the dead-time window* before its gate ever turns ON—achieving **primary-side Zero-Voltage Switching (ZVS)** alongside sinusoidal **secondary-side Zero-Current Switching (ZCS, zero rectifier reverse-recovery spikes!)**.
2. **Device Breakthrough — Wide-Bandgap SiC MOSFETs & GaN HEMTs**: Lateral 2D-electron-gas enhancement-mode GaN HEMTs possess **zero physical PN body diode ($Q_{rr} \equiv 0$!)** and roughly $3\text{–}5\times$ lower $R_{\text{ds(on)}} \cdot Q_g$ figure of merit than silicon Superjunction FETs. The catch is blistering **`50–100 V/ns` ($dv/dt$) voltage slews and multi-kA/$\mu$s ($di/dt$) current transitions**—where just `3 nH` of common-source package inductance or `15 fF` of Miller $C_{gd}$ coupling will false-trigger a gate and destroy the half-bridge in nanoseconds.

## Core Syllabus: Switching-Loss Anatomy → LLC FHA Synthesis → WBG Gate-Loop Design

| Syllabus Module | Governing Physics, Equations & Operating Boundaries | `LTspice` & Python Design Deliverables |
| :--- | :--- | :--- |
| **Hard-Switching Loss & Double-Pulse Testing (DPT)** | V-I overlap, voltage-nonlinear $C_{\text{oss}}(v_{ds})$ energy integral $E_{\text{oss}} = \int_0^{V_{\text{dc}}} v\,C_{\text{oss}}(v)\,dv$ (dissipated internally at hard turn-ON, stored losslessy at fast turn-OFF!), $Q_{rr}$ spikes; industry-standard **Double-Pulse Testbench** extracting $E_{\text{on}}, E_{\text{off}}$ | `LTspice` `650 V` SiC/GaN clamped-inductive Double-Pulse Test quantifying turn-on microjoules vs. gate resistance & parasitic loop inductance |
| **Series/Parallel Tanks & LLC First Harmonic Approx. (FHA)** | Why Series Resonant (SRC) fails light-load regulation and Parallel Resonant (PRC) suffers high circulating current; **LLC FHA AC load referral $R_{ac} = \frac{8}{\pi^2} n^2 R_{\text{load}}$** & gain transfer magnitude $M(f_n, Q, L_n) = \left| \frac{L_n f_n^2}{(L_n + 1)f_n^2 - 1 + j(f_n^2 - 1) f_n Q L_n} \right|$ ($L_n = L_m / L_r$) | Automated Python LLC gain-family plotter sizing $n, L_r, C_r, L_m$ for unity-gain resonant efficiency ($f_n = 1$) at nominal input and boost margin at brownout |
| **Inductive ZVS Region vs. Capacitive Shoot-Through Region** | Dual resonances $f_{r1} = \frac{1}{2\pi\sqrt{L_r C_r}}$ (load-independent $M=1$ pivot) and $f_{r2} = \frac{1}{2\pi\sqrt{(L_r + L_m)C_r}}$; **frequencies right of the peak-gain ridge ($\partial M/\partial f_n < 0$) present inductive tank impedance ($\rightarrow$ ZVS!)**; left of the ridge turns capacitive; dead-time charge rule $I_{\text{mag,pk}} t_{\text{dead}} \ge 2 C_{\text{oss,eq}} V_{\text{dc}}$ | Verifying worst-case overload inductive phase margin and bounding $L_{m,\max}$ so ZVS holds from zero load to $100\%$ load |
| **SiC / GaN High-$dv/dt$ Miller Immunity & Kelvin Loops** | Miller displacement current $i_g = C_{gd} \frac{dv_{ds}}{dt}$ pulling gate above GaN's low `1.4 V` threshold; **4-pin Kelvin Source packages** decoupling power $di/dt$ from common-source inductance $L_{cs}$; eGaN reverse-conduction dead-time voltage drop (`2.5–4.5 V`) | Comparing 3-pin TO-247 (`5 nH` shared source ringing) against 4-pin Kelvin TO-247-4 / flux-canceling PCB return planes in `LTspice` |

## Three Hardware-Destroying Traps in LLC & Wide-Bandgap Power Stages

!!! warning "Three Failure Modes That Vaporize High-Frequency Half-Bridges Instantly"
    1. **Sliding left of the LLC peak-gain ridge into the Capacitive Region during brownout or overload**: As a PFM controller lowers switching frequency $f_s$ below $f_{r1}$ to boost voltage during input sag or startup overload, crossing the peak of $M(f_n, Q)$ flips tank input impedance from inductive to **capacitive (tank current leads bridge voltage!)**. Two disasters strike simultaneously: primary current reverses *before* switching, causing brutal hard turn-on into a conducting opposite body diode, AND control-loop gain $\partial V_{\text{out}}/\partial f_s$ **inverts sign into positive runaway feedback**, destroying both FETs within microseconds! Firmware/hardware must enforce a hard minimum frequency clamp $f_{s,\min}$ safely right of the peak-gain ridge.
    2. **Setting `200 ns` silicon-style dead-time on an eGaN half-bridge wastes massive efficiency**: While enhancement-mode GaN HEMTs have zero $Q_{rr}$, during dead-time freewheeling they conduct backward through their 2DEG channel with an **effective reverse voltage drop of `2.5 V to 4.5 V`** (roughly $4\times$ worse than a silicon body diode!). Running `200 ns` dead-times at `600 kHz` burns several percent of total efficiency purely in dead-time conduction heat; GaN dead-times must be tuned tightly (`15–40 ns`) right at ZVS transition completion.
    3. **Missing a dedicated Kelvin-source gate return or over-ringing GaN's fragile `+6 V` gate ceiling**: Unlike forgiving $\pm 20\text{ V}$ silicon MOSFET gates, standard p-GaN gates specify an absolute maximum rating of **`+6.0 V to +7.0 V`** (driven nominally at `+5.0 V`) with a `1.4 V` turn-on threshold! Just `8 nH` of un-damped gate trace inductance rings `+5 V` edges past `+8 V` gate rupture, while un-clamped $50\text{ V/ns}$ Miller $C_{gd}$ injection false-triggers the low-side switch. Always route a dedicated Kelvin-source return directly under the gate trace with split turn-on/turn-off resistors ($R_{g,\text{on}} \approx 5\text{–}10\ \Omega,\; R_{g,\text{off}} \approx 0.5\text{–}1\ \Omega$ or Miller clamp).

Run this self-contained `NumPy` design script executing **end-to-end First Harmonic Approximation (FHA) tank sizing and ZVS boundary signoff for a `400 V -> 48 V / 1.0 kW` data-center half-bridge LLC converter** across a `340 V–420 V` DC input bus:

```python
import numpy as np

# === 400 V -> 48 V / 1.0 kW Data-Center Half-Bridge LLC Resonant Tank Sizing & ZVS Boundary Signoff ===
Vin_nom, Vin_min, Vin_max = 400.0, 340.0, 420.0
Vout, Pout = 48.0, 1000.0
fr1 = 250e3                      # Series resonant pivot f_r1 = 250 kHz (operates at M = 1.0 peak efficiency at 400 V!)
n_turns = (0.5 * Vin_nom) / Vout # Half-bridge primary swing Vin/2 -> transformer turns ratio Np:Ns = 4.167:1

R_load = Vout**2 / Pout
# 1. FHA AC equivalent resistance referred across transformer & full-wave rectifier: R_ac = (8 / pi^2) * n^2 * R_load
R_ac_full = (8.0 / np.pi**2) * (n_turns**2) * R_load

# 2. Choose inductance ratio Ln = Lm / Lr = 5.0 and full-load quality factor Q_full = 0.42
Ln, Q_full = 5.0, 0.42
Z0_tank = Q_full * R_ac_full
Lr = Z0_tank / (2.0 * np.pi * fr1)
Cr = 1.0 / (2.0 * np.pi * fr1 * Z0_tank)
Lm = Ln * Lr

# 3. Verify dead-time ZVS charge balance: peak magnetizing current I_mag_pk must discharge both switches' Coss within t_dead!
t_dead = 90e-9
C_oss_eq = 220e-12  # Charge-equivalent Coss of 650 V WBG switch (220 pF)
I_mag_pk = (n_turns * Vout) / (4.0 * Lm * fr1)
q_avail = I_mag_pk * t_dead
q_req = 2.0 * C_oss_eq * Vin_max

# 4. Sweep normalized frequency fn = fs / fr1 across [0.55, 1.60] to verify safe inductive-region peak gain > brownout need
fn = np.linspace(0.55, 1.60, 2000)
num = Ln * (fn**2)
den = ((Ln + 1.0) * (fn**2) - 1.0) + 1j * ((fn**2) - 1.0) * fn * Q_full * Ln
M_full = np.abs(num / den)

Z_par = (1j * fn * Ln * (1.0 / Q_full)) / (1j * fn * Ln + (1.0 / Q_full))
Z_in_norm = 1j * fn + 1.0 / (1j * fn) + Z_par
phase_deg = np.rad2deg(np.angle(Z_in_norm))  # > 0 deg strictly required for inductive ZVS!

M_req_brownout = Vin_nom / Vin_min           # Required gain at 340 V input sag (1.176)
safe_inductive = phase_deg > 3.0             # Enforce >= +3 deg inductive phase margin right of capacitive boundary
M_max_safe = np.max(M_full[safe_inductive])
f_min_clamp = fn[safe_inductive][np.argmax(M_full[safe_inductive])] * fr1

print(f"[LLC Tank] Turns n={n_turns:.2f}:1 | Lr={Lr*1e6:.2f} uH, Cr={Cr*1e9:.2f} nF, Lm={Lm*1e6:.1f} uH (fr2={fr1/np.sqrt(1+Ln)/1e3:.1f} kHz)")
print(f"[Inductive Gain Check] 340V brownout M_req={M_req_brownout:.3f} | Safe ZVS peak M_max={M_max_safe:.3f} @ f_min={f_min_clamp/1e3:.1f} kHz ({'PASS' if M_max_safe > M_req_brownout else 'FAIL'})")
print(f"[Dead-Time ZVS Signoff] I_mag_pk={I_mag_pk:.2f} A | 90 ns charge {q_avail*1e9:.1f} nC vs. 2*Coss*Vmax={q_req*1e9:.1f} nC ({'ZVS ACHIEVED' if q_avail > q_req else 'ZVS LOST'})")
```

## Three-Stage Self-Study & `LTspice` WBG Simulation Roadmap

1. **Weeks 1–3 (Switching-Loss Physics & WBG Double-Pulse Testbench)**: Study Chapter 4 of Erickson's 3rd Edition alongside Chapters 1–3 of Alex Lidow's *GaN Transistors for Efficient Power Conversion*. Import a manufacturer `650 V` SiC MOSFET or eGaN SPICE model into `LTspice` and build a clamped-inductive **Double-Pulse Test (DPT)** with `5 nH` of common-source inductance $L_{cs}$—comparing turn-on energy $E_{\text{on}}$ and Miller bounce on the inactive switch with and without a dedicated Kelvin-source gate return.
2. **Weeks 4–6 (Full Half-Bridge LLC Design & ZVS/Capacitive-Mode Verification)**: Study Erickson Chapters 20–22. Simulate the `400 V -> 48 V` half-bridge LLC tank sized above in `LTspice` with synchronous secondary rectifiers: verify zero-voltage `SW`-node transitions prior to gate turn-on at $f_s = f_{r1}$, $f_s > f_{r1}$ (light load), and $f_{\min} < f_s < f_{r1}$ (340 V brownout), then deliberately force $f_s$ below the peak-gain ridge in simulation to witness capacitive-mode current reversal firsthand.
3. **Weeks 7–8 (Planar Integrated Magnetics & Digital PFM Control)**: Explore how high-density chargers integrate $L_r$ directly into the controlled leakage inductance of a PCB planar transformer (checking interleaved-winding proximity losses in [`FEMM`](mit-6685-electric-machines.md)) and pair with **[ECEN 5817 Digital Power Control](digital-power-control.md)** for PFM + light-load burst-mode state machines.

## Curated Textbooks, Whitepapers & WBG Design Portals

- **Primary Textbook**: Robert W. Erickson & Dragan Maksimović, *Fundamentals of Power Electronics* (3rd Edition, Springer, 2020 — Chapters 4, 20, 21 & 22) and [CU Boulder CoPEC Portal](https://ecee.colorado.edu/~ecen5797/).
- **Industry-Standard LLC Design Guides**:
    - Infineon Application Note `AN-2012-09` (Sam Abdel-Rahman, *"Resonant LLC Converter: Operation and Design"*): [Infineon AC-DC & LLC Technical Notes](https://www.infineon.com/cms/en/product/power/ac-dc-power-conversion/)
    - Texas Instruments Power Supply Design Seminar (PSDS) — LLC Half-Bridge Design Papers: [TI Power Supply Design Seminar Archive](https://www.ti.com/design-resources/design-tools-simulation/power-supply-design-seminar.html)
- **Wide-Bandgap (GaN & SiC) Engineering References**:
    - Alex Lidow et al., *GaN Transistors for Efficient Power Conversion* (3rd Edition, Wiley) and [EPC GaN Design Support & `LTspice` Models](https://epc-co.com/epc/design-support)
    - Wolfspeed SiC MOSFET Double-Pulse & Gate-Drive Guides: [Wolfspeed Silicon Carbide Design Support](https://www.wolfspeed.com/tools-and-support/power/)
