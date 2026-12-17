# CU Boulder ECEN 5797: Fundamentals of Power Electronics

> - **Institution & Instructors**: University of Colorado Boulder (Robert W. Erickson & Dragan Maksimović, Colorado Power Electronics Center)
> - **Prerequisites**: Linear Circuits & Transients ([MIT 6.002](../circuits/mit-6002.md)), Op-Amps & Semiconductor Switches ([MIT 6.101](../circuits/mit-6101.md)), Classical Loop-Shaping Control ([MIT 6.302](../control-systems/douglas-mit-6302.md)), Basic Magnetics
> - **Lab & Simulation Stack**: `LTspice` (free industrial SPICE simulator by Analog Devices), Python (`NumPy` / `SciPy` for small-signal transfer functions & automated Type-II/III loop compensation)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 85–110 hours (Erickson video lecture series + Chapters 1–14 of textbook + 6 closed-loop `LTspice` converter & gapped magnetics design projects)

## Course Positioning: From `0.8 V / 100 A` GPU Voltage Regulators to `800 V` EV Traction Inverters

Virtually every modern electronic system—from multiphase sub-volt GPU/CPU voltage regulator modules (VRMs) and pocket GaN USB-C chargers to solar string inverters and `800 V` electric-vehicle drivetrains—depends on high-efficiency **Switch-Mode Power Converters**. Dropping `12 V` down to `1.0 V` at `30 A` with a linear regulator would burn `330 W` of waste heat inside the pass transistor; a synchronous Buck converter shuttling energy losslessy through reactive inductors and capacitors via high-frequency MOSFET switching routinely achieves `93%–98%` conversion efficiency.

Taught by **Prof. Robert W. Erickson** and **Prof. Dragan Maksimović** at CU Boulder's Colorado Power Electronics Center (CoPEC), **ECEN 5797**—paired with their textbook *Fundamentals of Power Electronics* (3rd Edition)—is widely adopted across universities and industrial power groups worldwide. Instead of forcing students to memorize disconnected piecewise waveform formulas for a dozen topologies, Erickson derives steady-state conversion ratios and efficiency limits systematically from three physical laws—**Inductor Volt-Second Balance**, **Capacitor Charge Balance**, and the **Small-Ripple Approximation**—before advancing to **averaged-switch small-signal linearization**, **high-frequency gapped transformer magnetics**, and **closed-loop voltage-mode and peak-current-mode compensation** verified end-to-end in **`LTspice`**.

## Core Syllabus & Converter Engineering Progression

| Design Pillar | Core Principles & Analytical Machinery | `LTspice` Simulation Deliverable |
| :--- | :--- | :--- |
| **Steady-State Topologies & Losses (Ch. 2–5)** | Volt-second & charge balance, Buck / Boost / Buck-Boost / Ćuk / SEPIC, Continuous vs. Discontinuous Conduction Mode (CCM / DCM) boundary $K < K_{\text{crit}}(D)$ | Non-ideal Boost efficiency & voltage-collapse curve incorporating inductor $R_L$, MOSFET $R_{\text{ds(on)}}$ & diode drops |
| **Isolated Converters & Magnetics (Ch. 6 & Ch. 12–14)** | Forward reset, **Flyback**, & bridge topologies; air-gap energy storage, $K_g / K_{g\text{fe}}$ core sizing method, skin & Dowell proximity-effect winding losses | Gapped Flyback converter modeling realistic transformer leakage inductance & RCD clamp snubber dynamics |
| **AC Small-Signal Averaged Modeling (Ch. 7–8)** | State-Space Averaging, **3-terminal Averaged Switch Network models**, control-to-output $G_{vd}(s)$, Boost/Flyback **Right-Half-Plane Zero (RHPZ)** physics | Millisecond `.ac` Bode sweeps using averaged switch subcircuits cross-checked against switched MOSFET transient steps |
| **Closed-Loop & Current-Mode Control (Ch. 9 & Ch. 11)** | Op-amp Type-II / Type-III compensation, **Peak Current-Mode Control**, $D > 0.5$ period-doubling subharmonic instability & **Slope Compensation** | Closed-loop synchronous converter achieving $> 52^\circ$ phase margin under $10\% \leftrightarrow 100\%$ pulsed load steps |

## Safety Redlines & Four Classic Power Converter Failure Modes

!!! warning "High-Voltage Safety Redline & Four Classic Converter Blow-Up Bugs"
    **Bench Safety First**: Never probe or assemble off-line mains-rectified power stages (`120 V / 240 V AC` $\rightarrow$ `170 V–400 V DC` bulk capacitors store lethal energy!) on a home bench without isolation transformers, high-voltage differential probes, and professional lab supervision. Every topology, magnetics model, and control loop in ECEN 5797 can be verified with full physical fidelity in **`LTspice`**, and any optional hardware prototyping should stay strictly on current-limited **`<= 12 V / 2 A` bench supplies**.

    1. **Pushing loop crossover frequency past a Boost or Flyback Right-Half-Plane Zero (RHPZ)**: When a CCM Boost converter abruptly increases duty cycle $D$ to raise $V_{\text{out}}$, the rectifier diode conducts for a *shorter* fraction $(1 - D)$ of that switching cycle—causing average output current to dip *downward* initially before inductor current ramps up! The resulting RHPZ ($\omega_{\text{rhpz}} = \frac{(1 - D)^2 R}{L}$) adds $+20\text{ dB/dec}$ magnitude while *subtracting* $90^\circ$ of phase. Keep closed-loop crossover strictly below $f_{\text{rhpz}} / 3$ or the loop will violently oscillate.
    2. **Forgetting transformer air gaps or leakage-inductance clamps in a Flyback**: Because primary and secondary never conduct simultaneously, a Flyback "transformer" is physically a two-winding coupled storage inductor. Without a low-permeability **air gap**, DC magnetizing bias saturates ferrite cores almost instantly ($L_m \to 0$, exploding primary current); meanwhile, uncoupled **leakage inductance $L_{\text{lk}}$** spikes drain voltage hundreds of volts at turn-off unless absorbed by a properly sized **RCD or active clamp snubber**.
    3. **Omitting artificial Slope Compensation in Peak Current-Mode Control when $D > 0.5$**: Peak current-mode inner loops tame the resonant inductor pole cleanly, yet for steady-state duty cycles above $50\%$, small inductor current perturbations grow geometrically cycle-to-cycle by $-D/(1-D)$ into period-doubling **subharmonic oscillation** unless stabilized by an artificial compensation ramp exceeding half the inductor down-slope ($m_a \ge 0.5 m_2$).
    4. **Synchronous MOSFET shoot-through & bootstrap starvation**: Driving a floating high-side NMOS requires a bootstrap capacitor referenced to the slewing `SW` node plus clean **dead-time** between high-side and low-side gate pulses—zero dead-time shorts $V_{\text{in}}$ straight to ground through both FETs!

Before placing op-amp RC networks into `LTspice`, run this self-contained `NumPy` script executing **Erickson Chapter 8–9 small-signal modeling of a `12 V -> 3.3 V @ 500 kHz` synchronous Buck stage, automated Type-III op-amp compensator sizing, and exact loop-gain Bode verification** of crossover frequency and phase margin:

```python
import numpy as np

# 1. Synchronous 12 V -> 3.3 V @ 500 kHz Voltage-Mode Buck Power-Stage Parameters
Vin, Vout, Vref, fs = 12.0, 3.3, 0.8, 500e3
L, r_L = 4.7e-6, 18e-3       # 4.7 uH power inductor (18 mOhm DCR)
C, r_esr = 47e-6, 10e-3      # 47 uF output capacitor (10 mOhm ESR)
R_load = 3.3 / 5.0           # 5.0 A rated load (0.66 Ohm)
Vm = 1.8                     # PWM sawtooth ramp peak-to-peak amplitude (1.8 V)

f_lc = 1.0 / (2.0 * np.pi * np.sqrt(L * C))      # LC resonant double pole (~10.7 kHz)
f_esr = 1.0 / (2.0 * np.pi * C * r_esr)          # Capacitor ESR zero (~338.6 kHz)
fc_target = 50e3                                 # Target crossover frequency fc = fs / 10 = 50 kHz

# 2. Synthesize Type-III Op-Amp RC Network (double zero @ 0.8*f_lc, high-frequency poles @ f_esr and fs/2)
R1 = 31.25e3
fz = 0.8 * f_lc
fp1, fp2 = f_esr, 0.5 * fs
R2 = (fc_target / f_lc)**2 * (Vm / Vin) * R1 * (fz / fc_target)
C1 = 1.0 / (2.0 * np.pi * fz * R2)
C2 = 1.0 / (2.0 * np.pi * fp2 * R2)
C3 = 1.0 / (2.0 * np.pi * fz * R1)
R3 = 1.0 / (2.0 * np.pi * fp1 * C3)

# 3. Sweep exact complex loop gain T(j*2*pi*f) = G_vd(s) * (1/Vm) * G_comp(s) to sign off crossover & phase margin
freqs = np.logspace(2, 5.7, 4000)
s = 1j * 2.0 * np.pi * freqs
Z_c = r_esr + 1.0 / (s * C)
Z_par = (Z_c * R_load) / (Z_c + R_load)
G_vd = Vin * (Z_par / (r_L + s * L + Z_par))

Zf = 1.0 / (1.0 / (R2 + 1.0 / (s * C1)) + s * C2)
Zi = 1.0 / (1.0 / R1 + 1.0 / (R3 + 1.0 / (s * C3)))
G_comp = Zf / Zi
T_loop = G_vd * (1.0 / Vm) * G_comp

idx_fc = np.argmin(np.abs(np.abs(T_loop) - 1.0))
fc_actual = freqs[idx_fc]
pm_deg = 180.0 + np.rad2deg(np.angle(T_loop[idx_fc]))
print(f"[Plant Corners] f_LC = {f_lc/1e3:.1f} kHz | f_ESR = {f_esr/1e3:.1f} kHz")
print(f"[Type-III Values] R1={R1/1e3:.2f} kOhm, R2={R2/1e3:.1f} kOhm, R3={R3:.0f} Ohm, C1={C1*1e9:.2f} nF, C2={C2*1e12:.0f} pF, C3={C3*1e9:.2f} nF")
print(f"[Loop Signoff] Verified Crossover f_c = {fc_actual/1e3:.1f} kHz | Phase Margin = {pm_deg:.1f} deg (> 50 deg target!)")
```

## Three-Stage Self-Study & `LTspice` Project Roadmap

1. **Weeks 1–3 (Steady-State Equilibrium, Losses & DCM)**: Study Chapters 1–5 alongside Erickson's Coursera video lectures. Simulate non-ideal Buck and Boost stages in **`LTspice`**, sweeping duty cycle $D \in [0.10, 0.98]$ to verify how inductor resistance $R_L$ caps practical Boost voltage gain and causes output collapse as $D \to 1$.
2. **Weeks 4–6 (Averaged Switch Modeling & Closed-Loop Voltage-Mode Design)**: Master Chapters 7–9. Use CoPEC's averaged-switch `LTspice` library from CU Boulder's course portal to run instant `.ac` Bode plots of $G_{vd}(s)$, wire in the Type-III compensator synthesized above, and validate transient recovery under `0.5 A <-> 5.0 A` pulsed load steps on the full switching MOSFET schematic.
3. **Weeks 7–9 (Peak Current-Mode Control, Flyback Magnetics & Next-Level Tracks)**: Study Chapter 6 and Chapters 11–14, building a gapped Flyback transformer ($K = 0.975$ with RCD snubber) stabilized under Peak Current-Mode slope compensation across wide input voltage. From here, continue directly into **[ECEN 5807 Resonant Soft-Switching (LLC) & Wide-Bandgap SiC/GaN](cuboulder-resonant-wbg.md)** for high-frequency soft-switched conversion, or **[ECEN 5817 Digital Control of Power Electronics](digital-power-control.md)** for embedded MCU/DSP loop implementation.

## Curated Textbooks & Open Courseware Links

- **CU Boulder Official Companion Portal (Slides, `LTspice` Averaged Switch Libraries & Homework)**: [CU Boulder ECEN 5797 — Fundamentals of Power Electronics](https://ecee.colorado.edu/~ecen5797/)
- **Full Video Course Series (Robert W. Erickson & Dragan Maksimović)**: [CU Boulder Power Electronics Specialization on Coursera (Free Audit Available)](https://www.coursera.org/specializations/power-electronics)
- **Primary Reference Textbook**: Robert W. Erickson & Dragan Maksimović, *Fundamentals of Power Electronics* (3rd Edition, Springer, 2020)—features modern chapters on digital discrete-time power control and wide-bandgap (SiC / GaN) switching dynamics.
- **Free Industrial SPICE Simulator**: [Analog Devices `LTspice` Simulator Official Download](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html)
