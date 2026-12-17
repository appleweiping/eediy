# ETH Zurich AMR & ROS 2: Autonomous Mobile Robots & Navigation Stack

> - **Institution & Instructors**: ETH Zurich Autonomous Systems Lab (Roland Siegwart, Marco Hutter, Margarita Chli, Davide Scaramuzza)
> - **Prerequisites**: Linear Algebra & 3D Rigid-Body Transforms ($SO(3)$ / $SE(3)$; see [Northwestern ME 449](lynch-modern-robotics.md)), Probability & Bayes Filtering ([MIT 6.041](../math-physics/mit-6041.md)), Feedback Control, Linux Python / C++
> - **Lab & Simulation Stack**: Ubuntu 22.04 / 24.04 (or WSL2) + `ROS 2` (Humble / Jazzy), `Nav2`, `slam_toolbox`, `Gazebo` / `MuJoCo`, `RViz2`
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 85–115 hours (ETHZ AMR lecture series + pure-Python EKF/MCL SLAM implementations + single- and multi-robot `ROS 2` `Nav2` Gazebo projects)

## Course Positioning: Bridging Probabilistic Robotics Theory and Production ROS 2 Autonomy

Countless makers get a differential-drive chassis spinning its wheels with microcontroller PWM and quadrature encoders, only to hit a wall the moment floor tape disappears and the robot must **localize, map an unknown multi-room building, fuse slipping wheel odometry with an IMU and 2D/3D LiDAR, and replan dynamically around moving pedestrians**. Treating `ROS 2` navigation packages as 500-line YAML black boxes leads to endless coordinate-frame and timing bugs; conversely, reading pure SLAM math papers without a real-time middleware and simulation stack leaves algorithms stranded on static benchmarks.

**Autonomous Mobile Robots (AMR)** from ETH Zurich's Autonomous Systems Lab (**Roland Siegwart, Marco Hutter, Margarita Chli, and Davide Scaramuzza**) provides one of the cleanest end-to-end engineering foundations in mobile robotics. We recommend a **dual-loop study methodology** pairing ETHZ's mathematical core with modern **`ROS 2` (`slam_toolbox` + `Nav2` + `Gazebo`)**:

- **Inner Loop (White-Box Python Algorithms)**: Before touching any DDS middleware, write differential/Ackermann midpoint integration, Extended Kalman Filter (EKF) sensor fusion, Monte Carlo particle-filter localization (MCL), A\*, and Dynamic Window Approach (DWA) in 150 lines of pure `NumPy` so every covariance ellipse and motion constraint is crystal clear.
- **Outer Loop (Production `ROS 2` System Integration)**: Master DDS Quality-of-Service (`SensorDataQoS`) profiles, rigid-body transform trees (`tf2`), hardware interfaces (`ros2_control`), layered 2D occupancy costmaps, Behavior-Tree recovery orchestration, and multi-robot namespace isolation.

## End-to-End Mobile Autonomy Architecture

| Autonomy Layer | Core Mathematical Models & Algorithms | Production `ROS 2` Ecosystem Stack |
| :--- | :--- | :--- |
| **Locomotion & Kinematics** | Differential-drive, Ackermann steering & omnidirectional kinematics, non-holonomic lateral slip constraint ($\dot{y}_{\text{body}} = 0$) | `ros2_control` (`diff_drive_controller` / `ackermann_steering_controller`) |
| **Exteroceptive Perception** | LiDAR motion deskewing, RANSAC line/plane extraction, pinhole camera projection, epipolar geometry & Visual Odometry (VO) | `sensor_msgs/LaserScan`, `PointCloud2`, `image_pipeline`, `pointcloud_to_laserscan` |
| **State Estimation & SLAM** | Odometry noise propagation, **asynchronous EKF / UKF fusion**, KLD-adaptive Monte Carlo particle filtering (AMCL), Pose-Graph SLAM | `robot_localization` (`ekf_node`), `nav2_amcl`, `slam_toolbox` |
| **Global & Local Planning** | Configuration-space (C-space) inflation, **A\* / curvature-constrained Hybrid A\*** global search, **DWA & sampling-based MPPI** local trajectory control | `Nav2` (`SmacPlannerHybrid`, `DWBLocalPlanner`, `MPPIController`, `BehaviorTree.CPP`) |

## Battle-Tested ROS 2 Navigation & Multi-Robot Debugging Rules

!!! warning "Four Root Causes Behind 90% of 'Spinning, Ghost-Mapping, Doorframe-Stuck' Robots"
    1. **Broken `tf2` coordinate trees, inverted sensor mounts, or wall-clock vs. sim-time skew**: `ROS 2` strictly enforces **REP-103 / REP-105 right-handed conventions** (`base_link`: $+X$ forward, $+Y$ left, $+Z$ up; standard frame chain `map -> odom -> base_link -> laser_frame`). Mounting a physical LiDAR backwards without setting `yaw = 3.14159` in your URDF—or leaving `use_sim_time: false` on even a single node during a `Gazebo` run—causes laser scans to rotate *with* the chassis in `RViz2` or throw `Extrapolation into the future` drops, smearing walls into unusable ghost maps.
    2. **Double-counting wheel-encoder yaw and IMU yaw rate inside `robot_localization`**: Smooth epoxy floors corrupt differential wheel-odometry heading within seconds during in-place turns. When configuring `ekf_node` to fuse `/odom` and `/imu/data`, feed longitudinal linear velocity $v_x$ from wheel encoders while delegating angular yaw rate $\omega_z$ to a bias-calibrated IMU gyroscope—never fuse both integrated pose and differentiated velocity of the same sensor axis without proper cross-covariance handling.
    3. **Setting Costmap `inflation_radius` equal to `robot_radius`**: Many beginners assume `inflation_radius` defines the collision hitbox, setting it equal to chassis radius. That gives the global A\* planner zero cost incentive to stay away from walls—forcing paths to hug sharp doorframes where a $3\text{ cm}$ controller overshoot triggers lethal-obstacle recovery spins! Keep `footprint` / `robot_radius` true to physical hardware dimensions, and set `inflation_radius` substantially wider (e.g., $0.60\text{–}0.80\text{ m}$ for a $0.25\text{ m}$ robot) so exponential cost decay centers trajectories cleanly down hallways.
    4. **Global `/tf` collisions in multi-robot `ROS 2` deployments**: Spawning two robots in the same `Gazebo` world or Wi-Fi subnet that both publish `odom -> base_link` onto global `/tf` violently tears the transform tree apart. Isolate multi-robot fleets using `PushRosNamespace` together with frame prefixes (`robot1/odom -> robot1/base_link`) or remapped private `/robot1/tf` topics.

Before editing a multi-hundred-line `Nav2` YAML file, run this self-contained `NumPy` script executing **differential-drive midpoint prediction plus range-bearing landmark EKF updates** to watch banana-shaped dead-reckoning uncertainty collapse the instant an exteroceptive beacon measurement arrives:

```python
import numpy as np

def wrap_angle(a: float) -> float:
    return (a + np.pi) % (2.0 * np.pi) - np.pi

def ekf_step(x: np.ndarray, P: np.ndarray, v: float, omega: float, dt: float,
             Q: np.ndarray, landmark: np.ndarray | None = None, z: np.ndarray | None = None, R: np.ndarray | None = None):
    """Propagate [px, py, theta] differential-drive pose and fuse optional [range, bearing] landmark observation."""
    th_mid = x[2] + 0.5 * omega * dt
    x_pred = np.array([
        x[0] + v * np.cos(th_mid) * dt,
        x[1] + v * np.sin(th_mid) * dt,
        wrap_angle(x[2] + omega * dt),
    ])
    F_x = np.array([
        [1.0, 0.0, -v * np.sin(th_mid) * dt],
        [0.0, 1.0,  v * np.cos(th_mid) * dt],
        [0.0, 0.0,  1.0],
    ])
    P_pred = F_x @ P @ F_x.T + Q
    if landmark is None or z is None or R is None:
        return x_pred, P_pred

    dx, dy = landmark[0] - x_pred[0], landmark[1] - x_pred[1]
    q = dx**2 + dy**2
    dist = np.sqrt(q)
    z_hat = np.array([dist, wrap_angle(np.arctan2(dy, dx) - x_pred[2])])
    H = np.array([
        [-dx / dist, -dy / dist,  0.0],
        [ dy / q,    -dx / q,    -1.0],
    ])
    innov = np.array([z[0] - z_hat[0], wrap_angle(z[1] - z_hat[1])])
    S = H @ P_pred @ H.T + R
    K = P_pred @ H.T @ np.linalg.inv(S)
    x_upd = x_pred + K @ innov
    x_upd[2] = wrap_angle(x_upd[2])
    P_upd = (np.eye(3) - K @ H) @ P_pred
    return x_upd, P_upd

rng = np.random.default_rng(42)
x_true = np.zeros(3)
x_est, P_est = np.zeros(3), np.eye(3) * 1e-4
Q_cov, R_cov = np.diag([4e-4, 4e-4, 8e-4]), np.diag([0.05**2, np.deg2rad(2.0)**2])
beacon = np.array([4.0, 2.5])

for step in range(1, 61):
    v_cmd, w_cmd, dt = 0.5, 0.12, 0.1
    x_true = np.array([
        x_true[0] + v_cmd * np.cos(x_true[2] + 0.5 * w_cmd * dt) * dt,
        x_true[1] + v_cmd * np.sin(x_true[2] + 0.5 * w_cmd * dt) * dt,
        wrap_angle(x_true[2] + w_cmd * dt),
    ])
    v_enc, w_enc = v_cmd + rng.normal(0, 0.04), w_cmd + rng.normal(0, 0.05)
    if step % 20 == 0:
        dx, dy = beacon[0] - x_true[0], beacon[1] - x_true[1]
        z_meas = np.array([
            np.hypot(dx, dy) + rng.normal(0, 0.05),
            wrap_angle(np.arctan2(dy, dx) - x_true[2] + rng.normal(0, np.deg2rad(2.0))),
        ])
        x_est, P_est = ekf_step(x_est, P_est, v_enc, w_enc, dt, Q_cov, beacon, z_meas, R_cov)
        mode = "OBS_UPDATE"
    else:
        x_est, P_est = ekf_step(x_est, P_est, v_enc, w_enc, dt, Q_cov)
        mode = "PRED_ONLY "
    if step in (19, 20, 59, 60):
        pos_err = np.linalg.norm(x_est[:2] - x_true[:2])
        sigma_xy = np.sqrt(P_est[0, 0] + P_est[1, 1])
        print(f"Step {step:02d} [{mode}] | True XY error: {pos_err:.3f} m | 1-sigma uncertainty: {sigma_xy:.3f} m")
```

## Three-Stage Self-Study Execution Plan

1. **Stage 1 — From-Scratch Python Algorithms (Weeks 1–3)**: Work through ETHZ AMR lecture notes on non-holonomic kinematics, laser/camera models, Markov/EKF localization, and path planning. Implement particle-filter localization, A\* / Hybrid A\*, and Dynamic Window Approach (DWA) in pure Python (using `PythonRobotics` only as a post-implementation reference). To dive deeper into loop-closure pose-graph solvers, pair directly with **[Uni Bonn Stachniss LiDAR/Visual Odometry & Graph SLAM](stachniss-slam.md)**.
2. **Stage 2 — ROS 2 Core, Sensor QoS & `tf2` Verification (Weeks 4–5)**: Set up Ubuntu 24.04 (`ROS 2 Jazzy`) or 22.04 (`ROS 2 Humble`), master Best-Effort vs. Reliable `SensorDataQoS` matching, build a custom differential or Ackermann robot `Xacro/URDF` equipped with simulated LiDAR and IMU in `Gazebo`, and validate a warning-free transform tree via `ros2 run tf2_tools view_frames`.
3. **Stage 3 — `slam_toolbox`, `Nav2` MPPI & Full-Stack Autonomy Projects (Weeks 6–8)**:
    - Map a multi-room indoor environment asynchronously with `slam_toolbox`, serialize the pose-graph map, and benchmark `Nav2` using `SmacPlannerHybrid` paired with sampling-based **`MPPIController`** through tight doorways and moving obstacles;
    - Study complete multi-module system integration and autonomous exploration architecture using the open-source reference repository **[appleweiping/Autonomous-Robotics-Project](https://github.com/appleweiping/Autonomous-Robotics-Project)** to see how perception, localization, state-machine task scheduling, and navigation launch configurations fit together cleanly.

!!! tip "Low-Cost Hardware-in-the-Loop Bridge"
    Even before purchasing a mobile chassis, you can flash `micro-ROS` onto a USD 10 **ESP32-S3 or STM32 Nucleo board** (from the [Embedded Systems Chapter](../embedded/index.md)) wired to a physical BMI088/MPU6050 IMU, streaming live gyroscope packets over UDP/serial straight into `robot_localization` inside WSL2 or Ubuntu.

## Curated Textbooks & Open-Source Stack Links

- **ETH Zurich Official Course Portal**: [ETHZ ASL — Autonomous Mobile Robots Lecture Materials](https://asl.ethz.ch/education/lectures/autonomous_mobile_robots.html)
- **Core Reference Textbooks**:
    - Roland Siegwart, Illah R. Nourbakhsh, & Davide Scaramuzza, *Introduction to Autonomous Mobile Robots* (2nd Edition, MIT Press)—integrates locomotion mechanics, sensor physics, probabilistic localization, and planning into one cohesive volume.
    - Sebastian Thrun, Wolfram Burgard, & Dieter Fox, *Probabilistic Robotics* (MIT Press)—the standard theoretical treatment of Bayes filters, motion/beam models, EKF-SLAM, FastSLAM, and Monte Carlo localization.
- **Robotics Middleware, Navigation & Full-Stack Project Repositories**:
    - [ROS 2 Official Documentation](https://docs.ros.org/) and [Nav2 Navigation Stack Documentation](https://docs.nav2.org/)
    - [`slam_toolbox` Lifelong Mapping & Localization](https://github.com/SteveMacenski/slam_toolbox)
    - End-to-end autonomous robotics integration reference: [appleweiping/Autonomous-Robotics-Project](https://github.com/appleweiping/Autonomous-Robotics-Project)
    - [Gazebo Robotics Simulator](https://gazebosim.org/) and pure-Python algorithm reference [AtsushiSakai/PythonRobotics](https://github.com/AtsushiSakai/PythonRobotics)
