# MIT 6.832: Underactuated Robotics

> - **Institution & Instructor**: MIT (Russ Tedrake, Toyota Professor of EECS, AeroAstro, & MechE; VP of Robotics Research at TRI)
> - **Prerequisites**: Linear Algebra, Differential Equations, State-Space Control & LQR ([Steve Brunton Control Bootcamp](brunton-control-bootcamp.md)), Convex Optimization ([Stanford EE 364A](../math-physics/stanford-ee364a.md) recommended), Python
> - **Lab & Simulation Stack**: Python `Drake` (`pydrake` + `Meshcat` 3D visualizer), interactive Jupyter / Deepnote notebooks
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 95–130 hours (22 full video lectures + interactive online textbook + 10+ `Drake` trajectory optimization & Lyapunov control labs)

## Course Positioning: Working *With* Nonlinear Physics Instead of Fighting It

Introductory robotic manipulation courses traditionally assume **fully actuated** serial arms equipped with oversized geared servo motors at every joint: evaluate inverse dynamics ($\mathbf{M}(\mathbf{q})\ddot{\mathbf{q}} + \mathbf{C}(\mathbf{q},\dot{\mathbf{q}})\dot{\mathbf{q}} - \boldsymbol{\tau}_g(\mathbf{q})$), cancel every physical nonlinearity via exact feedback linearization, and command a decoupled double integrator $\ddot{\mathbf{q}} = \mathbf{u}$.

Modern agile machines—**bipedal humanoids, legged quadrupeds during flight and contact transitions, quadrotors maneuvering aggressively under rotor thrust bounds, reusable landing boosters, and Acrobot gymnasts**—shatter that assumption. Whenever independent actuators are fewer than degrees of freedom ($\operatorname{rank}(\mathbf{B}(\mathbf{q})) < \dim(\mathbf{q})$) or bounded by strict torque saturation and unilateral ground friction cones, brute-force feedback cancellation is physically impossible. You must exploit natural nonlinear dynamics rather than erasing them.

Authored and taught by **Russ Tedrake** at MIT CSAIL, **MIT 6.832 Underactuated Robotics** is widely recognized across robotics R&D labs as a benchmark graduate curriculum on nonlinear robot dynamics, trajectory planning, and formal verification. Best of all for independent learners, the entire course lives as an **open-access interactive online textbook** tightly integrated with MIT's open-source **`Drake`** C++/Python engine—every phase portrait, Sum-of-Squares Lyapunov funnel, and 3D Acrobot swing-up animation runs directly in live Python notebooks.

## Core Technical Pillars

| Module | Canonical Benchmark Systems | Mathematical & Algorithmic Engine |
| :--- | :--- | :--- |
| **Phase Portraits & Energy Shaping** | Torque-limited pendulum, Acrobot, Pendubot | Manipulator equations $\mathbf{M}(\mathbf{q})\ddot{\mathbf{q}} + \mathbf{C}(\mathbf{q},\dot{\mathbf{q}})\dot{\mathbf{q}} = \boldsymbol{\tau}_g(\mathbf{q}) + \mathbf{B}\mathbf{u}$, homoclinic energy pumping + upright LQR capture |
| **Lyapunov Verification via SOS** | Polynomial & trigonometric closed-loop vector fields | Semidefinite Programming (SDP) & **Sum-of-Squares (SOS)** formal Region-of-Attraction (RoA) certificates |
| **Trajectory Optimization** | Cart-Pole swing-up, planar quadrotor obstacle slalom | Direct Shooting vs. **Hermite-Simpson Direct Collocation**, Differential Flatness, sparse NLP solvers |
| **Funnel Stabilization, Contact & MPC** | Rimless wheel, compass-gait walker, hybrid hopping | **Time-Varying LQR (TVLQR)** & LQR-Tree funnels, Poincaré limit-cycle stability, Linear Complementarity (LCP) |

## Three Practical Pitfalls in Underactuated Planning & `Drake`

!!! warning "Three Classic Failure Modes in Nonlinear Swing-Up and Trajectory Optimization"
    1. **Using Single Shooting over long horizons on unstable plants**: Integrating an unstable inverted pendulum or biped forward for 3 seconds causes exponential sensitivity ($e^{\lambda t}$) to initial control knots, blowing up NLP Jacobians. Complementing [CMU 16-745](cmu-16745-optimal-control.md), **prefer Direct Collocation or Multiple Shooting**, where knot states $\mathbf{x}[0..N]$ and inputs $\mathbf{u}[0..N]$ are joint decision variables coupled by sparse local spline defect constraints.
    2. **Feeding open-loop optimal torques $\mathbf{u}^*(t)$ straight into hardware without trajectory feedback**: Even tiny integration-step or friction discrepancies knock an open-loop Acrobot swing-up off its unstable upright saddle manifold within milliseconds. Always pair nominal trajectory optimization $(\mathbf{x}^*(t), \mathbf{u}^*(t))$ with a high-rate **Time-Varying LQR (TVLQR)** gain schedule $\mathbf{u}(t) = \mathbf{u}^*(t) - \mathbf{K}(t)(\mathbf{x}(t) - \mathbf{x}^*(t))$ (or online receding-horizon MPC)!
    3. **Forcing rigid-body impacts and Coulomb friction through smooth event-blind ODE integrators**: Foot-ground touchdown introduces discontinuous velocity jumps and unilateral friction-cone complementarity ($f_n \ge 0,\ \phi(\mathbf{q}) \ge 0,\ f_n \cdot \phi(\mathbf{q}) = 0$). Naive finite-difference gradients shatter across contact transitions; use mode-scheduled hybrid collocation or contact-implicit formulations natively supported in `Drake`.

## Python / `Drake` Verification: Torque-Limited Pendulum Energy-Shaping Swing-Up + SOS Region-of-Attraction Certificate

On Linux, macOS, or Windows WSL2 Ubuntu, `pip install drake` gives full access to `pydrake` and `Meshcat`. The script below runs anywhere out of the box: Part 1 uses pure `NumPy/SciPy` to implement MIT 6.832 Chapter 2's classic **severely torque-limited pendulum swing-up**—where maximum motor torque is capped at **only $35\%$ of peak gravity torque** (making static lifting physically impossible!), pumping homoclinic orbital energy over three swings before handing off seamlessly inside the certified upright **LQR Lyapunov basin**; Part 2 runs `Drake`'s **Sum-of-Squares (SOS)** formal Region-of-Attraction verifier whenever `pydrake` is installed:

```python
import numpy as np
from scipy import integrate, linalg

# === 1. MIT 6.832 Ch. 2 Benchmark: Torque-Limited Pendulum (u_max = 0.35 * m*g*l) Energy Pumping + LQR Basin Handoff ===
m, l, g, b = 1.0, 1.0, 9.81, 0.05
u_max = 0.35 * m * g * l  # Max motor torque = 3.43 N*m vs. 9.81 N*m peak gravity torque -> cannot lift statically!

# Linearize around upright equilibrium (theta = pi, theta_dot = 0) and solve CARE for local LQR capture basin
A_top = np.array([[0.0, 1.0], [g / l, -b / (m * l**2)]])
B_top = np.array([[0.0], [1.0 / (m * l**2)]])
Q_top, R_top = np.diag([20.0, 4.0]), np.array([[0.5]])
P_top = linalg.solve_continuous_are(A_top, B_top, Q_top, R_top)
K_top = (linalg.inv(R_top) @ B_top.T @ P_top)[0]

E_upright = m * g * l  # Homoclinic upright orbital energy (zero potential reference at horizontal axis)

def wrap_to_pi(ang: float) -> float:
    return (ang + np.pi) % (2.0 * np.pi) - np.pi

def hybrid_swingup_lqr(x: np.ndarray) -> float:
    th, om = x
    err_top = np.array([wrap_to_pi(th - np.pi), om])
    # Switch smoothly into LQR once trajectory enters quadratic Lyapunov sublevel funnel (e^T P e < 1.2)
    if float(err_top @ P_top @ err_top) < 1.2:
        u = -float(K_top @ err_top)
    else:
        E_cur = 0.5 * m * (l**2) * (om**2) - m * g * l * np.cos(th)
        u = b * om - 1.8 * om * (E_cur - E_upright)
    return float(np.clip(u, -u_max, u_max))

sol = integrate.solve_ivp(
    lambda _t, x: [x[1], (-m * g * l * np.sin(x[0]) - b * x[1] + hybrid_swingup_lqr(x)) / (m * l**2)],
    (0.0, 9.0),
    [0.05, 0.0],
    max_step=0.02,
)
th_f, om_f = sol.y[:, -1]
print(f"[35%-Torque Swing-Up + LQR Capture] 9.0s Upright Angle Error: {abs(wrap_to_pi(th_f - np.pi))*180/np.pi:.3f} deg | Speed: {abs(om_f):.4f} rad/s")

# === 2. Formal Sum-of-Squares (SOS) Region-of-Attraction Certificate (runs automatically when pydrake is installed) ===
try:
    from pydrake.solvers import MathematicalProgram, Solve

    prog = MathematicalProgram()
    z = prog.NewIndeterminates(1, "z")[0]
    V_dot = 2 * z * (-z + z**3)  # Certify z_dot = -z + z^3 is asymptotically stable for all |z| <= 0.95
    lam = prog.NewSosPolynomial({z}, degree=2)[0].ToExpression()
    prog.AddSosConstraint(-V_dot - lam * (0.95**2 - z**2) - 1e-4 * z**2)
    print(f"[Drake SOS Semidefinite Certificate] Formal RoA |z|<=0.95 verified: {Solve(prog).is_success()}")
except ImportError:
    pass
```

## How to Self-Study MIT 6.832 Effectively

1. **Master Chapters 1–12 Before Jumping to Humanoids**: Do not rush past the 1-DOF and 2-DOF chapters. Implementing energy-shaping swing-up, SOS Lyapunov funnel verification, Hermite-Simpson Direct Collocation, and TVLQR stabilization on the torque-limited pendulum, Acrobot, and Cart-Pole builds $80\%$ of the mathematical muscle needed for legged locomotion and aerial agility.
2. **Solve the Browser-Runnable / Local `Drake` Autograded Exercises**: Every chapter in Russ Tedrake's online textbook concludes with open Jupyter/Deepnote exercises equipped with automated verification tests—making them standout portfolio artifacts for robotics control roles.

## Curated Textbooks & Open Courseware Links

- **Interactive Online Textbook & Runnable `Drake` Notebooks**: [Underactuated Robotics — Algorithms for Walking, Running, Swimming, Flying, and Manipulation (Russ Tedrake, MIT CSAIL)](https://underactuated.csail.mit.edu/) (also accessible via `https://underactuated.mit.edu/`)
- **Full MIT 6.832 Classroom Video Archive**: [MIT 6.832 Underactuated Robotics Official YouTube Channel](https://www.youtube.com/channel/UChfUOAhz7ynELF-s_1LPpWg)
- **Open-Source Multibody Dynamics & Mathematical Programming Engine**: [Project Drake (`pydrake` / C++) Documentation](https://drake.mit.edu/)
- **Companion Sister Course on Perception & Contact Manipulation**: [Robotic Manipulation (MIT 6.4210 by Russ Tedrake)](https://manipulation.csail.mit.edu/)
