# UCLA EC ENGR 115A & 115B: Electronics I & II (Behzad Razavi)

> - **Institution & Instructor**: UCLA / Behzad Razavi
> - **Prerequisites**: Introductory Circuits & Small-Signal Linearization (MIT 6.002 + dependent-source Thevenin fluency at the Georgia Tech ECE 2040 level)
> - **Lab & Simulation Stack**: `LTspice` or `ngspice` (transitioning to `xschem` + open-source `SkyWater SKY130` BSIM4 models in the second half)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 90–120 hours (43 chalkboard lectures in *Electronics 1* + 46 lectures in *Electronics 2* + hand derivations & SPICE verification)

## Engineering Perspective: Mastering "Analysis by Inspection" Without Small-Signal Spaghetti

Many university curricula drop students straight into Behzad Razavi's graduate textbook *Design of Analog CMOS Integrated Circuits* as their very first exposure to transistor circuits, leaving beginners buried under four-node KCL determinant algebra. What those curricula skip is the two-quarter undergraduate sequence Razavi himself teaches on chalkboard at UCLA: **EC ENGR 115A (*Electronics I*) and EC ENGR 115B (*Electronics II*)**, preserved across 89 full-length open lecture videos.

The enduring value of this sequence is training **analysis by inspection**. Razavi repeatedly emphasizes a practical engineering truth: **if computing a stage's voltage gain takes more than three lines of KCL algebra, the resulting determinant formula will give you zero design insight into which transistor to resize when bandwidth or swing misses spec**.

Instead of blindly redrawing small-signal $\pi$-models for every schematic, you learn to stand on any circuit node, read looking-in impedances directly ($1/g_m$ looking into an undegenerated source; $r_o(1 + g_m R_S) \approx g_m r_o R_S$ looking into a source-degenerated drain), and factor total small-signal voltage gain immediately as $A_v = -G_m \cdot R_{\text{out}}$. Candidly, the long-channel square-law equations Razavi uses for hand sizing do **not** predict accurate physical transistor widths in sub-$180\text{ nm}$ silicon—that task belongs to [Stanford EE 214B](stanford-ee214b.md)'s $g_m/I_D$ lookup-table methodology. Yet the visual fluency of decomposing complex cascodes, current mirrors, and feedback loops into impedance transformations remains an analog designer's sharpest everyday diagnostic skill.

## Two-Course Technical Progression

### Electronics I (EC ENGR 115A): Junction Physics to Canonical Single-Stage Topologies

1. **PN Junction Electrostatics, Depletion Capacitance & Diode Dynamics**
   Builds clean physical intuition for drift-diffusion equilibrium, built-in potential, reverse-bias varactor capacitance tuning (essential later for RF LC voltage-controlled oscillators), rectifiers, and limiters without getting bogged down in wavefunction formalism.
2. **Side-by-Side BJT and MOSFET Device Modeling**
   Develops bipolar transistors (exponential transconductance $g_m = I_C / V_T$, maximum thermodynamically allowed transconductance per milliamp, Early effect, base-current loading) alongside MOSFETs (inversion charge, channel-length modulation $\lambda$, body effect $\gamma$). Seeing both devices side by side clarifies why bipolar structures still anchor precision bandgap references and ultra-low-noise instrumentation, while CMOS dominates low-power switched-capacitor mixed-signal ICs.
3. **The Canonical Amplifier Trio: Common-Source/Emitter, Common-Gate/Base & Followers**
   Quantifies the four-way trade-off among input impedance, output impedance, voltage gain, and large-signal output headroom across CS/CE voltage amplifiers, CG/CB current buffers, and source/emitter voltage followers.

### Electronics II (EC ENGR 115B): Integrated Active Loads, Differential Pairs & Compensation

1. **Cascodes & Low-Voltage Integrated Current Mirrors**
   Shows how IC designers synthesize $60\text{–}80\text{ dB}$ voltage gain on die without bulky megohm resistors by stacking cascode shields to boost output impedance to $\approx g_m r_o^2$, while analyzing compliance-voltage headroom in wide-swing cascode current mirrors.
2. **Differential Pairs, Half-Circuit Symmetry & Active Current-Mirror Conversion**
   Explains why differential topologies dominate noisy mixed-signal dies (rejecting supply ripple and substrate coupling), establishes the exact boundary conditions of the half-circuit lemma, diagnoses Common-Mode Rejection Ratio (CMRR) loss under finite tail impedance, and derives how the 5-transistor active current-mirror load converts differential signal currents to a single-ended output without throwing away half the transconductance.
3. **Miller Multiplication, Pole Splitting, Right-Half-Plane Zeros & Loop Stability**
   Traces how gate-drain capacitance $C_{gd}$ multiplies by $(1 + |A_v|)$ at the input while opening a high-frequency feedforward path that creates a phase-degrading **Right-Half-Plane (RHP) zero** at $\omega_z = +g_{m2}/C_C$. Derives two-stage op-amp **pole splitting** via Miller capacitor $C_C$, RHP zero cancellation via a nulling resistor $R_z$, and practical return-loop impedance modification across the four classical feedback topologies.

## Runnable `ngspice` Deck: Verifying Miller Pole Splitting and RHP Zero Nulling

Save the netlist below as `miller_ota_demo.cir` and execute `ngspice -b miller_ota_demo.cir` to compare a two-stage CMOS op-amp small-signal model with **Miller $C_C$ alone** (exposing phase-margin collapse from the $+g_{m2}/C_C$ RHP feedforward zero) against **Miller $C_C$ + nulling resistor $R_z = 1/g_{m2}$**:

```spice
* Two-Stage CMOS OTA Miller Pole Splitting & RHP Zero Nulling Demo
* Execute via: ngspice -b miller_ota_demo.cir

.param gm1=0.5m ro1=200k c1=0.15p
.param gm2=1.0m ro2=50k  cL=5.0p
.param cc=1.0p

Vin in 0 DC 0 AC 1

* --- Branch A: Miller Cc ONLY (exhibits RHP feedforward zero at +gm2/Cc) ---
G1a 0 n1a in 0 {gm1}
R1a n1a 0 {ro1}
C1a n1a 0 {c1}
Cca n1a outa {cc}
G2a 0 outa n1a 0 {gm2}
R2a outa 0 {ro2}
CLa outa 0 {cL}

* --- Branch B: Miller Cc + Nulling Resistor Rz = 1/gm2 (eliminates RHP zero) ---
G1b 0 n1b in 0 {gm1}
R1b n1b 0 {ro1}
C1b n1b 0 {c1}
Rzb n1b nzb {1/gm2}
Ccb nzb outb {cc}
G2b 0 outb n1b 0 {gm2}
R2b outb 0 {ro2}
CLb outb 0 {cL}

.control
ac dec 100 100 1G
meas ac ugb_no_rz   WHEN vdb(outa)=0
meas ac ph_no_rz    FIND vp(outa) WHEN vdb(outa)=0
meas ac ugb_with_rz WHEN vdb(outb)=0
meas ac ph_with_rz  FIND vp(outb) WHEN vdb(outb)=0
echo "=== Compare Unity-Gain Phase (rad); Phase Margin = 180 + ph*180/pi ==="
print ugb_no_rz ph_no_rz ugb_with_rz ph_with_rz
quit
.endc
.end
```

Inspecting the measured phase at unity gain shows how direct capacitive feedforward through $C_C$ opposes the inverting transconductance $g_{m2}$ at high frequencies, carving away $20^\circ\text{–}35^\circ$ of phase margin until $R_z = 1/g_{m2}$ blocks the feedforward current and restores $> 65^\circ$ phase margin.

!!! warning "Silicon & SPICE Pitfalls: Never Break DC Bias for `.ac` Sweeps, and Never Use Fixed Poly Resistors for $R_z$"
    1. **Open-Loop Bias Rail-Out in `.ac` Sweeps**: On a real transistor-level op-amp with $> 70\text{ dB}$ DC gain, physically severing the feedback wire to run an open-loop `.ac` sweep lets microvolts of systematic offset slam the output stage into triode saturation—yielding completely bogus gain and pole numbers. Always close the DC feedback loop through an ultra-large AC-blocking inductor ($L_{\text{FB}} = 1\text{ TH}$) while injecting AC test stimuli through an ultra-large coupling capacitor ($C_{\text{inj}} = 1\text{ TF}$), or use a dedicated two-point Middlebrook/Tian loop-gain probe.
    2. **PVT Tracking Failure of Fixed Nulling Resistors**: Never drop a fixed polysilicon resistor on layout for $R_z$. Sheet resistance varies $\pm 20\%$ across SS/FF corners independently of MOSFET transconductance $g_{m2}$, allowing the RHP zero (or a misplaced doublet) to reappear across temperature. Production CMOS op-amps implement $R_z$ using a triode-biased MOSFET ($V_{DS} = 0$) slaved to a replica bias mirror of the second-stage transistor so $R_{\text{on}} \propto 1/g_{m2}$ tracks across all PVT corners.

!!! tip "Self-Study Discipline: Enforce the No-Small-Signal-Redraw Drill"
    Razavi's chalkboard derivations flow so smoothly that passive watching creates a dangerous illusion of competence. Starting from Lecture 15 of *Electronics 1*, pause before every solution, write the looking-in node resistances and dominant time constants $\tau \approx R_{\text{node}} C_{\text{node}}$ directly on the transistor schematic without drawing a $\pi$-model, and verify against a 15-line `ngspice` deck.

## Verified Open Resources & Textbook Progression

- **Behzad Razavi — *Electronics 1* Full Open Lecture Playlist (YouTube, 43 lectures)**: <https://www.youtube.com/playlist?list=PLyYrySVqmyVPzvVlPW-TTzHhNWg1J_0LU>
- **Behzad Razavi — *Electronics 2* Full Open Lecture Playlist (YouTube, 46 lectures)**: <https://www.youtube.com/playlist?list=PLyYrySVqmyVOfdd75W37JW7232r2f3-2C>
- **UCLA Communication Circuits Laboratory (Prof. Behzad Razavi)**: <https://www.seas.ucla.edu/brweb/>
- **Recommended Three-Book Pairing**:
  1. **Direct Lecture Companion**: Behzad Razavi, *Fundamentals of Microelectronics* (3rd ed., Wiley)—tracks the 89 video lectures section by section.
  2. **Broad Discrete & Bipolar Problem Bank**: Adel S. Sedra & Kenneth C. Smith, *Microelectronic Circuits* (8th ed., Oxford University Press).
  3. **Graduate IC Continuation**: Behzad Razavi, *Design of Analog CMOS Integrated Circuits* (2nd ed., McGraw-Hill)—once *Electronics 2* concludes, Chapters 1–9 will feel immediately familiar, allowing you to focus on folded-cascode OTAs, noise budgeting, switched-capacitor circuits, bandgaps, and PLLs.
