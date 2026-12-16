# EE Learning Roadmap

The Electrical & Computer Engineering (EE / ECE) curriculum looks like **one thick trunk branching into four distinct canopies**. The first three semesters—**Linear Algebra, Differential Equations & Probability, Electromagnetism, Circuits, Signals & Systems, and Digital Logic**—form a shared mathematical and physical vocabulary. Past that trunk, Analog/RF IC design, Computer Architecture & VLSI, DSP/Communications/Robotics, and Embedded/Power systems diverge rapidly across physical scales and toolchains.

The highest-leverage self-study strategy is therefore **never** grinding all 38 courses sequentially. Instead: **spend 4–6 months locking down the shared core trunk, then immediately pick one primary specialization track (Track A–D) and build verified simulation or silicon/hardware artifacts all the way to the top.**

---

## Global Prerequisite & Track Graph

```mermaid
flowchart TD
    subgraph Foundations["1. Math & Physics Foundations"]
        M1806["MIT 18.06 Linear Algebra"]
        M1803["MIT 18.03 Differential Equations"]
        M6041["MIT 6.041 Probabilistic Systems"]
        M802["MIT 8.02 Electricity & Magnetism"]
        EE364A["Stanford EE 364A Convex Optimization"]
    end

    subgraph Core["2. Shared EE Core Trunk"]
        EE16["UCB EECS 16A/B Info Devices & Systems"]
        C6002["MIT 6.002 / GT ECE 2040 Circuits"]
        DDCA["ETHZ DDCA + HDLBits Digital Design"]
        SIG["MIT RES.6-007 & UCB EE 120 Signals & Systems"]
    end

    subgraph AnalogTrack["Track A: Analog, AMS & RF IC"]
        LAB6101["MIT 6.101 Analog Lab"]
        RAZAVI["UCLA Razavi Electronics I/II & MIT 6.012"]
        HAJ["Caltech Hajimiri Analog Design"]
        IC["Stanford EE 214B (gm/Id) & UCB EE 140/240B"]
        RF["MIT 6.013 EM → Razavi RF & PySDR"]
    end

    subgraph DigitalTrack["Track B: Digital Systems, Arch & VLSI"]
        N2T["Nand2Tetris / MIT 6.004"]
        ARCH["UCB CS 61C → Cornell ECE 4750"]
        FPGA["MIT 6.111 & Cornell ECE 5760 FPGA SoC"]
        ASIC["MIT 6.375 → TinyTapeout / OpenROAD Silicon"]
    end

    subgraph SignalControlTrack["Track C: DSP, Comms, Control & Robotics"]
        FFT["Stanford EE 261 Fourier → UCB EE 123 DSP"]
        COMMS["MIT 6.02/6.450 Digital Comms & MacKay ITILA"]
        CTRL["Control Bootcamp & MIT 6.302 Feedback Control"]
        ROBO["MIT 6.832 Underactuated Robotics & ETHZ AMR"]
    end

    subgraph EmbeddedPowerTrack["Track D: Embedded, CPS & Power Electronics"]
        EMB["Stanford CS 107E Bare-Metal & UT EE 319K ARM"]
        CPS["UCB EECS 149 Cyber-Physical Systems"]
        PWR["CU Boulder ECEN 5797 Power Electronics"]
    end

    M1806 --> EE16
    M1803 --> C6002
    M802 --> C6002
    M1803 --> SIG
    M1806 --> SIG
    M1806 --> EE364A

    C6002 --> LAB6101 --> RAZAVI --> HAJ --> IC
    M802 --> RF
    RAZAVI --> RF

    DDCA --> N2T --> ARCH --> ASIC
    DDCA --> FPGA --> ASIC

    SIG --> FFT --> COMMS
    M6041 --> COMMS
    SIG --> CTRL --> ROBO
    EE364A --> ROBO

    DDCA --> EMB --> CPS
    C6002 --> PWR
    CTRL --> PWR
```

---

## Stage 0: Fast-Start Bootstrap (For Beginners & CS Crossover Learners)

If you are coming from pure software or starting freshman year, jumping straight into transistor small-signal meshes or partial differential wave equations kills momentum. Start with this **4-course fast-feedback bootstrap**:

1. **[MIT 18.06 Linear Algebra](courses/math-physics/mit-1806.md)** + **[UCB EECS 16A/B](courses/circuits/ucb-ee16ab.md)**: Berkeley connects subspaces, least squares, circuits, op-amps, GPS correlation, and state-space LQR control through hands-on capacitive touchscreens, compressive imaging, and acoustic localization labs in Python.
2. **[Nand2Tetris](courses/digital-arch/nand2tetris.md)** → **[ETHZ DDCA](courses/digital-arch/ethz-ddca.md)** + **[HDLBits](courses/digital-arch/hdlbits.md)**: Demystify how Boolean gates build an ALU, CPU, assembler, and compiler in two weeks, then immediately drill real synchronous Verilog timing and finite-state machines on HDLBits so you stop writing HDL like sequential C.
3. **[MIT 6.002 Circuits and Electronics](courses/circuits/mit-6002.md)** (with `LTspice`): Master the lumped-matter discipline and see how the exact same MOSFET acts as a digital logic switch under large signals and an analog amplifier under small perturbations.

---

## Four Specialization Tracks in Detail

### Track A: Analog, Mixed-Signal & RF Integrated Circuits

The classic octagon-trade-off discipline balancing noise, linearity, bandwidth, gain, supply headroom, power, area, and PVT variation:

1. **Circuit Analysis & Bench Intuition**: [MIT 6.002](courses/circuits/mit-6002.md) (or [Georgia Tech ECE 2040](courses/circuits/gt-linear-circuits.md) for systematic nodal/phasor drill) → [MIT 6.101 Analog Electronics Lab](courses/circuits/mit-6101.md) (verify biasing, op-amp loop stability, and discrete regulators in `LTspice`).
2. **Device Physics & Razavi Core**: Pair [MIT 6.012 Microelectronic Devices](courses/analog-ic/mit-6012.md) with **[UCLA Razavi Electronics I & II](courses/analog-ic/ucla-razavi-electronics.md)**—Razavi's chalkboard derivations of CS/CG/CD stages, cascodes, differential pairs, current mirrors, and pole-splitting compensation remain unmatched.
3. **Time-Constant Mastery & Nanoscale CMOS Sizing**: Study **[Caltech Hajimiri Analog Circuit Design](courses/analog-ic/caltech-hajimiri-analog.md)** for Zero-Value/Transfer Time Constants (ZVT/TTC) and physical noise analysis; then advance to **[Stanford EE 214B ($g_m/I_D$ Sizing)](courses/analog-ic/stanford-ee214b.md)** and **[UCB EE 140 / 240B](courses/analog-ic/ucb-ee140-240.md)**. Replace obsolete square-law hand equations with BSIM4 lookup-table design using our **[SPICE & SKY130 Open Analog IC Guide](tools/analog-spice-sky130.md)**.
4. **High-Frequency & RF Extension**: Add [MIT 6.013 Electromagnetics](courses/em-rf-power/mit-6013.md) (transmission lines and Smith charts) and **[UCLA Razavi RF Microelectronics & PySDR](courses/em-rf-power/razavi-rf-pysdr.md)** covering Friis noise figure, IIP3, LNAs, mixers, and PLLs.

### Track B: Digital Systems, Computer Architecture & Open-Source Silicon

Built for learners targeting CPU/GPU microarchitecture, AI/DSP hardware accelerators, FPGA SoCs, and RTL-to-GDSII physical implementation:

1. **Synchronous RTL Foundations**: [ETHZ DDCA (Onur Mutlu)](courses/digital-arch/ethz-ddca.md) + [HDLBits](courses/digital-arch/hdlbits.md) for setup/hold timing, metastability, and FSM synthesis discipline.
2. **RISC-V Microarchitecture & Verification**: Build a hazard-forwarding 5-stage RISC-V pipeline in [UCB CS 61C](courses/digital-arch/ucb-cs61c.md) or [MIT 6.004](courses/digital-arch/mit-6004.md), then level up to **[Cornell ECE 4750](courses/digital-arch/cornell-ece4750.md)** to learn industrial modular RTL verification, non-blocking caches, and multicore ring interconnects.
3. **FPGA Systems & Hardware Acceleration**: Master clock-domain crossing (CDC), AXI-Stream backpressure, and BRAM timing closure in [MIT 6.111 / 6.205](courses/vlsi-fpga/mit-6111.md), followed by fixed-point DSP/physics hardware accelerators in [Cornell ECE 5760](courses/vlsi-fpga/cornell-ece5760.md).
4. **Complex ASICs & Real Tape-Out**: Study guarded atomic actions and PPA exploration in [MIT 6.375](courses/vlsi-fpga/mit-6375.md), then execute **[TinyTapeout & OpenLane](courses/vlsi-fpga/tinytapeout-openlane.md)** alongside our **[OpenROAD ASIC Flow Guide](tools/digital-rtl-openroad.md)** to push your Verilog through `Yosys`, `OpenROAD`, `OpenSTA`, and `KLayout` DRC/LVS to real SKY130 silicon.

### Track C: Signal Processing, Communications, Optimization & Robotics

The mathematically deepest branch of ECE, forming the backbone of wireless systems, medical imaging, and embodied robotics:

1. **Mathematical Pillars**: Pair [MIT 18.06](courses/math-physics/mit-1806.md) and [MIT 18.03](courses/math-physics/mit-1803.md) with [MIT 6.041 Probabilistic Systems](courses/math-physics/mit-6041.md) and **[Stanford EE 364A Convex Optimization (Stephen Boyd)](courses/math-physics/stanford-ee364a.md)**—modern array beamforming, compressed sensing, and model-predictive control all reduce to convex optimization.
2. **Signals & Real-World DSP**: [MIT RES.6-007 & UCB EE 120](courses/signals-comms/mit-res6007.md) → [Stanford EE 261 Fourier Transform](courses/signals-comms/stanford-ee261.md) → **[MIT RES.6-008 & UCB EE 123 DSP](courses/signals-comms/mit-res6008-ee123.md)** (capturing live RF spectrum with a $30 RTL-SDR dongle and demodulating FM/APRS packets in Python).
3. **Digital Communications & Information Theory**: [MIT 6.02 & 6.450 Digital Communications](courses/signals-comms/mit-602-6450.md) (Nyquist pulse shaping, matched filtering, QAM carrier recovery, Viterbi decoding) + **[MacKay Information Theory (MIT 6.050J)](courses/signals-comms/mackay-itila.md)** (entropy, arithmetic coding, Blahut-Arimoto capacity, and LDPC belief propagation).
4. **Feedback Control & Robotics**: [Control Bootcamp & MIT 6.302](courses/control-robotics/brunton-control-6302.md) (Bode/Nyquist loop shaping + state-space LQR/Kalman) → **[MIT 6.832 Underactuated Robotics (Russ Tedrake)](courses/control-robotics/mit-6832.md)** (Lyapunov verification, direct collocation, and MPC in `Drake`) → **[ETHZ Autonomous Mobile Robots & ROS 2](courses/control-robotics/ethz-amr-ros2.md)** (odometry, EKF/particle-filter SLAM, and motion planning).

### Track D: Embedded Systems, Cyber-Physical Systems & Power Electronics

For builders who want deterministic firmware, motor drives, switching power converters, and custom multi-layer PCBs interacting reliably with the physical world:

1. **Bare-Metal Mastery Without Vendor Bloat**: Start with **[Stanford CS 107E](courses/embedded/stanford-cs107e.md)**—writing linker scripts, GPIO/timer/interrupt drivers, and a graphical console directly against hardware manuals with zero OS or vendor HAL—and pair with **[UT Austin EE 319K](courses/embedded/utaustin-ee319k.md)** for ARM Cortex-M ADC/DAC acquisition and real-time threading.
2. **Real-Time Guarantees & Formal CPS Modeling**: Study **[UCB EECS 149 Cyber-Physical Systems](courses/embedded/ucb-eecs149.md)** for hybrid dynamics, RMS/EDF scheduling, priority inversion, and temporal-logic verification.
3. **Custom PCBs & Switching Power Conversion**: Follow our **[KiCad PCB & Budget Home Bench Guide](tools/pcb-bench-embedded.md)** for schematic capture, return-current layout, and bench bring-up; dive into **[CU Boulder ECEN 5797 Power Electronics (Robert Erickson)](courses/em-rf-power/cuboulder-power-electronics.md)** to model and compensate Buck, Boost, and Flyback converters in `LTspice`.
