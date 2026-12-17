# UCB EECS 149: Introduction to Embedded and Cyber-Physical Systems

> - **Institution & Instructors**: UC Berkeley / Edward A. Lee & Sanjit A. Seshia
> - **Prerequisites**: Embedded C fluency, signals & systems / differential equations basics, and introductory computer architecture (complete Stanford CS 107E or UT Austin EE 319K first)
> - **Lab & Simulation Stack**: Embedded C, ARM Cortex-M4F (`nRF52840`) + Kobuki mobile robot platform, `Lingua Franca` (deterministic CPS coordination language), formal model-checking tools (`SPIN` / `NuSMV` / LTL verifiers)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 95–120 hours (Lee & Seshia textbook mastery + IMU/robot hybrid-state labs + real-time scheduling & formal verification problem sets)

## Why "It Compiled and Didn't Crash" Fails in Cyber-Physical Systems

After finishing a bare-metal microcontroller course, you know how to read an I2C gyroscope and spin a PWM motor. Yet when you engineer a quadrotor flight controller, automotive anti-lock braking (ABS), surgical robotics, or grid protection relays, a profound paradigm shift occurs: **in desktop or web software, a 25 ms latency spike is a minor UI hiccup; in a Cyber-Physical System (CPS), 25 ms of feedback-loop phase lag erodes closed-loop phase margin and crashes the aircraft.**

Created at UC Berkeley by CPS pioneer **Edward A. Lee** and formal-verification authority **Sanjit A. Seshia**—and backed by their celebrated open-access MIT Press textbook—**EECS 149** elevates embedded engineering from ad-hoc C hacking into a rigorous systems discipline uniting **continuous physical dynamics, discrete hybrid state machines, mathematical real-time scheduling guarantees, and temporal-logic formal verification**.

## Four Foundational Pillars of EECS 149

### 1. Hybrid Systems: Coupling Continuous ODEs with Discrete Automata

Physical plants evolve in continuous time ($\dot{x}(t) = f(x(t), u(t))$), whereas digital controllers execute discrete state transitions. EECS 149 formalizes their interaction through **Extended Finite State Machines** and **Hybrid Automata**—exposing subtle modeling pathologies such as **Zeno behavior** (taking infinitely many discrete transitions in finite physical time) and noisy boundary chattering (and how to design provably stable hysteresis guards).

### 2. Deterministic Concurrency Beyond Raw Threads (`Lingua Franca`)

Building directly on Edward Lee's famous critique *The Problem with Threads*, the course examines why shared-memory multithreading with mutexes injects catastrophic timing nondeterminism into safety-critical controllers. You study Synchronous-Reactive (SR) models, dataflow actors, timed statecharts, and Berkeley's modern open-source coordination framework **`Lingua Franca` (LF)**, which treats **logical time and physical deadlines** as first-class language constructs to guarantee deterministic concurrent execution.

### 3. Real-Time Scheduling Mathematics & Priority Inversion

Instead of guessing RTOS task priorities by trial and error, you prove hard real-time schedulability mathematically:

- **Rate Monotonic Scheduling (RMS)**: Assigning higher fixed priorities to shorter-period tasks, deriving the classic Liu & Layland utilization bound $\sum_{i=1}^n \frac{C_i}{T_i} \le n(2^{1/n} - 1) \to \ln 2 \approx 69.3\%$, and performing exact worst-case response-time analysis when task sets exceed $69.3\%$;
- **Earliest Deadline First (EDF)**: Proving **100% single-core utilization optimality** under dynamic priorities while understanding domino deadline-miss cascades under transient overload;
- **Priority Inversion & Mars Pathfinder Post-Mortem**: Tracing how a medium-priority task preempting a mutex-holding low-priority task starved the highest-priority bus-management thread on NASA's 1997 **Mars Pathfinder** lander—causing repeated watchdog resets on Mars until engineers remotely enabled **Priority Inheritance Protocol (PIP)** / **Priority Ceiling Protocol (PCP)** in VxWorks!

### 4. Linear Temporal Logic (LTL) & Formal Model Checking

Simulation and bench testing can only sample finitely many trajectories; they can never prove the absence of corner-case concurrency deadlocks. Sanjit Seshia introduces **Linear Temporal Logic (LTL)**—expressing crisp safety (`G`: Globally) and liveness (`F`: Finally, `U`: Until, `X`: Next) specifications such as *"Every collision-sensor trigger is followed within 5 ms by brake actuation, and brake release never occurs while wheel slip exceeds threshold"*—and running automated state-space reachability / model checkers to synthesize concrete counterexample traces whenever an invariant can be violated.

## End-to-End Sensor-to-Actuator Latency & Jitter Budgeting

Across the robotics labs (fusing accelerometer and gyroscope MEMS sensors via complementary/tilt filtering and driving multi-mode autonomous obstacle navigation on an ARM Cortex-M4F controller), you learn to account for every microsecond in the **sensor-to-actuator latency budget**: MEMS anti-aliasing filter group delay → I2C/SPI bus serialization time → interrupt masking & preemption jitter → Worst-Case Execution Time (WCET) → PWM update deadtime.

## Public Resources & Free MIT Press Textbook

- **Free Official Textbook Download (*Introduction to Embedded Systems: A Cyber-Physical Systems Approach, 2nd Edition* by Edward A. Lee & Sanjit A. Seshia, complete MIT Press PDF legally free!)**: <https://ptolemy.berkeley.edu/books/leeseshia/>
- **UC Berkeley EECS 149 Official Course Catalog & Archive**: <https://www2.eecs.berkeley.edu/Courses/EECS149/>
- **Lingua Franca Open-Source Deterministic Real-Time CPS Framework**: <https://www.lf-lang.org/>
