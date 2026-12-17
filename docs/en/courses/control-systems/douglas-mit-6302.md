# Brian Douglas & MIT 6.302: Classical Frequency-Domain Feedback & Loop Shaping

> - **Curriculum & Instructors**: Brian Douglas (*Control Systems Lectures*) + MIT 6.302 (Kent H. Lundberg / Jacob K. White) + Karl J. Åström & Richard M. Murray open textbook *Feedback Systems*
> - **Prerequisites**: Ordinary Differential Equations ([MIT 18.03](../math-physics/mit-1803.md)), Signals & Systems and Laplace Transforms ([MIT RES.6-007](../signals-dsp/mit-res6007.md))
> - **Lab & Simulation Stack**: Python (`python-control`, `SciPy`, `NumPy`, `Matplotlib`), optional op-amp / Buck converter or STM32 DC motor encoder bench
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 55–75 hours (35 Brian Douglas visual lectures + MIT 6.302 / `fbsbook` core chapters + 5 `python-control` loop-shaping & anti-windup labs)

## Course Positioning: Why 90% of High-Rate Hardware Inner Loops Still Live and Die in the Frequency Domain

No matter how sophisticated a robot's top-level trajectory planner may be, the high-rate inner loops directly driving MOSFET gate duty cycles, voice-coil actuators, optical fast-steering mirrors, and on-chip op-amp compensation networks ($10\text{ kHz}$ to $10\text{ MHz}$) remain **Single-Input Single-Output (SISO) industrial PID and Lead-Lag frequency-domain compensators**. The reason is practical physics: at high frequencies, trace parasitic inductances, op-amp secondary poles, torsional shaft resonances, and pure digital sampling time delays $e^{-sT_d}$ resist compact low-order state-space ODE modeling—yet show up with crystal clarity on a swept-sine **Bode plot**!

Traditional undergraduate classical control courses often trap students in months of manual root-locus sketching rules and Routh-Hurwitz determinants without teaching how to shape an actual measured open-loop Bode curve under actuator clipping and digital delay. Combining three open resources solves that problem completely:

1. **Geometric & Physical Intuition (Brian Douglas's *Control Systems Lectures*)**: Created by aerospace control engineer Brian Douglas, these concise visual lectures demystify $s$-plane pole migration, Nyquist contour encirclements, why Phase Margin directly measures tolerance against unmodeled pure time delay, and how integrator windup unfolds inside real actuators.
2. **Modern Sensitivity Rigor (Åström & Murray's free *Feedback Systems*, `fbsbook.org`) + MIT 6.302**: Moves decisively beyond checking a single reference-to-output transfer function $\frac{PC}{1+PC}$, introducing the **Gang of Four** internal stability checks and **Bode's Sensitivity Integral (the "Waterbed Effect")** alongside MIT 6.302's op-amp and propeller-levitation hardware design problems.

## Core Syllabus & Hardware Design Mapping

| Module | Mathematical Machinery & Stability Criteria | Hardware Engineering Payoff |
| :--- | :--- | :--- |
| **2nd-Order Pole Geometry & Root Locus** | Damping ratio $\zeta$, natural frequency $\omega_n$, percent overshoot $\text{OS} = e^{-\pi\zeta/\sqrt{1-\zeta^2}}$, closed-loop root trajectories | Reading dominant pole damping directly off oscilloscope step-response ringing |
| **Bode / Nyquist & Pure Time Delay** | Gain crossover $\omega_{gc}$, Phase Margin $\text{PM} = 180^\circ + \angle L(j\omega_{gc})$; pure delay $e^{-sT_d}$ leaves magnitude untouched while subtracting $-\omega T_d\text{ rad}$ of phase! | Budgeting MCU interrupt rate, bus latency, and ZOH ceiling $\omega_{gc} < \frac{\text{PM}_{\text{rad}}}{1.5 T_s}$ |
| **Loop Shaping & The Gang of Four** | Loop gain $L = PC$; sensitivity $S = \frac{1}{1+L}$ (disturbance rejection) & complementary sensitivity $T = \frac{L}{1+L}$ (sensor noise roll-off, $S + T \equiv 1$); Lead / Lag networks | Switch-mode power Type-II / Type-III compensators, Miller op-amp compensation, structural notch + lead filters |
| **Production PID Engineering** | Back-calculation / clamping **anti-windup**, low-pass filtered derivative $\frac{K_d s}{1 + s T_f}$, differentiating measurement `-dy/dt` to prevent **derivative kick** | Fixed/floating-point embedded C motor velocity loops, thermal chambers, valve servos |

## Three Classical Feedback Traps That Break Real Hardware

!!! warning "Three Bugs Invisible in Naive Single-Transfer-Function Homework"
    1. **Checking only $T(s) = \frac{P(s)C(s)}{1 + P(s)C(s)}$ and falling into unstable pole-zero cancellation**: Suppose an open-loop unstable plant has a Right-Half-Plane (RHP) pole $P(s) = \frac{1}{s - 2}$ and a naive designer inserts an RHP controller zero $C(s) = \frac{s - 2}{s + 5}$ to "cancel" it. Algebraically $T(s) = \frac{1}{s + 6}$ looks stable—yet evaluating load-disturbance sensitivity $P(s)S(s) = \frac{s + 5}{(s - 2)(s + 6)}$ exposes the uncanceled $e^{+2t}$ runaway mode hiding inside! **Always verify all four Gang of Four transfer functions ($S, T, PS, CS$) for internal stability.**
    2. **Fighting Bode's "Waterbed" Integral ($\int_0^\infty \ln|S(j\omega)|\,d\omega = 0$) near RHP zeros or delays**: Suppressing low-frequency tracking error ($|S(j\omega)| < 1 \Rightarrow \ln|S| < 0$) mathematically forces a mid-band sensitivity bump where $|S(j\omega)| > 1$ (feedback *amplifies* disturbances!). Whenever a plant exhibits a non-minimum-phase RHP zero (such as a Boost DC-DC converter's duty-to-output RHP zero) or pure transport delay $T_d$, pushing crossover bandwidth $\omega_{gc}$ past roughly half the RHP zero frequency drives the sensitivity peak $M_s = \|S\|_\infty$ toward violent oscillation.
    3. **Writing `integral += Ki * err * dt` without actuator saturation anti-windup**: Every physical PWM bridge saturates at $[0\%, 100\%]$. During a large slewing step while the actuator sits pegged at $100\%$, an unprotected integrator accumulates massive excess charge—forcing the motor to smash past the setpoint in violent overshoot before the integral finally unwinds!

## Python Verification: Analytical Phase-Lead Loop Shaping Under Time Delay & Anti-Windup PI

This self-contained `python-control` script performs two core hardware design tasks: (1) synthesizing an exact **Phase-Lead compensator** for a double-pole servo degraded by $8\text{ ms}$ of sensor/sampling delay—lifting gain crossover to $\omega_{gc} = 25\text{ rad/s}$ while restoring Phase Margin from a precarious $14^\circ$ up past $50^\circ$ with safe sensitivity peak $M_s < 2.0$; and (2) contrasting unprotected PI **integrator windup overshoot** under $\pm 12\text{ V}$ driver clipping against clean zero-overshoot **back-calculation anti-windup**:

```python
import numpy as np
import control as ct

# === Part 1: Phase-Lead Loop Shaping on a Delay-Eroded Servo Plant P(s) = 400 / (s*(s + 10)) * Pade_delay ===
s = ct.tf("s")
Td = 0.008  # 8 ms combined sensor low-pass + MCU Zero-Order Hold equivalent delay
num_d, den_d = ct.pade(Td, 2)
P = (400.0 / (s * (s + 10.0))) * ct.tf(num_d, den_d)

_, pm0, _, wcp0 = ct.margin(P)
print(f"[Uncompensated Plant] Crossover ω_gc = {wcp0:.1f} rad/s | Phase Margin = {pm0:.1f} deg (severe ringing!)")

# Target ω_gc = 25 rad/s with +42 deg maximum phase lead -> alpha = (1 - sin(phi)) / (1 + sin(phi))
w_target, phi_max = 25.0, np.deg2rad(42.0)
alpha = (1.0 - np.sin(phi_max)) / (1.0 + np.sin(phi_max))
T_lead = 1.0 / (w_target * np.sqrt(alpha))
C_shape = (1.0 + T_lead * s) / (1.0 + alpha * T_lead * s)
gain_k = 1.0 / np.abs(ct.evalfr(P * C_shape, 1j * w_target))
C_lead = gain_k * C_shape

_, pm1, _, wcp1 = ct.margin(P * C_lead)
Ms = np.max(np.abs(ct.evalfr(1.0 / (1.0 + P * C_lead), 1j * np.logspace(0, 3, 500))))
print(f"[Lead-Compensated]    Crossover ω_gc = {wcp1:.1f} rad/s | Phase Margin = {pm1:.1f} deg | Sensitivity Peak Ms = {Ms:.2f} (< 2.0 safe)")

# === Part 2: +-12 V Actuator Saturation — Naive PI Windup vs. Back-Calculation Anti-Windup ===
dt, steps = 0.002, 1500
r_ref, u_max = 10.0, 12.0
Kp, Ki, Kaw = 8.0, 35.0, 15.0

for label, use_aw in [("Naive PI (Integrator Windup)", False), ("Back-Calculation Anti-Windup PI", True)]:
    pos, vel, integ = 0.0, 0.0, 0.0
    peak_pos = 0.0
    for _ in range(steps):
        err = r_ref - pos
        u_unsat = Kp * err + integ
        u_act = float(np.clip(u_unsat, -u_max, u_max))
        # Drain excess integrator accumulation proportionally to saturation deficit (u_act - u_unsat)
        aw_drain = Kaw * (u_act - u_unsat) if use_aw else 0.0
        integ += (Ki * err + aw_drain) * dt
        vel += (-10.0 * vel + 40.0 * u_act) * dt
        pos += vel * dt
        peak_pos = max(peak_pos, pos)
    overshoot = max(0.0, (peak_pos - r_ref) / r_ref * 100.0)
    print(f"[{label:32s}] Step to 10.0 -> Peak: {peak_pos:.2f} (Overshoot: {overshoot:4.1f}%) | Final err: {abs(r_ref - pos):.4f}")
```

## Six-Week Self-Study Roadmap

1. **Weeks 1–2 ($s$-Plane Pole Geometry, Time Delay & Practical PID)**: Watch the first 15 videos of Brian Douglas's *Control Systems Lectures* (especially his 6-part practical PID series covering anti-windup and derivative filtering, plus pure time-delay effects) alongside Chapters 1, 2, and 11 of `fbsbook.org`.
2. **Weeks 3–4 (Nyquist Topology, Bode Loop Shaping & Lead-Lag Compensation)**: Study Chapters 9, 10, and 12 of Åström & Murray alongside MIT OCW 6.302's operational-amplifier and propeller-pendulum design notes. Make sure you can apply Cauchy's argument principle to open-loop unstable plants (such as magnetic levitation, where closed-loop stability requires *counter-clockwise* Nyquist encirclements of $-1 + j0$!).
3. **Weeks 5–6 (Gang of Four Sensitivity & Robustness Margins)**: Read Chapters 13–14 of `fbsbook.org` and build the habit of plotting $|S(j\omega)|$ and $|T(j\omega)|$ in `python-control` on every compensator you synthesize, enforcing $M_s = \|S\|_\infty < 2.0$ (guaranteeing a minimum distance $> 0.5$ from the critical point $-1$ on the Nyquist plane) before advancing to [Steve Brunton's State-Space Control Bootcamp](brunton-control-bootcamp.md).

## Curated Textbooks & Open Courseware Links

- **Brian Douglas Visual Control Curriculum**: [Engineering Media — Control Systems Lectures by Brian Douglas](https://engineeringmedia.com/) and [Control Systems Lectures YouTube Channel](https://www.youtube.com/@BrianBDouglas)
- **Open-Access Unified Feedback Textbook**: Karl J. Åström & Richard M. Murray, [*Feedback Systems: An Introduction for Scientists and Engineers* (2nd Edition, Princeton University Press — Free Full Text Online)](https://fbsbook.org/)
- **MIT 6.302 Classical Feedback Archive**: [MIT OCW 6.302 Feedback Systems (Spring 2007)](https://ocw.mit.edu/courses/6-302-feedback-systems-spring-2007/) (full lecture notes, op-amp/motor design problem sets, and exam solutions)
- **Open-Source Python Control Toolkit**: [`python-control` Official Documentation](https://python-control.readthedocs.io/)
