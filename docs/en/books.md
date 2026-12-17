# Recommended Books

In Electrical & Computer Engineering, a poorly written textbook does real damage: it drops fifteen coupled partial differential equations or small-signal parameters onto page one without explaining what physical bottleneck forced engineers to invent that model in the first place. Great engineering books do the exact opposite — they reveal **the physical intuition, the simplifying approximation, and the exact frequency, voltage, or geometry regime where that approximation breaks down**.

Below are our battle-tested book recommendations across all 17 domains of this guide. Several of these classics have been legally released online for free by their authors.

---

## 1. Mathematics, Optimization & Semiconductor Device Physics

| Title & Authors | Domain | Why It Stands Out & How to Read It |
| :--- | :--- | :--- |
| ***Introduction to Linear Algebra***<br/>Gilbert Strang | Linear Algebra | Companion to [MIT 18.06](courses/math-physics/mit-1806.md). Builds deep geometric intuition around the four fundamental subspaces, orthogonal projections, least squares, and SVD rather than mechanical determinant crunching. |
| ***Div, Grad, Curl, and All That***<br/>H. M. Schey | Vector Calculus & Fields | A crisp 160-page informal text using electrostatic and fluid flow pictures to make divergence, curl, Gauss's theorem, and Stokes' theorem effortless before tackling Maxwell's equations. |
| ***Convex Optimization***<br/>Stephen Boyd & Lieven Vandenberghe | Convex Optimization ([Free Official PDF](https://web.stanford.edu/~boyd/cvxbook/)) | Companion to [Stanford EE 364A](courses/math-physics/stanford-ee364a.md). The shared mathematical engine behind analog circuit sizing, antenna beamforming, compressed sensing, and robotic MPC trajectory optimization. |
| ***Modern Semiconductor Devices for Integrated Circuits***<br/>Chenming Hu | Semiconductor & CMOS Devices ([Free Official PDF](https://www.chu.berkeley.edu/modern-semiconductor-devices-for-integrated-circuits-chenming-calvin-hu-2010/)) | Companion to [UCB EE 130](courses/semiconductor-photonics/ucb-ee130-devices.md). Written by the inventor of the FinFET; bypasses tedious quantum formalism to deliver crystal-clear band diagrams, MOS C-V curves, and nanoscale short-channel physics. |
| ***Silicon Photonics Design: From Devices to Systems***<br/>Lukas Chrostowski & Michael Hochberg | Silicon Photonics | Companion to [UBC Phot1x](courses/semiconductor-photonics/ubc-siepic-photonics.md). Bridges FDTD waveguide mode solving, directional couplers, and microring resonators directly to foundry PDK layout verification. |

---

## 2. Circuits, Analog/Mixed-Signal Silicon & High-Speed Hardware

| Title & Authors | Domain | Why It Stands Out & How to Read It |
| :--- | :--- | :--- |
| ***Foundations of Analog and Digital Electronic Circuits***<br/>Anant Agarwal & Jeffrey Lang | Intro Circuits & Electronics | Companion to [MIT 6.002](courses/circuits/mit-6002.md). Unifies the lumped-circuit abstraction, MOS switch logic, RLC transients, and small-signal amplification far better than traditional resistor-mesh doorstops. |
| ***The Art of Electronics (3rd Ed.)***<br/>Paul Horowitz & Winfield Hill | Board-Level Hardware Design | Born in Harvard physics instrumentation labs; packed with real part numbers, precision low-noise front ends, voltage references, power-rail decoupling, and bench pitfalls with minimal academic fluff. |
| ***Design of Analog CMOS Integrated Circuits (2nd Ed.)***<br/>Behzad Razavi | Core CMOS Analog ICs | Builds unmatched circuit-inspection fluency across current mirrors, cascodes, differential pairs, noise, feedback stability, two-stage op-amp compensation, and bandgap references. |
| ***Systematic Design of Analog CMOS Circuits: Using Pre-Computed Lookup Tables***<br/>Paul Jespers & Boris Murmann | Nanoscale $g_m/I_D$ Analog Sizing | Companion to [Stanford EE 214B](courses/analog-ic/stanford-ee214b.md). Replaces broken nanoscale hand square-law formulas with systematic lookup-table trade-offs across noise, bandwidth, intrinsic gain, and power. |
| ***Understanding Delta-Sigma Data Converters (2nd Ed.)***<br/>Shanthi Pavan, Richard Schreier & Gabor Temes | Data Converters (ADC/DAC) | Companion to [Delta-Sigma Converters](courses/mixed-signal-ic/delsig-oversampling-adc.md) and the open `delsig` toolbox; walks cleanly from oversampling noise-shaping intuition to continuous-time loop excess-delay compensation and DEM. |
| ***Signal and Power Integrity — Simplified (3rd Ed.)***<br/>Eric Bogatin | High-Speed PCB SI/PI | Companion to [SI/PI](courses/pcb-highspeed-hw/bogatin-feranec-sipi.md). Explains characteristic impedance, termination reflections, differential crosstalk, split-plane return disasters, and PDN target impedance without intimidating field math. |
| ***Electromagnetic Compatibility Engineering***<br/>Henry W. Ott | Hardware EMC, Grounding & ESD | Companion to [Hardware EMC](courses/pcb-highspeed-hw/emc-grounding-esd.md). Dismantles cargo-cult "split analog/digital ground" myths by analyzing minimum-inductance high-frequency return-current loops and common-mode radiation. |

---

## 3. Digital Logic, Computer Architecture, EDA & HW/SW Co-Design

| Title & Authors | Domain | Why It Stands Out & How to Read It |
| :--- | :--- | :--- |
| ***Digital Design and Computer Architecture (RISC-V Edition)***<br/>Sarah Harris & David Harris | Digital Logic & CPU Datapaths | Companion to [ETHZ DDCA](courses/digital-arch/ethz-ddca.md). Exceptionally clear progression from CMOS gates, FSMs, and SystemVerilog idioms to single-cycle, multicycle, and 5-stage pipelined RISC-V cores. |
| ***Computer Architecture: A Quantitative Approach (6th Ed.)***<br/>John Hennessy & David Patterson | Graduate Architecture & Accelerators | The quantitative reference for out-of-order superscalar execution, memory hierarchies, vector/SIMD/GPU threading, and domain-specific AI accelerators (DSAs). |
| ***CMOS VLSI Design: A Circuits and Systems Perspective (4th Ed.)***<br/>Neil Weste & David Harris | Digital Integrated Circuits | Connects RTL gates to physical transistors: logical effort delay modeling, 6T SRAM read/write stability margins, carry-lookahead/tree adders, clock distribution, and power gating. |
| ***VLSI Physical Design: From Graph Partitioning to Timing Closure (2nd Ed.)***<br/>Andrew B. Kahng, Jens Lienig et al. | Digital Backend & EDA Algorithms | Companion to [UCSD CSE 241A](courses/eda-verification/ucsd-sta-physical-design.md). Lucid algorithmic walkthrough of floorplanning, analytical placement, clock-tree synthesis, routing, and static timing closure. |
| ***Computer Systems: A Programmer's Perspective (CS:APP, 3rd Ed.)***<br/>Randal Bryant & David O'Hallaron | Hardware/Software Boundary | Companion to [CMU 15-213](courses/hw-sw-codesign/cmu-15213-csapp.md). Reveals how ISA encoding, pipeline hazards, cache lines, linkers, and hardware page tables shape every C program and OS kernel. |

---

## 4. Signals, Wireless Communications, Control, Robotics, RF & Power

| Title & Authors | Domain | Why It Stands Out & How to Read It |
| :--- | :--- | :--- |
| ***Signals and Systems (2nd Ed.)*** & ***Discrete-Time Signal Processing (3rd Ed.)***<br/>Alan V. Oppenheim et al. | Signals & Digital Signal Processing | Companions to [MIT RES.6-007](courses/signals-dsp/mit-res6007.md) and [RES.6-008](courses/signals-dsp/mit-res6008-ee123.md). Rigorous mathematical structure with outstanding problem sets; best read alongside Python spectral visualizations. |
| ***Fundamentals of Wireless Communication***<br/>David Tse & Pramod Viswanath | Wireless Communications ([Free Official PDF](https://web.stanford.edu/~dntse/wireless_book.html)) | Companion to [Wireless Fading & OFDM](courses/communications-wireless/tse-wireless-ofdm.md). Derives coherence time/bandwidth, diversity, cyclic-prefix OFDM, and MIMO directly from multipath propagation physics. |
| ***Information Theory, Inference, and Learning Algorithms***<br/>David J. C. MacKay | Information Theory & Coding ([Free Official PDF](https://www.inference.org.uk/itprnn/book.pdf)) | Companion to [MacKay Information Theory](courses/communications-wireless/mackay-itila.md). Connects Shannon capacity, arithmetic coding, LDPC factor-graph belief propagation, and Bayesian inference with rare clarity. |
| ***Feedback Systems: An Introduction for Scientists and Engineers (2nd Ed.)***<br/>Karl Johan Åström & Richard M. Murray | Feedback Control ([Free Official Online Book](https://fbsbook.org/)) | Companion to [Classical & State-Space Control](courses/control-systems/douglas-mit-6302.md). seamlessly unifies state-space dynamics with frequency-domain loop shaping, robustness margins, and anti-windup engineering. |
| ***Modern Robotics*** & ***Underactuated Robotics***<br/>Kevin Lynch & Frank Park / Russ Tedrake | Robotics & Optimal Control (Both Officially Free Online) | `modernrobotics.org` replaces painful DH tables with clean $SE(3)$ screw-theory exponentials; `underactuated.mit.edu` pairs nonlinear dynamics, LQR/MPC trajectory optimization, and interactive `Drake` code. |
| ***Microwave Engineering (4th Ed.)*** & ***RF Microelectronics (2nd Ed.)***<br/>David M. Pozar / Behzad Razavi | Microwave Networks & CMOS RFIC | Pozar grounds transmission lines, Smith charts, S-parameters, couplers, and filters; Razavi links transceiver system budgets (NF, IIP3, phase noise) directly to transistor-level LNAs, mixers, and LC-VCOs. |
| ***Fundamentals of Power Electronics (3rd Ed.)***<br/>Robert W. Erickson & Dragan Maksimović | Power Electronics | Companion to [CU Boulder ECEN 5797](courses/power-energy/cuboulder-ecen5797.md). Derives converter steady state, averaged-switch small-signal models, RHPZ loop compensation, soft switching, and high-frequency magnetics from first principles. |
