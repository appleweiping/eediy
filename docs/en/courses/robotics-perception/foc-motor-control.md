# Field-Oriented Control (FOC) of PMSM & BLDC Motors: Theory to Bench Firmware

> - **Core Lecture Series & Open Stacks**: Texas Instruments Dave Wilson (*Teaching Old Motors New Tricks*) + MIT Actuator Engineering (Benjamin Katz quadruped QDD thesis) + Open-Source `SimpleFOC` & `ODrive` / `VESC`
> - **Prerequisites**: Three-Phase AC Circuits & RL Transients ([MIT 6.002](../circuits/mit-6002.md)), Classical PI Loop Shaping ([MIT 6.302](../control-systems/douglas-mit-6302.md)), Half-Bridge PWM Power Stages & Dead-Time ([CU Boulder ECEN 5797](../power-energy/cuboulder-ecen5797.md))
> - **Lab & Simulation Stack**: Python (`NumPy` discrete-time inverter + PMSM + sensorless flux observer simulation), `LTspice`, **`SimpleFOC`** + `12 V` gimbal/drone brushless motor + SPI magnetic encoder (`AS5047P`) + `STM32G4` / `ESP32-S3` 3-phase gate-drive board
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 65–85 hours (Dave Wilson lecture series + from-scratch Python Clarke/Park/SVPWM/observer testbench + low-voltage closed-loop torque & impedance hardware bring-up)

## Course Positioning: The Final Centimeter Between High-Level Robot Torque $\tau_{\text{cmd}}$ and Stator Copper

Inside a physics engine like `MuJoCo` or `Drake`, writing `ctrl = tau_desired` applies an ideal, ripple-free torque to a robot joint instantaneously. On a real workbench, however, a 3-phase **Permanent-Magnet Synchronous Motor (PMSM)** or **Brushless DC (BLDC)** actuator presents three coupled stator terminals ($A, B, C$) driven by six switching MOSFETs. Driving those phases with naive six-step trapezoidal commutation abruptly snaps stator current every $60^\circ$ electrical—producing audible acoustic whine and $15\%$ cogging/commutation torque ripple that ruins compliant robot arms, quadruped legs (such as MIT Mini Cheetah's quasi-direct-drive actuators), and camera gimbals.

**Field-Oriented Control (FOC, or Vector Control)** solves this by asking why brushed DC motors were so effortless to control in the first place: mechanical commutator bars physically lock the armature current sheet **$90^\circ$ electrical orthogonal** to the rotor permanent-magnet flux at every angle, yielding linear torque $T_e = K_t I_a$. In a brushless motor, FOC synthesizes an **electronic, frictionless commutator in microcontroller firmware** at $20\text{–}40\text{ kHz}$:

Pairing Texas Instruments motor-control architect **Dave Wilson's *Teaching Old Motors New Tricks* video series** with the open-source **`SimpleFOC`** library (and production C/C++ firmware from **`ODrive`** and **`VESC`**) gives self-learners both deep electromagnetic intuition and clean, readable embedded code.

## The Five-Step Real-Time FOC Interrupt Pipeline

Inside every PWM switching period (e.g., $f_{\text{PWM}} = 20\text{ kHz}$, giving the MCU interrupt service routine just **$50\ \mu\text{s}$** total budget!), an industrial FOC loop executes five deterministic transformations:

| ISR Stage | Governing Equations & Physical Role | Embedded Hardware & Firmware Realities |
| :--- | :--- | :--- |
| **1. Phase Current Sampling & Clarke Transform ($abc \to \alpha\beta$)** | Kirchhoff's neutral constraint $i_a + i_b + i_c = 0$; amplitude-invariant Clarke projection onto stationary orthogonal $(\alpha, \beta)$ stator axes:<br>$i_\alpha = i_a,\quad i_\beta = \frac{1}{\sqrt{3}}(i_a + 2i_b)$ | Center-aligned timer triggers dual simultaneous ADCs precisely at the midpoint of the low-side MOSFET conduction window |
| **2. Rotor-Synchronized Park Transform ($\alpha\beta \to dq$)** | Multiply mechanical encoder angle by pole pairs $\theta_e = p \cdot \theta_m$ and rotate into the spinning rotor flux frame $(d, q)$:<br>$i_d = i_\alpha \cos\theta_e + i_\beta \sin\theta_e,\quad i_q = -i_\alpha \sin\theta_e + i_\beta \cos\theta_e$ | **Direct-axis current $i_d$** aligns parallel to rotor magnets (flux weakening); **quadrature current $i_q$** sits $90^\circ$ orthogonal, producing pure torque $T_e = \frac{3}{2} p \psi_f i_q$! |
| **3. Decoupled $d/q$ Current PI Regulators** | Command $i_d^* = 0$ (Maximum Torque Per Ampere on surface PMSMs) and $i_q^* = \tau_{\text{cmd}} / K_t$; pole-zero cancellation tuning $K_p = \omega_{\text{bw}} L_s,\; K_i = \omega_{\text{bw}} R_s$ plus cross-coupling back-EMF decoupling | Reduces high-frequency 3-phase AC sinusoidal tracking to **two DC steady-state PI loops** operating on constant setpoints! |
| **4. Inverse Park & Space-Vector PWM (SVPWM)** | Rotate $(v_d^*, v_q^*)$ back to $(v_\alpha^*, v_\beta^*)$ and inject zero-sequence min-max neutral offset $v_{\text{offset}} = -\frac{1}{2}(\max(v_{abc}) + \min(v_{abc}))$ ("saddle wave") | Boosts linear undistorted line-to-line voltage range by **$15.47\%$ ($\frac{2}{\sqrt{3}} \approx 1.1547\times$)** over pure sinusoidal PWM, utilizing the full $V_{\text{dc}}$ bus! |
| **5. Sensorless Rotor Angle Estimation (Optional)** | When encoders are impractical (drones, pumps, fans), estimate back-EMF or rotor flux via a **Sliding-Mode Observer (SMO)** or **Ortega Nonlinear Flux-Linkage Observer** + PLL | Back-EMF vanishes at zero speed; requires open-loop $I/f$ startup or high-frequency inductance-saliency voltage injection (HFI) |

## Three Hardware-Killing FOC Bring-Up Pitfalls

!!! warning "Three Real-World Firmware & Power-Stage Traps That Smoke MOSFETs"
    1. **Sampling a low-side current shunt when its PWM duty cycle approaches $100\%$**: Most compact 3-phase inverters place sense resistors between each **low-side NMOS source and ground**—current flows through that shunt *only* while the low-side FET is turned ON (and after $0.8\text{–}1.5\ \mu\text{s}$ of switching ringing settles). When phase $A$ reaches $95\%$ duty cycle at high speed, its low-side ON window shrinks below $1\ \mu\text{s}$, returning pure switching garbage to the ADC! Production firmware dynamically selects the **two phases with the lowest instantaneous duty cycles** (widest low-side ON windows, e.g., $i_b, i_c$) and reconstructs the third via $i_a = -(i_b + i_c)$.
    2. **Inverted encoder direction or confusing total poles ($2p$) with pole pairs ($p$)**: Park's transform requires electrical angle $\theta_e = p \cdot \theta_m - \theta_{\text{offset}}$ aligned with phase $A$'s magnetic axis. Entering $14$ instead of $p = 7$ on a 14-magnet outrunner—or mounting the magnetic encoder with reversed CW/CCW sign—turns negative feedback into positive regenerative runaway the millisecond closed-loop current control enables! Always perform initial zero-angle alignment and loop tests on a current-limited **`12 V / 1.5 A` bench power supply**.
    3. **Regenerative braking DC-bus overvoltage on benchtop power supplies**: Commanding rapid deceleration or active damping turns a spinning PMSM into a 3-phase generator pumping kinetic energy *backward* onto the DC bus. Unlike a lithium battery, a standard unidirectional benchtop DC power supply cannot sink reverse current—causing $V_{\text{dc}}$ bulk capacitors to surge from `24 V` past `65 V` in milliseconds and destroying gate drivers and MCUs! Add an active **brake-resistor chopper circuit** or heavy TVS clamp across the DC bus whenever testing high-inertia loads off a bench supply.

Run this self-contained 75-line `NumPy` simulation implementing a complete **$20\text{ kHz}$ discrete-time PMSM FOC drive—including Clarke/Park transforms, pole-zero-canceled $dq$ PI loops, SVPWM min-max saddle modulation, and an Ortega nonlinear sensorless flux-linkage observer** recovering automatically from a $25^\circ$ initial rotor angle error:

```python
import numpy as np

# 1. Surface-mount PMSM parameters (24V bus, 14-pole / 7-pole-pair actuator motor)
Rs, Ls = 0.35, 1.8e-4           # Phase resistance 0.35 Ohm, phase inductance 180 uH
psi_f = 0.0065                  # Permanent-magnet flux linkage 6.5 mWb
poles = 7                       # Pole pairs p = 7
J_rotor, B_fric = 1.2e-5, 1e-4  # Rotor inertia & viscous damping
Vdc = 24.0

# 2. Pole-zero cancellation current-loop PI tuning for 1.2 kHz closed-loop bandwidth
w_bw = 2.0 * np.pi * 1200.0
Kp_i, Ki_i = w_bw * Ls, w_bw * Rs

dt = 50e-6  # 20 kHz PWM switching & integration step (50 us)
ia = ib = ic = 0.0
theta_e, omega_m = 0.0, 0.0
int_d = int_q = 0.0

# Initialize Ortega nonlinear flux observer with a deliberate +25 deg electrical angle error
th_err0 = np.deg2rad(25.0)
eta_hat = psi_f * np.array([np.cos(th_err0), np.sin(th_err0)])
gamma_obs = 8000.0

iq_ref = 4.0                      # Desired quadrature torque current i_q* = 4.0 A, flux i_d* = 0 A
v_max_svpwm = Vdc / np.sqrt(3.0)  # Linear SVPWM phase-voltage circle (+15.47% over Vdc/2 SPWM!)

for _ in range(1200):  # Simulate 60 ms closed-loop spin-up
    # --- [A] Clarke Transform: (ia, ib) -> (i_alpha, i_beta) ---
    i_alpha = ia
    i_beta = (ia + 2.0 * ib) / np.sqrt(3.0)

    # --- [B] Extract estimated electrical angle theta_hat from flux-linkage observer ---
    flux_rotor = eta_hat - Ls * np.array([i_alpha, i_beta])
    theta_hat = np.arctan2(flux_rotor[1], flux_rotor[0])

    # --- [C] Park Transform: (i_alpha, i_beta) -> (id, iq) ---
    c, s = np.cos(theta_hat), np.sin(theta_hat)
    id_meas =  i_alpha * c + i_beta * s
    iq_meas = -i_alpha * s + i_beta * c

    # --- [D] Decoupled d/q Current PI Regulators + Circular Voltage Clamping ---
    err_d, err_q = 0.0 - id_meas, iq_ref - iq_meas
    int_d += Ki_i * err_d * dt
    int_q += Ki_i * err_q * dt
    vd, vq = Kp_i * err_d + int_d, Kp_i * err_q + int_q
    v_mag = np.hypot(vd, vq)
    if v_mag > v_max_svpwm:
        vd, vq = vd * (v_max_svpwm / v_mag), vq * (v_max_svpwm / v_mag)

    # --- [E] Inverse Park & Min-Max Zero-Sequence SVPWM Modulation ---
    v_alpha = vd * c - vq * s
    v_beta  = vd * s + vq * c
    va_ref = v_alpha
    vb_ref = -0.5 * v_alpha + (np.sqrt(3.0) / 2.0) * v_beta
    vc_ref = -0.5 * v_alpha - (np.sqrt(3.0) / 2.0) * v_beta
    v_offset = -0.5 * (max(va_ref, vb_ref, vc_ref) + min(va_ref, vb_ref, vc_ref))
    duty_abc = np.clip((np.array([va_ref, vb_ref, vc_ref]) + v_offset) / Vdc + 0.5, 0.0, 1.0)

    # --- [F] Update Ortega Nonlinear Sensorless Flux Observer ---
    flux_sq_err = psi_f**2 - float(flux_rotor @ flux_rotor)
    eta_dot = np.array([v_alpha, v_beta]) - Rs * np.array([i_alpha, i_beta]) + 0.5 * gamma_obs * flux_rotor * flux_sq_err
    eta_hat += eta_dot * dt

    # --- [G] Continuous-Physics 3-Phase Star-Connected PMSM Plant Step ---
    v_leg = duty_abc * Vdc
    v_phase = v_leg - np.mean(v_leg)
    omega_e = poles * omega_m
    bemf = omega_e * psi_f * np.array([
        -np.sin(theta_e),
        -np.sin(theta_e - 2.0 * np.pi / 3.0),
        -np.sin(theta_e + 2.0 * np.pi / 3.0),
    ])
    di_dt = (v_phase - Rs * np.array([ia, ib, ic]) - bemf) / Ls
    ia, ib, ic = np.array([ia, ib, ic]) + di_dt * dt

    iq_true = -(ia * np.sin(theta_e)) + ((ia + 2.0 * ib) / np.sqrt(3.0)) * np.cos(theta_e)
    Te = 1.5 * poles * psi_f * iq_true
    omega_m += ((Te - B_fric * omega_m) / J_rotor) * dt
    theta_e = (theta_e + poles * omega_m * dt + np.pi) % (2.0 * np.pi) - np.pi

ang_err_deg = np.rad2deg((theta_hat - theta_e + np.pi) % (2.0 * np.pi) - np.pi)
print(f"Speed @ 60 ms: {omega_m * 60 / (2*np.pi):.0f} RPM | True i_q: {iq_true:.2f} A (target 4.00 A) | Sensorless angle error: {ang_err_deg:.2f} deg")
```

## Three-Stage Bench Prototyping Roadmap

1. **Weeks 1–2 (Electromagnetic Intuition & Python SVPWM Lab)**: Watch all four parts of Dave Wilson's *Teaching Old Motors New Tricks* series. Modify the Python simulator above to compare pure sinusoidal PWM (`v_offset = 0`) against min-max SVPWM, plotting `duty_abc` to observe the characteristic double-humped saddle waveform and confirm the $15.47\%$ linear voltage headroom gain.
2. **Weeks 3–4 (Sub-USD 50 `SimpleFOC` Sensored Bench Bring-Up)**: Pair a current-limited `12 V` bench supply with an `STM32G431` ESC evaluation board (such as ST's compact `B-G431B-ESC1` or a `SimpleFOCShield`), a small gimbal outrunner motor, and an SPI magnetic encoder (`AS5047P`—prefer low-latency SPI over slow I2C `AS5600` sensors for high-bandwidth current/velocity loops!). Step sequentially through open-loop velocity spin, automatic electrical zero calibration, **pure $i_q$ torque mode (program a virtual spring-damper $\tau = -K\Delta\theta - B\omega$ and feel haptic detents with your fingers!)**, and cascaded position control.
3. **Weeks 5–6 (Register-Level Timer-ADC Synchronization & Interior PMSMs)**: Inspect the C/C++ interrupt handlers inside **`ODrive`** or **`VESC`** firmware to see how `STM32` `TIM1` center-aligned complementary outputs with hardware dead-time trigger injected dual-ADC conversions with zero CPU jitter. For deeper magnetic circuit design, reluctance torque in Interior PMSMs ($L_d \neq L_q$), and finite-element saturation analysis, cross directly into Chapter 17's **[MIT 6.685 Electric Machines & `FEMM` Magnetics](../power-energy/mit-6685-electric-machines.md)**.

## Curated Lectures, Theses & Open-Source Motor Firmware

- **Dave Wilson's Classic FOC Lecture Series**: [Texas Instruments Training — Teaching Old Motors New Tricks (Parts 1–4)](https://www.ti.com/video/series/teaching-old-motors-new-tricks.html)
- **Interactive Open-Source FOC Documentation & Library**: [SimpleFOC Official Theory & Hardware Guide (`docs.simplefoc.com`)](https://docs.simplefoc.com/) and [simplefoc/Arduino-FOC GitHub](https://github.com/simplefoc/Arduino-FOC)
- **Production Open-Source Robot Actuator & ESC Codebases**:
    - MIT Mini Cheetah Quasi-Direct-Drive Actuator Firmware (Benjamin Katz): [bgkatz/3phase_integrated](https://github.com/bgkatz/3phase_integrated)
    - High-Performance Dual-Axis Brushless Servo Controller: [odriverobotics/ODrive (v3 Open Firmware)](https://github.com/odriverobotics/ODrive)
    - Sensorless Ortega Flux-Observer ESC Firmware (Benjamin Vedder): [vedderb/bldc (VESC Firmware)](https://github.com/vedderb/bldc)
