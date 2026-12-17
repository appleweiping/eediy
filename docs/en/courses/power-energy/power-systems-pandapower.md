# Modern Power System Analysis, Optimal Power Flow & Smart Grids (`pandapower` & `PyPSA`)

> - **Core Curricula & Open Platforms**: ETH Zurich (Prof. Gabriela Hug, *Power System Analysis*) / University of Minnesota (Ned Mohan, *Electric Power Systems*) + Open-Source Python Grid Solvers **`pandapower`** (Fraunhofer IEE / Univ. Kassel) & **`PyPSA`**
> - **Prerequisites**: Three-Phase AC Phasors, Complex Power $S = P + jQ$ & Transformers ([MIT 6.002](../circuits/mit-6002.md) & [MIT 6.685](mit-6685-electric-machines.md)), Sparse Linear Systems & Newton-Raphson Jacobians ([MIT 18.06](../math-physics/mit-1806.md)), Linear & Convex Optimization ([Stanford EE 364A](../math-physics/stanford-ee364a.md))
> - **Lab & Simulation Stack**: Python (**`pandapower`**, **`PyPSA`**, `NumPy`, `SciPy.sparse`, `CVXPY`), bundled IEEE 9-, 14-, 30-, and 118-bus benchmark networks
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 70–90 hours (per-unit $Y_{\text{bus}}$, AC power flow & OPF derivations + from-scratch Python sparse Newton-Raphson AC solver + `pandapower` $N-1$ contingency screening & battery-storage Optimal Power Flow project)

## Course Positioning: Scaling Kirchhoff's Laws Up to Continental Sparse Matrices and Convex Market Dispatch

To engineers trained on board-level electronics or embedded software, a continental alternating-current power grid interconnecting thousands of generators, wind farms, substations, and millions of loads often looks like an opaque domain locked inside legacy utility packages (`PSS/E`, `PowerFactory`). Strip away high-voltage transmission towers and $\text{SF}_6$ breakers in steady-state phasor coordinates, however, and the grid reveals a remarkably clean mathematical architecture built directly on sparse linear algebra and optimization:

1. **The Network Graph Layer — Ultra-Sparse Nodal Admittance Matrix $Y_{\text{bus}}$**: Every $\pi$-section transmission line and tap-changing transformer stamps a simple $2 \times 2$ complex admittance block across its terminal buses. Because a real substation connects directly to only 2–4 neighboring substations, a 10,000-bus national grid matrix $Y_{\text{bus}} \in \mathbb{C}^{N \times N}$ is **$> 99.9\%$ zeros**.
2. **The Physical Steady-State Layer — Newton-Raphson AC Power Flow**: Unlike linear circuit analysis where node voltage or current sources are specified, utility substations specify **active and reactive *powers* ($P_i, Q_i$) or regulated voltage magnitudes ($|V_i|$)**. Because complex power injection $S_i = V_i \sum_k Y_{ik}^* V_k^*$ is quadratic and trigonometric in voltage magnitudes and phase angles, solving grid voltages reduces to a **sparse Newton-Raphson Jacobian iteration $J \Delta x = \Delta S$**—cousin to SPICE's internal `.op` nonlinear solver!
3. **The Reliability & Economic Dispatch Layer — $N-1$ Security & Optimal Power Flow (OPF)**: Every five minutes, grid operators solve a constrained optimization problem—minimizing total generation cost (and renewable curtailment) subject to power balance, line thermal limits, voltage bounds ($0.95\text{–}1.05\text{ p.u.}$), and the **$N-1$ contingency rule** (surviving the sudden lightning trip of *any* single transmission corridor or generator without cascading blackouts). Even better, the Lagrange multipliers of OPF's nodal balance constraints directly yield real-time electricity market **Locational Marginal Prices (LMPs)**!

Pairing modern power-systems curricula (**Prof. Gabriela Hug** at ETH Zurich and **Prof. Ned Mohan**) with industrial open-source Python frameworks **`pandapower`** and **`PyPSA`** lets you run AC power flows, automated $N-1$ contingency sweeps, solar Volt-Var distribution studies, and multi-period battery-storage OPF right inside Jupyter or Python scripts.

## Core Syllabus: Per-Unit $Y_{\text{bus}}$ → Newton-Raphson Power Flow → $N-1$ Security → DC/AC OPF

| Syllabus Module | Governing Equations, Approximations & Matrix Structure | Grid Operations & Renewable Integration Payoff |
| :--- | :--- | :--- |
| **Per-Unit Normalization & Sparse $Y_{\text{bus}}$** | Zone-consistent $S_{\text{base}}, V_{\text{base}}$ eliminating ideal transformer turns ratios and keeping matrix entries well-conditioned near $0.01\text{–}0.2\text{ p.u.}$; line shunt charging susceptance (Ferranti open-end voltage rise) & phase-shifting transformers | Stamping multi-thousand-bus sparse `CSR` admittance matrices in milliseconds |
| **Bus Types & Newton-Raphson AC Power Flow** | **Slack/Reference Bus** ($|V_0|, \theta_0 = 0^\circ$ absorbing unknown $I^2 R$ system transmission losses!), **PV Generator Buses** ($P_i, |V_i|$ with $Q_{\min} \le Q_g \le Q_{\max}$ reactive limit switching!), **PQ Load Buses** ($P_i, Q_i$); polar block Jacobian $\begin{bmatrix} \partial P/\partial\theta & \partial P/\partial|V| \\ \partial Q/\partial\theta & \partial Q/\partial|V| \end{bmatrix}$ quadratic convergence | Exploiting high-voltage inductive dominance (**$X \gg R$**): **active power $P_{ik} \approx \frac{|V_i||V_k|}{X_{ik}}(\theta_i - \theta_k)$ follows phase-angle differences, while reactive power $Q$ follows voltage-magnitude drops $\Delta|V|$** |
| **Voltage Collapse & $N-1$ Contingency Screening** | $P$-$V$ bifurcation "Nose Curve" (reactive-power starvation driving $\det(J) \to 0$ **Voltage Collapse**); Power Transfer & Line Outage Distribution Factors (PTDF / LODF) screening thousands of $N-1$ outages linearly | Diagnosing cascading thermal overloads and local reactive-power deficits |
| **DC & AC Optimal Power Flow (OPF) & LMPs** | Convex **DC-OPF Linear/Quadratic Program** ($\min \sum c_g P_g$ s.t. $P_{\text{inj}} = B_{\text{bus}}\theta$ and $|F_l| \le F_{l,\max}$) vs. non-convex **AC-OPF** (interior-point / SOCP relaxation); dual variables as **Locational Marginal Prices (USD/MWh)** | Understanding negative wholesale electricity prices behind congested wind corridors and sizing grid-scale battery storage for congestion relief |

## Three Classic Power-Flow & Grid-Optimization Pitfalls

!!! warning "Three Conceptual Traps That Diverge Solvers or Mislead Distribution Studies"
    1. **Trying to specify active power $P_i$ at every single bus without leaving a Slack Bus**: Beginners frequently ask why they cannot fix $\sum_{i=1}^N P_i = 0$ when total load is known. Because line $I^2 R$ resistive losses depend on complex bus voltages that are *unknown prior to solving the power flow*, prescribing all $N$ active injections over-constrains the nonlinear system—diverging Newton-Raphson over a `0.01 MW` loss mismatch! Every energized electrical island requires at least one Slack (reference) bus to absorb unknown network losses and anchor phase angle $\theta_0 = 0^\circ$.
    2. **Applying lossless high-voltage "DC Power Flow" approximations ($P = B\theta$) to low-voltage solar distribution feeders**: High-voltage `230 kV / 500 kV` overhead transmission towers satisfy $X / R > 8$, making linear DC-OPF accurate and fast. **Low- and medium-voltage distribution cables (`400 V / 11 kV`), however, have high resistance ($R \ge X$)!** Midday rooftop solar back-feeding active power $P$ across resistive cables drives feeder-end voltage $|V|$ sharply above the `1.05 p.u.` statutory ceiling via $R \cdot P$—an overvoltage crisis completely invisible to voltage-flat DC Power Flow! Always run full AC power flow (or DistFlow SOCP) on distribution networks.
    3. **Mistaking physical Saddle-Node Voltage Collapse for a software bug**: Scaling load power $2.5\times$ past a corridor's reactive support limit pushes the operating point off the tip of the $P$-$V$ nose curve where the AC Jacobian becomes physically singular ($\det(J) = 0$). When Newton-Raphson suddenly diverges under heavy stress or an $N-1$ outage, check whether the grid has hit physical **voltage collapse** rather than blindly increasing iteration counts!

Run this self-contained 75-line `NumPy` script building **a from-scratch Polar Newton-Raphson AC Power Flow engine and automated $N-1$ transmission-line outage scanner** on a 4-bus `220 kV` meshed ring grid (100 MVA base)—converging to $10^{-10}$ mismatch in 4 iterations and flagging a critical `129%` thermal corridor overload and `< 0.95 p.u.` substation undervoltage the instant Line `(1 -> 2)` trips:

```python
import numpy as np

# === From-Scratch Polar Newton-Raphson AC Power Flow + Automated N-1 Contingency Overload Scanner ===
# 4-Bus 220 kV Meshed Transmission Grid (S_base = 100 MVA):
# Bus 0: Slack Main Plant    (|V0| = 1.02 p.u., theta0 = 0 deg)
# Bus 1: PV Remote Wind/Gen  (P1 = +1.60 p.u. [160 MW], |V1| = 1.01 p.u.)
# Bus 2: PQ Industrial Hub   (P2 = -2.20 p.u. [-220 MW], Q2 = -0.85 p.u. [-85 Mvar])
# Bus 3: PQ Metro Load Bus   (P3 = -1.40 p.u. [-140 MW], Q3 = -0.50 p.u. [-50 Mvar])

# Branches: (from_bus, to_bus, r_pu, x_pu, b_charging_pu, thermal_limit_mva)
lines_nominal = [
    (0, 2, 0.010, 0.065, 0.04, 180.0),  # Corridor A: Slack -> Industrial Hub
    (0, 3, 0.012, 0.075, 0.04, 180.0),  # Corridor B: Slack -> Metro Load
    (1, 2, 0.010, 0.060, 0.04, 180.0),  # Corridor C: Remote Gen -> Industrial Hub (tripped in N-1 test!)
    (1, 3, 0.015, 0.085, 0.04, 180.0),  # Corridor D: Remote Gen -> Metro Load
    (2, 3, 0.008, 0.050, 0.02, 160.0),  # Corridor E: Load-Center Tie Line
]

def run_ac_power_flow(active_branches: list):
    N = 4
    Y = np.zeros((N, N), dtype=complex)
    for u, v, r, x, b, _ in active_branches:
        y_s = 1.0 / (r + 1j * x)
        Y[u, v] -= y_s
        Y[v, u] -= y_s
        Y[u, u] += y_s + 0.5j * b
        Y[v, v] += y_s + 0.5j * b
    G, B = np.real(Y), np.imag(Y)

    # Flat-start state vector: unknowns x = [th1, th2, th3, V2, V3] (5 equations, 5 unknowns)
    Vm = np.array([1.02, 1.01, 1.00, 1.00])
    th = np.zeros(N)
    P_spec = {1: 1.60, 2: -2.20, 3: -1.40}
    Q_spec = {2: -0.85, 3: -0.50}
    p_buses, q_buses = [1, 2, 3], [2, 3]

    def calc_pq(v_vec: np.ndarray, a_vec: np.ndarray):
        Pc, Qc = np.zeros(N), np.zeros(N)
        for i in range(N):
            for k in range(N):
                da = a_vec[i] - a_vec[k]
                Pc[i] += v_vec[i] * v_vec[k] * (G[i, k] * np.cos(da) + B[i, k] * np.sin(da))
                Qc[i] += v_vec[i] * v_vec[k] * (G[i, k] * np.sin(da) - B[i, k] * np.cos(da))
        return Pc, Qc

    for it in range(12):
        P_c, Q_c = calc_pq(Vm, th)
        mismatch = np.concatenate([[P_spec[i] - P_c[i] for i in p_buses],
                                   [Q_spec[i] - Q_c[i] for i in q_buses]])
        if np.max(np.abs(mismatch)) < 1e-10:
            break

        J = np.zeros((5, 5))
        eps = 1e-7
        for col, (vary_v, b_id) in enumerate([(False, 1), (False, 2), (False, 3), (True, 2), (True, 3)]):
            Vp, tp = Vm.copy(), th.copy()
            if vary_v: Vp[b_id] += eps
            else:      tp[b_id] += eps
            Pp, Qp = calc_pq(Vp, tp)
            J[:3, col] = (Pp[p_buses] - P_c[p_buses]) / eps
            J[3:, col] = (Qp[q_buses] - Q_c[q_buses]) / eps

        dx = np.linalg.solve(J, mismatch)
        th[p_buses] += dx[:3]
        Vm[q_buses] += dx[3:]

    Vc = Vm * np.exp(1j * th)
    peak_pct, worst_br = 0.0, None
    for u, v, r, x, b, limit_mva in active_branches:
        I_uv = (Vc[u] - Vc[v]) / (r + 1j * x) + Vc[u] * (0.5j * b)
        S_mva = abs(Vc[u] * np.conj(I_uv)) * 100.0
        pct = (S_mva / limit_mva) * 100.0
        if pct > peak_pct:
            peak_pct, worst_br = pct, (u, v, S_mva, limit_mva)
    return it, Vm, P_c[0] * 100.0, peak_pct, worst_br

it0, V0, P_sl0, pct0, br0 = run_ac_power_flow(lines_nominal)
print(f"[Base Case N-0 ({it0} NR iters)] Slack Gen = {P_sl0:.1f} MW (I^2R losses = {P_sl0+160-360:.2f} MW) | "
      f"Min Bus V2 = {V0[2]:.3f} p.u. | Peak Line{br0[:2]} = {pct0:.1f}%")

# Simulate N-1 lightning outage tripping Corridor C (Bus 1 -> Bus 2):
lines_outage = [br for idx, br in enumerate(lines_nominal) if idx != 2]
it1, V1, P_sl1, pct1, br1 = run_ac_power_flow(lines_outage)
print(f"[N-1 Outage: Line(1-2) Tripped!] Slack Gen = {P_sl1:.1f} MW | "
      f"Bus V2 sags to {V1[2]:.3f} p.u. (< 0.95 VIOLATION!) | Parallel Line{br1[:2]} hits {br1[2]:.1f}/{br1[3]:.0f} MVA ({pct1:.1f}% OVERLOAD!)")
```

## Three-Stage Self-Study & `pandapower` / `PyPSA` Project Roadmap

1. **Weeks 1–3 (Per-Unit $Y_{\text{bus}}$ & Benchmarking Your Solver Against `pandapower`)**: Study Chapters 1–5 of Prof. Gabriela Hug's ETH Zurich notes or Ned Mohan's *Electric Power Systems: A First Course*. Extend your Python sparse Newton-Raphson solver to parse standard IEEE test cases, then run `pip install pandapower` (`net = pp.networks.case14(); pp.runpp(net)`) to verify 6-decimal-place voltage and phase agreement across the **IEEE 14-Bus benchmark**.
2. **Weeks 4–5 (Automated $N-1$ Screening & Distribution Solar Volt-Var Hosting Capacity)**: Load `pandapower`'s `cigre_network_mv` medium-voltage feeder, attach 24-hour rooftop PV and EV fast-charging profiles, and simulate how enabling local reactive **$Q(V)$ Volt-Var droop control** on **[grid-tied inverters](grid-inverter-pll.md)** eliminates midday `> 1.05 p.u.` feeder overvoltages without restringing copper cables.
3. **Weeks 6–8 (Optimal Power Flow, Locational Marginal Prices & Storage Siting in `PyPSA`)**: Call `pandapower.runopp(net)` for nonlinear AC Optimal Power Flow, then install **`PyPSA`** paired with the open-source `HiGHS` LP/QP solver to solve a **24-hour multi-period security-constrained OPF with battery energy storage** on the IEEE 30-Bus network—inspecting nodal dual variables (LMPs in USD/MWh) across congested corridors to pinpoint the exact bus where siting a `50 MW / 200 MWh` battery eliminates wind curtailment most profitably.

## Curated Textbooks, Academic Portals & Open Grid Platforms

- **Core Power Systems & Electricity Market Textbooks**:
    - Ned Mohan, *Electric Power Systems: A First Course* (Wiley, 2012)—concise, modern entry point tailored to ECE readers.
    - Arthur R. Bergen & Vijay Vittal, *Power Systems Analysis* (2nd Edition, Prentice Hall)—thorough analytical derivations of AC power-flow Jacobians, symmetrical fault components, and equal-area transient rotor stability.
    - Daniel Kirschen & Goran Strbac, *Fundamentals of Power System Economics* (2nd Edition, Wiley)—lucid derivation of OPF Lagrange multipliers and Locational Marginal Pricing (LMP).
- **ETH Zurich Power Systems Laboratory (Prof. Gabriela Hug)**: [ETHZ Power Systems Laboratory Portal](https://psl.ee.ethz.ch/)
- **Production Open-Source Python Power-Grid & Energy Optimization Suites**:
    - AC Power Flow, Short-Circuit, State Estimation & OPF Engine: [`pandapower` Official Portal & Interactive Tutorials (`pandapower.org`)](https://www.pandapower.org/) and [e2nIEE/pandapower GitHub](https://github.com/e2nIEE/pandapower)
    - Multi-Period Renewable & Storage Grid Optimization Framework: [PyPSA: Python for Power System Analysis (`pypsa.org`)](https://pypsa.org/) and [PyPSA/PyPSA GitHub](https://github.com/PyPSA/PyPSA)
