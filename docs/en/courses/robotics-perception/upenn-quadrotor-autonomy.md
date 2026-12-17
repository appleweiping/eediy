# UPenn MEAM 620: Aerial Robotics, Differential Flatness & $SO(3)$ Flight Control

> - **Institution & Instructors**: University of Pennsylvania GRASP Lab (Vijay Kumar, Mark Yim, Camillo J. Taylor, Nikolai Matni)
> - **Prerequisites**: 3D Rigid-Body Kinematics & Rotation Matrices $SO(3)$ ([Northwestern ME 449](lynch-modern-robotics.md)), Convex Quadratic Programming ([Stanford EE 364A](../math-physics/stanford-ee364a.md)), Nonlinear Lyapunov Stability ([MIT 2.152](../control-systems/mit-2152-nonlinear-control.md))
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy`, `CVXPY` / `OSQP`), UPenn GRASP Lab's open-source `RotorPy` simulator, optional `PX4 Autopilot` SITL & `Bitcraze Crazyflie 2.1` nano-quadrotor
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 80–110 hours (Coursera Aerial Robotics ramp-up + MEAM 620 foundational papers/projects + from-scratch Lee $SO(3)$ geometric controller & 3D corridor Minimum-Snap QP trajectory planner)

## Course Positioning: Moving Beyond Small-Angle Hover PID to Agile 3D Flight

Most introductory quadrotor tutorials linearize roll ($\phi$), pitch ($\theta$), and yaw ($\psi$) around level hover ($\sin\theta \approx \theta, \cos\theta \approx 1$) and tune three decoupled single-axis PID loops. That approximation holds for gentle station-keeping, yet collapses the moment an autonomous drone must **bank $60^\circ$ through a narrow window, execute rapid obstacle avoidance inside cluttered forests, or recover from upside-down disturbances**: Euler-angle kinematic Jacobians hit gimbal-lock singularities at $\theta = \pm 90^\circ$, while naive quaternion feedback that ignores the $SU(2)$ double cover ($q$ and $-q$ represent the exact same physical orientation!) suffers the dangerous **unwinding phenomenon**—commanding a full $358^\circ$ flip to correct a $2^\circ$ attitude error.

Developed by **Prof. Vijay Kumar's group at UPenn's GRASP Lab**, graduate course **MEAM 620: Advanced Robotics (Aerial Robotics)** established the mathematical architecture behind modern agile autonomous drones worldwide. Its syllabus rests on two landmark engineering pillars:

1. **Geometric Attitude & Position Control Directly on $SO(3)$ (Lee, Leok & McClamroch, 2010)**: Abandoning local coordinate charts altogether, the controller operates directly on $3 \times 3$ rotation matrices $R \in SO(3)$ via the configuration error $\Psi(R, R_d) = \frac{1}{2}\text{tr}(I - R_d^T R)$ and Lie-algebra attitude error vector $e_R = \frac{1}{2}(R_d^T R - R^T R_d)^\vee$. It is globally free of coordinate singularities and enjoys rigorous Lyapunov almost-global exponential stability across extreme banking and inverted recovery maneuvers.
2. **Differential Flatness & Minimum-Snap Trajectory Generation (Mellinger & Kumar, 2011)**: A quadrotor is an **underactuated** 6-DOF rigid body (12-dimensional state) driven by only 4 rotor speeds. Solving full non-convex 12-state optimal control online inside a tiny onboard computer is prohibitive. Mellinger and Kumar proved that **every state variable ($p, v, R, \omega$) and every control input (collective thrust $f$ and body moments $M$) can be expressed algebraically in closed form using four "flat outputs" $\sigma = [x(t), y(t), z(t), \psi(t)]^T$ and their time derivatives up to fourth order (position's 4th derivative is *Snap*, $p^{(4)}(t)$)**! Consequently, 3D dynamically feasible trajectory generation inside polyhedral obstacle-free corridors reduces to a **convex Quadratic Program (QP)** minimizing $\int \|p^{(4)}(t)\|^2 dt$ over piecewise 7th-order polynomials—solvable to global optimality in a couple of milliseconds.

## Core Syllabus: Aerodynamics → $SO(3)$ Geometric Control → Minimum-Snap QP → VIO

| Module | Governing Equations & Mathematical Machinery | Onboard Flight & Autonomy Payoff |
| :--- | :--- | :--- |
| **Rigid-Body Dynamics & Rotor Mixing** | Newton-Euler equations $m\ddot{p} = -mg e_3 + f R e_3$ and $J\dot{\omega} + \omega \times J\omega = M$; $4 \times 4$ thrust/reaction-torque allocation matrix & motor saturation clamping | Faithful simulation of counter-rotating yaw reaction torque, aerodynamic drag & motor spin-up lag |
| **Lee $SO(3)$ Geometric Tracking Controller** | Aligning desired body thrust axis $b_{3d} = \frac{F_{\text{des}}}{\|F_{\text{des}}\|}$, constructing $R_d = [b_{1d}, b_{2d}, b_{3d}] \in SO(3)$, manifold errors $e_R$ & $e_\omega = \omega - R^T R_d \omega_d$ | Singularity-free tracking from gentle hover up to $80^\circ+$ aggressive banking & inverted attitude recovery |
| **Differential Flatness & Minimum-Snap QP** | Flatness map: $\ddot{p} + g e_3 \mapsto (f, R_d)$, Jerk $\dddot{p} \mapsto \omega_d$, Snap $p^{(4)} \mapsto \dot{\omega}_d \mapsto M_d$; piecewise 7th-order continuity & corridor inequality constraints | Millisecond generation of smooth trajectories bundled with exact feedforward angular rates and moments |
| **3D Safe Flight Corridors & VIO Fusion** | Occupancy/ESDF 3D A\* / Jump-Point Search (JPS), convex polyhedral corridor inflation, Error-State EKF (ESKF) fusing $200+\text{ Hz}$ IMU with camera features | Complete GPS-denied autonomy loop: sense $\rightarrow$ inflate safe corridor $\rightarrow$ solve QP $\rightarrow$ track on $SE(3)$ |

## Three Classic Flight-Control & Trajectory-Planning Traps

!!! warning "Three Subtle Implementation Bugs That Crash Simulated and Real Quadrotors"
    1. **Computing collective thrust as `norm(F_des)` instead of projecting onto the current body $Z$-axis `dot(F_des, R @ e3)`**: A quadrotor's propellers can *only* push along its **actual instantaneous** body $+Z$ axis ($b_3 = R e_3$). If the vehicle is currently tilted away from $R_d$ (or recovering from an inverted disturbance) and you command $f = \|F_{\text{des}}\|$, the thrusters blast full force into the wrong direction and slam the vehicle into the floor! Always project via the inner product **$f = \max(0,\; F_{\text{des}}^T (R e_3))$**, naturally throttling thrust down until the high-bandwidth inner attitude loop rotates $b_3$ into alignment with $b_{3d}$.
    2. **Assembling raw unscaled monomial powers $[1, t, t^2, \dots, t^7]$ over multi-second segments**: On a $T = 4\text{ s}$ segment, a 7th-order Snap Hessian mixes entries of order $T^1 = 4$ with $T^{14} \approx 2.68 \times 10^8$, blowing the matrix condition number past $10^{12}$ and causing QP solvers to fail numerically! Always normalize each segment onto dimensionless time $\tau = t / T_k \in [0, 1]$ via the chain rule, or formulate the problem in terms of endpoint boundary derivatives (Richter, Bry & Roy's unconstrained closed-form block elimination).
    3. **Throwing away differential-flatness feedforward terms ($\ddot{p}_d, \omega_d$)**: Differentiating your 7th-order Minimum-Snap polynomial twice and three times gives exact feedforward acceleration $\ddot{p}_d(t)$ and desired body angular velocity $\omega_d(t)$ for free. Feeding *only* sampled position waypoints $p_d(t)$ into a position feedback loop wastes the entire point of differential flatness and introduces half-meter phase lag around fast corners!

Run this self-contained 75-line `NumPy` simulation combining **normalized 7th-order Minimum-Snap trajectory synthesis** with **full nonlinear 3D quadrotor dynamics and Lee's $SO(3)$ geometric tracking controller**—recovering cleanly from an initial $25^\circ$ roll perturbation while tracking an aggressive climb to sub-centimeter accuracy:

```python
import numpy as np

def vee(S: np.ndarray) -> np.ndarray:
    return np.array([S[2, 1], S[0, 2], S[1, 0]])

def hat(w: np.ndarray) -> np.ndarray:
    return np.array([[0.0, -w[2], w[1]], [w[2], 0.0, -w[0]], [-w[1], w[0], 0.0]])

def min_snap_segment_7th(p0: np.ndarray, p1: np.ndarray, v0: np.ndarray, v1: np.ndarray, T: float) -> np.ndarray:
    """Solve normalized tau = t/T in [0, 1] 7th-order Minimum-Snap coefficients with zero endpoint accel/jerk."""
    A = np.array([
        [1, 0, 0, 0,  0,   0,   0,   0],
        [0, 1, 0, 0,  0,   0,   0,   0],
        [0, 0, 2, 0,  0,   0,   0,   0],
        [0, 0, 0, 6,  0,   0,   0,   0],
        [1, 1, 1, 1,  1,   1,   1,   1],
        [0, 1, 2, 3,  4,   5,   6,   7],
        [0, 0, 2, 6, 12,  20,  30,  42],
        [0, 0, 0, 6, 24,  60, 120, 210],
    ], dtype=float)
    rhs = np.vstack([p0, v0 * T, np.zeros(3), np.zeros(3), p1, v1 * T, np.zeros(3), np.zeros(3)])
    return np.linalg.solve(A, rhs)

def eval_flat_poly(C: np.ndarray, t: float, T: float):
    tau = np.clip(t / T, 0.0, 1.0)
    p = sum(C[k] * (tau**k) for k in range(8))
    v = sum(k * C[k] * (tau**(k - 1)) for k in range(1, 8)) / T
    a = sum(k * (k - 1) * C[k] * (tau**(k - 2)) for k in range(2, 8)) / (T**2)
    j = sum(k * (k - 1) * (k - 2) * C[k] * (tau**(k - 3)) for k in range(3, 8)) / (T**3)
    return p, v, a, j

# Synthesize a fast 1.6-second 3D maneuver from (0, 0, 0) to (2.5, 1.8, 1.5) m
T_seg = 1.6
coeffs = min_snap_segment_7th(np.zeros(3), np.array([2.5, 1.8, 1.5]), np.zeros(3), np.zeros(3), T_seg)

# Quadrotor physical parameters + deliberate 25-deg initial roll disturbance to test SO(3) manifold control
m, g = 0.85, 9.81
J = np.diag([0.0045, 0.0045, 0.0080])
p, v, omega = np.zeros(3), np.zeros(3), np.zeros(3)
phi0 = np.deg2rad(25.0)
R = np.array([[1, 0, 0], [0, np.cos(phi0), -np.sin(phi0)], [0, np.sin(phi0), np.cos(phi0)]])
e3 = np.array([0.0, 0.0, 1.0])

kp, kv, kR, kw = 18.0, 7.5, 1.4, 0.22
dt = 0.002
max_tilt_deg, errors = 0.0, []

for step in range(int(T_seg / dt)):
    pd, vd, ad, jd = eval_flat_poly(coeffs, step * dt, T_seg)
    # 1. Outer translational loop + differential-flatness acceleration feedforward
    F_des = -kp * (p - pd) - kv * (v - vd) + m * g * e3 + m * ad
    f_cmd = max(0.0, float(F_des @ (R @ e3)))

    # 2. Construct singularity-free desired attitude R_d in SO(3) (zero desired yaw -> b1_ref = [1, 0, 0])
    b3d = F_des / np.linalg.norm(F_des)
    b2d = np.cross(b3d, np.array([1.0, 0.0, 0.0]))
    b2d /= np.linalg.norm(b2d)
    b1d = np.cross(b2d, b3d)
    Rd = np.column_stack([b1d, b2d, b3d])

    # 3. Extract desired angular velocity omega_d directly from flat Jerk vector jd
    h_omega = (m / max(f_cmd, 1e-3)) * (jd - (b3d @ jd) * b3d)
    omega_d = np.array([-b2d @ h_omega, b1d @ h_omega, 0.0])

    # 4. Lee geometric attitude control law on SO(3)
    e_R = 0.5 * vee(Rd.T @ R - R.T @ Rd)
    e_w = omega - R.T @ Rd @ omega_d
    M_cmd = -kR * e_R - kw * e_w + np.cross(omega, J @ omega)

    # 5. Lie-group exponential attitude integration keeping R strictly orthogonal
    acc = -g * e3 + (f_cmd / m) * (R @ e3)
    domega = np.linalg.solve(J, M_cmd - np.cross(omega, J @ omega))
    p += v * dt
    v += acc * dt
    omega += domega * dt
    ang = np.linalg.norm(omega) * dt
    if ang > 1e-9:
        W = hat(omega * dt / ang)
        R = R @ (np.eye(3) + np.sin(ang) * W + (1.0 - np.cos(ang)) * (W @ W))
    max_tilt_deg = max(max_tilt_deg, np.rad2deg(np.arccos(np.clip(R[2, 2], -1.0, 1.0))))
    errors.append(np.linalg.norm(p - pd))

print(f"Peak bank angle: {max_tilt_deg:.1f} deg | Final 3D error: {errors[-1]*100:.2f} cm | Trajectory RMSE: {np.sqrt(np.mean(np.square(errors)))*100:.2f} cm")
```

## Three-Stage Self-Study & Simulation Roadmap

1. **Weeks 1–3 (Dynamics & $SO(3)$ Geometric Controller in `RotorPy`)**: If you are new to multirotors, audit Vijay Kumar's Coursera *Aerial Robotics* course over one week for 1D/2D/3D mechanics intuition. Then read Lee, Leok & McClamroch's 6-page CDC 2010 paper line by line, install UPenn GRASP Lab's open-source Python simulator **[`RotorPy`](https://github.com/spencerfolk/rotorpy)**, and implement your own `SE3Control` class capable of tracking high-speed figure-eight trajectories and recovering from inverted initial attitudes.
2. **Weeks 4–6 (3D Safe Flight Corridors & Multi-Segment Minimum-Snap QP)**: Read Mellinger & Kumar's ICRA 2011 paper. Build a 3D occupancy-grid A\* front-end that inflates convex axis-aligned **Safe Flight Corridors**, then formulate and solve a multi-segment 7th-order Minimum-Snap QP in `CVXPY` / `OSQP` enforcing $C^3$ waypoint continuity and corridor box inequalities inside `RotorPy` obstacle maps.
3. **Weeks 7–9 (Error-State EKF VIO & Embedded Flight Firmware)**: Implement an Error-State Extended Kalman Filter (ESKF) fusing $250\text{ Hz}$ simulated IMU measurements with $30\text{ Hz}$ camera feature observations. To bridge into real embedded flight code, inspect `controller_mellinger.c` inside the open-source **`Bitcraze Crazyflie`** firmware (a direct C implementation of MEAM 620's controller on an STM32F4!) or fly your planner against **`PX4 Autopilot`** Software-In-The-Loop (SITL).

## Curated Courses, Papers & Open-Source Flight Stacks

- **Introductory Video Course (Prof. Vijay Kumar)**: [UPenn Robotics: Aerial Robotics on Coursera (Free Audit Available)](https://www.coursera.org/learn/robotics-flight)
- **UPenn GRASP Lab Official Python Multirotor Simulator**: [`spencerfolk/rotorpy` — Multirotor Aerodynamics, SE(3) Control, Min-Snap & VIO](https://github.com/spencerfolk/rotorpy)
- **Foundational MEAM 620 Papers**:
    - Taeyoung Lee, Melvin Leok, & N. Harris McClamroch, *"Geometric Tracking Control of a Quadrotor UAV on SE(3)"*, *IEEE CDC*, 2010 ([arXiv:1003.2005 Open Preprint](https://arxiv.org/abs/1003.2005)).
    - Daniel Mellinger & Vijay Kumar, *"Minimum Snap Trajectory Generation and Control for Quadrotors"*, *IEEE ICRA*, 2011.
- **Production Autonomous Drone & Embedded Firmware Repositories**:
    - Agile obstacle-avoidance trajectory planner reference: [ZJU-FAST-Lab/ego-planner](https://github.com/ZJU-FAST-Lab/ego-planner)
    - Embedded C Mellinger/Lee controller on nano-quadrotors: [bitcraze/crazyflie-firmware](https://github.com/bitcraze/crazyflie-firmware) and [PX4 Open-Source Autopilot](https://px4.io/)
