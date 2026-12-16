# UCLA EC ENGR 115A & 115B: Electronics I & II (Behzad Razavi)

> - **Institution & Instructors**: UCLA / Behzad Razavi
> - **Prerequisites**: Introductory Circuits & Small-Signal Concepts (MIT 6.002 + dependent-source Thevenin fluency at the Georgia Tech ECE 2040 level)
> - **Lab & Simulation Stack**: `LTspice` or `ngspice` (transitioning to `xschem` + `SkyWater SKY130` BSIM4 models in the second half)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 90–120 hours (43 lectures in *Electronics 1* + 46 lectures in *Electronics 2* + circuit derivations & SPICE verification)

## Learning "Analysis by Inspection" from Analog IC's Master Pedagogue

Many students jump straight into Behzad Razavi's famous graduate textbook *Design of Analog CMOS Integrated Circuits* and immediately drown in four-transistor small-signal KCL algebra. What they missed is the foundational two-quarter undergraduate sequence Razavi himself teaches on chalkboard at UCLA: **EC ENGR 115A (*Electronics I*) and 115B (*Electronics II*)**, fully preserved across nearly 90 crystal-clear open video lectures.

Razavi's signature gift is teaching **analysis by inspection**. He constantly warns against blindly substituting small-signal `π`-models and grinding through lifeless determinant algebra—because a three-line determinant gives zero insight into which transistor must be resized when gain or bandwidth falls short. Instead, you train your eyes to stand on any node, read the looking-in impedances directly (`1/g_m` into a source, `≈ g_m r_o R_S` looking into a degenerated drain), decompose total voltage gain into `-G_m · R_out`, and spot headroom bottlenecks in seconds.

## Two-Course Technical Progression

### Electronics I (EC ENGR 115A): Semiconductor Physics Intuition to Single-Stage Amplifiers

1. **PN Junction Electrostatics, Depletion Capacitance & Diode Circuits**
   Builds physical intuition for drift-diffusion equilibrium, built-in potential, reverse-bias varactor tuning (vital later for RF LC-VCOs), rectifiers, and limiters without drowning in quantum mechanics.
2. **Side-by-Side BJT and MOSFET Device Modeling**
   Contrasts exponential BJT transconductance (`g_m = I_C / V_T`, maximum transconductance efficiency per milliamp, Early effect, base-current loading) against MOSFET operation (inversion, channel-length modulation `λ`, body effect `γ`), explaining why bipolar/BiCMOS still shines in bandgaps and ultra-low-noise front-ends while CMOS dominates scalable mixed-signal silicon.
3. **The Canonical Stage Trio: Common-Source/Emitter, Common-Gate/Base & Followers**
   Maps out the fundamental trade-offs among input impedance, output impedance, small-signal voltage gain, and large-signal output voltage headroom across CS/CE, CG/CB, and source/emitter followers.

### Electronics II (EC ENGR 115B): Entering True Integrated-Circuit Topology Design

1. **Cascodes & Precision Integrated Current Mirrors**
   Demonstrates how IC designers synthesize `60–80 dB` voltage gain without bulky resistors by stacking cascode devices to boost output resistance to `≈ g_m r_o²`, alongside compliance-voltage trade-offs in low-voltage cascode mirrors.
2. **Differential Pairs, Half-Circuit Symmetry & Active Current-Mirror Loads**
   Explains why differential signaling rules noisy mixed-signal dies (rejecting supply and substrate bounce), rigorously establishes the half-circuit lemma, diagnoses Common-Mode Rejection Ratio (CMRR) degradation from finite tail impedance, and derives the brilliant symmetry of the 5-transistor active-mirror single-ended conversion stage.
3. **Miller Multiplication, Pole Splitting, Right-Half-Plane Zeros & Feedback**
   Traces how gate-drain overlap capacitance `C_gd` gets multiplied by `(1 + |A_v|)` at the input while creating a phase-destroying **Right-Half-Plane (RHP) feedforward zero**, shows how Miller compensation capacitor `C_C` achieves **pole splitting** in two-stage op-amps (and how a nulling resistor `R_z ≥ 1/g_m2` cancels or flips the RHP zero), and systematizes the four feedback topologies without fragile rote formulas.

## Verified Open Resources & Textbook Progression

- **Behzad Razavi — *Electronics 1* Full Open Lecture Playlist (YouTube, 43 lectures)**: <https://www.youtube.com/playlist?list=PLyYrySVqmyVPzvVlPW-TTzHhNWg1J_0LU>
- **Behzad Razavi — *Electronics 2* Full Open Lecture Playlist (YouTube, 46 lectures)**: <https://www.youtube.com/playlist?list=PLyYrySVqmyVOfdd75W37JW7232r2f3-2C>
- **UCLA Communication Circuits Laboratory (Prof. Behzad Razavi)**: <https://www.seas.ucla.edu/brweb/>
- **The Three-Book Pairing**:
  1. **Direct Companion**: Behzad Razavi, *Fundamentals of Microelectronics* (3rd ed.)—follows the 89 lectures section for section.
  2. **Broad Reference Bank**: Adel S. Sedra & Kenneth C. Smith, *Microelectronic Circuits* (8th ed.).
  3. **Immediate Next Step**: Behzad Razavi, *Design of Analog CMOS Integrated Circuits* (2nd ed.)—once *Electronics 2* concludes, you are ready to dive straight into folded-cascode OTAs, noise analysis, switched-capacitor circuits, bandgaps, and PLLs.

## Self-Study Execution Plan

- **Enforce the "No Small-Signal Redraw" Drill**: After Lecture 15 of *Electronics 1*, force yourself to compute `G_m`, `R_out`, and voltage gain directly on the transistor schematic by inspection before checking via explicit small-signal substitution.
- **Simulate Miller Pole Splitting & RHP Zero Nulling in `ngspice` / `LTspice`**: Build a 7-transistor two-stage CMOS op-amp driving a `5 pF` load. Run `.ac` open-loop stability sweeps with `C_C = 0`, `C_C = 1 pF` (observing dominant pole drop, output pole pushout to `≈ g_m2 / C_L`, and phase dip from the RHP zero at `g_m2 / C_C`), and finally insert nulling resistor `R_z = 1 / g_m2` to recover `> 60°` phase margin.
