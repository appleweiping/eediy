# UCB EECS 16A & 16B: Designing Information Devices and Systems I & II

> - **Institution & Instructors**: UC Berkeley / Vladimir Stojanovic, Ali Niknejad, Miki Lustig, Anant Sahai, Claire Tomlin, Sayeef Salahuddin, et al.
> - **Prerequisites**: Single-Variable Calculus (MIT 18.01) and introductory Python programming (applied linear algebra and state-space differential equations are developed systematically in-course; pairs well with MIT 18.06 / 18.03)
> - **Lab & Simulation Stack**: Python (`Jupyter` / `NumPy` / `SciPy`) + `ngspice` / `LTspice` (optional ESP32/STM32 dual-encoder robot chassis & electret microphone front-end)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 120–160 hours for the full two-semester sequence (or 25–35 hours in targeted lab-harvest mode if you already completed MIT 18.06 and 6.002)

## Berkeley's Systems Curriculum: Fusing Linear Algebra, Analog Front-Ends, DSP, and Control

Traditional engineering programs lock math, circuits, signal processing, and control inside separate rooms for two years—students row-reduce matrices in freshman fall, solve resistor meshes in sophomore fall, and wait until senior design to discover how a capacitive sensor front-end, an anti-aliasing filter, an ADC, and a least-squares estimator or state-space controller actually interact.

UC Berkeley's two-semester foundational sequence **EECS 16A & 16B** breaks down those walls completely: **every new linear-algebraic theorem, differential equation, and op-amp topology is motivated by—and immediately deployed inside—a working cyber-physical information device.** Assessing its trade-offs candidly: because the two courses carry introductory linear algebra, circuits, signals, and state-space control simultaneously, pure circuit analysis topics like AC complex power or multi-transistor biasing receive less drill time than in dedicated classes, and the 40+ chapters of written Berkeley Course Notes represent substantial reading. Where 16A/B shines like almost no other open course is **hardware-algorithm co-design across analog front-ends and matrix algorithms**.

## Core Technical Pillars Across Six End-to-End System Modules

### Semester 1 (EECS 16A): Linear Algebra × Analog Sensing Readout × Inverse Problems

1. **Computational Single-Pixel Tomography & Matrix Conditioning**
   Models optical mask projection $\mathbf{y} = H\mathbf{x} + \mathbf{w}$ to motivate Gaussian elimination, column-space span, full-rank invertibility, and condition numbers—demonstrating experimentally why structured Hadamard illumination masks dramatically outperform naive single-pixel raster scans ($H = I$) under fixed photodiode readout noise.
2. **Resistive & Capacitive Touchscreen Front-Ends (Switched-Capacitor Charge Sharing)**
   Applies nodal analysis, Thevenin equivalents, **switched-capacitor charge conservation**, and virtual-ground op-amp charge integrators to convert `50 fF` finger-touch mutual-capacitance shifts into clean rail-to-rail analog voltages—direct preparation for SAR ADC charge-redistribution DACs and MEMS capacitive readout ICs.
3. **Acoustic / GPS Positioning via Gold-Code Cross-Correlation & Least Squares**
   Builds from inner products and pseudo-random Gold-code matched filtering to orthogonal projections, overdetermined least squares ($\hat{\mathbf{x}} = (A^T A)^{-1} A^T \mathbf{b}$), and Orthogonal Matching Pursuit (OMP), triangulating 3D receiver coordinates from noisy multi-beacon Time-Difference-of-Arrival (TDOA) waveforms.

### Semester 2 (EECS 16B): Differential Equations × CMOS Dynamics × SVD/PCA × State-Space Control

16B injects continuous/discrete dynamics and closed-loop feedback, culminating in **SIXTRAC**, a voice-commanded autonomous wheeled robot:

1. **CMOS Gate `RC` Switching Transients, Phasors, and Active Analog Filters**
   Derives digital interconnect `RC` propagation delay and switching energy from first-order ODEs, then advances to sinusoidal phasors, Bode magnitude/phase synthesis, and multi-stage active microphone preamplifiers and anti-aliasing filters.
2. **Data-Driven System Identification, Controllability, Linearization, and LQR Control**
   Real two-wheeled robots veer off course under open-loop PWM because of motor mismatch and wheel friction. 16B teaches you to record wheel-encoder step data, identify discrete state-space dynamics $\mathbf{x}[k+1] = A\mathbf{x}[k] + B\mathbf{u}[k]$ via least squares, test the controllability matrix rank $\operatorname{rank}([B, AB, \dots, A^{n-1}B])$, linearize nonlinear trajectories via Jacobians, and lock closed-loop tracking via pole placement and Linear Quadratic Regulators (LQR).
3. **Singular Value Decomposition (SVD), PCA, and Real-Time Voice Classification**
   Digitizes analog-filtered microphone waveforms, extracts DFT spectral frames, and projects high-dimensional feature vectors onto a 2D/3D **SVD / Principal Component Analysis (PCA)** subspace to classify spoken navigation commands cleanly.

## Common Hardware-Algorithm Co-Design Pitfalls

!!! warning "Watch Out for Switched-Capacitor Energy Loss Myths and Aggressive Pole-Placement Saturation"
    1. **Charge is conserved during capacitor charge sharing—stored electrostatic energy is NOT**: When two capacitors $C_1(V_1)$ and $C_2(V_2)$ connect across a CMOS switch, total isolated node charge $Q_{\text{tot}} = C_1 V_1 + C_2 V_2 = (C_1 + C_2)V_{\text{final}}$ is strictly conserved, while energy $\Delta E = \frac{1}{2}\frac{C_1 C_2}{C_1 + C_2}(V_1 - V_2)^2$ always dissipates as heat in the switch channel regardless of how small $R_{\text{on}}$ is! Crucially, routing that node into an op-amp virtual ground ($v_- \approx 0\text{ V}$) pumps all signal charge onto feedback capacitor $C_F$ ($\Delta V_{\text{out}} = -\frac{\Delta C_s}{C_F} V_{\text{drive}}$), rendering sensitivity immune to large stray trace capacitances $C_{\text{par}}$ to ground.
    2. **Placing discrete-time poles near $z = 0$ (deadbeat control) triggers violent PWM actuator saturation**: In 16B's robot control lab, placing closed-loop eigenvalues too aggressively produces huge feedback gains $K$ that slam motor PWM duty cycles between `0%` and `100%` on every encoder tick, invalidating linear state-space models and inducing limit-cyclefishtailing.

!!! tip "How to Complete 16A & 16B Labs Without Campus Hardware Kits"
    Computational imaging, GPS trilateration, SVD voice classification (using your laptop's built-in microphone), and the discrete-time robot state-space dynamics simulator run **100% natively in Python Jupyter notebooks** available on the course portals. Replicate the touchscreen charge-integrator and active audio filters in `ngspice` / `LTspice`, and optionally port your Python state-feedback gain matrix $K$ onto any inexpensive ESP32/STM32 two-wheel encoder chassis.

## Hands-On Python Co-Design Lab: Parasitic-Immune Charge Readout & State-Space Wheel Straightening

Run this 35-line `SciPy` script to verify two signature EECS 16A/B insights: first, why an op-amp virtual-ground charge integrator preserves `330 mV` sensitivity from a `50 fF` touchscreen capacitance shift even when swamped by `20 pF` of stray pad capacitance; second, how closed-loop state-feedback pole placement cancels a `12%` motor mismatch that otherwise sends an open-loop wheeled robot veering off track:

```python
import numpy as np
from scipy import signal

# 1. EECS 16A Capacitive Touch Readout: Passive Charge Sharing vs Op-Amp Virtual-Ground Charge Amplifier
V_dd = 3.3
C_s0, dC_touch = 1.0e-12, -50.0e-15   # 1.0 pF baseline mutual cap, -50 fF finger touch shift
C_ref, C_f, C_par = 1.0e-12, 0.5e-12, 20.0e-12  # 20 pF stray PCB trace/pad capacitance to ground

# Stray C_par crushes passive divider swing, whereas op-amp virtual ground holds C_par at 0 V!
dv_passive = V_dd * ((C_s0 + dC_touch) / (C_s0 + dC_touch + C_ref + C_par) - C_s0 / (C_s0 + C_ref + C_par))
dv_charge_amp = -(dC_touch / C_f) * V_dd
print(f"50 fF touch shift -> Passive divider delta: {dv_passive*1e3:+.2f} mV | Op-amp charge integrator delta: {dv_charge_amp*1e3:+.1f} mV")

# 2. EECS 16B SIXTRAC Wheeled Robot State-Space Control: x = [wheel_distance_mismatch, velocity_diff]^T
A = np.array([[1.0, 0.05], [0.0, 0.78]])
B = np.array([[0.002], [0.12]])
ctrb_rank = np.linalg.matrix_rank(np.hstack([B, A @ B]))
K = signal.place_poles(A, B, np.array([0.65, 0.70])).gain_matrix

x_open, x_closed = np.array([0.02, 0.0]), np.array([0.02, 0.0])
motor_asymmetry = np.array([0.0, 0.015])  # Persistent asymmetric wheel drag disturbance
for _ in range(40):
    x_open = A @ x_open + motor_asymmetry
    x_closed = A @ x_closed + B @ (-K @ x_closed) + motor_asymmetry

print(f"Controllability rank = {ctrb_rank} | Pole-placement gain K = {np.round(K, 3)}")
print(f"Lateral drift after 40 steps -> Open-loop: {x_open[0]*100:6.2f} cm | Closed-loop state feedback: {x_closed[0]*100:5.2f} cm")
```

## Verified Open Resources & Reference Repo

- **UC Berkeley EECS 16A Official Course Portal (20+ textbook-grade PDF Course Notes chapters, discussion worksheets, past exams & Jupyter lab archives)**: <https://eecs16a.org/>
- **UC Berkeley EECS 16B Official Course Portal (complete notes, exams & SIXTRAC lab notebooks)**: <https://eecs16b.org/>
- **Structured Two-Semester Study Notes, Derivations & Python/SPICE Labs Reference Repository**: <https://github.com/appleweiping/ucb-ee16ab>
- **Open Simulation Tooling**: Scientific Python (`SciPy` / `Jupyter`: <https://scipy.org/>) and `ngspice` (<https://ngspice.sourceforge.io/>).
