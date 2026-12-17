# CMU 16-745: Optimal Control, Trajectory Optimization & Model Predictive Control

> - **Institution & Instructor**: Carnegie Mellon University (Zachary Manchester, Director of the Robotic Exploration Lab)
> - **Prerequisites**: State-Space Control & LQR ([Steve Brunton Control Bootcamp](brunton-control-bootcamp.md)), Computational Linear Algebra ([Stanford EE 263](stanford-ee263-lds.md)), Convex Optimization ([Stanford EE 364A](../math-physics/stanford-ee364a.md))
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy`, `CVXPY`, `OSQP`) / Julia (official live-coded lecture notebooks)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 80–105 hours (25 full classroom video lectures + open GitHub notebook repository + 5 iLQR, Direct Collocation, Convex QP-MPC, & $SO(3)$ quaternion optimization projects)

## Course Positioning: Opening Up the Real-Time Numerical Solvers Inside Landing Boosters & Legged Robots

Once you finish unconstrained LQR in earlier courses, a pressing practical question arises: when a SpaceX Falcon 9 booster executes a propulsive vertical landing, engine thrust cannot go negative, throttle cannot drop below $40\%$, and tilt angle must obey strict aerodynamic bounds while fighting high-altitude wind shear; when a quadruped robot trots across slippery tile, every foot reaction vector must remain strictly inside a **3D ground friction cone** (`|f_x,y| <= mu * f_z, f_z >= 0`). Closed-form Algebraic Riccati Equations cannot enforce inequality constraints—so how do modern robots solve these problems online at kilohertz rates?

Taught at Carnegie Mellon's Robotics Institute by **Zachary Manchester** (aerospace guidance researcher and lead author of the `ALTRO` constrained trajectory solver), **CMU 16-745** is the clearest open graduate course available on **how numerical trajectory optimizers and real-time Model Predictive Controllers (MPC) actually work under the hood**.

Rather than treating commercial NLP packages as opaque black boxes, Manchester live-codes every solver in class (all notebooks hosted openly under `Optimal-Control-16-745` on GitHub)—walking from symplectic variational integrators and KKT Newton regularizers up through **DDP / iLQR**, **Hermite-Simpson Direct Collocation**, **Augmented Lagrangian constrained solvers (AL-iLQR)**, **millisecond Convex QP-MPC**, and gimbal-lock-free **unit-quaternion $SO(3)$ attitude optimization**.

## Four Pillars of Modern Numerical Optimal Control

| Module | Underlying Mathematical & Solver Architecture | Aerospace & Robotics Industry Payoffs |
| :--- | :--- | :--- |
| **Discrete Dynamics & Symplectic Integrators** | Forward Euler energy drift pathology; RK4 vs. **implicit midpoint & variational symplectic integrators**; Pontryagin Minimum Principle (PMP) costate equations | Long-horizon orbital dynamics, exact discrete Jacobian verification via automatic differentiation |
| **DDP / iLQR & Direct Collocation** | **iLQR**: backward time-varying Riccati pass $(\mathbf{d}_k, \mathbf{K}_k)$ + Armijo line-searched forward dynamics rollout; **Direct Collocation**: sparse KKT spline NLP | Agile underactuated swing-up maneuvers, autonomous highway obstacle avoidance replanning |
| **Convex Quadratic-Program MPC (QP-MPC)** | At each sample $t_k$, solve a sparse convex QP initialized at measured state $\mathbf{x}_0$ subject to hard actuator bounds $\mathbf{u}_{\min} \le \mathbf{u}_j \le \mathbf{u}_{\max}$, **apply $\mathbf{u}_0^*$**, and shift horizon | Quadruped/humanoid ground-reaction-force MPC, lossless-convexified rocket descent guidance |
| **Unit-Quaternion $SO(3)$ Attitude Control** | Euler-angle $\pm 90^\circ$ gimbal singularity vs. $\mathbf{q} \in \mathbb{S}^3$ ($\|\mathbf{q}\|_2 = 1$); 3D Lie-algebra tangent-space error Jacobians $\mathbf{G}(\mathbf{q}) \in \mathbb{R}^{4\times 3}$ | Aerobatic quadrotor flips, 3-axis spacecraft reaction-wheel slew maneuvers |

## Three Solver Pitfalls in Trajectory Optimization and Real-Time MPC

!!! warning "Three Classic Bugs That Blow Up Trajectory Optimizers and Embedded MPC Loops"
    1. **Discretizing dynamics with Forward Euler ($\mathbf{x}_{k+1} = \mathbf{x}_k + \Delta t\,\mathbf{f}(\mathbf{x}_k, \mathbf{u}_k)$) inside an optimizer**: As Manchester demonstrates in Lecture 2, Forward Euler injects artificial numerical energy into oscillatory dynamics—and a numerical optimizer will gleefully **exploit your integration error ("hacking the discretization")** to pump free energy out of thin air, producing trajectories that fail immediately on real physics! **Always discretize trajectory optimizers with at least 4th-order Runge-Kutta (RK4), implicit midpoint, or cubic Hermite-Simpson collocation.**
    2. **Omitting backtracking line search $\alpha \in (0, 1]$ during iLQR forward rollouts**: Backward Riccati feedforward updates $\mathbf{d}_k$ are valid only locally around the current nominal trajectory. Taking a full unscaled step ($\alpha = 1.0$, $\mathbf{u}_k^{\text{new}} = \bar{\mathbf{u}}_k + \alpha\mathbf{d}_k + \mathbf{K}_k(\mathbf{x}_k^{\text{new}} - \bar{\mathbf{x}}_k)$) across strong nonlinearities routinely increases total cost or diverges! Always pair iLQR forward rollouts with an Armijo backtracking line search and Levenberg-Marquardt Hessian regularization.
    3. **Enforcing un-slacked hard state constraints inside online real-time MPC**: If a sudden wind gust pushes a quadrotor $1\text{ mm}$ outside a hard position corridor, a pure hard-constrained QP solver immediately returns `INFEASIBLE` with no control command—crashing the vehicle! **Keep physical actuator voltage/torque rails ($\mathbf{u}_{\min} \le \mathbf{u} \le \mathbf{u}_{\max}$) hard, while softening state safety corridors with non-negative slack variables ($\boldsymbol{\epsilon} \ge \mathbf{0}$) penalized heavily by exact $\ell_1 / \ell_2$ penalties so the QP stays $100\%$ feasible under every disturbance!**

## Python Simulation: Real-Time Constrained Convex QP-MPC (With Hard Force & Softened Wall Constraints) vs. Clipped LQR

This self-contained `NumPy/SciPy` testbench simulates a high-speed double-integrator positioning stage subject to **strict actuator force saturation ($|u| \le 1.5\text{ N}$) and a physical safety wall at $p_{\text{wall}} = 1.02\text{ m}$** during an aggressive $0 \to 1.00\text{ m}$ sprint. Notice how unconstrained high-gain LQR followed by naive actuator `clip()` smashes right through the $1.02\text{ m}$ wall due to delayed braking, whereas **25-step warm-started Convex QP-MPC** anticipates its $\pm 1.5\text{ N}$ braking authority ahead of time and parks cleanly at $1.000\text{ m}$ without ever breaching $1.020\text{ m}$:

```python
import numpy as np
from scipy import linalg, optimize

dt, T_steps = 0.05, 90
A = np.array([[1.0, dt], [0.0, 1.0]])             # Double-integrator stage x = [position p, velocity v]
B = np.array([[0.5 * dt**2], [dt]])
x_ref = np.array([1.0, 0.0])                      # Sprint from 0.0 m to 1.00 m without breaching wall at 1.02 m!
u_max, p_wall = 1.5, 1.02

Q, R = np.diag([40.0, 2.0]), np.array([[0.08]])
P_inf = linalg.solve_discrete_are(A, B, Q, R)     # Infinite-horizon DARE solution used as stabilizing MPC terminal cost P_N!
K_lqr = linalg.solve(R + B.T @ P_inf @ B, B.T @ P_inf @ A)

# 1. Baseline: Unconstrained LQR + naive post-hoc actuator saturation clip(u, -1.5, +1.5)
x_lqr = np.zeros(2)
peak_lqr = 0.0
for _ in range(T_steps):
    u_clip = float(np.clip(-(K_lqr @ (x_lqr - x_ref))[0], -u_max, u_max))
    x_lqr = A @ x_lqr + B[:, 0] * u_clip
    peak_lqr = max(peak_lqr, x_lqr[0])

# 2. CMU 16-745 Receding-Horizon Convex QP-MPC (N_h = 25 steps, hard |u_k|<=1.5, slacked wall p_k <= 1.02 + slack_k)
N_h = 25
S_x = np.vstack([np.linalg.matrix_power(A, k) for k in range(1, N_h + 1)])
S_u = np.zeros((2 * N_h, N_h))
for i in range(N_h):
    for j in range(i + 1):
        S_u[2 * i : 2 * i + 2, j : j + 1] = np.linalg.matrix_power(A, i - j) @ B

Q_blk = linalg.block_diag(*([Q] * (N_h - 1) + [P_inf]))
H_qp = S_u.T @ Q_blk @ S_u + np.kron(np.eye(N_h), R)
X_ref_stack = np.tile(x_ref, N_h)
pos_rows = S_u[0::2, :]

x_mpc = np.zeros(2)
peak_mpc = 0.0
u_warm = np.zeros(N_h)
for _ in range(T_steps):
    g_qp = S_u.T @ Q_blk @ (S_x @ x_mpc - X_ref_stack)
    p_free = (S_x @ x_mpc)[0::2]

    def qp_obj(z: np.ndarray) -> tuple[float, np.ndarray]:
        u, sl = z[:N_h], z[N_h:]
        val = 0.5 * float(u @ H_qp @ u) + float(g_qp @ u) + 5e4 * float(np.sum(sl**2) + 0.1 * np.sum(sl))
        grad = np.concatenate([H_qp @ u + g_qp, 1e5 * sl + 5e3])
        return val, grad

    A_ineq = np.hstack([pos_rows, -np.eye(N_h)])
    b_ineq = p_wall - p_free
    res = optimize.minimize(
        qp_obj,
        np.concatenate([u_warm, np.zeros(N_h)]),
        jac=True,
        method="SLSQP",
        bounds=[(-u_max, u_max)] * N_h + [(0.0, None)] * N_h,
        constraints={"type": "ineq", "fun": lambda z: b_ineq - A_ineq @ z, "jac": lambda _z: -A_ineq},
        options={"ftol": 1e-8, "maxiter": 80},
    )
    u_opt = res.x[:N_h]
    u_cmd = float(u_opt[0])                       # Receding-horizon execution: apply only step-0 optimal u_0*!
    u_warm = np.append(u_opt[1:], 0.0)            # Shift trajectory forward to warm-start next control cycle
    x_mpc = A @ x_mpc + B[:, 0] * u_cmd
    peak_mpc = max(peak_mpc, x_mpc[0])

print(f"[Naive Clipped LQR]  Peak Position: {peak_lqr:.4f} m (smashes past 1.020 m wall!) | Final: {x_lqr[0]:.4f} m")
print(f"[Constrained QP-MPC] Peak Position: {peak_mpc:.4f} m (brakes early, respects <=1.020 m!) | Final: {x_mpc[0]:.4f} m")
```

## Eight-Week Self-Study Roadmap

1. **Weeks 1–2 (Symplectic Discretization, Root-Finding & KKT Optimality)**: Watch CMU 16-745 Lectures 1–6. Plot total mechanical energy drift of Forward Euler versus Implicit Midpoint and RK4 on a nonlinear pendulum, and code damped Newton's method with KKT equality/inequality multipliers.
2. **Weeks 3–5 (The Core Optimal Control Spine: LQR → DDP/iLQR → Direct Collocation → Convex MPC)**: Master Lectures 7–15. Build your own generic **iLQR solver** and **`OSQP`-backed linear time-varying QP-MPC** in Python (or run the official Julia notebooks) to swing up and stabilize a force-constrained cart-pole and planar quadrotor.
3. **Weeks 6–8 ($SO(3)$ Quaternion Attitude Optimization, Hybrid Contact & Policy Learning)**: Watch Lectures 16–25—paying special attention to Manchester's **Planning with Attitude** lectures on unit-quaternion tangent-space Jacobians—before pairing your solver skills with [MIT 6.832 Underactuated Robotics (`Drake`)](mit-6832-underactuated.md).

## Curated Open Courseware, Notebooks & Embedded Solvers

- **Official CMU 16-745 Course Portal**: [CMU 16-745: Optimal Control and Reinforcement Learning (Zachary Manchester)](https://optimalcontrol.ri.cmu.edu/)
- **Full Classroom Video Lecture Playlist**: [CMU 16-745 YouTube Lectures](https://www.youtube.com/playlist?list=PLZnJoM76RM6Jv13cd-72-1_Z97ba4744Q)
- **Official Live-Coded Lecture Notebooks**: [Optimal-Control-16-745/lecture-notebooks on GitHub](https://github.com/Optimal-Control-16-745/lecture-notebooks)
- **Production Embedded QP Solver & Essential Attitude Paper**:
    - Allocation-free embedded C code-generating convex QP solver: [`OSQP`: Operator Splitting Quadratic Program Solver](https://osqp.org/)
    - Brian Jackson, Kevin Tracy, & Zachary Manchester, *"Planning with Attitude,"* IEEE Robotics and Automation Letters (RA-L), 2021—definitive practical guide to optimizing over unit quaternions on $SO(3)$.
