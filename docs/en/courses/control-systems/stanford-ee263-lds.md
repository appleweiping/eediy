# Stanford EE 263: Introduction to Linear Dynamical Systems

> - **Institution & Instructor**: Stanford University (Stephen P. Boyd)
> - **Prerequisites**: Linear Algebra ([MIT 18.06](../math-physics/mit-1806.md), matrix factorizations & least squares), Differential Equations ([MIT 18.03](../math-physics/mit-1803.md))
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy.linalg`, `Matplotlib`), Jupyter Notebook
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 65–85 hours (20 full classroom lecture videos + Boyd's complete open lecture slides/notes + 8 realistic multi-input engineering & inversion problem sets)

## Course Positioning: Turning Static Matrix Algebra Into a Computational Engine for Dynamics & Inversion

Almost every engineering undergraduate passes an introductory linear algebra course, yet most walk away viewing $\mathbf{A}\mathbf{x} = \mathbf{b}$ as a static $3 \times 3$ textbook exercise. Later, when confronted with real multivariable engineering tasks—*computing the minimum-fuel thruster profile that docks a spacecraft at $t = 3.0\text{ s}$ with zero terminal velocity*, or *reconstructing an unknown upstream thermal fault pulse from blurred, noisy downstream thermocouple logs*—few recognize that both problems reduce cleanly to **Singular Value Decomposition (SVD) and multi-objective regularized least squares on linear dynamical operators**!

Taught for decades at Stanford by convex-optimization pioneer **Stephen Boyd** (also instructor of [Stanford EE 364A](../math-physics/stanford-ee364a.md)), **Stanford EE 263** is widely regarded across industry and academia as one of the sharpest applied graduate foundation courses in electrical and aerospace engineering. Rather than dwelling on fragile symbolic determinants or scalar transfer functions, Boyd frames multivariable discrete and continuous dynamical systems $\dot{\mathbf{x}} = \mathbf{A}\mathbf{x} + \mathbf{B}\mathbf{u}$ directly through **numerical linear algebra**: QR factorizations, SVD energy ellipsoids, matrix exponentials $e^{\mathbf{A}t}$, Jordan transient growth, and Tikhonov trade-off curves capable of solving 100-state synthesis and estimation problems in milliseconds.

## Core Syllabus & Computational Linear Algebra Architecture

| Module | Mathematical Machinery & Factorizations | Real-World Engineering & Inversion Payoffs |
| :--- | :--- | :--- |
| **Multi-Objective Least Squares & Pseudoinverses** | Full-rank QR least squares, underdetermined **minimum-norm** $\mathbf{A}^T(\mathbf{A}\mathbf{A}^T)^{-1}\mathbf{y}$, bi-criterion Tikhonov regularization $\min \|\mathbf{A}\mathbf{u}-\mathbf{y}\|_2^2 + \lambda\|\mathbf{D}\mathbf{u}\|_2^2$ | Ill-posed sensor/optical blur deconvolution, smooth actuator waveform synthesis, multi-sensor localization |
| **Autonomous Systems & Matrix Exponential $e^{\mathbf{A}t}$** | $\mathbf{x}(t) = e^{\mathbf{A}t}\mathbf{x}(0)$, real/complex conjugate eigenmodes, defective **Jordan-block $t^k e^{\lambda t}$ excursion**, Cayley-Hamilton theorem | Large-scale on-chip RLC interconnect delay & crosstalk transients, Markov chain mixing rates, modal damping |
| **SVD Geometry & Minimum-Energy Reachability** | Finite-horizon reachability map $\mathcal{C}_T = [\mathbf{A}^{T-1}\mathbf{B}, \dots, \mathbf{A}\mathbf{B}, \mathbf{B}]$; SVD $\mathcal{C}_T = \mathbf{U}\mathbf{\Sigma}\mathbf{V}^T$ exposes **reachability energy ellipsoids** | Minimum-propellant orbital maneuvers, quantifying directional actuator authority across coupled mechanical modes |
| **State Reconstruction & Periodic Systems** | Finite-window observability matrix $\mathcal{O}_T$ batch smoothing, linear time-periodic **Floquet multipliers** via monodromy matrix $\mathbf{\Phi}(T)$ | Post-flight black-box initial-state reconstruction, stability of switched-capacitor circuits & helicopter rotors |

## Three Numerical Pitfalls in High-Dimensional Dynamical Systems

!!! warning "Three Numerical Landmines When Coding Dynamical Systems and Input Inversion"
    1. **Computing $e^{\mathbf{A}t}$ via truncated Taylor series or naive eigendecomposition $\mathbf{V} e^{\mathbf{\Lambda} t} \mathbf{V}^{-1}$**: Whenever a system is near critical damping or possesses non-orthogonal eigenvectors ($\operatorname{cond}(\mathbf{V}) \gg 1$, a **non-normal matrix**), inverting $\mathbf{V}$ magnifies floating-point rounding by orders of magnitude—and **even when every eigenvalue satisfies $\operatorname{Re}(\lambda_i) < 0$, non-normal modal interference can trigger massive transient energy growth ($\|e^{\mathbf{A}t}\|_2 \gg 1$) before asymptotic decay sets in!** Always evaluate matrix exponentials via scaling-and-squaring Padé approximation (`scipy.linalg.expm`).
    2. **Inverting ill-posed physical convolution matrices with unregularized `pinv(H) @ y_obs`**: Thermal diffusion, RC interconnects, and mechanical inertia act as low-pass smoothing operators whose trailing singular values $\sigma_i$ decay exponentially toward zero. Unregularized pseudoinversion divides high-frequency sensor noise by $10^{-12}$, flooding the reconstructed input with wild alternating spikes! **Always trace the EE 263 Pareto trade-off curve (residual $\|\mathbf{H}\mathbf{u}-\mathbf{y}\|_2$ versus input roughness $\|\mathbf{D}_2\mathbf{u}\|_2$) to pick a regularized operating point.**
    3. **Forming the normal matrix $\mathcal{C}_T \mathcal{C}_T^T$ explicitly before calling `np.linalg.inv`**: Squaring a matrix of condition number $\kappa$ squares its condition number to $\kappa^2$—wiping out IEEE-754 double precision whenever $\kappa \ge 10^8$! Solve minimum-norm reachability $\min \|\mathbf{u}\|_2 \text{ s.t. } \mathcal{C}_T \mathbf{u} = \mathbf{x}_{\text{des}}$ directly on $\mathcal{C}_T$ via SVD/QR-backed `scipy.linalg.lstsq(C_T, x_des)`.

## Python Verification: SVD Minimum-Energy Vibration-Free Maneuver & Regularized Input Deconvolution

This standalone Python testbench solves two signature Stanford EE 263 problems: (A) computing the **exact minimum-energy force sequence** driving an underdamped coupled two-mass spring assembly to rest at $+1.0\text{ m}$ in $N = 40$ steps with **zero residual spring vibration** while exposing a dramatic directional energy gap via $\mathcal{C}_N$'s singular values; and (B) recovering an unknown dual-pulse excitation through an ill-conditioned smoothing sensor via second-difference Tikhonov regularization:

```python
import numpy as np
from scipy import linalg

# === Part A: Underdamped Two-Mass Spring System (4 states: [q1, q2, v1, v2], single actuator force u on mass 1) ===
m1, m2, k_sp, c_d = 1.0, 1.0, 8.0, 0.2
A_c = np.array([
    [0.0, 0.0, 1.0, 0.0],
    [0.0, 0.0, 0.0, 1.0],
    [-k_sp / m1, k_sp / m1, -c_d / m1, c_d / m1],
    [k_sp / m2, -k_sp / m2, c_d / m2, -c_d / m2],
])
B_c = np.array([[0.0], [0.0], [1.0 / m1], [0.0]])

dt, N = 0.05, 40  # Point-to-point vibration-free rest-to-rest transfer in T = 2.0 s (40 steps)
M_zoh = linalg.expm(np.block([[A_c, B_c], [np.zeros((1, 5))]]) * dt)
A_d, B_d = M_zoh[:4, :4], M_zoh[:4, 4:5]

# Finite-horizon reachability operator C_N (shape: 4 x N) mapping U = [u(0)..u(N-1)]^T -> x(N)
C_N = np.hstack([np.linalg.matrix_power(A_d, N - 1 - k) @ B_d for k in range(N)])
_, sigmas, _ = linalg.svd(C_N, full_matrices=False)
print(f"[Reachability SVD] Singular values: {np.round(sigmas, 4)} (hardest vs. easiest state direction costs {(sigmas[0]/sigmas[-1])**2:.1f}x more energy!)")

# Desired terminal state: both masses parked at +1.0 m with zero velocity and zero spring stretch!
x_des = np.array([1.0, 1.0, 0.0, 0.0])
u_min_e, _, _, _ = linalg.lstsq(C_N, x_des)

x_end = np.zeros(4)
for uk in u_min_e:
    x_end = A_d @ x_end + B_d[:, 0] * uk
print(f"[Minimum-Energy Control] Terminal error ||x(N) - x_des||_2 = {linalg.norm(x_end - x_des):.2e} | Input energy = {np.sum(u_min_e**2)*dt:.3f}")

# === Part B: Ill-Posed Sensor Blur Input Deconvolution via Second-Difference Tikhonov Regularization ===
rng = np.random.default_rng(263)
T_len = 80
t_idx = np.arange(T_len)
u_true = np.exp(-0.5 * ((t_idx - 22) / 3.0) ** 2) - 0.8 * np.exp(-0.5 * ((t_idx - 52) / 4.0) ** 2)
h_blur = 0.18 * np.exp(-0.18 * np.arange(25))
H_toeplitz = linalg.toeplitz(np.pad(h_blur, (0, T_len - len(h_blur))), np.zeros(T_len))
y_noisy = H_toeplitz @ u_true + 0.015 * rng.standard_normal(T_len)

u_naive, _, _, _ = linalg.lstsq(H_toeplitz, y_noisy)
D2 = np.diff(np.eye(T_len), n=2, axis=0)
u_reg, _, _, _ = linalg.lstsq(
    np.vstack([H_toeplitz, np.sqrt(1.2) * D2]),
    np.concatenate([y_noisy, np.zeros(T_len - 2)]),
)
print(f"[Deconvolution RMSE] Unregularized lstsq (noise blow-up): {np.sqrt(np.mean((u_naive - u_true)**2)):.3f} -> Smooth Regularized: {np.sqrt(np.mean((u_reg - u_true)**2)):.3f}")
```

## Self-Study Strategy & Bridge to Convex Optimal Control

1. **70% of EE 263's Value Lives in Stephen Boyd's Problem Sets**: Almost none of EE 263's famous homework exercises ask for sterile algebraic proofs; instead, each problem is an authentic miniature engineering design case (*hard-disk voice-coil minimum-voltage seek profiles, multi-zone semiconductor wafer rapid thermal annealing, tomographic deblurring, aircraft gust regulation*). Download the open homework archive and solve them in Python `NumPy/SciPy`.
2. **See the Seamless Bridge From EE 263 to Convex QP-MPC**: Notice how minimum-energy control in EE 263 solves an *equality-constrained* least-squares problem analytically. The moment you add one realistic hardware inequality—*"keep force strictly inside $|u_k| \le 1.8\text{ N}$ at every millisecond"*—analytical pseudoinverses evolve directly into [Stanford EE 364A](../math-physics/stanford-ee364a.md) Convex Quadratic Programming and [CMU 16-745 Real-Time Model Predictive Control (MPC)](cmu-16745-optimal-control.md)!

## Curated Textbooks & Open Courseware Links

- **Active Stanford EE 263 Course Portal (Full Lecture Slides, Notes & Problem Sets)**: [Stanford EE 263: Introduction to Linear Dynamical Systems](https://ee263.stanford.edu/)
- **Stanford Engineering Everywhere Full 20-Lecture Video Archive**: [Stanford SEE — EE 263 (Stephen Boyd)](https://see.stanford.edu/Course/EE263) and [Full YouTube Playlist](https://www.youtube.com/playlist?list=PL06960BA52D0DB32B)
- **Open-Access Companion Textbooks**:
    - Stephen Boyd & Lieven Vandenberghe, [*Introduction to Applied Linear Algebra: Vectors, Matrices, and Least Squares (VMLS)* (Free Full PDF Online)](https://web.stanford.edu/~boyd/vmls/)—the ideal three-day refresher on QR factorization and multi-objective least squares before starting EE 263.
    - Chi-Tsong Chen, *Linear System Theory and Design* (4th Edition, Oxford University Press)—standard reference for realization theory, minimal state-space realizations, and coprime factorizations.
