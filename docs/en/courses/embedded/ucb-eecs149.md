# UCB EECS 149: Introduction to Embedded and Cyber-Physical Systems

> - **Institution & Instructors**: UC Berkeley / Edward A. Lee & Sanjit A. Seshia
> - **Prerequisites**: Embedded C fluency, signals & systems / differential equations basics, and introductory computer architecture (complete [Stanford CS 107E](stanford-cs107e.md) or [UT Austin ECE 319K](utaustin-ee319k.md) first)
> - **Lab & Simulation Stack**: Embedded C, ARM Cortex-M4F (`nRF52840`) / Kobuki mobile robot platform, `Lingua Franca` (deterministic CPS coordination language), `Python` real-time schedulability & model-checking analyzers, plus heterogeneous SoC CPS design (multi-board **Xilinx Zynq `PYNQ-Z2`** project reference [`Embedded-Cry-Detection-and-Soothing-System`](https://github.com/appleweiping/Embedded-Cry-Detection-and-Soothing-System))
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 95–120 hours (Lee & Seshia free MIT Press textbook + IMU/robot hybrid-automata labs + exact response-time analysis & LTL verification problem sets)

## Why "It Compiled and Ran for an Hour" Fails in Cyber-Physical Systems

After completing bare-metal, peripheral interfacing, and RTOS courses, you know how to sample an I2C gyroscope and drive a PWM actuator. Yet when you engineer a quadrotor flight controller, automotive anti-lock braking (ABS), closed-loop medical monitoring hardware, or power-grid protection relays, a fundamental physical reality takes over: **in desktop or web software, a 25 ms latency spike is a harmless UI hiccup; in a Cyber-Physical System (CPS), 25 ms of feedback-loop phase lag erodes closed-loop phase margin and destabilizes the physical plant.**

Created at UC Berkeley by CPS pioneer **Edward A. Lee** and formal-verification authority **Sanjit A. Seshia**—and accompanied by their free open-access MIT Press textbook—**EECS 149** elevates embedded engineering from ad-hoc C coding into a rigorous systems discipline uniting **continuous physical dynamics, discrete hybrid state machines, exact real-time schedulability proofs, and temporal-logic formal verification**.

---

## Four Foundational Pillars of EECS 149

### 1. Hybrid Systems: Coupling Continuous ODEs With Discrete Automata

Physical plants evolve in continuous time ($\dot{\mathbf{x}}(t) = f(\mathbf{x}(t), \mathbf{u}(t))$), whereas digital controllers execute discrete mode transitions. EECS 149 formalizes their closed-loop interaction via **Extended Finite State Machines** and **Hybrid Automata**, exposing dangerous modeling pathologies before hardware is ever powered on:

- **Zeno Behavior**: Taking infinitely many discrete mode switches in finite physical time (stalling numerical simulators and burning out physical relays/MOSFETs);
- **Noisy Boundary Chattering**: Millivolt ADC thermal noise dithering across a single scalar threshold and chattering actuators—solved provably via **hysteresis guard bands**.

### 2. Deterministic Concurrency Beyond Raw Threads (`Lingua Franca`)

Building directly on Edward Lee's famous critique *The Problem with Threads*, the course examines why shared-memory multithreading with ad-hoc mutexes injects astronomical state-interleaving nondeterminism into safety-critical loops. You compare Synchronous-Reactive (SR) semantics, dataflow actors, timed statecharts, and Berkeley's open-source coordination language **`Lingua Franca` (LF)**—which promotes **logical timestamps and physical `deadline(5 msec)` violation handlers** to first-class compiler primitives, eliminating data races by construction.

### 3. Exact Real-Time Scheduling Mathematics: Beyond the 69.3% Bound

Rather than assigning RTOS task priorities by guesswork, you prove hard real-time deadline guarantees mathematically:

- **Rate Monotonic Scheduling (RMS) & Exact Response-Time Analysis (RTA)**: Assigning higher fixed priorities to shorter-period tasks yields the classic Liu & Layland sufficient utilization bound $\sum_{i=1}^n \frac{C_i}{T_i} \le n(2^{1/n} - 1) \to \ln 2 \approx 69.3\%$. EECS 149 goes further, teaching the **exact worst-case Response-Time Analysis fixed-point recurrence** incorporating priority-inheritance mutex blocking $B_i$:
  $$R_i^{(k+1)} = C_i + B_i + \sum_{j \in hp(i)} \left\lceil \frac{R_i^{(k)}}{T_j} \right\rceil C_j$$
  proving whether high-utilization (85%–95%) harmonic or mixed-period industrial task sets meet every hard deadline $R_i \le D_i$!
- **Earliest Deadline First (EDF) & Priority Inversion**: Proving **100% single-core utilization optimality** under dynamic EDF scheduling, analyzing domino deadline-miss cascades under transient overload, and bounding mutex blocking under **Priority Inheritance (PIP)** and **Priority Ceiling Protocol (PCP)**.

### 4. Linear Temporal Logic (LTL) & Automated Model Checking

Bench testing only samples finitely many physical trajectories; it can never prove the absence of corner-case concurrency deadlocks. Sanjit Seshia introduces **Linear Temporal Logic (LTL)**—writing precise safety (`G`: Globally) and bounded liveness (`F`: Finally, `U`: Until, `X`: Next) specifications, and running finite-state model checkers to exhaustively verify invariants or synthesize minimal counterexample traces.

---

## Hands-On Mini-Lab: Exact Hard-Real-Time Response-Time Analysis (RTA) Verifier in Python

Run this zero-dependency Python script implementing automotive/avionics-standard **Exact Response-Time Analysis with mutex blocking $B_i$**. Watch it prove mathematically that an **88.0%-utilized** 3-task control system—far exceeding the conservative 78.0% Liu-Layland 3-task sufficient bound—still meets every hard deadline with exact deterministic slack margins:

```python
#!/usr/bin/env python3
"""Exact Hard-Real-Time Response-Time Analysis (RTA) with Mutex Blocking B_i."""
import math

# Task tuple: (name, WCET C_i [ms], Period T_i [ms], Deadline D_i [ms], Max Blocking B_i [ms])
# Ordered strictly by Rate-Monotonic priority (shortest period = highest priority)
TASKS = [
    ("FOC_Current_Loop",  0.35,  1.0,  1.0, 0.05),  # U = 35.0%
    ("IMU_Attitude_EKF",  1.40,  5.0,  5.0, 0.15),  # U = 28.0%
    ("Sonar_Obstacle_SM", 5.00, 20.0, 20.0, 0.00),  # U = 25.0% -> Total U = 88.0%!
]

def verify_rta_schedulability(tasks: list[tuple[str, float, float, float, float]]) -> None:
    n = len(tasks)
    total_u = sum(c / t for _, c, t, _, _ in tasks)
    ll_bound = n * (2.0 ** (1.0 / n) - 1.0)
    print(f"Total CPU Utilization : {total_u*100:.1f}% (Liu-Layland Sufficient Bound: {ll_bound*100:.1f}%)\n")

    for i, (name, c_i, t_i, d_i, b_i) in enumerate(tasks):
        # Fixed-point recurrence: R_{k+1} = C_i + B_i + sum_{j < i} ceil(R_k / T_j) * C_j
        r = c_i + b_i
        while True:
            interference = sum(math.ceil(r / tasks[j][2]) * tasks[j][1] for j in range(i))
            r_next = c_i + b_i + interference
            if r_next > d_i:
                print(f"[FAIL] {name:18s} | WCRT > {d_i:.2f} ms HARD DEADLINE MISSED!")
                break
            if abs(r_next - r) < 1e-9:
                slack_pct = (d_i - r_next) / d_i * 100.0
                print(f"[PASS] {name:18s} | WCRT = {r_next:5.2f} ms <= D = {d_i:5.2f} ms (Margin: {slack_pct:4.1f}%)")
                break
            r = r_next

if __name__ == "__main__":
    verify_rta_schedulability(TASKS)
```

---

## Multi-Board Heterogeneous CPS Case Study (`PYNQ-Z2` Edge Sensing & Actuation)

A signature capstone of EECS 149 is architecting an end-to-end multi-node Cyber-Physical System uniting physical signal conditioning, edge inference/DSP, deterministic inter-board communication, and closed-loop state-machine actuation:

- **Open-Source Multi-Board Reference Project ([`appleweiping/Embedded-Cry-Detection-and-Soothing-System`](https://github.com/appleweiping/Embedded-Cry-Detection-and-Soothing-System))**: Built across interconnected **Xilinx Zynq-7000 `PYNQ-Z2` (dual-core ARM Cortex-A9 + programmable FPGA fabric)** boards, this project integrates real-time edge acoustic cry detection, cross-board telemetry synchronization, hysteresis-guarded mode transitions, and automated physical soothing actuation. Study its architecture to see how **end-to-end sensor-to-actuator latency budgets** (acoustic windowing $\rightarrow$ feature extraction $\rightarrow$ cross-board transport $\rightarrow$ actuator interlock state machine) are partitioned cleanly across heterogeneous embedded hardware.

---

## Safety-Critical CPS Engineering Pitfalls

!!! warning "Two Classic Failures in Real-Time Cyber-Physical Systems"
    - **Plugging Average Execution Time Into WCET Equations**: Bench profiling measures *average-case* latency, whereas hard real-time proofs require **Worst-Case Execution Time ($C_i = \text{WCET}$)**. A single cold instruction-cache miss, dynamic `malloc()` coalescing sweep, or unbounded data-dependent loop can inflate a 0.2 ms nominal routine to 4.5 ms and collapse downstream deadlines. Ban dynamic heap allocation inside real-time control loops and bound every loop statically!
    - **Software-Triggered ADC Sampling Jitter**: Triggering an ADC conversion *after* an RTOS task wakes from `vTaskDelay(1)` injects preemption jitter $\Delta t$ directly into sampling instants—producing effective voltage error $\Delta V \approx \frac{dx}{dt}\Delta t$ and corrupting derivative/filter phase! **Always trigger periodic ADCs directly from a dedicated hardware timer output compare signal, using DMA completion interrupts merely to hand buffered blocks to the processing task.**

---

## Public Resources, Free Textbook & Project Links

- **Free Official MIT Press Textbook (*Introduction to Embedded Systems: A Cyber-Physical Systems Approach, 2nd Edition* by Edward A. Lee & Sanjit A. Seshia)**: <https://ptolemy.berkeley.edu/books/leeseshia/>
- **UC Berkeley EECS 149 Official Course Catalog & Lab Archives**: <https://www2.eecs.berkeley.edu/Courses/EECS149/>
- **`Lingua Franca` Open-Source Deterministic Real-Time CPS Coordination Language**: <https://www.lf-lang.org/>
- **Multi-Board Heterogeneous `PYNQ-Z2` CPS Project Reference (`Embedded-Cry-Detection-and-Soothing-System`)**: <https://github.com/appleweiping/Embedded-Cry-Detection-and-Soothing-System>
