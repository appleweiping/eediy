# UW Control Bootcamp & MIT 6.302: Feedback Control Systems

> - **Institution & Instructors**: University of Washington (Steve Brunton) & MIT 6.302 (Kent H. Lundberg / Jacob K. White)
> - **Prerequisites**: Differential Equations (MIT 18.03), Linear Algebra & SVD (MIT 18.06), Signals & Systems (Laplace & Bode plots)
> - **Lab & Simulation Stack**: Python (`python-control`, `SciPy`, `NumPy`, `Matplotlib`), optional STM32 / Arduino propeller-levitation bench
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 65–85 hours (Brunton's 33 bootcamp videos + MIT 6.302 loop-shaping notes + 5 `python-control` design labs)

## Course Positioning: Uniting Classical Loop-Shaping with Modern State-Space Optimal Control

University curricula often split control engineering into two disconnected silos: a junior-year classical control course obsessed with hand-sketching root-locus rules on paper, and a graduate state-space course filled with `x_dot = A x + B u` matrix proofs that never mention actuator saturation, sensor noise amplification, or phase margin degradation from digital sampling delay.

Combining **MIT 6.302 (Classical Feedback & Loop Shaping)** with **Steve Brunton's UW Control Bootcamp (State-Space, LQR & Kalman Filtering)**—anchored by Karl Åström and Richard Murray's modern open-access textbook *Feedback Systems*—bridges both worlds cleanly:

1. **Classical Frequency-Domain Intuition (MIT 6.302 + Åström & Murray)**: Grounded in physical op-amps, DC motors, and propeller pendulums, you learn **Bode loop shaping**, Nyquist encirclement geometry, lead-lag compensation, sensitivity vs. complementary sensitivity (`S(s) + T(s) = 1` and Bode's "waterbed" integral), and practical PID engineering.
2. **Modern State-Space & Optimal Estimation (Steve Brunton's Control Bootcamp)**: A fast-paced, crystal-clear 33-lecture arc built around a single running physical benchmark—the **nonlinear Cart-Pole inverted pendulum**: Jacobian linearization → controllability/observability **Gramians & SVD** → pole placement → **Linear Quadratic Regulator (LQR)** → **Kalman Filtering (LQE)** → **LQG separation** and why naive LQG can lose robustness margins!

## Core Syllabus & Engineering Mapping

| Paradigm | Core Mathematical Tools | Where It Dominates in Industry |
| :--- | :--- | :--- |
| **Industrial PID + Anti-Windup** | Integrator clamping / back-calculation, filtered derivative on measurement (`-dy/dt`) | >90% of SISO motor current/velocity loops, thermal & process loops |
| **Frequency-Domain Loop Shaping** | Bode/Nyquist gain & phase margins, lead-lag networks, Gang of Four (`S, T, PS, CS`) | Switch-mode power converter loops, precision galvos, op-amp compensation |
| **State-Space & Gramians** | Kalman rank vs. Gramian singular values, Ackermann pole placement, Luenberger observers | Coupled multi-state mechatronics & virtual state reconstruction |
| **Optimal Control & Estimation** | Algebraic Riccati Equations (CARE / DARE), `(Q, R)` tuning, Kalman covariance & LQG | Inverted pendulums, launch-vehicle TVC attitude control, UAV navigation |

## Four Battle-Tested Control Pitfalls Beyond Textbook Theory

!!! danger "Four Real-Hardware Traps That Break Naive Textbook Controllers"
    1. **Deploying textbook PID (`Kp*e + Ki*∫e dt + Kd*de/dt`) without saturation protection**: Real PWM bridges and valves saturate! While saturated, an unprotected integrator keeps accumulating error (**Integrator Windup**), causing violent overshoot or mechanical crashes once the error finally changes sign. Likewise, differentiating raw quantized encoder error `de/dt` amplifies high-frequency noise and causes massive **derivative kick** on setpoint steps. Always implement **back-calculation anti-windup** and low-pass filtered derivative on `-dy/dt`.
    2. **Treating `rank(ctrb(A, B)) == n` as a binary pass/fail check**: As Steve Brunton emphasizes, algebraic rank ignores actuator energy limits. If the smallest singular value of the Controllability Gramian is `10^-9`, steering along that state direction demands physically impossible kilovolt inputs.
    3. **Forgetting digital sampling & ZOH phase lag**: A `50°` continuous-time phase margin shrinks rapidly on a microcontroller: Zero-Order Hold plus a one-sample compute delay eats roughly `1.5 * ω_c * T_s` radians of phase at crossover frequency `ω_c`. Sample at least `20–50x` faster than your target closed-loop bandwidth.
    4. **Assuming LQG inherits LQR's robustness**: John Doyle's famous 1978 one-page paper (*"Guaranteed Margins for LQG Regulators"*) proved its abstract in four words: *There are none!* Full-state LQR guarantees `>= 60°` phase margin, whereas coupling LQR with an aggressive Kalman observer can collapse stability margins under small plant parameter drift. Always inspect the broken-loop Nyquist plot of the combined LQG compensator!

With **`python-control`** (the open-source Python counterpart to MATLAB's Control System Toolbox), you can synthesize an LQR stabilizer for a cart-pole pendulum and inspect its closed-loop eigenvalues in a dozen lines:

```python
import numpy as np
import control as ct

# Linearized upright cart-pole state: x = [cart_pos, cart_vel, theta_upright, theta_dot]
M, m, L, g = 1.0, 0.2, 0.5, 9.81
A = np.array([
    [0, 1, 0, 0],
    [0, 0, -m * g / M, 0],
    [0, 0, 0, 1],
    [0, 0, (M + m) * g / (M * L), 0],
])
B = np.array([[0], [1.0 / M], [0], [-1.0 / (M * L)]])

K, _, eig_cl = ct.lqr(A, B, np.diag([10.0, 1.0, 100.0, 10.0]), np.array([[0.5]]))
print("Optimal LQR Gain K:", np.round(K, 3))
print("Closed-loop poles:", np.round(eig_cl, 3))
```

## Recommended Study Sequence

1. **Weeks 1–3 (Classical Loop Shaping & Practical PID)**: Read Chapters 1, 2, 9, 10, 11, and 12 of Åström & Murray's free *Feedback Systems* textbook alongside MIT 6.302 lecture notes. Practice designing lead-lag compensators in `python-control` (`ct.bode_plot`, `ct.nyquist_plot`, `ct.margin`) and test actuator clipping with and without anti-windup.
2. **Weeks 4–6 (State-Space, LQR & Kalman Filtering)**: Watch all 33 concise videos in Steve Brunton's **Control Bootcamp**, then simulate the full **nonlinear** cart-pole differential equations (`scipy.integrate.solve_ivp`) stabilized around the upright equilibrium by your discrete-time LQR + Kalman Filter loop.

## Curated Textbooks & Open Courseware Links

- **Steve Brunton's State-Space Course**: [UW Control Bootcamp — Steve Brunton (33-Video YouTube Playlist)](https://www.youtube.com/playlist?list=PLMrJAkhIeNNR20Mz-VpzgfQs5zrYi085m)
- **MIT Classical Loop-Shaping Archive**: [MIT OCW 6.302 Feedback Systems](https://ocw.mit.edu/courses/6-302-feedback-systems-spring-2007/)
- **Open-Access Unified Textbook**: Karl J. Åström & Richard M. Murray, [*Feedback Systems: An Introduction for Scientists and Engineers* (2nd Edition, Princeton University Press — Free Full Text Online)](https://fbsbook.org/)
- **Open-Source Simulation Toolkit**: [`python-control` Official Documentation](https://python-control.readthedocs.io/)
