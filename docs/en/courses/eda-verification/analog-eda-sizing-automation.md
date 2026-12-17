# Analog & Mixed-Signal Circuit Sizing Automation: Convex GP to Multi-Fidelity Bayesian EDA

> - **Foundational Research & Open Stack**: Stanford Stephen Boyd & Mark Horowitz (*Optimizing CMOS Op-Amp Design via Geometric Programming*) + Modern SPICE-in-the-Loop Surrogate Optimization (open research reference [`appleweiping/SPECTRA`](https://github.com/appleweiping/SPECTRA))
> - **Prerequisites**: Two-stage & folded-cascode op-amp pole-zero physics, **`Stanford EE 214B` ($g_m/I_D$ Analog IC Design)**, and **`Stanford EE 364A` (Convex Optimization & Gaussian Process fundamentals)**
> - **Lab & Simulation Stack**: `Python 3`, `CVXPY` (`gp=True` Disciplined Geometric Programming), batch `ngspice 42`, `SkyWater SKY130` open PDK, `PyTorch` / `BoTorch` (constrained multi-fidelity Bayesian optimization)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 70–95 hours (Boyd GP reproduction ~25 hours + $g_m/I_D$ parameterization & `ngspice` batch parser ~25 hours + multi-fidelity PVT-constrained Bayesian optimization ~30 hours)

## Why Digital Synthesis Scales to Billions of Gates While Analog Sizing Still Demands Deep Craft

In digital VLSI, nobody manually sizes the channel width $W$ and length $L$ of individual NAND gates. In analog and mixed-signal IC teams, however, experienced designers still spend weeks iterating transistor dimensions, bias currents, and compensation networks against tightly coupled, competing specifications: open-loop DC gain ($A_0$), unity-gain bandwidth (GBW), phase margin (PM), input-referred thermal and $1/f$ noise, PSRR, slew rate, output swing, and worst-case stability across **45 Process-Voltage-Temperature (PVT) corners** plus Pelgrom Monte Carlo mismatch.

Analog sizing resists naive automation because every knob pulls multiple specifications in opposite directions—raising tail current boosts GBW and slew rate while inflating overdrive voltage $V_{\text{ov}}$, crushing headroom, and degrading intrinsic gain $g_m r_o$—and nanoscale device behavior across weak, moderate, and strong inversion is governed by hundred-parameter **BSIM4 / PSP compact SPICE models** with no exact closed-form equations.

This module bridges two landmark generations of **Analog EDA (Circuit Sizing Automation)**: starting from **Stephen Boyd and Mark Horowitz's analytical Convex Geometric Programming (GP)** formulation at Stanford, and advancing to modern **physics-informed ($g_m/I_D$) multi-fidelity SPICE-in-the-loop Bayesian Optimization** actively deployed in contemporary DAC/ICCAD/TCAD research and industrial sizing engines.

---

## Three Generations of Analog Sizing Automation

### 1. Analytical Posynomial Geometric Programming (Boyd & Horowitz `GPCAD`)

In their classic Stanford work (*Optimizing CMOS Op-Amp Design via Geometric Programming*), Maria Hershenson, Stephen Boyd, and Thomas Lee / Mark Horowitz observed that under power-law or fitted monomial models, nearly every op-amp performance metric—active area, quiescent power, inverse transconductance, non-dominant-to-dominant pole separation, overdrive margin, and thermal noise—takes the form of a **monomial** or **posynomial** (sum of positive-coefficient products of powers) over strictly positive variables $\mathbf{x} = (W_1,\dots,W_n, L_1,\dots,L_n, I_{\text{bias}}, C_c) > 0$:
$$f(\mathbf{x}) = \sum_{k=1}^K c_k \prod_{i=1}^m x_i^{a_{ik}}, \quad c_k > 0, \; a_{ik} \in \mathbb{R}$$

Although $f(\mathbf{x}) \le 1$ is non-convex in raw geometric space, applying the **logarithmic change of variables $y_i = \ln x_i$ and taking logs** transforms every monomial equality into a linear hyperplane and every posynomial inequality into a strictly convex Log-Sum-Exp constraint:
$$\tilde{f}(\mathbf{y}) = \ln \sum_{k=1}^K \exp\Big(\ln c_k + \mathbf{a}_k^\top \mathbf{y}\Big) \le 0$$

- **Strengths & the Model-to-Silicon Gap**: Interior-point solvers find the **mathematically guaranteed global optimum** (or generate a dual certificate proving physical infeasibility!) in **30 milliseconds**, tracing entire power-vs-bandwidth Pareto surfaces effortlessly. However, analytical posynomial approximations diverge by 20%–50% from real sub-130 nm BSIM4/PSP foundry models across moderate inversion, short-channel DIBL, and velocity saturation—motivating direct SPICE-in-the-loop verification.

### 2. Physics-Informed Search Space Reparameterization via $g_m/I_D$

A notorious mistake in naive black-box "AI for Analog Sizing" papers is searching directly over raw geometric widths $W_i \in [0.5\,\mu\text{m}, 300\,\mu\text{m}]$ and raw gate bias voltages. Over 90% of random samples push differential pairs or cascode mirrors into deep triode or cutoff, wasting vast SPICE compute trying to learn basic Kirchhoff and saturation laws from scratch!

By embedding **`Stanford EE 214B` $g_m/I_D$ inversion-efficiency physics** directly into the optimizer's parameterization:

- Search over meaningful circuit invariants: inversion level $(g_m/I_D)_i \in [5, 22]\,\text{V}^{-1}$, channel length $L_i$, branch current ratios, and compensation capacitance $C_c$;
- Map $(g_m/I_D, L, I_D)$ to physical transistor widths $W_i = I_{D,i} / J_D\big((g_m/I_D)_i, L_i\big)$ via pre-characterized PDK current-density lookup tables or self-biased diode references. **Operating-point feasibility jumps from $<10\%$ to $>85\%$ on iteration zero.**

### 3. SPICE-in-the-Loop Multi-Fidelity Constrained Bayesian Optimization & `SPECTRA`

To guarantee foundry-accurate signoff without running tens of thousands of brute-force corner sweeps, modern analog sizing frameworks place batch `ngspice` directly inside a sample-efficient surrogate loop:

- **Constrained Gaussian Process Surrogates (`cEI` / `qNEHVI`)**: Independent Gaussian Processes model the posterior mean $\mu_m(\mathbf{x})$ and epistemic uncertainty $\sigma_m(\mathbf{x})$ of both the objective (power / Figure-of-Merit) and every nonlinear constraint ($\text{Gain} \ge 70\,\text{dB}$, $\text{PM} \ge 60^\circ$, $\min_j (V_{DS,j} - V_{DS,\text{sat},j}) \ge 80\,\text{mV}$). Acquisition functions weight expected objective improvement by the joint probability of satisfying all constraints simultaneously.
- **Multi-Fidelity Cost-Aware PVT Evaluation**: Evaluating a single nominal (`TT, 1.8V, 27C`) `.op` + `.ac` simulation in `ngspice` takes ~50 ms (low fidelity $s=0$), whereas evaluating full **45-corner PVT sweeps + large-signal `.tran` step settling + mismatch Monte Carlo** costs orders of magnitude more compute (high fidelity $s=1$). Multi-fidelity surrogates learn the cross-fidelity correlation structure—screening hundreds of candidates cheaply at nominal TT and triggering full multi-corner signoff only on high-confidence Pareto designs.
- **Open-Source Research Reference**: Explore **[`appleweiping/SPECTRA`](https://github.com/appleweiping/SPECTRA)** for an open-source research reference demonstrating modular SPICE-in-the-loop analog sizing automation, parametric netlist evaluation, and sample-efficient multi-specification circuit optimization.

---

## Hands-On Mini-Lab: Millisecond Convex GP Two-Stage Op-Amp Sizer in `CVXPY`

Install `pip install cvxpy` and run this 35-line Disciplined Geometric Program (`gp=True`) to solve for the globally minimal-power two-stage Miller-compensated CMOS op-amp driving $C_L = 2\,\text{pF}$ at $\text{GBW} \ge 80\,\text{MHz}$, $\text{Gain} \ge 66\,\text{dB}$, and $\text{SR} \ge 80\,\text{V}/\mu\text{s}$:

```python
#!/usr/bin/env python3
"""Convex Geometric Programming (GP) CMOS Two-Stage Op-Amp Sizing via CVXPY."""
import cvxpy as cp
import numpy as np

# Strictly positive GP decision variables:
# W1: diff-pair width (m), W6: 2nd-stage PMOS width (m),
# I1: Stage-1 tail current (A), I2: Stage-2 branch current (A), Cc: Miller cap (F)
W1 = cp.Variable(pos=True, name="W1")
W6 = cp.Variable(pos=True, name="W6")
I1 = cp.Variable(pos=True, name="I1")
I2 = cp.Variable(pos=True, name="I2")
Cc = cp.Variable(pos=True, name="Cc")

# Analytical anchor constants (180nm-class technology parameters)
L = 0.5e-6
KP_N, KP_P = 180e-6, 45e-6          # u_n*Cox, u_p*Cox (A/V^2)
LAMBDA_Sum = 0.12                   # (lambda_n + lambda_p) channel-length mod (1/V)
VDD, CL = 1.8, 2.0e-12              # 1.8V supply, 2.0 pF capacitive load

# Monomial device physics laws
gm1  = cp.sqrt(KP_N * (W1 / L) * I1)        # Stage-1 input transconductance
gm6  = cp.sqrt(2.0 * KP_P * (W6 / L) * I2)  # Stage-2 driver transconductance
vov1 = cp.sqrt(I1 / (KP_N * (W1 / L)))      # Diff-pair overdrive V_GS - V_TH
vov6 = cp.sqrt(2.0 * I2 / (KP_P * (W6 / L)))
a_v1 = gm1 / (0.5 * I1 * LAMBDA_Sum)        # Stage-1 open-loop voltage gain
a_v2 = gm6 / (I2 * LAMBDA_Sum)              # Stage-2 open-loop voltage gain
gbw_rad   = gm1 / Cc                        # Unity-gain bandwidth (rad/s)
p2_rad    = gm6 / (CL + Cc)                 # Non-dominant output pole (rad/s)
slew_rate = I1 / Cc                         # Slew rate limit (V/s)

constraints = [
    W1 >= 2e-6, W1 <= 300e-6, W6 >= 4e-6, W6 <= 600e-6,
    Cc >= 0.4e-12, Cc <= 8e-12,
    vov1 >= 0.10, vov1 <= 0.30,             # Enforce clean saturation headroom
    vov6 >= 0.12, vov6 <= 0.35,
    a_v1 * a_v2 >= 2000.0,                  # DC Gain >= 66 dB
    gbw_rad >= 2.0 * np.pi * 80e6,          # GBW >= 80 MHz
    p2_rad >= 2.6 * gbw_rad,                # Phase Margin >= ~63 deg (zero cancelled)
    slew_rate >= 80e6,                      # Slew Rate >= 80 V/us
]

# Objective: Globally minimize quiescent power VDD * (I1 + I2)
prob = cp.Problem(cp.Minimize(VDD * (I1 + I2)), constraints)
prob.solve(gp=True)

print(f"GP Status : {prob.status} | Min Power: {prob.value * 1e3:.3f} mW")
print(f"W1 = {W1.value*1e6:.1f} um | W6 = {W6.value*1e6:.1f} um | Cc = {Cc.value*1e12:.2f} pF")
print(f"I1 = {I1.value*1e6:.1f} uA | I2 = {I2.value*1e6:.1f} uA | Gain = {20*np.log10((a_v1*a_v2).value):.1f} dB")
```

Seeding a `SkyWater SKY130` `ngspice` Bayesian trust-region optimizer around this convex GP warm-start converges to full PVT-compliant BSIM4 silicon sizing in a fraction of pure random-restart budgets!

---

## Analog Sizing Automation Pitfalls

!!! warning "Three Classic Failure Modes in Automated Analog Circuit Optimization"
    - **Optimizing `.ac` Metrics Alone Without `.tran` Step-Response Verification**: Small-signal `.ac` linearizes around a single DC point! Automated optimizers frequently exploit deceptive operating points that boast $80\,\text{dB}$ small-signal gain and $65^\circ$ phase margin on `.ac`, yet suffer catastrophic large-signal slewing lockup, CMFB latch-up, or microsecond pole-zero doublet settling tails under a full-swing `.tran` step testbench.
    - **Nominal-Corner (`TT 27C`) Cliff-Edge Fragility**: Unconstrained single-corner optimization pushes cascode transistors right onto the $V_{DS} = V_{DS,\text{sat}}$ boundary to maximize $r_o$. Shifting to `SS -40C` or `FF 125C` moves $V_{TH}$ by $40\,\text{mV}$, plunging tail mirrors into triode and collapsing gain by $35\,\text{dB}$. Always enforce explicit saturation margin constraints across worst-case PVT corners.
    - **Zero Post-Layout Parasitic Guardband**: A pre-layout schematic sized to hit $\text{GBW} = 80.1\,\text{MHz}$ with zero margin will drop below $65\,\text{MHz}$ after Magic/KLayout RC parasitic extraction (PEX). Always build a 15%–25% bandwidth/phase-margin guardband or attach estimated wiring capacitances during schematic sizing.

---

## Public Resources & Research Links

- **Stephen Boyd's Stanford Op-Amp Geometric Programming Paper & Lecture Archive**: <https://web.stanford.edu/~boyd/papers/opamp.html>
- **`SPECTRA` Open-Source Analog Circuit Sizing & Optimization Research Reference**: <https://github.com/appleweiping/SPECTRA>
- **`CVXPY` Disciplined Geometric Programming (`gp=True`) Official Tutorial**: <https://www.cvxpy.org/tutorial/dgp/index.html>
- **`BoTorch` Constrained, Multi-Objective & Multi-Fidelity Bayesian Optimization Library**: <https://botorch.org/>
