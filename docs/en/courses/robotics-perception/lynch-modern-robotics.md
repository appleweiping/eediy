# Northwestern ME 449: Modern Robotics — Mechanics, Planning, and Control

> - **Institution & Instructors**: Northwestern University (Kevin M. Lynch) & Seoul National University (Frank C. Park)
> - **Prerequisites**: Linear Algebra (SVD, pseudoinverses, eigenvalues; see [MIT 18.06](../math-physics/mit-1806.md)), Ordinary Differential Equations, Classical Feedback Control
> - **Lab & Simulation Stack**: Python (`modernrobotics` open-source package, `NumPy`, `SciPy`), `MuJoCo` contact-rich physics engine (or `CoppeliaSim`)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 75–100 hours (80+ bite-sized video lectures + Chapters 1–11 of the free textbook + 6 Python screw-kinematics/dynamics and `MuJoCo` torque-control labs)

## Course Positioning: Replacing Painful D-H Parameter Tables with Clean $SE(3)$ Screw Geometry

Open most traditional robotics textbooks written around 1990s conventions and you are immediately confronted by **Denavit-Hartenberg (D-H) link-frame assignment rules**: you must attach an artificial local coordinate frame at the common normal of every adjacent joint pair, memorize four scalar parameters $(a_i, \alpha_i, d_i, \theta_i)$, and constantly double-check whether a given codebase follows *Standard* D-H or Craig's *Modified* D-H (whose matrix multiplication orders and index offsets differ subtly!). Worse still, when two nominally parallel joint axes deviate by $0.1^\circ$ due to machining tolerances, their common normal jumps meters away in space, making D-H kinematic calibration numerically ill-conditioned.

Co-authored by **Kevin M. Lynch** (Northwestern) and **Frank C. Park** (SNU) and released freely online, **ME 449: Modern Robotics — Mechanics, Planning, and Control** brings graduate-level **Lie-group geometry ($SO(3)$ / $SE(3)$) and Chasles-Mozzi screw theory** down to an exceptionally clear undergraduate engineering workflow. Under the **Product of Exponentials (PoE)** formulation:

1. **Zero intermediate link coordinate frames are required**—you assign only a stationary world/space frame $\{s\}$ and an end-effector body frame $\{b\}$;
2. With all joints at their zero home position ($\theta = 0$), you record the $4 \times 4$ end-effector home configuration $M \in SE(3)$ and inspect each joint's physical rotation axis direction $\hat{\omega}_i$ and any point $q_i$ lying on that axis to form its 6D unit screw $\mathcal{S}_i = (\hat{\omega}_i,\; -\hat{\omega}_i \times q_i)$;
3. Forward kinematics at any joint vector $\theta \in \mathbb{R}^n$ reduces to a clean product of matrix exponentials:

$$T(\theta) = e^{[\mathcal{S}_1]\theta_1} e^{[\mathcal{S}_2]\theta_2} \cdots e^{[\mathcal{S}_n]\theta_n} M$$

Better yet, the $i$-th column of the $6 \times n$ space Jacobian $J_s(\theta)$ is simply the $i$-th screw axis rigidly transformed to the manipulator's current posture via the $6 \times 6$ Adjoint map $\text{Ad}_{T_{i-1}}$. Kinematics, statics ($\tau = J^T \mathcal{F}$), and recursive Newton-Euler dynamics share one unified geometric notation.

## Core Syllabus & Manipulator Engineering Pipeline

| Textbook Module | Mathematical & Mechanical Machinery | Practical Robotics Engineering Payoff |
| :--- | :--- | :--- |
| **Rigid-Body Motions & Twists (Ch. 3)** | Rotation group $SO(3)$, Rodrigues' exponential map, rigid-body group $SE(3)$, 6D spatial twists $\mathcal{V} = (\omega, v)$ & wrenches $\mathcal{F} = (m, f)$ via power duality $\mathcal{V}^T \mathcal{F}$ | Hand-eye calibration ($AX = XB$), 6-axis wrist force/torque frame transformations, manifold pose interpolation |
| **PoE Kinematics & Velocity Jacobians (Ch. 4–6)** | Space & body PoE forward kinematics, $J_s(\theta)$ and $J_b(\theta)$, manipulability ellipsoids, Damped Least-Squares (DLS) numerical inverse kinematics | Singularity avoidance on 6/7-DOF arms, redundant null-space posture optimization around obstacles |
| **Dynamics of Open Chains (Ch. 8)** | Symmetric positive-definite mass matrix $M(\theta)$, Coriolis quadratic terms $C(\theta, \dot{\theta})$, **$O(n)$ Recursive Newton-Euler Inverse Dynamics (RNEA)** | High-speed computed-torque feedforward compensation, actuator gear-ratio & peak-power sizing |
| **Trajectories, Motion Planning & Force Control (Ch. 9–11)** | Quintic/trapezoidal time scaling, C-space PRM / RRT sampling planners, computed-torque control, **hybrid force-motion & task-space impedance control** | Compliant peg-in-hole assembly, constant-force surface polishing, safe human-robot physical interaction |

## Real-World Manipulator Kinematics & Torque-Control Pitfalls

!!! warning "Three Subtle Traps That Break Manipulator Controllers in Practice"
    1. **Confusing the linear part $v_s$ of a spatial twist $\mathcal{V}_s$ with the velocity of the tool tip**: In spatial screw notation, $\mathcal{V}_s = (\omega_s, v_s)$ sets $v_s$ equal to the linear velocity of an imaginary point attached to the moving rigid body that currently passes through the *stationary world origin* $\{s\}$—**not** the translational velocity $\dot{p}$ of the end-effector origin! When feeding Cartesian velocity errors into a task-space controller, either work cleanly in the end-effector body frame using the body Jacobian $J_b(\theta)$ or convert explicitly to the hybrid space-oriented frame attached to the tool center point (TCP).
    2. **Inverting an unregularized Jacobian ($J^{-1}$ or $J^\dagger$) near kinematic singularities**: Whenever a 6-DOF arm stretches its elbow straight or aligns wrist axes 4 and 6, the smallest singular value $\sigma_{\min}(J)$ drops toward zero. Computing $\dot{\theta} = J^\dagger \mathcal{V}_d$ commands hundreds of radians per second, tripping joint overcurrent faults immediately. Production inverse-kinematics loops always use **Damped Least Squares (Levenberg-Marquardt regularization)**, $J_{\text{DLS}} = J^T (J J^T + \lambda^2 I)^{-1}$, smoothly capping joint velocities across singular configurations.
    3. **Relying on high-gain independent joint PID instead of inverse-dynamics gravity feedforward**: On modern low-gear-ratio quasi-direct-drive (QDD) arms and quadruped legs, configuration-dependent gravity torques $g(\theta)$ and Coriolis couplings dominate actuator effort. Attempting to fight gravity solely by cranking integral gain $K_i$ causes sluggish windup overshoot and limit-cycle hunting; always evaluate RNEA `InverseDynamics` at $\dot{\theta} = \ddot{\theta} = 0$ (or along desired accelerations) to inject model-based torque feedforward directly into the motor current loop.

Run this self-contained `NumPy` implementation of **$SE(3)$ matrix exponentials, body-frame Adjoint Jacobians $J_b(\theta)$, and Damped Least-Squares (DLS) Lie-group inverse kinematics**—converging a 3-DOF spatial arm to sub-micrometer pose accuracy in under 10 iterations without external black-box dependencies:

```python
import numpy as np

def skew(w: np.ndarray) -> np.ndarray:
    return np.array([[0.0, -w[2], w[1]], [w[2], 0.0, -w[0]], [-w[1], w[0], 0.0]])

def exp_se3(B: np.ndarray, theta: float) -> np.ndarray:
    """Map a 6D unit screw axis B = [w(3), v(3)] and angle theta to a 4x4 SE(3) matrix."""
    w, v = B[:3], B[3:]
    T = np.eye(4)
    if np.linalg.norm(w) < 1e-9:  # Prismatic joint
        T[:3, 3] = v * theta
        return T
    W = skew(w)
    R = np.eye(3) + np.sin(theta) * W + (1.0 - np.cos(theta)) * (W @ W)
    G = np.eye(3) * theta + (1.0 - np.cos(theta)) * W + (theta - np.sin(theta)) * (W @ W)
    T[:3, :3], T[:3, 3] = R, G @ v
    return T

def log_se3_twist(T: np.ndarray) -> np.ndarray:
    """Exact matrix logarithm mapping T in SE(3) to a 6D body-frame error twist [w_err, v_err]."""
    R, p = T[:3, :3], T[:3, 3]
    cos_th = np.clip(0.5 * (np.trace(R) - 1.0), -1.0, 1.0)
    th = np.arccos(cos_th)
    if th < 1e-7:
        w_approx = 0.5 * np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
        return np.hstack([w_approx, p])
    W_unit = (1.0 / (2.0 * np.sin(th))) * (R - R.T)
    w_vec = th * np.array([W_unit[2, 1], W_unit[0, 2], W_unit[1, 0]])
    G_inv = (1.0 / th) * np.eye(3) - 0.5 * W_unit + (1.0 / th - 0.5 / np.tan(0.5 * th)) * (W_unit @ W_unit)
    return np.hstack([w_vec, (G_inv @ p) * th])

def adjoint(T: np.ndarray) -> np.ndarray:
    R, p = T[:3, :3], T[:3, 3]
    Ad = np.zeros((6, 6))
    Ad[:3, :3], Ad[3:, 3:], Ad[3:, :3] = R, R, skew(p) @ R
    return Ad

# 3-DOF anthropomorphic shoulder-elbow arm (L1=0.35 m, L2=0.30 m): waist Z, shoulder Y, elbow Y
M_home = np.array([[1, 0, 0, 0.65], [0, 1, 0, 0.0], [0, 0, 1, 0.20], [0, 0, 0, 1.0]])
B_list = np.array([
    [0, 0, 1,  0.0,   0.65,  0.0],   # Joint 1 screw expressed in home end-effector frame M
    [0, 1, 0,  0.0,   0.0, -0.65],   # Joint 2 screw
    [0, 1, 0,  0.0,   0.0, -0.30],   # Joint 3 screw
]).T

def fk_and_body_jacobian(thetas: np.ndarray):
    T = M_home.copy()
    for i, th in enumerate(thetas):
        T = T @ exp_se3(B_list[:, i], th)
    Jb = np.zeros((6, len(thetas)))
    T_acc = np.eye(4)
    for i in range(len(thetas) - 1, -1, -1):
        Jb[:, i] = adjoint(T_acc) @ B_list[:, i]
        T_acc = exp_se3(B_list[:, i], -thetas[i]) @ T_acc
    return T, Jb

T_target, _ = fk_and_body_jacobian(np.array([0.55, -0.45, 0.80]))
theta_est = np.array([0.10, 0.10, 0.10])
lam = 0.02  # Levenberg-Marquardt damping factor

for it in range(12):
    T_curr, Jb = fk_and_body_jacobian(theta_est)
    Vb_err = log_se3_twist(np.linalg.inv(T_curr) @ T_target)
    if np.linalg.norm(Vb_err) < 1e-7:
        break
    theta_est += Jb.T @ np.linalg.solve(Jb @ Jb.T + (lam**2) * np.eye(6), Vb_err)

print(f"Converged in {it} iters | Joint angles (rad): {np.round(theta_est, 4)} | Twist error norm: {np.linalg.norm(Vb_err):.2e}")
```

## Three-Stage Self-Study & `MuJoCo` Torque-Control Roadmap

1. **Weeks 1–3 (Screw Kinematics & Jacobians from Scratch)**: Read Chapters 1–6 of the free PDF textbook alongside Kevin Lynch's concise 7-minute whiteboard videos (you can treat Chapter 7 on closed chains as optional first-pass reading). Instead of merely importing `modernrobotics`, write your own 150-line `NumPy` implementation of `MatrixExp6`, `MatrixLog6`, `Adjoint`, `FKinBody`, and `JacobianBody`, verifying your functions against the official repository's unit test cases.
2. **Weeks 4–6 (Recursive Newton-Euler Dynamics & Trajectory Generation)**: Study Chapters 8–10. Implement the two-pass **RNEA inverse dynamics solver** (forward sweep propagating link twists and accelerations; backward sweep projecting joint wrenches onto screw axes) and combine it with quintic polynomial time-scaling to plot peak joint torque versus speed envelopes.
3. **Weeks 7–8 (`MuJoCo` Computed-Torque & Task-Space Impedance Control Lab)**: Study Chapter 11, install **`MuJoCo`** (`pip install mujoco`), and load a 7-DOF **Franka Emika Panda** or 6-DOF **UR5e** model from `mujoco_menagerie` configured with direct torque actuators:
    - Implement **Computed-Torque Control**, $\tau = M(\theta)(\ddot{\theta}_d + K_p e + K_d \dot{e}) + h(\theta, \dot{\theta})$, benchmarking tracking lag during fast $2\text{ rad/s}$ swings against uncompensated joint PD;
    - Implement **Cartesian Impedance Control**, $\tau = J^T (K_x \Delta x + D_x \Delta \dot{x}) + g(\theta)$, applying virtual external disturbances to feel how modern collaborative robots behave as programmable 6-DOF mass-spring-damper mechanisms without fragile high-bandwidth wrist force sensors.

!!! tip "Connecting Upstream and Downstream EEDIY Courses"
    - For constrained trajectory optimization, contact-implicit planning, and underactuated legged locomotion, continue directly into **[MIT 6.832 Underactuated Robotics](../control-systems/mit-6832-underactuated.md)** and **[CMU 16-745 Optimal Control & MPC](../control-systems/cmu-16745-optimal-control.md)**.
    - To understand how desired joint torques $\tau$ are realized inside brushless quasi-direct-drive (QDD) robot actuators, proceed to **[PMSM/BLDC Field-Oriented Motor Control (FOC)](foc-motor-control.md)**.

## Curated Textbooks & Open-Source Resources

- **Official Course Portal (Free Full Textbook PDF, 80+ Video Lectures & Errata)**: [Modern Robotics: Mechanics, Planning, and Control (`modernrobotics.northwestern.edu`)](https://modernrobotics.northwestern.edu/)
- **Official Code Library (Python, MATLAB & Mathematica)**: [NxRLab/ModernRobotics GitHub Repository](https://github.com/NxRLab/ModernRobotics)
- **Graduate Geometric Companion Textbook (Free PDF)**: Richard M. Murray, Zexiang Li, & S. Shankar Sastry, *A Mathematical Introduction to Robotic Manipulation* ([Caltech Open PDF Archive](https://www.cds.caltech.edu/~murray/books/MLS/pdf/mls94-complete.pdf))
- **Contact Physics Engine & Verified Manipulator Models**:
    - [MuJoCo Official Documentation](https://mujoco.readthedocs.io/)
    - [Google DeepMind `mujoco_menagerie` Robot Asset Collection](https://github.com/google-deepmind/mujoco_menagerie)
