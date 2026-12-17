# CU Boulder ECEN 5797: Fundamentals of Power Electronics

> - **Institution & Instructors**: University of Colorado Boulder (Robert W. Erickson & Dragan Maksimović, Colorado Power Electronics Center)
> - **Prerequisites**: Linear Circuits & Transients (MIT 6.002), Op-Amps & Semiconductor Switches (MIT 6.101), Classical Loop-Shaping Control (MIT 6.302), Magnetics basics
> - **Lab & Simulation Stack**: `LTspice` (free industrial SPICE simulator by Analog Devices), Python (`python-control` / `SciPy` for small-signal loop compensation)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 85–110 hours (Erickson video lectures + Chapters 1–14 of textbook + 6 closed-loop `LTspice` converter & magnetics design projects)

## Course Positioning: From `0.8 V / 50 A` CPU Voltage Regulators to `800 V` EV Traction Inverters

Every modern electronic system—from multiphase sub-volt GPU/CPU buck regulators and pocket GaN USB-C chargers to solar microinverters and `800 V` SiC electric-vehicle drivetrains—lives or dies by high-efficiency **Switch-Mode Power Converters**. Dropping `12 V` to `1.0 V` at `30 A` with a linear regulator would incinerate `330 W` as waste heat; a synchronous Buck converter shuttling energy through reactive inductors and capacitors via high-frequency MOSFET switching routinely achieves `93%–98%` efficiency.

Taught by **Robert W. Erickson** and **Dragan Maksimović** at CU Boulder's renowned Colorado Power Electronics Center (CoPEC), **ECEN 5797**—paired with their landmark textbook *Fundamentals of Power Electronics*—is universally recognized as the premier curriculum in switch-mode power conversion. Rather than memorizing disconnected waveform formulas for dozens of topologies, you derive everything systematically from three physical laws—**Inductor Volt-Second Balance**, **Capacitor Charge Balance**, and the **Small-Ripple Approximation**—before advancing to **averaged-switch small-signal linearization**, **high-frequency gapped transformer magnetics**, and **closed-loop voltage-mode and peak-current-mode compensation** simulated end-to-end in **`LTspice`**.

## Core Syllabus & Converter Engineering Progression

| Design Pillar | Core Principles & Analytical Machinery | `LTspice` Simulation Deliverable |
| :--- | :--- | :--- |
| **Steady-State Topologies & Losses** | Volt-second & charge balance, Buck / Boost / Buck-Boost / Ćuk / SEPIC, Continuous vs. Discontinuous Conduction Mode (CCM / DCM) | Non-ideal Boost efficiency & voltage collapse curve incorporating `R_L`, `R_ds(on)`, & diode drops |
| **Isolated Converters & Magnetics** | Forward, **Flyback**, & bridge topologies; magnetizing reset, air-gap energy storage, `K_g` core sizing & proximity/skin losses | Gapped Flyback converter with realistic transformer leakage inductance & RCD clamp snubber |
| **AC Small-Signal Averaged Modeling** | State-Space Averaging, **Averaged Switch Network models**, control-to-output `G_vd(s)`, Boost/Flyback **Right-Half-Plane Zero (RHPZ)** | Millisecond `.ac` Bode sweeps using averaged switch subcircuits cross-checked against switched transient steps |
| **Closed-Loop & Current-Mode Control** | Op-amp Type-II / Type-III compensation, **Peak Current-Mode Control**, `D > 0.5` subharmonic instability & **Slope Compensation** | Closed-loop synchronous converter achieving `> 52°` phase margin under `10% <-> 100%` load transients |

## Safety Redlines & Four Classic Power Converter Failure Modes

!!! danger "High-Voltage Safety Redline & Four Classic Converter Blow-Up Bugs"
    **Safety First**: Never probe or build off-line mains-rectified power stages (`120 V / 240 V AC` -> `170 V–400 V DC` bulk capacitors store lethal energy!) on a home bench without isolation transformers, high-voltage differential probes, and professional lab supervision. Every topology, magnetics model, and control loop in ECEN 5797 can be verified with full physical fidelity in **`LTspice`**—and any optional hardware prototyping should stay strictly on current-limited **`<= 12 V / 2 A` bench supplies**!

    1. **Pushing loop crossover frequency past a Boost or Flyback Right-Half-Plane Zero (RHPZ)**: When a CCM Boost converter suddenly increases duty cycle `D` to raise `V_out`, the diode conducts for a *shorter* fraction `(1 - D)` of the cycle—causing average output current to dip *downward* initially before inductor current ramps up! The resulting RHPZ (`ω_rhpz = (1 - D)^2 * R / L`) boosts gain by `+20 dB/dec` while *subtracting* `90°` of phase. Keep closed-loop crossover strictly below `f_rhpz / 3` or the loop will violently oscillate!
    2. **Forgetting transformer air gaps or leakage-inductance clamps in a Flyback**: A Flyback "transformer" is actually a coupled two-winding energy-storage inductor. Without a low-permeability **air gap**, DC magnetizing bias saturates ferrite cores almost instantly (`L -> 0`, exploding switch current); meanwhile, uncoupled **leakage inductance** spikes drain voltage hundreds of volts at turn-off unless tamed by a properly sized **RCD or active clamp snubber**.
    3. **Omitting artificial Slope Compensation in Peak Current-Mode Control when `D > 0.5`**: Peak current-mode inner loops tame the inductor pole beautifully, yet for steady-state duty cycles above `50%`, small current perturbations grow geometrically cycle-to-cycle into period-doubling **subharmonic oscillation** unless stabilized by an artificial compensation ramp exceeding half the inductor down-slope.
    4. **Synchronous MOSFET shoot-through & bootstrap starvation**: Driving a floating high-side NMOS requires a bootstrap capacitor referenced to the slewing `SW` node plus clean **dead-time** between high-side and low-side gate pulses—zero dead-time shorts `V_in` straight to ground through both FETs!

Before dropping op-amp RC networks into an `LTspice` schematic, use a 20-line Python script to synthesize exact **Type-III compensator** values placing crossover at `f_s / 10` while lifting phase across the resonant LC double pole:

```python
import numpy as np

# Automated Type-III voltage-mode compensator sizing for a 12V -> 3.3V, 500 kHz synchronous Buck stage
Vin, Vm, fs = 12.0, 1.8, 500e3
L, C, r_esr = 4.7e-6, 47e-6, 10e-3

f_lc = 1.0 / (2 * np.pi * np.sqrt(L * C))      # LC resonant double pole (~10.7 kHz)
f_esr = 1.0 / (2 * np.pi * C * r_esr)          # Capacitor ESR zero (~338.6 kHz)
fc, R1 = 50e3, 31.25e3                         # Target crossover fc = 50 kHz, upper divider R1 = 31.25 kOhm

fz = 0.8 * f_lc
fp1, fp2 = f_esr, 0.5 * fs
R2 = (fc / f_lc) ** 2 * (Vm / Vin) * (fp1 / (fp1 - fc)) * R1 * (fz / fc)
C1, C2 = 1.0 / (2 * np.pi * fz * R2), 1.0 / (2 * np.pi * fp2 * R2)
C3 = 1.0 / (2 * np.pi * fz * R1)
R3 = 1.0 / (2 * np.pi * fp1 * C3)
print(f"f_LC={f_lc/1e3:.1f} kHz | Type-III RC network: R2={R2/1e3:.1f} kOhm, R3={R3:.0f} Ohm, C1={C1*1e9:.2f} nF, C2={C2*1e12:.0f} pF, C3={C3*1e9:.2f} nF")
```

## Recommended Self-Study & `LTspice` Project Roadmap

1. **Weeks 1–3 (Steady-State Equilibrium, Losses & DCM)**: Study Chapters 1–5 alongside Erickson's Coursera video lectures. Simulate non-ideal Buck and Boost stages in **`LTspice`**, sweeping duty cycle `D` from `0.1` to `0.98` to verify how inductor resistance `R_L` caps maximum practical Boost gain and pulls efficiency down at extreme duty ratios.
2. **Weeks 4–6 (Averaged Switch Modeling & Closed-Loop Voltage-Mode Design)**: Master Chapters 7–9. Download CoPEC's averaged-switch `LTspice` library from CU Boulder's course page to run instant `.ac` Bode plots of `G_vd(s)`, synthesize a Type-III compensator, and validate transient recovery under `0.5 A <-> 5 A` pulsed load steps on the full switching MOSFET schematic.
3. **Weeks 7–9 (Peak Current-Mode Control & Flyback Magnetics)**: Study Chapter 6 and Chapters 11–14. Design a gapped Flyback transformer with realistic coupling (`K = 0.975`), size an RCD clamp snubber, and stabilize its peak current-mode loop across wide input voltage (`D` crossing `0.5`) with slope compensation in `LTspice`.

## Curated Textbooks & Open Courseware Links

- **CU Boulder Official Companion Portal (Slides, `LTspice` Averaged Switch Libraries & Homework)**: [CU Boulder ECEN 5797 — Fundamentals of Power Electronics](https://ecee.colorado.edu/~ecen5797/)
- **Full Video Course Series (Robert W. Erickson & Dragan Maksimović)**: [CU Boulder Power Electronics Specialization on Coursera (Free Audit Available)](https://www.coursera.org/specializations/power-electronics)
- **Definitive Textbook**: Robert W. Erickson & Dragan Maksimović, *Fundamentals of Power Electronics* (3rd Edition, Springer, 2020)—the 3rd edition adds superb modern chapters on digital power control loops (sampling/PWM delay & limit-cycle quantization) and wide-bandgap (SiC / GaN) switching dynamics.
- **Free SPICE Simulation Environment**: [Analog Devices `LTspice` Simulator Official Download](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html)
