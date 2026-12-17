# ETH Zurich AMR & ROS 2: Autonomous Mobile Robots & Navigation Stack

> - **Institution & Instructors**: ETH Zurich Autonomous Systems Lab (Roland Siegwart, Marco Hutter, Margarita Chli, Davide Scaramuzza)
> - **Prerequisites**: Linear Algebra & 3D Rigid-Body Transforms (`SO(3)` / `SE(3)`), Probability & Bayes Filtering, Feedback Control, Linux Python / C++
> - **Lab & Simulation Stack**: Ubuntu / WSL2 + `ROS 2` (Jazzy / Humble), `Nav2`, `slam_toolbox`, `Gazebo` / `MuJoCo`, `RViz2`
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 85–115 hours (ETHZ AMR lecture series + pure-Python EKF/MCL SLAM implementations + full ROS 2 `Nav2` Gazebo project)

## Course Positioning: Bridging Probabilistic Robotics Theory and Production ROS 2 Autonomy

Countless makers get a differential-drive robot spinning its wheels with microcontroller PWM and wheel encoders, only to hit a wall the moment floor tape disappears and the robot must **localize, map an unknown indoor building, fuse slipping wheel odometry with an IMU and 2D/3D LiDAR, and replan dynamically around moving obstacles**. Treating `ROS 2` packages as mysterious YAML black boxes leads to endless coordinate-frame bugs; reading pure SLAM math papers without a simulation stack leaves algorithms stranded on paper.

**Autonomous Mobile Robots (AMR)** from ETH Zurich's renowned Autonomous Systems Lab (**Roland Siegwart, Davide Scaramuzza, Marco Hutter, and Margarita Chli**) provides the cleanest end-to-end engineering foundation in mobile robotics. Pairing ETHZ's mathematical framework with hands-on implementation in **pure Python first, followed by full-stack `ROS 2` (`slam_toolbox` + `Nav2` + `Gazebo`)**, turns probabilistic robotics into muscle memory.

## End-to-End Autonomy Architecture

| Autonomy Layer | Core Mathematical Models & Algorithms | Production `ROS 2` Ecosystem Stack |
| :--- | :--- | :--- |
| **Locomotion & Kinematics** | Differential-drive, Ackermann steering & omnidirectional kinematics, non-holonomic constraints | `ros2_control` (`diff_drive_controller` / `ackermann_steering_controller`) |
| **Exteroceptive Perception** | LiDAR scan deskewing, RANSAC line/plane extraction, pinhole camera geometry & Visual Odometry (VO) | `sensor_msgs/LaserScan`, `PointCloud2`, `image_pipeline` |
| **State Estimation & SLAM** | Odometry motion models, **EKF / UKF sensor fusion**, Monte Carlo particle filtering (AMCL), Pose-Graph SLAM | `robot_localization`, `nav2_amcl`, `slam_toolbox` |
| **Global & Local Planning** | C-space obstacle inflation, **A\* / Hybrid A\*** global search, **DWA & MPPI** sampling-based local control | `Nav2` (`SmacPlannerHybrid`, `DWBLocalPlanner`, `MPPIController`) |

## Battle-Tested ROS 2 Navigation & SLAM Debugging Rules

!!! danger "The Three Root Causes Behind 90% of 'Spinning, Ghost-Mapping, Wall-Crashing' Robots"
    1. **Broken `tf2` coordinate trees, inverted sensor frames, or clock skew**: `ROS 2` enforces **REP-103 / REP-105 right-handed conventions** (`base_link`: `+X` forward, `+Y` left, `+Z` up; standard chain `map -> odom -> base_link -> laser_frame`). Mounting a LiDAR backwards without setting `yaw = π` in your URDF—or forgetting `use_sim_time: true` across Gazebo nodes—causes laser scans to rotate *with* the chassis in `RViz2`, smearing walls into unusable ghost maps!
    2. **Over-trusting wheel-encoder yaw during skid/turn maneuvers**: Floor slip corrupts differential wheel heading within seconds. When fusing wheel odometry and an IMU inside `robot_localization`, rely on the calibrated IMU gyroscope for yaw rate (`vyaw`) rather than double-counting noisy differential-wheel heading integration.
    3. **Confusing `robot_radius` with Costmap `inflation_radius`**: Setting `inflation_radius == robot_radius` gives the global A* planner zero clearance preference away from walls—forcing paths to hug doorframes where minor tracking overshoot triggers collision recovery spins. Keep `footprint` / `robot_radius` true to hardware dimensions, and set `inflation_radius` substantially wider so exponential cost decay naturally centers trajectories down hallways.

Before launching a 500-line `Nav2` YAML configuration, verify differential-drive midpoint integration and **EKF Jacobian covariance propagation** in 20 lines of pure `NumPy` to see how heading variance `σ_θ^2` stretches cross-track uncertainty into a banana-shaped contour:

```python
import numpy as np

def diff_drive_ekf_predict(x: np.ndarray, P: np.ndarray, v: float, omega: float, dt: float, Q: np.ndarray):
    """Propagate [px, py, theta] pose and 3x3 covariance P for differential-drive midpoint kinematics."""
    th_mid = x[2] + 0.5 * omega * dt
    x_next = x + np.array([v * np.cos(th_mid) * dt, v * np.sin(th_mid) * dt, omega * dt])
    F_x = np.array([
        [1.0, 0.0, -v * np.sin(th_mid) * dt],
        [0.0, 1.0,  v * np.cos(th_mid) * dt],
        [0.0, 0.0,  1.0],
    ])
    return x_next, F_x @ P @ F_x.T + Q

pose, cov = np.zeros(3), np.eye(3) * 1e-4
for _ in range(50):
    pose, cov = diff_drive_ekf_predict(pose, cov, v=0.6, omega=0.15, dt=0.1, Q=np.diag([1e-4, 1e-4, 5e-4]))
print("Dead-reckoned pose (5s):", np.round(pose, 3), "| XY 1-sigma (m):", np.round(np.sqrt(np.diag(cov)[:2]), 3))
```

## Three-Stage Self-Study Execution Plan

1. **Stage 1 — From-Scratch Python Algorithms (Weeks 1–3)**: Work through ETHZ AMR lectures on kinematics, sensor models, Markov/EKF localization, SLAM, and path planning. Implement 2D EKF-SLAM, particle-filter localization, A*, and Dynamic Window Approach (DWA) in pure Python (using `PythonRobotics` only as a post-implementation reference).
2. **Stage 2 — ROS 2 Core, URDF & `tf2` Mastery (Weeks 4–5)**: Set up Ubuntu 24.04 (`ROS 2 Jazzy`) or 22.04 (`ROS 2 Humble`), build a custom differential or Ackermann robot URDF with simulated LiDAR + IMU in `Gazebo`, and verify a warning-free transform tree via `ros2 run tf2_tools view_frames`.
3. **Stage 3 — Full-Stack `slam_toolbox` & `Nav2` Deployment (Weeks 6–8)**: Map a multi-room Gazebo environment asynchronously with `slam_toolbox`, then benchmark `Nav2` using `SmacPlannerHybrid` paired with sampling-based **`MPPIController`** through tight doorways and dynamic obstacles.

## Curated Textbooks & Open-Source Stack Links

- **ETH Zurich Official Course Portal**: [ETHZ ASL — Autonomous Mobile Robots Lecture Materials](https://asl.ethz.ch/education/lectures/autonomous_mobile_robots.html)
- **Essential Textbooks**:
    - Roland Siegwart, Illah R. Nourbakhsh, & Davide Scaramuzza, *Introduction to Autonomous Mobile Robots* (2nd Edition, MIT Press)
    - Sebastian Thrun, Wolfram Burgard, & Dieter Fox, *Probabilistic Robotics* (MIT Press)—the definitive treatise on Bayes filters, EKF/FastSLAM, and AMCL.
- **Robotics Middleware & Simulation References**:
    - [ROS 2 Official Documentation](https://docs.ros.org/) and [Nav2 Navigation Stack Documentation](https://docs.nav2.org/)
    - [Gazebo Simulator](https://gazebosim.org/) and [MuJoCo Physics Engine](https://mujoco.org/)
    - Pure-Python algorithm reference suite: [AtsushiSakai/PythonRobotics](https://github.com/AtsushiSakai/PythonRobotics)
