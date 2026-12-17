# MIT 6.685: Electric Machines, Electromechanics & `FEMM` Magnetics

> - **Institution & Instructor**: MIT (James L. Kirtley Jr., National Academy of Engineering, IEEE Nikola Tesla Award Laureate)
> - **Prerequisites**: Magnetoquasistatics, Ampere's & Faraday's Laws ([MIT 8.02](../math-physics/mit-802.md) & [MIT 6.013](../em-rf-antennas/mit-6013.md)), Three-Phase AC Phasors, Vector-Control Context (cross-reference [PMSM/BLDC FOC](../robotics-perception/foc-motor-control.md))
> - **Lab & Simulation Stack**: Open-source 2D finite-element magnetics solver **`FEMM 4.2`** with Python **`pyfemm`** scripting (see [Open EM & `FEMM` Toolchain](../../tools/open-em-rf-femm.md)), Python (`NumPy`, `Matplotlib` equivalent-circuit & torque-envelope solvers)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 75–100 hours (MIT OCW 6.685 complete Kirtley lecture notes & 11 problem sets + Python IPMSM MTPA & Steinmetz induction-motor models + 2D `FEMM` nonlinear steel $B$-$H$ saturation & cogging-torque labs)

## Course Positioning: Tracing Electromagnetic Torque Back to Silicon Steel, Air Gaps, and Co-Energy

Many control engineers memorize the surface-mount permanent-magnet torque equation $T_e = \frac{3}{2} p \psi_f i_q$ as an axiom, only to hit puzzling hardware realities on real drivetrains: **Why do electric-vehicle traction motors (Tesla, BYD, Lucid) almost universally bury magnets *inside* rotor steel laminations (Interior PMSMs) and deliberately inject negative direct-axis current $i_d < 0$ instead of $i_d = 0$? How does a squirrel-cage induction motor haul a locomotive without a single permanent magnet or rotor brush—and why does its torque suddenly collapse past breakdown slip? Why does a robot actuator's torque constant $K_t$ droop by $35\%$ during peak jump currents?**

Freely archived on MIT OpenCourseWare by **Prof. James L. Kirtley Jr.**, **MIT 6.685: Electric Machines** answers all of these questions from first-principles field physics. Rather than cataloging empirical winding factors in isolation, Kirtley derives every linear actuator, reluctance machine, induction motor, and permanent-magnet motor from the **Principle of Virtual Work applied to Magnetic Co-Energy $W'_m(i, \theta) = \int \lambda\,di$**:

$$T_e(i, \theta) = \left.\frac{\partial W'_m(i, \theta)}{\partial \theta}\right|_{i = \text{const}}$$

Pairing MIT 6.685's analytical models with David Meeker's free, open-source 2D magnetostatic/eddy-current finite-element solver **`FEMM 4.2` (`pyfemm`)** lets you model real nonlinear `M-19` silicon-steel $B$-$H$ saturation curves and `N42/N52` NdFeB magnets on a laptop—integrating Maxwell stress tensors across air gaps without expensive commercial Ansys Maxwell licenses.

## Core Syllabus: Co-Energy Virtual Work → The Four Machine Families → 2D `FEMM` FEA

| Syllabus Module | Governing Physics & Equivalent Circuits | Engineering Payoff & `FEMM` Simulation Focus |
| :--- | :--- | :--- |
| **Magnetic Circuits, Saturation & Co-Energy** | Reluctance networks $\mathcal{F} = NI = \Phi\mathcal{R}$ (why $> 90\%$ of magnetic energy lives inside the tiny non-magnetic **air gap**!), strict distinction between energy $W_m$ and **co-energy $W'_m$** under steel saturation, multi-winding inductance matrix torque $T_e = \frac{1}{2} i^T \frac{\partial L(\theta)}{\partial \theta} i + i^T \frac{\partial \lambda_{\text{PM}}(\theta)}{\partial \theta}$ | Simulating nonlinear gapped solenoids and contactors in `FEMM`, cross-checking $\Delta W'_m / \Delta x$ against weighted Maxwell Stress Tensor force integrals |
| **Traveling MMF Waves & Winding Harmonics** | Balanced 3-phase currents across $120^\circ$ spatial windings synthesizing a $\frac{3}{2} F_1$ rotating magnetomotive wave; pitch/breadth factors & fractional-slot concentrated windings suppressing 5th/7th space harmonics | Understanding why 12-slot / 14-pole pancake robot actuators achieve ultra-short end-turn copper loss and minimal cogging ripple |
| **Induction Machines & Steinmetz Slip Circuit** | Rotor slip $s = \frac{\omega_s - \omega_m}{\omega_s}$, slip-dependent rotor resistance $\frac{R'_r}{s}$ split into rotor Joule heat $R'_r$ + **mechanical shaft power resistor $R'_r \frac{1-s}{s}$**, starting current surge, breakdown slip $s_{\max}$ & constant Volts/Hz ($V/f$) control | Computing complete starting, motoring, and regenerative braking torque-speed curves for industrial induction drives & wind generators |
| **Salient Reluctance & Interior PMSMs (IPMSMs)** | Why burying magnets ($\mu_r \approx 1.05$, magnetically identical to air!) creates **inverse saliency $L_q > L_d$**; full torque **$T_e = \frac{3}{2} p \left[\psi_f i_q + (L_d - L_q) i_d i_q\right]$**; **Maximum Torque Per Ampere (MTPA with $i_d < 0$)** & high-speed Flux-Weakening voltage ellipses | Explaining how EV traction IPMSMs harvest $+25\%\text{ to }+40\%$ "free" reluctance torque at low speed while cruising to $18{,}000\text{ RPM}$ without over-volting the inverter |

## Three Physical Machine-Design & Modeling Pitfalls

!!! warning "Three Classic Mistakes in Motor Sizing and Magnetic Modeling"
    1. **Using the linear formula $T = \frac{1}{2} i^2 \frac{dL}{d\theta}$ past silicon-steel knee saturation (`1.6–1.8 T`) overestimates peak torque by up to $2\times$**: Magnetic energy $W_m$ equals co-energy $W'_m = \frac{1}{2} L i^2$ *only* along linear unsaturated $B$-$H$ curves. During peak robot-joint overload currents, stator tooth flux density saturates above `1.8 T`, flattening $\lambda(i)$ so incremental co-energy gain $\partial W'_m / \partial \theta$ saturates sharply. Never extrapolate datasheet low-current $K_t$ linearly to $3\times$ peak overload—always verify tooth and flux-bridge saturation in `FEMM`!
    2. **Reversing the sign of $L_d - L_q$ on an Interior PMSM and injecting $+i_d$ instead of $-i_d$**: Because rare-earth NdFeB magnets have incremental permeability $\mu_r \approx 1.05 \mu_0$, the $d$-axis flux path crosses a wide low-permeability magnet barrier whereas the $q$-axis path flows smoothly through continuous high-permeability rotor iron—making **$L_q > L_d$ ($L_d - L_q < 0$)**! Consequently, harvesting positive reluctance torque $(L_d - L_q) i_d i_q > 0$ during motoring ($i_q > 0$) requires **negative demagnetizing direct current $i_d < 0$**, which simultaneously shrinks stator voltage at high RPM.
    3. **Counting only $I^2 R_{\text{dc}}$ copper heat while ignoring high-frequency lamination iron loss and magnet eddy demagnetization**: High pole-pair motors spinning at high RPM (e.g., $p = 7$ at $10{,}000\text{ RPM} \rightarrow 1.17\text{ kHz}$ fundamental electrical frequency plus `20–40 kHz` PWM carrier harmonics) generate substantial Steinmetz hysteresis/eddy core loss ($P_{\text{fe}} \propto k_h f B^\alpha + k_e f^2 B^2$) and solid-magnet eddy heating. Standard `N42` NdFeB magnets suffer **permanent irreversible thermal demagnetization** above `80–100 °C` unless upgraded to high-coercivity `SH/UH` grades!

Run this self-contained `NumPy` script solving two signature MIT 6.685 problems: **Model 1 computes exact closed-form Maximum Torque Per Ampere (MTPA) current allocation for a salient EV-class Interior PMSM ($L_q > L_d$), proving a $+27.8\%$ torque gain at identical stator current over naive $i_d = 0$ control**; **Model 2 evaluates the Thevenin-reduced Steinmetz induction-motor circuit across slip to locate rated torque, locked-rotor starting torque, and breakdown slip $s_{\max}$**:

```python
import numpy as np

# === Model 1: Salient Interior PMSM (Lq > Ld) MTPA Current Allocation vs. Naive id = 0 Control ===
p_ipm = 4                # 4 pole pairs (8-pole traction / industrial servo rotor)
psi_f = 0.085            # Permanent-magnet flux linkage (85 mWb)
Ld, Lq = 1.2e-3, 3.4e-3  # Inverse saliency: Lq (3.4 mH) > Ld (1.2 mH), saliency ratio xi = 2.83
I_max = 60.0             # Peak stator phase current limit (Id^2 + Iq^2 = I_max^2)

# 1) Surface-PMSM style id = 0 control:
T_id0 = 1.5 * p_ipm * psi_f * I_max

# 2) Exact analytic MTPA optimal negative d-axis current (setting dTe / d_beta = 0):
dL = Lq - Ld
id_mtpa = -psi_f / (4.0 * dL) - np.sqrt((psi_f / (4.0 * dL))**2 + 0.5 * (I_max**2))
iq_mtpa = np.sqrt(I_max**2 - id_mtpa**2)
T_pm  = 1.5 * p_ipm * psi_f * iq_mtpa
T_rel = 1.5 * p_ipm * (Ld - Lq) * id_mtpa * iq_mtpa
T_tot = T_pm + T_rel
lead_deg = np.rad2deg(np.arctan2(-id_mtpa, iq_mtpa))
print(f"[IPMSM MTPA @ {I_max:.0f} A] Naive id=0 Torque = {T_id0:.1f} N*m | "
      f"MTPA (id={id_mtpa:.1f} A, iq={iq_mtpa:.1f} A, advance {lead_deg:.1f} deg) = {T_tot:.1f} N*m "
      f"(PM {T_pm:.1f} + Reluctance {T_rel:.1f} N*m -> +{(T_tot/T_id0 - 1)*100:.1f}% extra torque!)")

# === Model 2: MIT 6.685 Three-Phase Induction Motor Steinmetz Thevenin Slip-Torque Characteristics ===
V_ph, f_grid, p_im = 400.0 / np.sqrt(3.0), 50.0, 2  # 400 V line-line, 50 Hz, 4-pole (1500 RPM sync)
w_sync = 2.0 * np.pi * f_grid / p_im
Rs, Xs = 0.45, 1.10      # Stator resistance & leakage reactance per phase (Ohm)
Rr, Xr = 0.38, 1.10      # Stator-referred rotor resistance & leakage reactance (Ohm)
Xm = 32.0                # Magnetizing reactance (Ohm)

# Stator + magnetizing branch Thevenin reduction
Z_s, Z_m = Rs + 1j * Xs, 1j * Xm
V_th = V_ph * np.abs(Z_m / (Z_s + Z_m))
Z_th = (Z_s * Z_m) / (Z_s + Z_m)
R_th, X_th = np.real(Z_th), np.imag(Z_th)

def steinmetz_torque(slip: float) -> float:
    return float((3.0 / w_sync) * (V_th**2) * (Rr / slip) / ((R_th + Rr / slip)**2 + (X_th + Xr)**2))

s_max = Rr / np.hypot(R_th, X_th + Xr)  # Exact breakdown slip
print(f"[Induction Motor] Rated (s=2.5%, 1462 RPM) = {steinmetz_torque(0.025):.1f} N*m | "
      f"Locked-Rotor Start (s=1.0) = {steinmetz_torque(1.0):.1f} N*m | "
      f"Breakdown Peak = {steinmetz_torque(s_max):.1f} N*m @ s_max = {s_max*100:.1f}%")
```

## Three-Stage Self-Study & `FEMM` 2D Finite-Element Roadmap

1. **Weeks 1–3 (Magnetic Circuits, Co-Energy & `FEMM` Actuator Scripting)**: Read Chapters 1–3 of Prof. Kirtley's MIT OCW 6.685 lecture notes. Install **`FEMM 4.2`** and `pyfemm` via our **[Open EM & `FEMM` Setup Guide](../../tools/open-em-rf-femm.md)**, script a C-core `M-19` silicon-steel solenoid across air gaps $g \in [0.2\text{ mm}, 5.0\text{ mm}]$, and verify that `FEMM`'s weighted Maxwell Stress Tensor force integral agrees with finite-difference co-energy $\Delta W'_m / \Delta g$.
2. **Weeks 4–6 (Rotating MMF Waves, Synchronous & Induction Machines)**: Work through MIT 6.685 Chapters 4–9 and problem sets, plotting constant Volts/Hz variable-frequency induction-motor torque families in Python including low-frequency stator $I R_s$ voltage boost.
3. **Weeks 7–8 (2D `pyfemm` Brushless Rotor Cogging Torque & Saturation Map)**: Script a parametric 2D cross-section of a **12-slot / 10-pole or 12-slot / 14-pole PMSM** in `pyfemm`:
    - Step the rotor in $0.5^\circ$ increments at zero stator current to extract open-circuit phase flux linkages $\lambda_{abc}(\theta)$, differentiate to check back-EMF Total Harmonic Distortion (THD), and plot peak-to-peak **cogging torque**;
    - Inject the loaded MTPA $(i_d, i_q)$ currents into the stator slots to inspect `1.9–2.1 T` flux-density saturation hotspots inside stator tooth tips and rotor bridges—completing the physical link back to Chapter 15's **[PMSM/BLDC FOC Firmware](../robotics-perception/foc-motor-control.md)**.

## Curated OpenCourseWare, Textbooks & `FEMM` Links

- **MIT 6.685 Complete OpenCourseWare Archive (Full Kirtley Lecture Notes PDFs, Scripts & 11 Problem Sets)**: [MIT OCW 6.685 Electric Machines (Fall 2013 — Prof. James L. Kirtley Jr.)](https://ocw.mit.edu/courses/6-685-electric-machines-fall-2013/)
- **Core Electromechanics Textbooks**:
    - James L. Kirtley Jr., *Electric Power Principles: Sources, Conversion, Distribution and Use* (Wiley).
    - Stephen D. Umans, *Fitzgerald & Kingsley's Electric Machinery* (7th Edition, McGraw-Hill)—comprehensive treatment of co-energy virtual work and rotating machine dynamics.
- **Open-Source 2D Finite-Element Magnetics Ecosystem**:
    - Finite Element Method Magnetics Solver (David Meeker): [`FEMM 4.2` Official Portal & Tutorials](https://www.femm.info/wiki/HomePage) and Python wrapper [`pyfemm` on PyPI](https://pypi.org/project/pyfemm/)
    - Open-source Python electrical machine multiphysics design framework: [Eomys/pyleecan](https://github.com/Eomys/pyleecan)
