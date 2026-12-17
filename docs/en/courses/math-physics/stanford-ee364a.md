# Stanford EE 364A: Convex Optimization I

> - **Institution & Instructors**: Stanford University / Stephen Boyd
> - **Prerequisites**: Solid Linear Algebra at the full MIT 18.06 level (especially symmetric positive-definite matrices, SVD, and subspaces), Multivariable Calculus, and basic probability
> - **Lab & Simulation Stack**: Python + `CVXPY` (backed by open-source solvers `Clarabel`, `ECOS`, `OSQP`, and `SCS`)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 75–95 hours (19 dense lectures + textbook chapters + *Additional Exercises* modeling & `CVXPY` coding labs)

## Turning Heuristic Parameter Tweaking into Provably Optimal Design

Before taking **Stanford EE 364A**, engineers often approach filter synthesis, antenna beamforming, wireless power allocation, optimal trajectory tracking, and transistor sizing as ad-hoc parameter tuning—nudging weights by hand and hoping local gradient descent does not stall in a bad valley. **Stephen Boyd** permanently upgrades how you formulate engineering problems around one decisive insight:

> **The watershed in optimization is not linear versus nonlinear—it is convex versus non-convex.**

Once you recognize or reformulate an engineering specification into a convex program (using epigraph variables, log-domain transformations, or Schur complements), modern interior-point solvers compute the **globally optimal design** reliably in milliseconds. Better yet, when a specification is physically impossible, Lagrangian duality hands back an **infeasibility certificate**—mathematical proof that no circuit, filter, or controller can simultaneously meet your bandwidth, noise, and power caps, saving months of futile bench or silicon iteration.

## Core Technical Pillars & ECE Applications

1. **Convex Sets, Convex Functions, and Disciplined Convex Programming (DCP)**
   Beyond brute-force second-derivative Hessian checks, Boyd teaches a compositional algebra of convexity-preserving operations (pointwise supremum, affine composition, perspective functions `t f(x/t)`, Schur complements). This exact calculus powers `CVXPY`, allowing you to build verifiable convex models programmatically.
2. **The Canonical Problem Hierarchy: LP, QP, SOCP, SDP, and GP**
   - **LP & QP**: Model Predictive Control (MPC) under actuator saturation and slew-rate limits; L1-regularized sparse signal recovery.
   - **Second-Order Cone Programming (SOCP)**: Robust antenna array beamforming under steering-vector uncertainty ellipsoids; minimax Chebyshev complex FIR filter synthesis.
   - **Semidefinite Programming (SDP)**: Automated synthesis of Lyapunov stability matrices (`AᵀP + PA ≺ 0`, `P ≻ 0`) via Linear Matrix Inequalities (LMIs) in multivariable control.
   - **Geometric Programming (GP)**: A secret weapon for hardware architects. Digital gate sizing under Elmore `RC` delay models and two-stage CMOS op-amp gain/bandwidth/area optimization take posynomial forms that turn convex under the logarithmic change of variables `y_i = log(x_i)`.
3. **Lagrangian Duality, KKT Conditions, and Pareto Trade-off Surfaces**
   Duality unlocks physical insight: KKT conditions yield the celebrated **water-filling power allocation** across parallel frequency/spatial channels in communications, while optimal dual variables (`λ*`) quantify exact **local sensitivities** (e.g., how many extra megahertz of unity-gain bandwidth an extra milliwatt of bias power buys along the Pareto-optimal boundary).

## Verified Open Resources & Reference Repo

- **Stanford EE 364A Official Course Portal (latest lecture slides, `CVXPY` notebooks & homework)**: <https://ee364a.stanford.edu/>
- **Free Official Textbook & Continually Updated *Additional Exercises* PDF (Boyd & Vandenberghe, *Convex Optimization*)**: <https://web.stanford.edu/~boyd/cvxbook/>
- **Complete Video Lecture Series by Stephen Boyd (Stanford Engineering Everywhere / YouTube)**: <https://www.youtube.com/playlist?list=PL3940DD956CDF0622>
- **CVXPY Official Documentation**: <https://www.cvxpy.org/>
- **Companion Study Notes, Derivations & `CVXPY` Engineering Labs Repository**: <https://github.com/appleweiping/stanford-ee364a-convex>

## Self-Study Execution Plan

Follow Boyd's own advice: spend **85–90% of your effort on problem formulation, reformulation tricks, and duality interpretation**, rather than writing custom primal-dual interior-point linear solvers from scratch (understanding barrier methods and KKT Newton steps conceptually in the final lectures is plenty).

To cement mastery, solve at least **12 computational problems** from the official *Additional Exercises* bundle in Python with `CVXPY`:

1. **Minimax FIR Filter Design**: Minimize peak stopband attenuation subject to passband ripple bounds and time-domain step-overshoot constraints, comparing your convex optimal impulse response against classic windowing methods.
2. **Digital Gate / Interconnect Sizing via Geometric Programming (`problem.solve(gp=True)`)**: Sweep the total dynamic power budget across 25 points to trace the exact global Pareto trade-off curve between critical-path delay and silicon area/power.
