# UW Steve Brunton Control Bootcamp: Modern State-Space Control & LQR / LQG

> - **Institution & Instructor**: University of Washington (Steve Brunton)
> - **Prerequisites**: Differential Equations ([MIT 18.03](../math-physics/mit-1803.md)), Linear Algebra & SVD ([MIT 18.06](../math-physics/mit-1806.md)), Classical Frequency-Domain Margins ([Brian Douglas & MIT 6.302](douglas-mit-6302.md))
> - **Lab & Simulation Stack**: Python (`python-control`, `SciPy.integrate`, `SciPy.linalg`, `Matplotlib`), Jupyter Notebook
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 50–70 hours (Brunton's 33 concise state-space lectures + full nonlinear Cart-Pole LQR, Kalman LQE, & LQG closed-loop labs)

## Course Positioning: Mastering State-Space Control Through One Cohesive Nonlinear Cart-Pole Benchmark

Once your plant evolves from a single-loop thermal heater or single-axis motor into a **coupled Cart-Pole inverted pendulum, a 6-DOF quadrotor, a thrust-vector-controlled launch booster, or an active multi-input vehicle suspension**, SISO transfer functions from [Brian Douglas & MIT 6.302](douglas-mit-6302.md) hit a structural wall: a single actuator simultaneously excites multiple coupled degrees of freedom, and physical sensors measure only a noisy subset of internal states.

Too many graduate *Modern Control* lectures present $\dot{\mathbf{x}} = \mathbf{A}\mathbf{x} + \mathbf{B}\mathbf{u}$ as an abstract catalog of canonical-form matrix proofs detached from physical mechanics—leaving students unsure how to linearize nonlinear Lagrangian dynamics at an unstable equilibrium or how to choose LQR penalty matrices $(\mathbf{Q}, \mathbf{R})$ without blind trial and error.

University of Washington professor **Steve Brunton** solves this in his 33-episode **Control Bootcamp** (each video an energetic, crystal-clear 8–18 minutes). From Lecture 1 to Lecture 33, Brunton threads every theorem through **one running physical system—the nonlinear Cart-Pole inverted pendulum**:

$$\text{Nonlinear ODE Jacobian Linearization} \longrightarrow \text{Controllability/Observability Rank \& Gramian SVD} \longrightarrow \text{Pole Placement vs. LQR Riccati} \longrightarrow \text{Kalman Filter (LQE) \& Separation Principle} \longrightarrow \text{John Doyle's LQG Robustness Warning}$$

## Core Syllabus & Modern State-Space Toolkit

| Module | Governing Matrix Equations & Geometry | Practical Engineering Decision Payoff |
| :--- | :--- | :--- |
| **Equilibrium Linearization & Eigenmodes** | $\dot{\mathbf{x}} = \mathbf{f}(\mathbf{x},\mathbf{u}) \Rightarrow \mathbf{A} = \left.\frac{\partial\mathbf{f}}{\partial\mathbf{x}}\right\|_{(\mathbf{x}^*,\mathbf{u}^*)}, \mathbf{B} = \left.\frac{\partial\mathbf{f}}{\partial\mathbf{u}}\right\|_{(\mathbf{x}^*,\mathbf{u}^*)}$; continuous $\operatorname{Re}\lambda_i(\mathbf{A}) < 0$, discrete $|\lambda_i(\mathbf{A}_d)| < 1$ | Characterizing unstable saddle manifolds (upright pendulum) versus stable spiral equilibria |
| **Controllability, Observability & Gramians** | Kalman rank $\operatorname{rank}[\mathbf{B}, \mathbf{A}\mathbf{B}, \dots, \mathbf{A}^{n-1}\mathbf{B}] = n$; Lyapunov **Controllability Gramian** $\mathbf{A}\mathbf{W}_c + \mathbf{W}_c\mathbf{A}^T + \mathbf{B}\mathbf{B}^T = \mathbf{0}$ | Inspecting $\mathbf{W}_c$ SVD energy ellipsoids to quantify actuator authority and optimal sensor placement |
| **Pole Placement vs. LQR Optimal Control** | Aggressive pole assignment blows up gains; **LQR** minimizes $\int_0^\infty (\mathbf{x}^T\mathbf{Q}\mathbf{x} + \mathbf{u}^T\mathbf{R}\mathbf{u})dt$ via Algebraic Riccati Equations (CARE / DARE) | Fast physical $(\mathbf{Q}, \mathbf{R})$ scaling via Bryson's rule; full-state continuous LQR guarantees $\ge 60^\circ$ phase margin! |
| **Kalman Filtering (LQE) & LQG Separation** | Observer poles $\mathbf{A} - \mathbf{L}\mathbf{C}$; dual Riccati equation solving optimal Kalman gain $\mathbf{L}$ from $(\mathbf{W}_{\text{proc}}, \mathbf{V}_{\text{meas}})$; **Separation Principle** decouples $(\mathbf{A}-\mathbf{B}\mathbf{K})$ and $(\mathbf{A}-\mathbf{L}\mathbf{C})$ | Reconstructing unmeasured angular velocity from noisy encoder/inclinometer readings for output feedback |

## Three Real-Hardware State-Space Pitfalls

!!! warning "Three Traps When Moving From Linearized Matrices to Physical Mechatronics"
    1. **Treating `rank(ctrb(A, B)) == n` as a binary pass/fail check**: Algebraic full rank only guarantees reachability if you possess *infinite* voltage and current. Whenever the Controllability Gramian has a tiny singular value ($10^{-9}$), steering along that weakly controllable state direction via arbitrary `place()` pole assignment demands megavolt gains that instantly peg your H-bridge into rail-to-rail oscillation! **Always inspect Gramian singular values and penalize actuator effort explicitly via LQR matrix $\mathbf{R}$.**
    2. **Validating LQR only on the linearized plant $\dot{\mathbf{x}} = (\mathbf{A} - \mathbf{B}\mathbf{K})\mathbf{x}$**: A linear matrix simulation will happily "stabilize" a cart-pole from a $170^\circ$ initial tilt because linear algebra does not know that $\sin\theta$ reverses gravity torque past horizontal! **Always test your synthesized discrete-time LQR/LQG controller against the full coupled nonlinear differential equations (including $\sin\theta, \cos\theta, \dot{\theta}^2$ centrifugal terms and actuator force limits).**
    3. **Assuming LQG automatically inherits LQR's famous $60^\circ$ phase margin**: John C. Doyle's celebrated 1978 one-page IEEE TAC note (*"Guaranteed Margins for LQG Regulators"*) proved its abstract in four words: **"There are none."** While full-state LQR boasts generous gain and phase margins, replacing true states $\mathbf{x}$ with high-gain Kalman estimates $\hat{\mathbf{x}}$ creates a dynamic compensator whose broken-loop phase margin can collapse below $5^\circ$, diverging under a $10\%$ payload mass shift! Always break the loop at the plant input and verify Nyquist/Bode margins ([Brian Douglas & MIT 6.302](douglas-mit-6302.md)) on the combined LQG compensator.

## Python Simulation: Discrete-Time LQG (LQR + Kalman Filter) Stabilizing the Full Nonlinear Cart-Pole ODE

Refusing to stop at a toy linear matrix test, this standalone Python benchmark linearizes the cart-pole around its unstable upright equilibrium ($\theta = 0$), solves dual discrete-time Algebraic Riccati Equations (`solve_discrete_are`) for the 100 Hz LQR gain $\mathbf{K}$ and steady-state Kalman gain $\mathbf{L}$, and closes the loop around the **exact nonlinear Lagrangian Cart-Pole equations**—recovering cleanly from a large $+20^\circ$ initial lean and $-0.35\text{ m}$ offset under $\pm 25\text{ N}$ actuator force clipping using **only noisy position and angle sensors** (zero direct velocity or gyro sensors!):

```python
import numpy as np
from scipy import integrate, linalg

rng = np.random.default_rng(42)
M, m, L, g, b_fric = 1.0, 0.25, 0.6, 9.81, 0.15  # 1 kg cart, 0.25 kg pole, 0.6 m length, rail damping 0.15
dt, T_sim = 0.01, 3.5                            # 100 Hz embedded discrete-time LQG control & estimation rate

# 1. Continuous Jacobian linearization around upright saddle x = [p, p_dot, theta (0 = upright), theta_dot]
A_c = np.array([
    [0.0, 1.0, 0.0, 0.0],
    [0.0, -b_fric / M, -(m * g) / M, 0.0],
    [0.0, 0.0, 0.0, 1.0],
    [0.0, -b_fric / (M * L), ((M + m) * g) / (M * L), 0.0],
])
B_c = np.array([[0.0], [1.0 / M], [0.0], [1.0 / (M * L)]])
C_d = np.array([[1.0, 0.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]])  # Measure only noisy [cart_pos p, angle theta]

# Exact matrix-exponential Zero-Order Hold (ZOH) discretization
M_aug = linalg.expm(np.block([[A_c, B_c], [np.zeros((1, 5))]]) * dt)
A_d, B_d = M_aug[:4, :4], M_aug[:4, 4:5]

# 2. Solve discrete-time Algebraic Riccati Equations (DARE) for LQR gain K_lqr and dual Kalman gain L_kf
Q_lqr, R_lqr = np.diag([15.0, 2.0, 120.0, 12.0]), np.array([[0.2]])
P_lqr = linalg.solve_discrete_are(A_d, B_d, Q_lqr, R_lqr)
K_lqr = linalg.solve(R_lqr + B_d.T @ P_lqr @ B_d, B_d.T @ P_lqr @ A_d)

W_proc = np.diag([1e-5, 2e-3, 1e-5, 5e-3])
V_meas = np.diag([0.015**2, np.deg2rad(1.2) ** 2])  # 1.5 cm encoder noise, 1.2 deg angle noise
P_kf = linalg.solve_discrete_are(A_d.T, C_d.T, W_proc, V_meas)
L_kf = P_kf @ C_d.T @ linalg.inv(C_d @ P_kf @ C_d.T + V_meas)

# 3. Full coupled nonlinear Cart-Pole ODE (no small-angle approximation!) + +-25 N saturated 100 Hz LQG loop
def nonlinear_cartpole_ode(_t: float, x: np.ndarray, u_force: float) -> list[float]:
    _, v, th, om = x
    s, c = np.sin(th), np.cos(th)
    denom = M + m * (s**2)
    p_ddot = (u_force - b_fric * v - m * L * (om**2) * s + m * g * s * c) / denom
    th_ddot = ((M + m) * g * s + c * (u_force - b_fric * v - m * L * (om**2) * s)) / (L * denom)
    return [v, p_ddot, om, th_ddot]

x_true = np.array([-0.35, 0.0, np.deg2rad(20.0), 0.0])  # Start displaced -0.35 m and tilted +20 deg!
x_hat = x_true.copy()
peak_force = 0.0

for step in range(int(T_sim / dt)):
    y_noisy = C_d @ x_true + rng.multivariate_normal([0.0, 0.0], V_meas)
    if step > 0:
        x_hat = x_pred + L_kf @ (y_noisy - C_d @ x_pred)
    u_cmd = float(np.clip(-(K_lqr @ x_hat)[0], -25.0, 25.0))
    peak_force = max(peak_force, abs(u_cmd))
    sol = integrate.solve_ivp(nonlinear_cartpole_ode, (0.0, dt), x_true, args=(u_cmd,), rtol=1e-7, atol=1e-9)
    x_true = sol.y[:, -1]
    x_pred = A_d @ x_hat + B_d[:, 0] * u_cmd  # Feed saturated actual force u_cmd into Kalman prediction!

print(f"Discrete LQR Gain K: {np.round(K_lqr[0], 2)}")
print(f"3.5s Nonlinear LQG Result -> Peak Force: {peak_force:.1f} N (limit 25 N) | Final Pos: {x_true[0]*100:.2f} cm | Final Tilt: {np.rad2deg(x_true[2]):.2f} deg")
```

!!! tip "Observer Anti-Windup Rule: Always Feed Saturated `u_cmd` Into the Kalman Predictor"
    Notice the final line inside the loop: `x_pred = A_d @ x_hat + B_d[:, 0] * u_cmd`. Whenever actuator hardware clips force at $\pm 25\text{ N}$, your observer's prediction step $\hat{\mathbf{x}}_{k+1|k} = \mathbf{A}_d\hat{\mathbf{x}}_k + \mathbf{B}_d u_k$ **must receive the clipped force `u_cmd` actually applied to the plant**, never the unclipped command `-K_lqr @ x_hat`! Feeding unclipped commands tricks the observer into hallucinating phantom acceleration and destabilizes velocity estimates.

## Five-Week Self-Study Roadmap

1. **Weeks 1–2 (Jacobian Linearization, Matrix Exponentials & Gramian SVD)**: Watch Steve Brunton's *Control Bootcamp* Episodes 1–14, derive the coupled nonlinear cart-pole denominator $M + m\sin^2\theta$ from Lagrangian mechanics, and solve `scipy.linalg.solve_continuous_lyapunov` to inspect controllability/observability Gramian ellipsoids. Pair directly with [Stanford EE 263](stanford-ee263-lds.md) for deeper modal and minimum-energy matrix geometry.
2. **Weeks 3–4 (LQR Riccati Synthesis & Kalman Separation)**: Watch Episodes 15–27, tuning $(\mathbf{Q}, \mathbf{R})$ systematically via Bryson's maximum-excursion scaling ($Q_{ii} = 1 / x_{i,\max}^2, R_{jj} = 1 / u_{j,\max}^2$) and connecting LQE directly back to [MIT 6.011 Statistical Kalman Inference](../signals-dsp/mit-6011-stat-dsp.md).
3. **Week 5 (LQG Margin Collapse & The Swing-Up Frontier)**: Finish Episodes 28–33. Then change the initial tilt in the Python script above from $20^\circ$ to $180^\circ$ (hanging straight down)—watching local LQR fail completely motivates your next leap into [CMU 16-745 Trajectory Optimization & MPC](cmu-16745-optimal-control.md) and [MIT 6.832 Underactuated Swing-Up Control](mit-6832-underactuated.md).

## Curated Textbooks & Open Courseware Links

- **Steve Brunton's Complete 33-Video Series**: [UW Control Bootcamp — Steve Brunton (YouTube Playlist)](https://www.youtube.com/playlist?list=PLMrJAkhIeNNR20Mz-VpzgfQs5zrYi085m)
- **Open-Access Companion Textbooks**:
    - Karl J. Åström & Richard M. Murray, [*Feedback Systems* (Chapters 6–8: State Feedback & Estimators — Free Online)](https://fbsbook.org/)
    - Steven L. Brunton & J. Nathan Kutz, [*Data-Driven Science and Engineering: Machine Learning, Dynamical Systems, and Control* (2nd Edition, Cambridge University Press — Free PDF & Python Code)](https://databookuw.com/)—extends the Bootcamp into system identification (ERA, OKID, DMD, and SINDy).
- **Essential Robustness Paper**: John C. Doyle, *"Guaranteed Margins for LQG Regulators,"* IEEE Transactions on Automatic Control, 23(4):756–757, 1978.
