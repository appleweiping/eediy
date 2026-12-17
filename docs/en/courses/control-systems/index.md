# Control Theory, Optimal Control & MPC Overview

Across electrical, mechatronic, and aerospace engineering, **Feedback Control** turns passive hardware into resilient autonomous machines that reject disturbances and tolerate component drift. From microsecond phase-margin compensation inside on-chip LDOs, PLLs, and switch-mode DC-DC converters up to brushless motor servo drives, wind-buffeted quadrotors, propulsive rocket landings, and whole-body Model Predictive Control (MPC) on bipedal humanoids, a unified mathematical framework governs closed-loop stability and performance.

Traditional university control sequences frequently leave self-learners stranded across three engineering chasms:

1. **Hand-Sketched Root-Locus Rules vs. Real Embedded Loop Failures**: Undergraduate classical control classes spend months hand-plotting asymptotes and Routh tables on paper while barely touching **integrator windup under PWM saturation**, **phase erosion from sensor filtering and microcontroller Zero-Order Hold (ZOH) delay $e^{-sT_d}$**, or Bode's sensitivity "waterbed" integral.
2. **Unconstrained Matrix Algebra vs. Hard-Constrained Online Optimization**: Introductory graduate state-space courses stop at closed-form Algebraic Riccati Equations for unconstrained LQR—leaving engineers stuck the moment motor voltage hits $\pm 24\text{ V}$ rails, rocket thrust cannot go negative, or foot contact forces must stay strictly inside ground friction cones (**Trajectory Optimization & Convex QP-MPC**).
3. **Brute-Force Nonlinear Cancellation vs. Physics-Aligned Stabilization**: Applying naive local linearization or exact feedback linearization to underactuated mechanisms, uncertain payloads, or Coulomb stick-slip friction routinely fails under model mismatch—motivating **Lyapunov energy synthesis, chattering-free boundary-layer Sliding Mode Control (SMC), and Sum-of-Squares (SOS) Region-of-Attraction verification**.

This chapter sequences six complementary open courses along a clean progression: **classical frequency-domain Bode loop shaping & anti-windup PID → modern state-space Gramians, LQR, and Kalman LQG → computational linear dynamical systems & input deconvolution → numerical trajectory optimization (iLQR / Dircol) & real-time constrained MPC → underactuated robotics in `Drake` → nonlinear Lyapunov, sliding-mode, and adaptive control**.

---

## Comparative Guide to All Six Courses

| Course | Control Paradigm & Mathematical Engine | Software & Simulation Stack | Difficulty / Workload | Primary Hardware & Industry Payoffs |
| :--- | :--- | :--- | :--- | :--- |
| **[Brian Douglas & MIT 6.302 · Classical Feedback](douglas-mit-6302.md)** | Laplace poles/zeros, Bode/Nyquist margins, Gang of Four sensitivity $S(s)$, anti-windup PID, pure time delay $e^{-sT_d}$ & lead-lag loop shaping | Python (`python-control`, `SciPy`) loop shaping & saturation testbenches | 🌟🌟🌟<br>55–75 h | Op-amp & switch-mode power converter loops, motor current/velocity inner loops, thermal & optical servos |
| **[Steve Brunton · State-Space Control & LQR/LQG](brunton-control-bootcamp.md)** | $\dot{\mathbf{x}}=\mathbf{A}\mathbf{x}+\mathbf{B}\mathbf{u}$, Jacobian linearization, controllability/observability Gramian SVD, pole placement, **LQR Riccati**, Kalman LQE & LQG margins | Python (`python-control`, `solve_ivp`) nonlinear Cart-Pole closed-loop bench | 🌟🌟🌟<br>50–70 h | Coupled multi-state mechatronics, gimbal/self-balancing stabilization, UAV state-estimation loops |
| **[Stanford EE 263 · Linear Dynamical Systems](stanford-ee263-lds.md)** | Matrix exponential $e^{\mathbf{A}t}$ modes & Jordan blocks, Cayley-Hamilton, **SVD minimum-energy reachability**, regularized input deconvolution & periodic Floquet systems | Python (`NumPy`, `SciPy.linalg`) large-scale matrix dynamics & inversion | 🌟🌟🌟🌟<br>65–85 h | Minimum-fuel spacecraft rendezvous, ill-posed sensor fault deconvolution, multi-port RLC modal analysis |
| **[CMU 16-745 · Optimal Control, Trajectory Opt & MPC](cmu-16745-optimal-control.md)** | Pontryagin Minimum Principle, symplectic integrators, Hermite-Simpson direct collocation, **DDP / iLQR**, **hard-constrained convex QP-MPC**, & $SO(3)$ unit-quaternion attitude optimization | Python (`CVXPY`, `OSQP`, `SciPy`) / Julia official lecture notebooks | 🌟🌟🌟🌟🌟<br>80–105 h | Legged quadruped/humanoid contact MPC, propulsive landing guidance, autonomous vehicle path tracking |
| **[MIT 6.832 · Underactuated Robotics (`Drake`)](mit-6832-underactuated.md)** | Manipulator Lagrangian mechanics, energy-shaping swing-up, **Sum-of-Squares (SOS) Lyapunov funnels**, hybrid contact complementarity & Time-Varying LQR (TVLQR) | MIT `Drake` (`pydrake` + `Meshcat` 3D visualizer) interactive online textbook | 🌟🌟🌟🌟🌟<br>95–130 h | Agile underactuated machines (Acrobot, bipeds, aggressive UAV flight), formal safety certificates |
| **[MIT 2.152 · Nonlinear, Lyapunov & Sliding-Mode](mit-2152-nonlinear-control.md)** | Phase-plane limit cycles (Van der Pol), **Lyapunov direct stability & LaSalle invariance**, feedback-linearization hazards, **boundary-layer Sliding Mode Control (SMC)** & adaptive laws | Python (`SciPy.integrate`, `NumPy`) large payload-mismatch & friction tracking | 🌟🌟🌟🌟<br>65–85 h | Industrial manipulators under unknown payload shifts, underwater ROVs, high-disturbance motor & flight control |

---

## Three Grounded Engineering Rules Across All Control Paradigms

1. **Frequency-Domain Margin Intuition Never Goes Out of Style**: Even when your outer loop runs state-space LQG or receding-horizon MPC, physical sensors still inject high-frequency noise, microcontrollers still add sampling plus Zero-Order Hold phase lag $e^{-sT_d}$, and mechanical shafts still ring at unmodeled structural resonances. Always inspect broken-loop Nyquist encirclements and sensitivity peaks $M_s = \|S(j\omega)\|_\infty$ taught in [Brian Douglas & MIT 6.302](douglas-mit-6302.md).
2. **Actuator Saturation Must Be Designed In, Never Patched On via `clip()`**: Designing an aggressive unconstrained linear gain and blindly clipping commands at the PWM driver causes severe integrator windup in SISO loops and directional destabilization in MIMO plants. Pair inner SISO PID loops with **back-calculation anti-windup**, and upgrade multi-actuator torque-limited systems to **online constrained QP-MPC** ([CMU 16-745](cmu-16745-optimal-control.md)) so the controller anticipates braking limits dozens of steps ahead.
3. **Physics-Based Feedforward + High-Rate Local Feedback Beats Either Alone**: As emphasized throughout [MIT 6.832](mit-6832-underactuated.md) and [MIT 2.152](mit-2152-nonlinear-control.md), open-loop optimal torque trajectories $\mathbf{u}^*(t)$ drift off unstable manifolds within milliseconds, while blind high-gain feedback amplifies sensor noise. Let nominal trajectory optimization or physical inverse dynamics supply $90\%$ of known gravity/inertial effort as feedforward, leaving high-rate feedback (TVLQR, QP-MPC, or boundary-layer SMC) to reject the remaining $10\%$ disturbance and model uncertainty.

---

## Recommended Tracks by Target Domain

- **Analog/Power IC (PMIC / PLL), Switch-Mode Power & Precision Instrumentation Track**: `Brian Douglas & MIT 6.302` (master lead-lag loop shaping, Nyquist stability, and ZOH delay budgets) → `Steve Brunton State-Space` → continue to [CU Boulder Digital Control of Power Electronics](../power-energy/digital-power-control.md).
- **Motor Drives (FOC), Flight Control & Industrial Mechatronics Track**: `Brian Douglas & MIT 6.302` → `Steve Brunton State-Space & LQR/LQG` → `MIT 2.152 Nonlinear Lyapunov, Sliding-Mode & Adaptive Control` → `CMU 16-745 Real-Time QP-MPC` → connect directly to [Quadrotor $SO(3)$ Control & Motor FOC](../robotics-perception/index.md).
- **Legged/Humanoid Robotics, Autonomous Motion Planning & Control Research Track**: `Steve Brunton State-Space` → `Stanford EE 263 Linear Dynamical Systems` (paired with [Stanford EE 364A Convex Optimization](../math-physics/stanford-ee364a.md)) → `CMU 16-745 Trajectory Optimization & MPC` → `MIT 6.832 Underactuated Robotics (Drake)`.

!!! tip "Zero-License Open-Source Control & Trajectory Optimization Workbench"
    Every frequency-domain loop shaper, nonlinear ODE testbench, convex MPC solver, and Sum-of-Squares verifier in this chapter runs cleanly in open-source Python (`Drake` runs natively on Ubuntu Linux, macOS, and Windows WSL2):
    ```bash
    pip install numpy scipy matplotlib control cvxpy osqp jupyterlab
    # Install MIT's Drake multibody & optimization engine on Linux / macOS / WSL2:
    pip install drake
    ```
