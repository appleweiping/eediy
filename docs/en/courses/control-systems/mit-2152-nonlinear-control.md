# MIT 2.152 & Slotine: Applied Nonlinear Control, Lyapunov & Sliding-Mode Control

> - **Institution & Instructor**: MIT (Jean-Jacques E. Slotine, Director of the Nonlinear Systems Laboratory)
> - **Prerequisites**: Differential Equations ([MIT 18.03](../math-physics/mit-1803.md)), Classical Loop Shaping ([Brian Douglas & MIT 6.302](douglas-mit-6302.md)), State-Space Control ([Steve Brunton Control Bootcamp](brunton-control-bootcamp.md))
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy.integrate`, `Matplotlib`), Jupyter Notebook
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 65–85 hours (Slotine's 21 recorded MIT lectures + 8 core chapters of *Applied Nonlinear Control* + 4 phase-plane, chattering-free SMC, & adaptive manipulator projects)

## Course Positioning: Guaranteeing Global Stability Under 150% Unknown Payload Shifts & Nonlinear Drag

In earlier state-space and trajectory-optimization courses ([Steve Brunton](brunton-control-bootcamp.md) and [CMU 16-745](cmu-16745-optimal-control.md)), synthesis largely assumes a reasonably accurate nominal plant model $\dot{\mathbf{x}} = \mathbf{f}(\mathbf{x}, \mathbf{u})$. Field robotics and industrial hardware routinely violate that comfort zone: **a robotic arm abruptly grasps an unweighed $15\text{ kg}$ casting, an underwater ROV fights quadratic vortex drag $c|\dot{x}|\dot{x}$ and ocean currents, or a high-speed servo encounters Coulomb stick-slip friction and thermal inductance drift**. In this regime, superposition collapses completely (systems exhibit self-sustained **limit-cycle oscillations** independent of initial conditions), and exact physical parameters are unknown at runtime.

Authored by MIT professor **Jean-Jacques Slotine** and Weiping Li, *Applied Nonlinear Control*—paired with Slotine's 21 recorded MIT classroom lectures (corresponding to MIT graduate course **2.152**)—is one of the most practical, hardware-respecting nonlinear control curricula ever created. Avoiding dry differential-geometric abstraction for its own sake, Slotine anchors every proof in physical energy dissipation and finite actuator bandwidth across three core paradigms:

1. **Lyapunov's Direct Method, LaSalle's Invariance Principle & Barbalat's Lemma**: Proving global stability and trajectory convergence via positive-definite energy-like functions $V(\mathbf{x}) > 0$ with non-positive power dissipation $\dot{V}(\mathbf{x}) \le 0$—without ever solving closed-form nonlinear ODEs.
2. **Exact Feedback Linearization Hazards vs. Boundary-Layer Sliding Mode Control (SMC)**: Compressing $n$-th order nonlinear tracking onto a 1st-order sliding surface $s = \left(\frac{d}{dt} + \lambda\right)^{n-1}\tilde{x} = 0$, while replacing discontinuous switching with a smooth **boundary layer $\operatorname{sat}(s / \Phi)$** so high-frequency chattering never excites unmodeled structural resonances.
3. **Lyapunov-Synthesized Online Adaptive Control**: Exploiting linear-in-the-parameters manipulator physics to adapt unknown payload inertia and drag coefficients online ($\dot{\hat{\mathbf{a}}} = -\mathbf{\Gamma}\mathbf{Y}^T s$) with mathematically guaranteed tracking convergence (the celebrated **Slotine-Li adaptive robot controller**).

## Four Technical Pillars of Applied Nonlinear Control

| Module | Core Theorems & Control Laws | Hardware Problems Solved |
| :--- | :--- | :--- |
| **Phase-Plane Geometry & Limit Cycles** | Saddle/focus/center classification, **Van der Pol oscillator** $\ddot{x} - \mu(1-x^2)\dot{x} + x = 0$, Poincaré-Bendixson theorem, describing functions | Predicting amplitude and frequency of sustained oscillations caused by relay dead-zones, gear backlash, and stick-slip friction |
| **Lyapunov Direct Stability & LaSalle / Barbalat** | Autonomous $\dot{V}(\mathbf{x}) \le 0 \Rightarrow$ **LaSalle's Invariant Set Theorem**; non-autonomous bounded $\ddot{V} \Rightarrow$ **Barbalat's Lemma** | Proving global asymptotic stability of PD + gravity compensation on multi-joint arms using physical damping alone |
| **Feedback Linearization vs. Sliding Mode (SMC)** | Relative degree & **internal zero-dynamics** stability; sliding variable $s = \dot{\tilde{x}} + \lambda\tilde{x}$, nominal feedforward + boundary-layer $-K(\mathbf{x})\operatorname{sat}(s/\Phi)$ | Guaranteeing explicit worst-case tracking accuracy $|\tilde{x}| \le \Phi / \lambda$ across $\pm 50\%$ parametric uncertainty and bounded wind gusts |
| **Lyapunov Online Adaptive Control** | Linear regressor factorization $\mathbf{M}\ddot{\mathbf{q}} + \mathbf{C}\dot{\mathbf{q}} + \mathbf{g} = \mathbf{Y}(\mathbf{q},\dot{\mathbf{q}},\dot{\mathbf{q}}_r,\ddot{\mathbf{q}}_r)\mathbf{a}$, composite energy $V = \frac{1}{2}s^T M s + \frac{1}{2}\tilde{\mathbf{a}}^T\mathbf{\Gamma}^{-1}\tilde{\mathbf{a}}$ | Instantaneous payload self-calibration after grasping unknown objects or releasing aerial cargo |

## Three Nonlinear Control Pitfalls That Destroy Real Actuators

!!! warning "Three Classic Mistakes When Deploying Textbook Nonlinear Controllers on Hardware"
    1. **Implementing raw discontinuous Sliding Mode Control with $-K\operatorname{sgn}(s)$ (violent chattering!)**: On paper, discontinuous $\operatorname{sgn}(s)$ drives $s \to 0$ in finite time. On real microcontrollers with microsecond sampling delay, inverter dead-time, and shaft compliance, $\operatorname{sgn}(s)$ slams motor voltage back and forth between $+V_{\max}$ and $-V_{\max}$ at kilohertz rates—overheating MOSFETs, stripping gearboxes, and ringing high-frequency unmodeled structural modes! **Always replace $\operatorname{sgn}(s)$ with Slotine's continuous boundary-layer saturation $\operatorname{sat}(s / \Phi) = \operatorname{clip}(s / \Phi, -1, 1)$ (or $\tanh(s / \Phi)$) and choose sliding bandwidth $\lambda$ strictly below your lowest unmodeled structural resonance.**
    2. **Applying exact input-output feedback linearization to non-minimum-phase plants**: Whenever relative degree $r < n$, algebraically forcing output $y^{(r)} = v$ hides $n - r$ internal states (**zero dynamics**) from the output. If those internal zero dynamics are unstable (as in direct altitude-from-elevator aircraft control or cart-position feedback linearization on an inverted pendulum), output $y(t)$ tracks the reference smoothly for two seconds right before internal states and actuator torques explode exponentially!
    3. **Running pure integral parameter adaptation $\dot{\hat{\mathbf{a}}} = -\mathbf{\Gamma}\mathbf{Y}^T s$ under sensor noise without dead-zones or projection**: When a robot holds a static pose (lacking Persistent Excitation) in the presence of tiny sensor bias noise, raw adaptive integrators can slowly drift without bound along the nullspace of $\mathbf{Y}$ (**parameter drift**) until gains burst into instability. Always guard production adaptive laws with a **tracking error dead-zone**, **parameter box projection**, or $\sigma$-modification leakage.

## Python Benchmark: Nominal Computed-Torque vs. Boundary-Layer SMC vs. Slotine Adaptive Control Under +150% Unknown Payload Mismatch

This standalone Python simulation tests an underwater rotary arm ($J\ddot{q} + c|\dot{q}|\dot{q} + G\sin q = u + d(t)$) tracking a fast sinusoid $q_d(t) = \sin(2t)$ under severe unknown mismatch: **the nominal controller assumes inertia $J_{\text{nom}} = 1.0$, whereas the actual arm carries an uncalibrated heavy payload with $J_{\text{true}} = 2.5$ ($+150\%$ inertia error!), $7\times$ higher quadratic fluid drag, and an external $5\text{ rad/s}$ current disturbance**. Compare steady-state tracking RMSE and torque slew rate $|\dot{u}|$ (confirming chattering-free actuation!):

```python
import numpy as np

dt, T_end = 0.001, 6.0
t_vec = np.arange(0.0, T_end, dt)

# True unknown physical plant vs. severely underestimated nominal model known to controller
J_true, c_true, G_true = 2.5, 1.4, 9.5
J_nom, c_nom, G_nom = 1.0, 0.2, 4.0

qd = np.sin(2.0 * t_vec)
qd_dot = 2.0 * np.cos(2.0 * t_vec)
qd_ddot = -4.0 * np.sin(2.0 * t_vec)

def evaluate_controller(mode: str) -> tuple[float, float]:
    q, q_dot = 0.4, 0.0  # Start with +0.4 rad initial tracking error
    lam, kd_s, phi = 6.0, 10.0, 0.08
    a_hat = np.array([J_nom, c_nom, G_nom], dtype=np.float64)
    Gamma = np.diag([4.5, 3.0, 12.0])

    errs, slew_rates = [], []
    u_prev = 0.0
    for k, t in enumerate(t_vec):
        q_tilde = q - qd[k]
        qd_tilde = q_dot - qd_dot[k]
        s = qd_tilde + lam * q_tilde          # Composite 1st-order sliding variable s
        qr_dot = qd_dot[k] - lam * q_tilde    # Reference velocity qr_dot such that (q_dot - qr_dot) == s
        qr_ddot = qd_ddot[k] - lam * qd_tilde

        if mode == "Nominal_CTC":
            # 1. Naive feedback-linearization Computed Torque relying on wrong nominal parameters
            u = J_nom * (qd_ddot[k] - 12.0 * qd_tilde - 36.0 * q_tilde) + c_nom * abs(q_dot) * q_dot + G_nom * np.sin(q)
        elif mode == "Boundary_SMC":
            # 2. Chattering-free Boundary-Layer Sliding Mode Control covering worst-case uncertainty bounds
            u_eq = J_nom * qr_ddot + c_nom * abs(q_dot) * q_dot + G_nom * np.sin(q)
            k_rob = 1.6 * abs(qr_ddot) + 1.5 * (q_dot**2) + 6.5 * abs(np.sin(q)) + 2.5
            u = u_eq - kd_s * s - k_rob * float(np.clip(s / phi, -1.0, 1.0))
        else:
            # 3. Slotine-Li Lyapunov Adaptive Control with dead-zone protection: u = Y @ a_hat - K_d * s
            Y = np.array([qr_ddot, abs(q_dot) * qr_dot, np.sin(q)])
            if abs(s) > 1e-3:
                a_hat += (-Gamma @ Y * s) * dt
            u = float(Y @ a_hat) - 14.0 * s

        # Advance true nonlinear dynamics (+150% inertia mismatch + quadratic drag + oscillating current gust)
        gust = 1.2 * np.cos(5.0 * t)
        q_ddot = (u + gust - c_true * abs(q_dot) * q_dot - G_true * np.sin(q)) / J_true
        q_dot += q_ddot * dt
        q += q_dot * dt
        errs.append(q_tilde)
        if k > 0:
            slew_rates.append(abs(u - u_prev) / dt)
        u_prev = u

    idx_ss = int(2.0 / dt)
    return float(np.sqrt(np.mean(np.square(errs[idx_ss:])))), float(np.mean(slew_rates[idx_ss:]))

for title, key in [
    ("Nominal Computed-Torque (Large Mismatch Error)", "Nominal_CTC"),
    ("Boundary-Layer Chattering-Free SMC", "Boundary_SMC"),
    ("Slotine-Li Online Lyapunov Adaptive Control", "Slotine_Adaptive"),
]:
    rmse, slew = evaluate_controller(key)
    print(f"[{title:46s}] Steady RMSE: {rmse*1000:6.2f} mrad | Mean Torque Slew |du/dt|: {slew:6.1f} N*m/s")
```

## Seven-Week Self-Study Roadmap

1. **Weeks 1–2 (Phase Portraits, Limit Cycles & Lyapunov / LaSalle Stability)**: Watch Lectures 1–6 of Slotine's recorded MIT course alongside Chapters 2–4 of *Applied Nonlinear Control*. Plot 2D phase portraits (`matplotlib.pyplot.streamplot`) of the Van der Pol oscillator and relay backlash systems, and prove via LaSalle's Invariance Principle why PD + gravity compensation globally stabilizes a multi-link robot arm without any integral term.
2. **Weeks 3–5 (Zero Dynamics & Time-Varying Boundary-Layer Sliding Mode Control)**: Watch Lectures 7–13 and study Chapters 6–7, deriving Slotine's dynamic boundary-layer modulation equation ($\dot{\Phi} + \lambda\Phi = k(\mathbf{x}_d)$) that trades tracking precision smoothly against finite actuator bandwidth.
3. **Weeks 6–7 (Lyapunov Adaptive Robotics & Nonlinear Contraction Theory)**: Master Chapters 8–9 (multi-joint **Slotine-Li adaptive control**) and finish with Slotine's final video lectures on **Contraction Analysis**—proving exponential incremental convergence between neighboring trajectories via Riemannian metrics without needing to know equilibrium locations in advance. From here, step directly into [Quadrotor $SO(3)$ Geometric Flight Control & Sensorless Motor FOC](../robotics-perception/index.md).

## Curated Textbooks & Open Courseware Links

- **Prof. Jean-Jacques Slotine's Full 21-Lecture MIT Video Series**: [MIT Nonlinear Control Lectures — Jean-Jacques Slotine (YouTube Playlist)](https://www.youtube.com/playlist?list=PL6AD832BD22833D07)
- **MIT OpenCourseWare Archive**: [MIT OCW 2.152 Nonlinear Control System Design](https://ocw.mit.edu/courses/2-152-nonlinear-control-system-design-spring-2003/)
- **Essential Textbooks**:
    - **Primary Hardware-Grounded Text**: Jean-Jacques E. Slotine & Weiping Li, *Applied Nonlinear Control* (Prentice Hall, 1991)—unmatched engineering clarity on Lyapunov design, boundary-layer SMC, and physical bandwidth limits.
    - **Rigorous Theorem & Singular-Perturbation Reference**: Hassan K. Khalil, *Nonlinear Systems* (3rd Edition, Prentice Hall)—the standard mathematical companion whenever you need formal Input-to-State Stability (ISS), converse Lyapunov, or two-time-scale singular perturbation proofs.
