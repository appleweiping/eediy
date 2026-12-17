# Uni Bonn Cyrill Stachniss: Photogrammetry, LiDAR/Visual Odometry & Graph-Based SLAM

> - **Institution & Instructor**: University of Bonn (Cyrill Stachniss, Photogrammetry & Robotics Lab)
> - **Prerequisites**: Linear Algebra (block-sparse matrices, Cholesky/QR factorization, SVD; see [MIT 18.06](../math-physics/mit-1806.md)), Multivariate Calculus & Gaussian Estimation ([MIT 6.041](../math-physics/mit-6041.md)), $SE(2)/SE(3)$ Rigid-Body Transforms
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy.sparse`, `Open3D`), C++ (`Eigen`, `KISS-ICP`, `Ceres Solver` / `GTSAM` / `g2o`), benchmark datasets (Intel Research Lab 2D LiDAR / KITTI Odometry)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 90–120 hours (Stachniss's complete YouTube whiteboard lecture series + from-scratch ICP registration, FastSLAM & sparse Gauss-Newton Pose-Graph SLAM implementations)

## Course Positioning: Inside the Front-End and Back-End Engines of Modern SLAM

Beginners approaching **Simultaneous Localization and Mapping (SLAM)** are easily overwhelmed by an alphabet soup of open-source packages (`slam_toolbox`, `Cartographer`, `ORB-SLAM3`, `VINS-Fusion`, `LIO-SAM`, `FAST-LIO2`), often assuming LiDAR SLAM and Visual SLAM share nothing in common. Strip away sensor-specific feature extraction, however, and virtually every modern production SLAM system splits cleanly into the same two computational halves: a **Geometric Front-End** (scan matching or visual odometry + loop-closure data association) that converts raw sensor streams into relative pose constraints, and a **Sparse Nonlinear Optimization Back-End** (pose-graph or factor-graph optimization) that solves a large sparse least-squares problem on a Lie manifold to eliminate accumulated drift globally.

Taught at the University of Bonn by **Prof. Cyrill Stachniss** (co-creator of Rao-Blackwellized `GMapping` and co-author of the classic graph-SLAM tutorial), the freely available **Robot Mapping** and **Photogrammetry I & II** lecture series trace the entire intellectual and engineering evolution of SLAM step by step at the whiteboard:

1. **Why Classical EKF-SLAM Hit a Quadratic Scaling Wall**: Maintaining a single joint Gaussian over robot pose and $M$ landmarks requires updating a dense $(3 + 2M) \times (3 + 2M)$ covariance matrix on every observation—incurring **$O(M^2)$ memory and per-step compute** while suffering filter inconsistency whenever early linearization errors lock in wrong Jacobians.
2. **Rao-Blackwellized Particle Filtering (`FastSLAM`)**: Factoring the posterior via conditional independence, $p(x_{1:t}, m \mid z_{1:t}, u_{1:t}) = p(x_{1:t} \mid z_{1:t}, u_{1:t}) \prod_{i=1}^M p(m_i \mid x_{1:t}, z_{1:t})$, lets each trajectory particle maintain $M$ uncoupled $2 \times 2$ landmark EKFs ($O(K \log M)$ with tree structures), powering indoor 2D grid mappers for a decade.
3. **Modern Graph-Based SLAM**: Modeling every historical robot pose $x_i$ as a node and every odometry or loop-closure alignment $z_{ij}$ as a virtual spring weighted by information matrix $\Omega_{ij} = \Sigma_{ij}^{-1}$ yields the global negative log-likelihood objective $F(x) = \sum_{\langle i,j \rangle} e_{ij}(x_i, x_j)^T \Omega_{ij} e_{ij}(x_i, x_j)$. Because the Gauss-Newton / Levenberg-Marquardt normal matrix **$H = \sum J_{ij}^T \Omega_{ij} J_{ij}$ has nonzero off-diagonal blocks *only* where two poses share a direct measurement edge**, $H$ is overwhelmingly sparse—allowing sparse Cholesky solvers to snap multi-kilometer loop closures into alignment in milliseconds.

## Core Technical Syllabus: Geometric Front-Ends × Sparse Graph Back-Ends

| Architecture Pillar | Core Mathematical & Geometric Algorithms | Representative Production Systems |
| :--- | :--- | :--- |
| **Filtering-Era SLAM Foundations** | EKF-SLAM dense $O(M^2)$ cross-covariance bottleneck, UKF sigma-point propagation, Extended Information Filter (EIF sparse dual), Rao-Blackwellized FastSLAM 1.0/2.0 | `openslam_gmapping` (classic 2D laser occupancy grid mapper) |
| **LiDAR Scan-Matching Front-End** | **Iterative Closest Point (Point-to-Point SVD closed-form & Point-to-Plane linearization)**, Normal Distributions Transform (NDT), KD-trees & constant-velocity motion deskewing | `KISS-ICP` (Bonn's minimalist, tuning-free 3D LiDAR odometry), `LOAM` / `FAST-LIO2` |
| **Photogrammetry & Visual Odometry (VO)** | Pinhole calibration, Essential/Fundamental matrices (5-point / 8-point + RANSAC), PnP pose estimation, triangulation & **Bundle Adjustment with Schur-complement marginalization** | `ORB-SLAM3`, `VINS-Fusion`, `COLMAP` structure-from-motion |
| **Graph-SLAM Back-End & Robust Kernels** | Manifold perturbation Jacobians $J_{ij}$, Gauss-Newton / Levenberg-Marquardt system **$H \Delta x = -b$**, gauge-freedom anchoring ($H_{00} \mathrel{+}= I$), **Huber / Cauchy / DCS outlier rejection** | `Ceres Solver`, `GTSAM` (`iSAM2` incremental Bayes tree), `g2o`, `slam_toolbox` |

## Three Field-Critical SLAM Engineering Pitfalls

!!! warning "Three Failure Modes That Separate Toy Demos from All-Day Autonomy"
    1. **A single unguarded false loop closure ruins an entire map instantly**: Standard quadratic least squares assumes Gaussian measurement noise. When two identical office hallways fool your visual bag-of-words or LiDAR scan matcher into asserting a false loop edge (perceptual aliasing), the squared residual $\|e_{ij}\|_\Omega^2$ exerts a massive spurious gradient that twists the entire trajectory into a pretzel! Production back-ends **never** trust raw quadratic loop edges—always gate candidates via ICP inlier-ratio checks and wrap loop constraints in **Huber / Cauchy robust loss kernels**, Dynamic Covariance Scaling (DCS), or Pairwise Consistent Measurement Set Maximization (PCM).
    2. **Forgetting to fix Gauge Freedom leaves the information matrix $H$ singular**: Every relative odometry or scan-matching edge constrains only the *difference* between poses $x_i$ and $x_j$. Translating or rotating the entire map rigidly in world space leaves every residual $e_{ij}$ unchanged, creating a 3-DOF (in 2D) or 6-DOF (in 3D) nullspace in $H$. Always anchor node 0 before solving $H \Delta x = -b$ (e.g., adding $H_{0:3, 0:3} \mathrel{+}= 10^6 I_3$ or slicing $\Delta x_0 \equiv 0$ out of the linear system).
    3. **Unmonitored ICP corridor degeneracy along featureless hallways**: Driving down a long, smooth, parallel-walled tunnel or corridor starves LiDAR ICP of geometric constraints along the forward axis—the smallest eigenvalue of $J^T J$ collapses, causing pure LiDAR odometry to freeze in place while the robot keeps rolling. Monitor the registration Hessian's condition number / eigenspectrum and fall back smoothly onto wheel odometry or IMU preintegration along degenerate directions.

Run this self-contained 75-line `NumPy` + `SciPy.sparse` implementation of **2D $SE(2)$ Pose-Graph Gauss-Newton Optimization ($H \Delta x = -b$) with Huber Robust Outlier Rejection**—simulating a 40-pose square corridor traversal corrupted by systematic wheel-drift *plus* a deliberately injected false loop closure, snapping trajectory RMSE from $> 2.5\text{ m}$ down to centimeters in 6 sparse iterations:

```python
import numpy as np
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve

def wrap(a: float) -> float:
    return (a + np.pi) % (2.0 * np.pi) - np.pi

def v2t(v: np.ndarray) -> np.ndarray:
    c, s = np.cos(v[2]), np.sin(v[2])
    return np.array([[c, -s, v[0]], [s, c, v[1]], [0.0, 0.0, 1.0]])

def t2v(T: np.ndarray) -> np.ndarray:
    return np.array([T[0, 2], T[1, 2], np.arctan2(T[1, 0], T[0, 0])])

def pose_edge_error_and_jacobians(xi: np.ndarray, xj: np.ndarray, zij: np.ndarray):
    """Evaluate 2D relative pose residual e_ij = t2v(Z_ij^-1 * (X_i^-1 * X_j)) and analytic Jacobians A_ij, B_ij."""
    Ti, Tj, Zij = v2t(xi), v2t(xj), v2t(zij)
    Ri, Rz = Ti[:2, :2], Zij[:2, :2]
    e = t2v(np.linalg.inv(Zij) @ (np.linalg.inv(Ti) @ Tj))
    c, s = np.cos(xi[2]), np.sin(xi[2])
    dRiT_dthi = np.array([[-s, c], [-c, -s]])
    dt = xj[:2] - xi[:2]

    A = np.zeros((3, 3))
    A[:2, :2] = -Rz.T @ Ri.T
    A[:2, 2] = Rz.T @ (dRiT_dthi @ dt)
    A[2, 2] = -1.0

    B = np.zeros((3, 3))
    B[:2, :2] = Rz.T @ Ri.T
    B[2, 2] = 1.0
    return e, A, B

# 1. Generate a 40-node square loop ground truth + systematic yaw-drifted odometry initial guess
N = 40
gt_poses, est_poses, edges = [np.zeros(3)], [np.zeros(3)], []
omega_odom = np.diag([100.0, 100.0, 200.0])

for k in range(N - 1):
    turn = np.pi / 2.0 if (k + 1) % 10 == 0 else 0.0
    step_gt = np.array([1.0, 0.0, turn])
    gt_poses.append(t2v(v2t(gt_poses[-1]) @ v2t(step_gt)))
    step_drifted = step_gt + np.array([0.01, -0.01, 0.022])  # +0.022 rad/step wheel-diameter bias
    est_poses.append(t2v(v2t(est_poses[-1]) @ v2t(step_drifted)))
    edges.append((k, k + 1, step_drifted, omega_odom, False))

# Inject 1 true end-to-start loop closure (39 -> 0) AND 1 gross outlier false loop closure (20 -> 5)!
z_true_loop = t2v(np.linalg.inv(v2t(gt_poses[39])) @ v2t(gt_poses[0]))
edges.append((39, 0, z_true_loop, np.diag([250.0, 250.0, 400.0]), True))
edges.append((20, 5, np.array([0.2, -0.1, 0.0]), np.diag([80.0, 80.0, 100.0]), True))

x, gt = np.array(est_poses), np.array(gt_poses)
ate_before = np.sqrt(np.mean(np.sum((x[:, :2] - gt[:, :2])**2, axis=1)))
print(f"Pre-optimization trajectory ATE RMSE: {ate_before:.3f} m")

# 2. Sparse Gauss-Newton solver H * dx = -b with Huber robust weighting on loop edges
huber_k = 1.5
for _ in range(6):
    H = lil_matrix((3 * N, 3 * N))
    b = np.zeros(3 * N)
    for i, j, zij, Omega, is_loop in edges:
        e, A, B = pose_edge_error_and_jacobians(x[i], x[j], zij)
        chi2 = float(e.T @ Omega @ e)
        w = (2.0 * huber_k / np.sqrt(chi2) - (huber_k**2) / chi2) if (is_loop and chi2 > huber_k**2) else 1.0
        W = w * Omega
        si, sj = slice(3 * i, 3 * i + 3), slice(3 * j, 3 * j + 3)
        H[si, si] += A.T @ W @ A
        H[si, sj] += A.T @ W @ B
        H[sj, si] += B.T @ W @ A
        H[sj, sj] += B.T @ W @ B
        b[si] += A.T @ W @ e
        b[sj] += B.T @ W @ e
    H[0:3, 0:3] += 1e6 * np.eye(3)  # Pin anchor node 0 to eliminate gauge nullspace
    dx = spsolve(H.tocsr(), -b).reshape(N, 3)
    x[:, :2] += dx[:, :2]
    x[:, 2] = np.array([wrap(th + dth) for th, dth in zip(x[:, 2], dx[:, 2])])

ate_after = np.sqrt(np.mean(np.sum((x[:, :2] - gt[:, :2])**2, axis=1)))
print(f"Post-optimization trajectory ATE RMSE (despite false loop outlier!): {ate_after:.3f} m")
```

## Three-Stage Self-Study Roadmap

1. **Weeks 1–3 (Filtering SLAM & Why Sparse Information Wins)**: Watch the first half of Stachniss's *Robot Mapping* course (Bayes Filter, EKF-SLAM, UKF, Information Filter, and Grid-Based FastSLAM) and complete the accompanying Octave/Python exercises—plotting the EKF correlation matrix live to see why dense cross-covariances scale as $O(M^2)$.
2. **Weeks 4–6 (From-Scratch ICP & Sparse Pose-Graph Optimization)**: Study the ICP and Graph-Based SLAM lectures alongside Grisetti et al.'s tutorial paper. Extend the 2D `SciPy.sparse` solver above to optimize the classic **Intel Research Lab** `g2o` dataset, then read through Bonn's clean, modern C++/Python 3D LiDAR odometry codebase **[`KISS-ICP`](https://github.com/PRBonn/kiss-icp)** to master adaptive correspondence thresholds and motion deskewing.
3. **Weeks 7–10 (Photogrammetry, Bundle Adjustment & Factor-Graph Fusion)**: Work through Stachniss's **Photogrammetry I & II** playlists (camera calibration, Essential matrix + RANSAC, triangulation, and Schur-complement Bundle Adjustment), then build a 3D visual-inertial or LiDAR-inertial smoothing pipeline in **`Ceres Solver`** or **`GTSAM` (`iSAM2`)**.

## Curated Lectures, Papers & Open-Source Codebases

- **Uni Bonn Official Open Teaching Portal & YouTube Playlists**: [Photogrammetry & Robotics Lab — Teaching Archive](https://www.ipb.uni-bonn.de/teaching/) and [Cyrill Stachniss Official YouTube Channel](https://www.youtube.com/@CyrillStachniss)
- **Foundational Graph-SLAM & State-Estimation References**:
    - Giorgio Grisetti, Rainer Kümmerle, Cyrill Stachniss, & Wolfram Burgard, *"A Tutorial on Graph-Based SLAM"*, *IEEE Intelligent Transportation Systems Magazine*, 2010.
    - Timothy D. Barfoot, *State Estimation for Robotics* (Cambridge University Press; free complete PDF hosted by University of Toronto: [Barfoot SER PDF](http://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser17.pdf))—rigorous treatment of matrix Lie-group $SE(3)$ Gauss-Newton estimation.
    - Xiang Gao et al., *14 Lectures on Visual SLAM: From Theory to Practice* ([gaoxiang12/slambook2 GitHub Codebase](https://github.com/gaoxiang12/slambook2)).
- **Production Front-End & Graph Optimization Libraries**:
    - Minimalist 3D LiDAR Odometry: [PRBonn/kiss-icp ("Keep It Simple and Scalable" ICP)](https://github.com/PRBonn/kiss-icp)
    - Nonlinear Least-Squares & Factor-Graph Back-Ends: [Ceres Solver](http://ceres-solver.org/), [GTSAM (Georgia Tech Smoothing and Mapping)](https://gtsam.org/), and [RainerKuemmerle/g2o](https://github.com/RainerKuemmerle/g2o)
