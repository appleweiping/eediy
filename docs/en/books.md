# Recommended Books

Lecture videos are unbeatable for building **physical intuition** during your first encounter with a subject, but the engineering details that decide whether a chip boots or oscillates—pole-zero approximations, BSIM $g_m/I_D$ design charts, clock-domain-crossing MTBF bounds, or state-space averaged converter models—only stick when you work through a definitive textbook and solve its design problems.

Rather than dumping an exhaustive bibliography, this page curates **1–2 battle-tested classics per subfield** used across the top ECE departments worldwide.

---

## 1. Circuits, Analog Electronics & Analog/RF IC Design

- ***Foundations of Analog and Digital Electronic Circuits*** — **Anant Agarwal & Jeffrey H. Lang**
    - **Paired Course**: [MIT 6.002](courses/circuits/mit-6002.md)
    - **Why Read It**: Arguably the most coherent introductory circuits book ever written. By framing circuit theory explicitly around the **Lumped-Matter Discipline**, it shows where Kirchhoff's laws emerge from Maxwell's equations and unifies digital MOS switching, small-signal amplification, and energy-storage transients under one conceptual roof.
- ***Microelectronic Circuits* (8th Ed.)** — **Adel S. Sedra, Kenneth C. Smith, Tony Chan Carusone & Vincent Gaudet**
    - **Paired Course**: Undergraduate electronics desk reference
    - **Why Read It**: When lecture slides skip intermediate steps, "Sedra & Smith" offers the clearest worked examples and graduated problem sets on diodes, BJT/MOSFET biasing, op-amp topologies, active filters, and digital CMOS stages.
- ***Design of Analog CMOS Integrated Circuits* (2nd Ed.)** — **Behzad Razavi**
    - **Paired Courses**: [UCLA Razavi Electronics](courses/analog-ic/ucla-razavi-electronics.md), [UCB EE 140](courses/analog-ic/ucb-ee140-240.md)
    - **Why Read It**: The universal standard for CMOS analog IC design—covering single-stage amplifiers, cascodes, differential pairs, current mirrors, frequency response, noise, feedback, OTAs, stability compensation, bandgap references, and PLLs. Razavi teaches you to inspect node impedances and dominant poles by sight rather than drowning in $6 \times 6$ nodal matrices. Pair with **Gray, Hurst, Lewis & Meyer** (*Analysis and Design of Analog Integrated Circuits*, 5th Ed.) for deeper bipolar/device coverage.
- ***Systematic Design of Analog CMOS Circuits: Using Pre-Computed Lookup Tables*** — **Paul G. A. Jespers & Boris Murmann**
    - **Paired Course**: [Stanford EE 214B](courses/analog-ic/stanford-ee214b.md)
    - **Why Read It**: The bridge between textbook square-law exercises and real nanoscale tape-outs. It shows how to pre-characterize BSIM4 $g_m/I_D$ lookup tables and translate gain, bandwidth, noise, and power specifications directly into transistor dimensions—pairing seamlessly with our [SPICE & SKY130 Analog IC Flow](tools/analog-spice-sky130.md).
- ***The Art of Electronics* (3rd Ed.)** — **Paul Horowitz & Winfield Hill**
    - **Paired Course**: [MIT 6.101](courses/circuits/mit-6101.md) & all board-level hardware work
    - **Why Read It**: Zero academic fluff—pure laboratory wisdom on real component non-idealities, precision op-amp input bias/offset traps, low-noise front ends, ADC/DAC interfacing, voltage references, and power-rail decoupling.
- ***RF Microelectronics* (2nd Ed.)** & ***Microwave Engineering* (4th Ed.)** — **Behzad Razavi** / **David M. Pozar**
    - **Paired Courses**: [MIT 6.013](courses/em-rf-power/mit-6013.md), [Razavi RF & PySDR](courses/em-rf-power/razavi-rf-pysdr.md)
    - **Why Read It**: Pozar masters passive transmission lines, waveguides, S-parameters, and Smith-chart matching; Razavi masters active CMOS transceiver budgets, noise figure, IIP3 linearity, LNAs, mixers, VCO phase noise, and frequency synthesizers.

---

## 2. Digital Design, Computer Architecture & CMOS VLSI

- ***Digital Design and Computer Architecture* (RISC-V Edition)** — **Sarah L. Harris & David Harris**
    - **Paired Courses**: [ETHZ DDCA](courses/digital-arch/ethz-ddca.md), [UCB CS 61C](courses/digital-arch/ucb-cs61c.md)
    - **Why Read It**: Moves cleanly from MOS switches, Boolean logic, and synthesizable SystemVerilog idioms (blocking vs. non-blocking discipline, setup/hold timing) straight into single-cycle, multi-cycle, and 5-stage pipelined RISC-V processors.
- ***Computer Organization and Design* (RISC-V Edition)** & ***Computer Architecture: A Quantitative Approach* (6th Ed.)** — **David A. Patterson & John L. Hennessy**
    - **Paired Courses**: [UCB CS 61C](courses/digital-arch/ucb-cs61c.md), [MIT 6.004](courses/digital-arch/mit-6004.md), [Cornell ECE 4750](courses/digital-arch/cornell-ece4750.md)
    - **Why Read It**: The definitive two-volume sequence on hardware/software interfaces, pipelining, memory hierarchies, out-of-order superscalar execution, cache coherence, and domain-specific hardware accelerators.
- ***CMOS VLSI Design: A Circuits and Systems Perspective* (4th Ed.)** — **Neil H. E. Weste & David Harris**
    - **Paired Courses**: [MIT 6.375](courses/vlsi-fpga/mit-6375.md), [TinyTapeout & OpenLane](courses/vlsi-fpga/tinytapeout-openlane.md)
    - **Why Read It**: Comprehensive treatment of Logical Effort delay modeling, static/dynamic standard cells, interconnect parasitics, power dissipation, SRAM arrays, clock distribution, and ASIC design-for-test.

---

## 3. Signals, Communications, Information Theory & Control

- ***Signals and Systems* (2nd Ed.)** & ***Discrete-Time Signal Processing* (3rd Ed.)** — **Alan V. Oppenheim et al.**
    - **Paired Courses**: [MIT RES.6-007](courses/signals-comms/mit-res6007.md), [MIT RES.6-008 & UCB EE 123](courses/signals-comms/mit-res6008-ee123.md)
    - **Why Read It**: The canonical foundation for continuous- and discrete-time Fourier, Laplace, and Z-domain analysis, sampling theory, filter design, and multirate DSP, complete with tiered Basic/Advanced/Extension problem sets.
- ***Convex Optimization*** — **Stephen Boyd & Lieven Vandenberghe** ([Free Official PDF](https://web.stanford.edu/~boyd/cvxbook/))
    - **Paired Course**: [Stanford EE 364A](courses/math-physics/stanford-ee364a.md)
    - **Why Read It**: Modern filter design, wireless power allocation, compressed sensing, trajectory optimization, and geometric-programming circuit sizing all speak the language of convexity, duality, and KKT conditions.
- ***Information Theory, Inference, and Learning Algorithms*** — **David J. C. MacKay** ([Free Official PDF](https://www.inference.org.uk/itila/book.html))
    - **Paired Course**: [MacKay & MIT 6.050J](courses/signals-comms/mackay-itila.md)
    - **Why Read It**: Unifies Shannon source/channel coding, modern sparse-graph error-correcting codes (LDPC sum-product belief propagation), and Bayesian inference with crystal-clear algorithmic intuition. For wireless fading and MIMO channels, complement with **David Tse & Pramod Viswanath**, *Fundamentals of Wireless Communication* (also freely available online).
- ***Feedback Systems* (2nd Ed.)** & ***Underactuated Robotics*** — **Karl J. Åström & Richard M. Murray** / **Russ Tedrake**
    - **Paired Courses**: [Control Bootcamp & MIT 6.302](courses/control-robotics/brunton-control-6302.md), [MIT 6.832](courses/control-robotics/mit-6832.md)
    - **Why Read It**: Both freely published online ([FBSwiki](https://fbswiki.org/) and [underactuated.mit.edu](https://underactuated.mit.edu/)). Åström & Murray seamlessly connect classical Bode/Nyquist loop shaping with state-space control, while Tedrake brings nonlinear dynamics, sum-of-squares Lyapunov certificates, and trajectory optimization alive in Python and `Drake`.

---

## 4. Embedded Systems & Power Electronics

- ***Introduction to Embedded Systems: A Cyber-Physical Systems Approach* (2nd Ed.)** — **Edward A. Lee & Sanjit A. Seshia** ([Free Official PDF](https://ptolemy.berkeley.edu/books/leeseshia/))
    - **Paired Course**: [UCB EECS 149](courses/embedded/ucb-eecs149.md)
    - **Why Read It**: Elevates embedded engineering above vendor register manuals into rigorous state-machine concurrency, continuous-discrete hybrid modeling, real-time scheduling guarantees, and temporal-logic verification.
- ***Fundamentals of Power Electronics* (3rd Ed.)** — **Robert W. Erickson & Dragan Maksimović**
    - **Paired Course**: [CU Boulder ECEN 5797](courses/em-rf-power/cuboulder-power-electronics.md)
    - **Why Read It**: The gold-standard reference on switching converters—deriving steady-state DC-DC topologies from inductor volt-second and capacitor charge balance before building averaged small-signal switch models, current-mode control loops, and high-frequency magnetics.
