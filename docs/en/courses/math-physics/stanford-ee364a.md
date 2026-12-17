# Stanford EE 364A: Convex Optimization I

> - **Institution & Instructors**: Stanford University / Stephen Boyd
> - **Prerequisites**: Solid Linear Algebra at the full MIT 18.06 level (especially symmetric positive-definite matrices, subspaces, and SVD), Multivariable Calculus, and basic probability
> - **Lab & Simulation Stack**: Python + `CVXPY` (backed by open-source conic solvers `Clarabel`, `ECOS`, `OSQP`, and `SCS`)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 75–95 hours (19 dense lectures + Chapters 1–11 of the textbook + *Additional Exercises* modeling & `CVXPY` coding labs)

## Turning Ad-Hoc Parameter Tweaking into Provably Optimal Hardware & Signal Design

Before studying **Stanford EE 364A**, engineers routinely approach filter synthesis, phased-array beamforming, wireless power allocation, optimal trajectory tracking, and transistor sizing as heuristic parameter tuning—nudging penalty weights by hand or hoping local gradient descent does not stall in a poor local minimum. **Stephen Boyd** reframes engineering synthesis around one decisive structural divide:

> **The true boundary between tractable and intractable optimization is not linear versus nonlinear—it is convex versus non-convex.**

Once you recognize or reformulate an engineering specification into a convex program—using epigraph auxiliary variables, logarithmic coordinate transforms, or Schur complements—modern interior-point solvers compute the **globally optimal design** reliably in milliseconds to seconds. Equally valuable in practice, when a target specification violates physics, Lagrangian duality returns an **infeasibility certificate**—rigorous proof that no circuit, filter, or controller can simultaneously meet your bandwidth, noise, and power caps, saving months of futile silicon or bench iteration.

## Core Technical Pillars & ECE Applications

1. **Convex Sets, Convex Functions, and Disciplined Convex Programming (DCP)**
   Moving beyond brute-force Hessian matrix checks, Boyd develops a compositional calculus of convexity-preserving operations (nonnegative weighted sums, affine composition, pointwise supremum $\sup_\alpha f_\alpha(x)$, perspective functions $t f(x/t)$, and Schur complements). This exact rule set powers `CVXPY`, verifying problem convexity automatically at model compile time.
2. **The Canonical Conic Hierarchy: LP, QP, SOCP, SDP, and Geometric Programming (GP)**
   - **LP & QP**: Real-time Model Predictive Control (MPC) under actuator torque/voltage saturation and slew-rate bounds; $L_1$-regularized sparse signal recovery.
   - **Second-Order Cone Programming (SOCP)**: **Robust antenna array beamforming** under steering-vector calibration uncertainty ellipsoids; minimax Chebyshev complex FIR filter synthesis.
   - **Semidefinite Programming (SDP)**: Automated synthesis of multivariable Lyapunov stability matrices ($A^T P + P A \prec 0$, $P \succ 0$) via Linear Matrix Inequalities (LMIs), alongside semidefinite relaxations in detection and phase retrieval.
   - **Geometric Programming (GP)**: A high-leverage tool for IC designers. Digital logic gate sizing under Elmore `RC` delay models and two-stage CMOS op-amp gain/bandwidth/phase-margin/area sizing naturally take monomial and posynomial forms that turn convex under the logarithmic change of variables $y_i = \ln x_i$.
3. **Lagrangian Duality, Slater's Condition, KKT Optimality, and Pareto Frontiers**
   Duality delivers sharp physical insight: KKT conditions yield **water-filling power allocation** across parallel OFDM/MIMO eigenchannels, while optimal dual variables ($\lambda_i^\star$) quantify exact **local shadow-price sensitivities** (for example, how many extra megahertz of unity-gain bandwidth an extra milliwatt of bias budget can buy along the Pareto-optimal design surface).

## Common Convex Modeling & `CVXPY` Pitfalls

!!! warning "Watch Out for Non-Affine Equality Constraints and DCP Syntax Violations"
    1. **Nonlinear equality constraints destroy convexity**: Writing `cp.sum_squares(x) == 1` or equating two posynomials makes a problem non-convex immediately—equality constraints in standard convex programs must be strictly affine ($Ax = b$). Often, physical monotonicity lets you relax an equality resource budget into a convex inequality ($f(x) \le 1$) that binds tightly at the optimum anyway.
    2. **Mathematically convex expressions can still violate DCP composition rules**: Although $\sqrt{x^2 + 1}$ is strictly convex, writing `cp.sqrt(cp.square(x) + 1)` triggers a `DCPError` because `sqrt` is concave! Express it cleanly using the Euclidean norm atom `cp.norm(cp.hstack([x, 1]), 2)`. Similarly, when solving Geometric Programs in `CVXPY`, always declare positive variables (`pos=True`) and call `prob.solve(gp=True)`.

!!! tip "Pedagogy Advice: Invest 85% of Your Effort in Problem Formulation, Not Solver Internals"
    Take Boyd's opening-lecture advice literally: unless your research is numerical linear algebra for conic solvers, spend **85–90% of your study hours on problem recognition, reformulation tricks, and duality interpretation** (understanding log-barrier Newton steps conceptually in the final lectures is plenty). Work through at least 10–12 applied coding problems from the official *Additional Exercises* PDF.

## Hands-On `CVXPY` Lab: CMOS Buffer-Chain Delay–Area Pareto Sizing via Geometric Programming

After running `pip install cvxpy`, execute this standalone Geometric Programming (GP) script to size a 3-stage cascaded CMOS inverter buffer driving a `120 fF` on-chip capacitive load under strict input-capacitance and total-area budgets—tracing exact points along the global delay-versus-area Pareto frontier:

```python
import cvxpy as cp
import numpy as np

# 3-stage CMOS buffer chain sizing via Geometric Programming (GP)
# Unit inverter intrinsic self-loading C_int = 3 fF, input gate cap C_in0 = 4 fF, R0 = 1.2 kOhm
C_int, C_in0, R0, C_load = 3.0, 4.0, 1.2, 120.0  # fF * kOhm -> delay in picoseconds (ps)

x = cp.Variable(3, pos=True)  # Stage transistor width multipliers x1, x2, x3 > 0

# Posynomial Elmore RC stage delays: D_k = 0.69 * (R0 / x_k) * (C_int * x_k + C_next)
d1 = 0.69 * (R0 / x[0]) * (C_int * x[0] + C_in0 * x[1])
d2 = 0.69 * (R0 / x[1]) * (C_int * x[1] + C_in0 * x[2])
d3 = 0.69 * (R0 / x[2]) * (C_int * x[2] + C_load)
total_delay = d1 + d2 + d3

for max_area in [15.0, 30.0, 60.0]:
    constraints = [
        x >= 1.0,                 # Minimum DRC device width
        x[0] <= 4.0,              # Cap stage-1 input loading on upstream logic gate
        cp.sum(x) <= max_area,    # Total silicon width / dynamic energy budget
    ]
    prob = cp.Problem(cp.Minimize(total_delay), constraints)
    prob.solve(gp=True)
    sizes = np.round(x.value, 2)
    print(f"Area cap = {max_area:4.1f}x | Globally optimal delay = {prob.value:6.2f} ps | Stage sizes x* = {sizes}")
```

Follow up by coding a **minimax Chebyshev FIR low-pass filter** or **SOCP robust uniform-linear-array beamformer** from *Additional Exercises* to experience conic optimization on complex-valued frequency and spatial responses.

## Verified Open Resources & Reference Repo

- **Stanford EE 364A Official Course Portal (latest lecture slides, `CVXPY` notebooks & homework sets)**: <https://ee364a.stanford.edu/>
- **Official Free Textbook PDF & Continually Updated *Additional Exercises* Bundle (Boyd & Vandenberghe, *Convex Optimization*)**: <https://web.stanford.edu/~boyd/cvxbook/>
- **Stephen Boyd Complete Classroom Video Lectures (YouTube Archive)**: <https://www.youtube.com/playlist?list=PL3940DD956CDF0622>
- **`CVXPY` Official Documentation & Source Repository**: <https://www.cvxpy.org/> (GitHub: <https://github.com/cvxpy/cvxpy>)
- **Companion Study Notes, Derivations & `CVXPY` Engineering Labs Repository**: <https://github.com/appleweiping/stanford-ee364a-convex>
