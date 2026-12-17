# Robotics Kinematics, SLAM Perception & Motor FOC Guide

Classical and modern control courses routinely abstract a physical machine into $\dot{x} = Ax + Bu$, implicitly assuming that the full state vector $x$ arrives noise-free from ideal sensors and that every joint actuator instantly delivers whatever generalized torque $\tau$ the controller requests. The moment you bolt together a 6-DOF serial manipulator, an indoor wheeled robot, or a carbon-fiber quadrotor, physical reality pushes back on three distinct fronts:

1. **Non-Euclidean Rigid-Body Geometry**: Three-dimensional rotations live on the curved Lie group $SO(3)$, not $\mathbb{R}^3$. Naively differentiating Euler angles or linearly interpolating attitudes fails catastrophically at gimbal-lock singularities and aggressive tilt angles.
2. **GPS-Denied Spatial Perception & Drift**: Wheel encoders slip and MEMS gyroscopes drift within seconds. Operating autonomously inside unknown warehouses, tunnels, or forests requires fusing exteroceptive LiDAR or camera geometry with inertial motion via **Simultaneous Localization and Mapping (SLAM)** and sparse nonlinear graph optimization.
3. **Electromagnetic Actuation at the Copper Level**: A microcontroller PWM duty cycle is not a torque source. Turning desired joint torques $\tau_{\text{cmd}}$ into low-ripple mechanical force demands microsecond-level 3-phase current sensing and **Field-Oriented Control (FOC)** across coupled stator windings.

This chapter curates **5 tightly integrated courses and open-source engineering stacks** spanning **$SE(3)$ screw kinematics and dynamics $\rightarrow$ full-stack ROS 2 mobile robot autonomy $\rightarrow$ LiDAR/visual odometry and pose-graph SLAM $\rightarrow$ quadrotor differential-flatness planning and $SO(3)$ geometric flight control $\rightarrow$ PMSM/BLDC motor Field-Oriented Control**.

---

## Chapter Course Comparison Matrix

| Course / Curriculum | Core Engineering Problem Solved | Primary Mathematical Machinery | Lab & Open-Source Software Stack | Prerequisites & Difficulty |
| :--- | :--- | :--- | :--- | :--- |
| **[Northwestern ME 449 · Modern Robotics](lynch-modern-robotics.md)** | Multi-DOF manipulator forward/inverse kinematics, velocity Jacobian singularities, recursive Newton-Euler dynamics & impedance control | Lie groups $SO(3)$ / $SE(3)$, screw theory Product of Exponentials (PoE), space/body Jacobians | Python `modernrobotics` library + `MuJoCo` closed-loop torque simulation | Linear Algebra, ODEs (🌟🌟🌟🌟) |
| **[ETHZ AMR & ROS 2 · Autonomous Mobile Robots](ethz-amr-ros2.md)** | Wheeled non-holonomic kinematics, multi-sensor EKF fusion, occupancy costmaps & full-stack dynamic obstacle navigation | Differential/Ackermann kinematics, EKF / particle-filter AMCL, A\* / Hybrid A\* & MPPI local control | Ubuntu / WSL2 + `ROS 2` (Humble/Jazzy) + `Nav2` + `slam_toolbox` + `Gazebo` | Probability, Feedback Control, Linux C++/Python (🌟🌟🌟🌟) |
| **[Uni Bonn Stachniss · Photogrammetry & Graph SLAM](stachniss-slam.md)** | Point-cloud & visual feature registration, loop-closure outlier rejection & globally consistent nonlinear pose-graph optimization | EKF-SLAM covariance scaling, Rao-Blackwellized FastSLAM, ICP, Gauss-Newton / LM sparse solver $H\Delta x = -b$ | From-scratch Python ICP & sparse 2D/3D pose-graph optimizer, `KISS-ICP`, `Ceres` / `GTSAM` | Sparse Linear Algebra, Bayesian Estimation (🌟🌟🌟🌟🌟) |
| **[UPenn MEAM 620 · Quadrotor Dynamics & $SO(3)$ Control](upenn-quadrotor-autonomy.md)** | Aggressive agile flight through cluttered corridors without Euler singularities or non-convex trajectory bottlenecks | Differential flatness, Minimum-Snap Quadratic Programming (QP), Lee geometric tracking control on $SO(3)$ | Python `CVXPY` / `SciPy` trajectory planner + `RotorPy` 3D $SE(3)$ flight simulator | Multivariable Calculus, Convex QP, Lyapunov Stability (🌟🌟🌟🌟🌟) |
| **[PMSM/BLDC FOC · Field-Oriented Motor Control](foc-motor-control.md)** | High-bandwidth torque control of 3-phase permanent-magnet motors, DC-bus utilization & sensorless rotor flux tracking | Clarke ($abc \to \alpha\beta$) & Park ($\alpha\beta \to dq$) transforms, Space-Vector PWM (SVPWM), flux/sliding-mode observers | Python discrete-time inverter+PMSM simulator + `SimpleFOC` + STM32 / low-voltage bench rig | AC Circuits, PI Loop Shaping, Basic Magnetics (🌟🌟🌟🌟) |

---

## Why This Sequence Beats Ad-Hoc Package Tweaking

1. **Skip Painful Denavit-Hartenberg (D-H) Coordinate Gymnastics for Unified $SE(3)$ Geometry**: Legacy robotics courses burn weeks forcing students to memorize four conflicting conventions of standard versus modified D-H link frames—which still suffer ill-conditioned jumps when two nearly parallel axes misalign by $0.1^\circ$. Northwestern's [ME 449 (Modern Robotics)](lynch-modern-robotics.md) formulates forward kinematics, space/body Jacobians, and dynamics directly via the **Product of Exponentials (PoE)** on $SE(3)$. You define only a base frame, a tool frame, and screw axes at the home position—the exact same Lie-group perturbation language used downstream in [Stachniss Graph SLAM](stachniss-slam.md) and [UPenn $SO(3)$ Flight Control](upenn-quadrotor-autonomy.md).
2. **Write the 100-Line Numerical Core Before Launching 500-Line ROS 2 YAML Stacks**: Engineers who only tweak `ROS 2` launch parameters get stuck whenever `tf2` extrapolates or a false loop closure warps a map; researchers who only derive equations on paper stumble over sensor QoS policies and costmap inflation radii. Writing pure-Python PoE inverse kinematics, ICP registration, and sparse Gauss-Newton pose-graph optimization first makes production stacks like `Nav2` and `slam_toolbox` completely transparent.
3. **Close the Hardware Loop Down to Stator Phase Currents**: High-level whole-body MPC and impedance controllers ([MIT 6.832](../control-systems/mit-6832-underactuated.md) / [CMU 16-745](../control-systems/cmu-16745-optimal-control.md)) are only as good as the actuator's torque-tracking bandwidth. [PMSM/BLDC Field-Oriented Control](foc-motor-control.md) demystifies how quasi-direct-drive (QDD) robot actuators decouple flux current $i_d = 0$ from quadrature torque current $i_q$ at $20\text{–}40\text{ kHz}$ switching rates.

---

## Suggested Study Tracks by Engineering Focus

- **Robotic Manipulation & Legged Actuation Track**: [Northwestern ME 449 Modern Robotics](lynch-modern-robotics.md) $\rightarrow$ [PMSM/BLDC FOC Motor Control](foc-motor-control.md) $\rightarrow$ pair with [CMU 16-745 Optimal Control & MPC](../control-systems/cmu-16745-optimal-control.md) in `MuJoCo` for compliant contact control.
- **Autonomous Ground Vehicles & Spatial Mapping Track**: [ETHZ AMR & ROS 2 Navigation](ethz-amr-ros2.md) $\rightarrow$ [Uni Bonn Stachniss LiDAR/Visual Odometry & Graph SLAM](stachniss-slam.md) $\rightarrow$ dive into production C++ codebases (`KISS-ICP`, `slam_toolbox`, `LIO-SAM`).
- **Autonomous Drones & Aerial Robotics Track**: [Northwestern ME 449](lynch-modern-robotics.md) (Chapter 3 on $SO(3)$ exponential coordinates) $\rightarrow$ [UPenn MEAM 620 Quadrotor $SO(3)$ Control & Minimum-Snap Planning](upenn-quadrotor-autonomy.md) $\rightarrow$ [Uni Bonn Stachniss SLAM](stachniss-slam.md) for visual-inertial odometry (VIO).
