# Grid-Connected Inverters & Renewable Energy Conversion: SOGI-PLL, PR Control & LCL Active Damping

> - **Core Textbook & Curriculum**: Aalborg University (Remus Teodorescu, Marco Liserre, & Pedro Rodríguez, *Grid Converters for Photovoltaic and Wind Power Systems*)
> - **Prerequisites**: Switch-Mode Bridge Modulation & Loop Shaping ([CU Boulder ECEN 5797](cuboulder-ecen5797.md)), Clarke/Park ($abc \to \alpha\beta \to dq$) Transforms & SVPWM ([PMSM/BLDC FOC](../robotics-perception/foc-motor-control.md)), Nyquist Frequency-Domain Stability ([MIT 6.302](../control-systems/douglas-mit-6302.md))
> - **Lab & Simulation Stack**: Python (`NumPy` / `SciPy` distorted-grid DSOGI-PLL, Proportional-Resonant current control & LCL active-damping simulator), `LTspice` switched LCL grid-tied inverter testbench
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 80–105 hours (Teodorescu core chapters + Python harmonic/fault-ride-through PLL benchmark + `LTspice` capacitor-current actively damped LCL inverter achieving `< 2%` grid current THD)

## Course Positioning: Synchronizing Solar and Battery Inverters to Distorted, Fault-Prone Weak Grids

Anyone who has studied Chapter 15's **[Brushless Motor FOC](../robotics-perception/foc-motor-control.md)** immediately recognizes a remarkable hardware symmetry: **a 3-phase solar, wind, or battery-storage grid-tied Voltage-Source Inverter (VSI) shares virtually the exact same power stage as a 3-phase PMSM motor drive**—a DC-link capacitor bank, six switching SiC MOSFETs or IGBTs, phase inductors, and synchronized current sensors. Instead of spinning a permanent-magnet rotor, however, the inverter pushes AC power into the `50 Hz / 60 Hz` utility **Point of Common Coupling (PCC)**:

- **No Mechanical Shaft Encoder Exists on the Utility Grid**: A **Grid-Following (GFL)** inverter must extract the exact fundamental positive-sequence grid phase $\hat{\theta}_g$ in milliseconds from polluted utility waveforms riddled with 5th/7th/11th rectifier harmonics and sudden asymmetric **single-phase fault voltage sags (Low-Voltage Ride-Through, LVRT)** using a **software Phase-Locked Loop (PLL)**—decoupling active current $i_d$ (regulating DC-bus voltage and solar **Maximum Power Point Tracking, MPPT**) from reactive voltage-support current $i_q$.
- **LCL Resonance & Weak-Grid Impedance Instability**: Meeting strict `IEEE 1547` harmonic injection limits ($\text{THD} < 5\%$) without massive inductors requires a third-order **LCL output filter**, which introduces a sharp, undamped $LC$ resonance peak. Suppressing that peak without burning tens of watts in passive resistors requires **capacitor-current active damping**, while connecting down long rural cables (**Weak Grids** with high grid inductance $L_g$) risks high-bandwidth PLL negative-resistance oscillations unless verified via **Jian Sun's impedance-ratio Nyquist criterion**.

Authored by **Remus Teodorescu, Marco Liserre, and Pedro Rodríguez** from Denmark's Aalborg University, ***Grid Converters for Photovoltaic and Wind Power Systems*** unifies distorted-grid synchronization, stationary-frame Proportional-Resonant (PR) control, LCL active damping, and fault ride-through into the standard engineering playbook for solar, wind, storage PCS, and bidirectional EV Vehicle-to-Grid (V2G) converters.

## Core Syllabus: Fault-Tolerant PLLs → Dual-Frame Current Loops → LCL Active Damping → Weak Grids

| Inverter Subsystem | Topologies, Transfer Functions & Control Laws | Engineering Challenge & Grid-Code Target |
| :--- | :--- | :--- |
| **Harmonic- & Unbalance-Immune Grid PLLs** | Balanced **Synchronous-Reference-Frame PLL (SRF-PLL: $v_q \to 0$)**; **Second-Order Generalized Integrator Quadrature Signal Generator (SOGI-QSG)** bandpass $v' = \frac{k\omega_0 s}{s^2 + k\omega_0 s + \omega_0^2} v$ & $90^\circ$-lagged $qv' = \frac{k\omega_0^2}{s^2 + k\omega_0 s + \omega_0^2} v$; **Dual-SOGI / DDSRF-PLL** canceling negative-sequence $2\omega_0$ double-frequency ripple | Maintaining $< 0.3^\circ$ steady-state phase jitter and $< 30\text{ ms}$ lock settling across $10\%$ 5th/7th harmonics + $50\%$ single-phase ground-fault sags |
| **PV MPPT & Squared-Voltage DC-Link Control** | Perturb-and-Observe (P&O) vs. Incremental Conductance MPPT; outer loop regulating $V_{\text{dc}}^2$ (linearizing capacitor energy $\frac{1}{2}C_{\text{dc}} V_{\text{dc}}^2$ against power steps!) to command $i_d^*$; single-phase $2\omega_0$ ripple-power decoupling | Fast cloud-transient tracking without DC-link overvoltage trips |
| **$dq$ PI vs. Stationary $\alpha\beta$ Proportional-Resonant (PR) Control** | Rotating $dq$ decoupled PI vs. **Stationary-Frame Proportional-Resonant (PR) Controller** $G_{\text{PR}}(s) = K_p + \frac{2 K_r \omega_c s}{s^2 + 2\omega_c s + \omega_0^2}$ (delivering high gain right at $\pm\omega_0$ to track both positive- and negative-sequence currents with zero steady-state error!) + $5\omega_0, 7\omega_0$ Harmonic Compensators (HC) | Achieving $< 2.0\%$ grid current THD even when background utility voltage already carries $5\%$ 5th-harmonic flat-topping |
| **LCL Filter Active Damping & Weak-Grid Stability** | LCL resonance $\omega_{\text{res}} = \sqrt{\frac{L_1 + L_2}{L_1 L_2 C_f}}$; lossless **filter-capacitor current proportional feedback $k_c i_c$** (synthesizing a zero-wattage **virtual damping resistor** across $C_f$!); **Impedance-Based Nyquist Criterion $Z_{\text{grid}}(s) / Z_{\text{inv}}(s)$** & Grid-Forming Virtual Synchronous Generators (VSG) | Eliminating hot passive damping resistors and preventing sub-synchronous / kHz trips on low-Short-Circuit-Ratio ($\text{SCR} \approx 2$) weak grids |

## Three Field-Critical Grid-Inverter Commissioning Traps

!!! warning "Three Real-World Bugs That Trip Breakers the Instant an Inverter Closes Onto the Grid"
    1. **Running an un-filtered SRF-PLL on distorted or unbalanced utility voltage**: Under an asymmetric single-phase sag (negative sequence $-\omega_0$) or 5th/7th rectifier harmonics ($-5\omega_0, +7\omega_0$), a forward $+\omega_0$ Park transform maps negative sequence into a massive **$100/120\text{ Hz}$ ($2\omega_0$) oscillation** and 5th/7th harmonics into **$300/360\text{ Hz}$ ($6\omega_0$) ripple** directly inside $v_q$! If SRF-PLL bandwidth is tuned fast (`80–120 Hz`), those ripples contaminate $\hat{\theta}_g$, causing inverse Park modulation to inject severe even/odd harmonic currents back into the grid. Always pre-filter via **DSOGI positive-sequence extraction** or decoupled **DDSRF** cells.
    2. **Digital $1.5 T_s$ transport delay flipping LCL capacitor-current active damping into a *negative* virtual resistor above $f_s / 6$**: In continuous time, feeding back capacitor current $k_c i_c$ emulates a positive parallel damping resistor across $C_f$. Inside a discrete DSP loop ([ECEN 5817](digital-power-control.md)), however, the $1.5 T_s$ sampling + PWM hold lag $e^{-j\omega(1.5 T_s)}$ crosses $-90^\circ$ at **$f_{\text{crit}} = f_s / 6$**, turning the synthesized virtual resistance *negative* above $f_s / 6$! Place LCL resonance safely inside the positive-damping window (or minimize delay toward $0.5 T_s$) so active damping never destabilizes open-loop poles.
    3. **Closing onto a live `230 V / 400 V` grid without synchronized PCC voltage feedforward**: Unlike a passive RL load starting at zero volts, the utility grid is a stiff external voltage source. Enabling PWM switching without pre-loading clean fundamental PCC voltage feedforward $v_g$ across the modulator causes huge inrush back-feed currents through $L_1 + L_2$ before the current integrator winds up, tripping hardware overcurrent faults instantly!

Run this self-contained 75-line `NumPy` benchmark comparing **a classical Synchronous-Reference-Frame PLL (SRF-PLL)** head-to-head against **Aalborg's Dual Second-Order Generalized Integrator Positive-Sequence PLL (DSOGI-PLL)** under a brutal grid fault combining **$12\%$ 5th harmonic + $8\%$ 7th harmonic + an abrupt $45\%$ single-phase ground-fault voltage sag on Phase A**:

```python
import numpy as np

# === Head-to-Head Benchmark: Standard SRF-PLL vs. Harmonic/Unbalance-Immune DSOGI-PLL at 20 kHz ISR ===
f0 = 50.0
w0 = 2.0 * np.pi * f0
dt = 50e-6                # 20 kHz DSP interrupt step (50 us)
N_steps = int(0.16 / dt)  # 160 ms total (8 utility cycles)

# Normalized 35 Hz natural-frequency PLL PI gains (damping zeta = 0.707)
wn_pll = 2.0 * np.pi * 35.0
Kp_pll, Ki_pll = 2.0 * 0.707 * wn_pll, wn_pll**2

th_srf, int_srf = 0.0, w0
k_sogi = np.sqrt(2.0)
xa1 = xa2 = xb1 = xb2 = 0.0  # Dual SOGI states: x1 = bandpass v', x2 = 90-deg quadrature q*v'
th_dsogi, int_dsogi = 0.0, w0

err_srf, err_dsogi = [], []

for k in range(N_steps):
    t = k * dt
    th_true = (w0 * t) % (2.0 * np.pi)

    # Severely polluted grid: 12% (-5th) & 8% (+7th) harmonics + sudden 45% single-phase sag on Phase A at t = 40 ms!
    sag_a = 0.55 if t >= 0.04 else 1.0
    va = sag_a * np.cos(w0 * t)             + 0.12 * np.cos(5 * w0 * t)             + 0.08 * np.cos(7 * w0 * t)
    vb = 1.0   * np.cos(w0 * t - 2*np.pi/3) + 0.12 * np.cos(5 * w0 * t + 2*np.pi/3) + 0.08 * np.cos(7 * w0 * t - 2*np.pi/3)
    vc = 1.0   * np.cos(w0 * t + 2*np.pi/3) + 0.12 * np.cos(5 * w0 * t - 2*np.pi/3) + 0.08 * np.cos(7 * w0 * t + 2*np.pi/3)

    # Amplitude-invariant Clarke transform abc -> (v_alpha, v_beta)
    v_al = (2.0 / 3.0) * (va - 0.5 * vb - 0.5 * vc)
    v_be = (2.0 / 3.0) * ((np.sqrt(3.0) / 2.0) * (vb - vc))

    # --- [Path A] Unfiltered Standard SRF-PLL ---
    vq_srf = -v_al * np.sin(th_srf) + v_be * np.cos(th_srf)
    int_srf += Ki_pll * vq_srf * dt
    th_srf = (th_srf + (int_srf + Kp_pll * vq_srf) * dt) % (2.0 * np.pi)

    # --- [Path B] DSOGI-PLL: Dual SOGI Quadrature Generators + Positive-Sequence Calculator (PNSC) ---
    d_xa1 = k_sogi * w0 * (v_al - xa1) - w0 * xa2
    d_xa2 = w0 * xa1
    xa1 += d_xa1 * dt
    xa2 += d_xa2 * dt

    d_xb1 = k_sogi * w0 * (v_be - xb1) - w0 * xb2
    d_xb2 = w0 * xb1
    xb1 += d_xb1 * dt
    xb2 += d_xb2 * dt

    # Instantaneous Positive-Sequence extraction cancels BOTH negative-sequence unbalance and 5th/7th harmonics!
    v_al_pos = 0.5 * (xa1 - xb2)
    v_be_pos = 0.5 * (xa2 + xb1)
    amp_pos = max(np.hypot(v_al_pos, v_be_pos), 0.2)
    vq_dsogi = (-v_al_pos * np.sin(th_dsogi) + v_be_pos * np.cos(th_dsogi)) / amp_pos
    int_dsogi += Ki_pll * vq_dsogi * dt
    th_dsogi = (th_dsogi + (int_dsogi + Kp_pll * vq_dsogi) * dt) % (2.0 * np.pi)

    if t >= 0.11:  # Measure steady-state phase ripple over final 50 Hz cycle (110..160 ms)
        err_srf.append(np.rad2deg((th_srf - th_true + np.pi) % (2*np.pi) - np.pi))
        err_dsogi.append(np.rad2deg((th_dsogi - th_true + np.pi) % (2*np.pi) - np.pi))

print(f"[Polluted + Single-Phase Sag Grid] Standard SRF-PLL peak-to-peak phase wobble = {np.ptp(err_srf):.2f} deg (SEVERE THD!)")
print(f"[Polluted + Single-Phase Sag Grid] DSOGI-PLL        peak-to-peak phase wobble = {np.ptp(err_dsogi):.3f} deg (ROCK-SOLID!)")
```

## Three-Stage Self-Study & Simulation Roadmap

1. **Weeks 1–3 (Single- & Three-Phase Fault-Tolerant PLL Family)**: Study Chapters 4 and 8 of Teodorescu, Liserre & Rodríguez's *Grid Converters for Photovoltaic and Wind Power Systems*. Test single-phase **SOGI-PLL**, **DDSRF-PLL**, and **DSOGI-PLL** in Python under `+2 Hz` frequency steps, $35^\circ$ phase jumps, and asymmetric line-to-ground voltage sags.
2. **Weeks 4–6 (Stationary-Frame PR + Harmonic Compensation & LCL Active Damping)**: Study Chapters 9–10 alongside Liserre's step-by-step LCL filter design paper. Build a `10 kW` (`700 V DC` $\rightarrow$ `400 V / 50 Hz`, `20 kHz` SVPWM) LCL grid-tied inverter in **`LTspice`**: observe violent undamped kHz LCL ringing first, then close an inner **filter-capacitor current proportional loop $k_c i_c$** paired with a stationary-frame `PR + 5th/7th HC` regulator to achieve `< 1.8%` grid current THD with zero passive resistor heat.
3. **Weeks 7–8 (Weak-Grid Impedance Stability & Grid-Forming Virtual Inertia)**: Read Prof. Jian Sun's 2011 *IEEE TPEL* paper on impedance-based Nyquist stability ($Z_{\text{grid}}(s) / Z_{\text{inv}}(s)$) to see how high grid inductance $L_g$ interacts with fast GFL PLLs, then contrast against modern **Grid-Forming (GFM) Virtual Synchronous Generator (VSG)** droop control—bridging directly into **[Bulk Power System Analysis & Optimal Power Flow](power-systems-pandapower.md)**.

## Curated Textbooks, Milestone Papers & Reference Designs

- **Canonical Textbook**: Remus Teodorescu, Marco Liserre, & Pedro Rodríguez, *Grid Converters for Photovoltaic and Wind Power Systems* (Wiley-IEEE Press, 2011).
- **Three Essential Industry Milestone Papers**:
    - Marco Liserre, Frede Blaabjerg, & Steffan Hansen, *"Design and Control of an LCL-Filter-Based Three-Phase Active Rectifier"*, *IEEE Transactions on Industry Applications*, 2005.
    - Jian Sun, *"Impedance-Based Stability Criterion for Grid-Connected Inverters"*, *IEEE Transactions on Power Electronics*, 2011.
    - Dan Pan, Xinbo Ruan et al., *"Capacitor-Current-Feedback Active Damping With Reduced Computation Delay for Improving Robustness of LCL-Type Grid-Connected Inverter"*, *IEEE TPEL*, 2014.
- **Open Firmware & Schematic Reference Designs**:
    - Texas Instruments C2000 Grid-Tied Solar & Vienna/T-Type Inverter Reference Designs (`TIDM-1007` / `TIDA-01606`): [TI Solar & Grid Inverter Reference Portal](https://www.ti.com/solution/solar-string-inverter)
