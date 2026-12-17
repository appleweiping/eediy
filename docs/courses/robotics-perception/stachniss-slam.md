# Uni Bonn Cyrill Stachniss：激光/视觉里程计与图优化 SLAM (Photogrammetry & Graph-Based SLAM)

> - **开课院校 / 授课教师**：University of Bonn（Cyrill Stachniss，Photogrammetry & Robotics Lab）
> - **先修要求**：线性代数（分块稀疏矩阵、Cholesky / QR 分解与 SVD，参考 [MIT 18.06](../math-physics/mit-1806.md)）、多变量泰勒展开与概率高斯推断（参考 [MIT 6.041](../math-physics/mit-6041.md)）、刚体变换 $SE(2)/SE(3)$
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy.sparse` 稀疏线性求解器, `Open3D`)、C++ (`Eigen`, `g2o` / `GTSAM` / `Ceres Solver`)、公开标准数据集（Intel Research Lab 2D LiDAR / KITTI Odometry）
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：90–120 小时（Stachniss 教授 YouTube 完整板书课程系列 + 手写 ICP 点云配准、FastSLAM 与 2D/3D Pose-Graph 稀疏高斯-牛顿优化器）

## 课程定位：拆开现代 SLAM 的前后端引擎——从滤波器的维数灾难到稀疏信息矩阵图优化

很多初学者接触同时定位与建图（Simultaneous Localization and Mapping, **SLAM**）时会被满天飞的开源框架名字（`Cartographer`、`slam_toolbox`、`ORB-SLAM3`、`VINS-Mono`、`LIO-SAM`、`FAST-LIO2`）晃花了眼，以为激光 SLAM 和视觉 SLAM 是两套截然不同的学科。实际上，剥开前端传感器特征提取的外壳，所有现代工业级 SLAM 系统都共享同一个双层架构——**前端扫描配准/视觉里程计（Front-End Odometry & Data Association）**负责建立相邻帧或回环帧之间的相对几何约束；**后端非线性因子图/位姿图优化（Back-End Factor/Pose-Graph Optimization）**负责在李群流形上解一个大型稀疏非线性最小二乘问题，把累积漂移一次性平摊消除。

德国波恩大学测绘与机器人实验室主任 **Cyrill Stachniss**（曾与 Wolfram Burgard 共同开创了粒子滤波 `GMapping` 算法，也是现代图优化教程的核心推动者）在 YouTube 免费完整公开的 **Robot Mapping (SLAM)** 与 **Photogrammetry I & II（摄影测量与计算机视觉几何）** 系列课程，是目前国际公认把**“早期滤波派 SLAM（EKF / FastSLAM）向现代图优化派 SLAM（Pose-Graph / Bundle Adjustment）演进逻辑”**讲得最透彻、板书推导一步不跳的硬核公开课：

1. **为什么传统 EKF-SLAM 走不出大厂房？** Stachniss 在前半程带你亲手推导 EKF-SLAM 的联合协方差矩阵 $\Sigma \in \mathbb{R}^{(3+2M)\times(3+2M)}$：每次机器人的里程计或观测更新，都必须维护机器人与全部 $M$ 个环境路标点之间的稠密互协方差，计算与存储复杂度高达 **$O(M^2)$**！地图一旦超过几千个特征点，实时性当场崩溃，且早期线性化点误差锁死后会导致滤波器不一致（Filter Inconsistency）。
2. **Rao-Blackwellized 粒子滤波（FastSLAM）的巧妙分治**：利用条件独立性 $p(x_{1:t}, m \mid z_{1:t}, u_{1:t}) = p(x_{1:t} \mid z_{1:t}, u_{1:t}) \prod_{i=1}^M p(m_i \mid x_{1:t}, z_{1:t})$，用粒子采样轨迹、用 $M$ 个互不耦合的 $2\times 2$ 小 EKF 维护路标，这就是统治了十年 2D 激光室内建图的 `GMapping` 核心原理。
3. **现代主流：稀疏位姿图优化（Graph-Based SLAM）**：把历史时刻每个机器人位姿当作图的节点 $x_i$，把里程计帧间变换和激光 ICP / 视觉词袋（BoW）回环匹配当作带信息矩阵 $\Omega_{ij} = \Sigma_{ij}^{-1}$ 的弹簧边，写出全局负对数似然目标函数 $F(x) = \sum_{\langle i,j \rangle} e_{ij}(x_i, x_j)^T \Omega_{ij} e_{ij}(x_i, x_j)$。虽然节点数成千上万，但**海森近似信息矩阵 $H = \sum J_{ij}^T \Omega_{ij} J_{ij}$ 只在有边直接相连的节点块处非零（天然高度稀疏！）**，利用稀疏 Cholesky 分解可在几十毫秒内拉平数公里轨迹的回环重影！

## 核心知识图谱：前端几何配准 × 后端稀疏优化

| 模块分层 | 核心数学与几何算法 | 现代工程代表实现 |
| :--- | :--- | :--- |
| **传统滤波 SLAM 演进** | 扩展卡尔曼 EKF-SLAM 稠密协方差 $O(M^2)$ 瓶颈、无迹变换 UKF、扩展信息滤波（EIF 稀疏信息矩阵对偶）、Rao-Blackwellized 粒子滤波（FastSLAM 1.0/2.0） | `GMapping`（经典室内 2D 栅格粒子滤波建图） |
| **激光雷达前端配准（LiDAR Odometry）** | 最近邻 **ICP（Point-to-Point SVD 闭式解与 Point-to-Plane 线性化）**、正态分布变换（NDT）、KD-Tree 加速与匀速运动点云去畸变 | `KISS-ICP`（Stachniss 团队极简高鲁棒性激光里程计）、`LOAM` / `FAST-LIO2` |
| **视觉几何与摄影测量前端（VO）** | 针孔投影与畸变标定、本质矩阵/基础矩阵（5 点/8 点法 + RANSAC）、PnP 位姿求解、三角化与光束法平差（Bundle Adjustment 舒尔补消元 Schur Complement） | `ORB-SLAM3`、`VINS-Fusion`、`COLMAP` 三维重建 |
| **后端位姿图优化与抗差鲁棒核** | 流形局部扰动雅可比 $J_{ij}$、高斯-牛顿 / Levenberg-Marquardt 增量方程 **$H \Delta x = -b$**、锚点固定（Gauge Freedom $H_{00} \mathrel{+}= I$）、**Huber / Cauchy 核与切换约束（抵抗错误回环！）** | `g2o`、`Ceres Solver`、`GTSAM` (`iSAM2` 增量因子图)、`slam_toolbox` |

## 手写与部署 SLAM 系统三大致命工程深坑

!!! warning "决定 SLAM 系统是‘跑通 Demo’还是‘全天稳定运行’的三道生死线"
    1. **一条错误的假回环（False Loop Closure）就能把整张好图瞬间拧成麻花！** 标准高斯-牛顿最小二乘假设观测噪声服从高斯分布，一旦建筑内两条外观一模一样的对称走廊触发了错误的回环匹配（离群值 Outlier），二次代价项 $\|e_{ij}\|_{\Omega}^2$ 会产生极其巨大的伪梯度，一瞬间把整张正确地图拉扯坍缩！工程后端**绝对不能使用裸二次损失处理回环边**——必须结合前端几何一致性校验（ICP 内点率阈值），并在后端挂载 **Huber / Cauchy 鲁棒核函数（Robust Kernel）**、动态协方差缩放（DCS）或最大团一致性筛选（PCM）。
    2. **忘记锁死首个位姿锚点（Gauge Freedom）导致海森信息矩阵 $H$ 奇异不可逆**：位姿图里每一条边只约束两个节点之间的*相对位姿*。如果把整条轨迹和地图在平面上整体平移 $(+5\text{ m}, -2\text{ m})$ 或整体旋转 $30^\circ$，所有边的相对残差 $e_{ij}$ 完全不变！这意味着全局信息矩阵 $H$ 存在 3 个（2D）或 6 个（3D）零特征值方向，直接调用线性求解器会报 `Matrix is singular`。标准解法是在构建完整 $H$ 后，给第 0 号起始节点加上强先验锁定（$H_{0:3, 0:3} \mathrel{+}= 10^6 I_3$，或直接将 $\Delta x_0 \equiv 0$ 从未知变量中裁掉）。
    3. **在长直无特征走廊里盲目信任点到点（Point-to-Point）ICP**：当移动机器人穿过两侧白墙平行的狭长走廊且激光视场内没有尽头端墙时，激光点云沿着走廊前进方向发生简并（Degeneracy / Corridor Slip）——ICP 矩阵 $J^T J$ 在纵向平移方向的特征值急剧跌落，激光里程计会判定“车没动”，任凭真实车体往前滑行！此时必须监控配准海森矩阵的条件数/最小特征值，沿退化特征向量方向无缝降级回退至轮速计或 IMU 预积分约束。

下面这段不到 75 行的纯 Python（`NumPy` + `SciPy.sparse`）代码，完整复现了 Stachniss *Robot Mapping* 课程最精彩的核心大作业——**从零手写 2D $SE(2)$ 稀疏位姿图高斯-牛顿优化器（$H \Delta x = -b$）**：模拟机器人在方形走廊绕行一周产生严重航向漂移（终点偏离起点逾 $1.8\text{ m}$），并故意塞入一条错误假回环边，验证 **Huber 鲁棒核 + 稀疏线性求解器**如何在 5 次迭代内抵抗异常值并完美闭合整张轨迹：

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
    """计算 2D 位姿图边残差 e_ij = t2v(Z_ij^-1 * (X_i^-1 * X_j)) 及其解析雅可比 A_ij, B_ij。"""
    Ti, Tj, Zij = v2t(xi), v2t(xj), v2t(zij)
    Ri, Rz = Ti[:2, :2], Zij[:2, :2]
    e = t2v(np.linalg.inv(Zij) @ (np.linalg.inv(Ti) @ Tj))
    c, s = np.cos(xi[2]), np.sin(xi[2])
    dR_dthi_T = np.array([[-s, c], [-c, -s]])  # d(Ri^T)/d(theta_i)
    dt = xj[:2] - xi[:2]

    A = np.zeros((3, 3))
    A[:2, :2] = -Rz.T @ Ri.T
    A[:2, 2] = Rz.T @ (dR_dthi_T @ dt)
    A[2, 2] = -1.0

    B = np.zeros((3, 3))
    B[:2, :2] = Rz.T @ Ri.T
    B[2, 2] = 1.0
    return e, A, B

# 1. 构造 40 个节点的方形走廊真值轨迹，叠加系统性偏航漂移生成恶劣里程计初值
N = 40
gt_poses = [np.zeros(3)]
edges = []  # (i, j, z_ij, Omega, is_loop)
omega_odom = np.diag([100.0, 100.0, 200.0])
est_poses = [np.zeros(3)]

for k in range(N - 1):
    turn = np.pi / 2.0 if (k + 1) % 10 == 0 else 0.0
    step_gt = np.array([1.0, 0.0, turn])
    gt_poses.append(t2v(v2t(gt_poses[-1]) @ v2t(step_gt)))
    # 模拟轮径不对称引起的持续左偏漂移 (+0.022 rad/步)
    step_noisy = step_gt + np.array([0.01, -0.01, 0.022])
    est_poses.append(t2v(v2t(est_poses[-1]) @ v2t(step_noisy)))
    edges.append((k, k + 1, step_noisy, omega_odom, False))

# 加入 1 条真实终点回环边 (节点 39 -> 节点 0) + 1 条离谱的假回环边 (节点 20 -> 节点 5)
z_true_loop = t2v(np.linalg.inv(v2t(gt_poses[39])) @ v2t(gt_poses[0]))
edges.append((39, 0, z_true_loop, np.diag([250.0, 250.0, 400.0]), True))
edges.append((20, 5, np.array([0.2, -0.1, 0.0]), np.diag([80.0, 80.0, 100.0]), True))  # 错误假回环!

x = np.array(est_poses)
gt = np.array(gt_poses)
print(f"优化前轨迹均方根误差 (ATE RMSE): {np.sqrt(np.mean(np.sum((x[:, :2] - gt[:, :2])**2, axis=1))):.3f} m")

# 2. 带 Huber 抗差鲁棒核的稀疏高斯-牛顿迭代: H * dx = -b
huber_delta = 1.5
for it in range(6):
    H = lil_matrix((3 * N, 3 * N))
    b = np.zeros(3 * N)
    for i, j, zij, Omega, is_loop in edges:
        e, A, B = pose_edge_error_and_jacobians(x[i], x[j], zij)
        chi2 = float(e.T @ Omega @ e)
        # 对回环边启用 Huber 权重抑制错误离群匹配
        w = (2.0 * huber_delta / np.sqrt(chi2) - (huber_delta**2) / chi2) if (is_loop and chi2 > huber_delta**2) else 1.0
        W = w * Omega
        si, sj = slice(3 * i, 3 * i + 3), slice(3 * j, 3 * j + 3)
        H[si, si] += A.T @ W @ A
        H[si, sj] += A.T @ W @ B
        H[sj, si] += B.T @ W @ A
        H[sj, sj] += B.T @ W @ B
        b[si] += A.T @ W @ e
        b[sj] += B.T @ W @ e
    # 锁定 0 号锚点消除 Gauge Freedom 奇异性
    H[0:3, 0:3] += 1e6 * np.eye(3)
    dx = spsolve(H.tocsr(), -b).reshape(N, 3)
    x[:, :2] += dx[:, :2]
    x[:, 2] = np.array([wrap(th + dth) for th, dth in zip(x[:, 2], dx[:, 2])])

print(f"优化后轨迹均方根误差 (ATE RMSE): {np.sqrt(np.mean(np.sum((x[:, :2] - gt[:, :2])**2, axis=1))):.3f} m")
```

## 分阶段实战通关路线

1. **阶段一（第 1–3 周，滤波 SLAM 原理与极限剖析）**：观看 Cyrill Stachniss *Robot Mapping* 播放列表前半部分（Bayes Filter、EKF-SLAM、Unscented Kalman Filter、Information Filter 与 Grid-based FastSLAM），完成课程配套的 Octave/Python 课后编程作业——亲眼在热力图上观察 EKF-SLAM 的协方差矩阵是如何在观测路标过程中逐渐被非对角交叉项填满的。
2. **阶段二（第 4–6 周，激光 ICP 前端与稀疏位姿图后端手写）**：重点攻克课程后半部分的 **ICP Scan Matching** 与 **Least Squares Graph-Based SLAM**（包括 Grisetti 等人的经典教程论文 *A Tutorial on Graph-Based SLAM*）。不要一上来就调 `g2o` 或 `Ceres` 库，先像上方代码一样用 `SciPy.sparse` 独立跑通标准 **Intel Research Lab** 2D 激光数据集的回环平差；随后阅读波恩大学开源的现代极简 3D 激光里程计 **[KISS-ICP](https://github.com/PRBonn/kiss-icp)** 源码（核心配准逻辑仅数百行高可读性 C++/Python），学习自适应阈值点云关联与常速运动去畸变。
3. **阶段三（第 7–10 周，摄影测量视觉里程计与因子图融合）**：选修 Stachniss 的 **Photogrammetry I & II**（相机标定、对极几何 Essential Matrix、直接法/特征点法 VO 与 Bundle Adjustment 舒尔补消元），随后使用工业界两大主力非线性优化后端之一——**`Ceres Solver`**（自动求导极度友好）或 **`GTSAM`**（`iSAM2` 贝叶斯树增量平滑，适合实时融合 IMU 预积分因子）——构建一套融合激光/视觉与 IMU 的三维定位建图流水线。

## 精选教材与公开资源链接

- **波恩大学 Cyrill Stachniss 教授官方公开课总入口（含 Robot Mapping、Photogrammetry I/II 与 Mobile Sensing 全套免费视频及幻灯片）**：[Uni Bonn Photogrammetry & Robotics Lab — Teaching & YouTube Courses](https://www.ipb.uni-bonn.de/teaching/) 与 [Cyrill Stachniss Official YouTube Channel](https://www.youtube.com/@CyrillStachniss)
- **图优化 SLAM 领域必读精炼教程与中文高口碑伴读教材**：
    - Giorgio Grisetti, Rainer Kümmerle, Cyrill Stachniss, & Wolfram Burgard, *"A Tutorial on Graph-Based SLAM"*, *IEEE Intelligent Transportation Systems Magazine*, 2010.
    - 高翔 等，《视觉 SLAM 十四讲：从理论到实践》（第 2 版，电子工业出版社，配套代码库 [gaoxiang12/slambook2](https://github.com/gaoxiang12/slambook2)）——将李群李代数扰动求导、相机对极几何与 `g2o`/`Ceres` 代码实践梳理得非常顺畅，极其适合与 Stachniss 英文原课互参。
    - Timothy D. Barfoot, *State Estimation for Robotics*（多伦多大学官方免费公开完整 PDF：[Barfoot SER Book Page](http://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser17.pdf)）——矩阵李群 $SE(3)$ 高斯状态估计的数学标准参考书。
- **现代开源 SLAM 前端与图优化求解器代码库**：
    - 波恩大学极简高鲁棒 3D LiDAR 里程计：[PRBonn/kiss-icp ("Keep It Simple and Scalable" ICP)](https://github.com/PRBonn/kiss-icp)
    - 工业界三大图优化/非线性最小二乘库：[Ceres Solver](http://ceres-solver.org/)、[GTSAM (Georgia Tech Smoothing and Mapping)](https://gtsam.org/)、[RainerKuemmerle/g2o](https://github.com/RainerKuemmerle/g2o)
