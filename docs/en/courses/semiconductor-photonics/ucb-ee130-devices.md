# UCB EE 130 / 230A: Integrated-Circuit Devices

> - **Institution & Instructors**: UC Berkeley / Chenming Hu (co-inventor of the FinFET and architect of the industry-standard BSIM SPICE compact models), Sayeef Salahuddin, et al.
> - **Prerequisites**: Semiconductor Fundamentals & PN Junctions (Purdue ECE 606 or equivalent band-diagram fluency) and Introductory Circuits (MIT 6.002)
> - **Lab & Simulation Stack**: `ngspice` + open-source `SkyWater SKY130 PDK` (foundry 130 nm CMOS BSIM4 device extraction, runnable locally or via `IIC-OSIC-TOOLS`)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 70–90 hours (8 open-access textbook chapters & Berkeley slide decks + problem derivations + `ngspice` BSIM4 $I$-$V$, $C$-$V$, and $g_m/I_D$ extraction labs)

## Bridging Solid-State Physics and Modern Foundry BSIM4 / FinFET Models

Students transitioning from an undergraduate electronics textbook to real IC design frequently hit a jarring disconnect: introductory books derive circuits using 1970s long-channel square-law equations, whereas opening a real foundry model card in `ngspice` (such as `SkyWater SKY130`) reveals hundreds of **BSIM4** parameters, short-channel drain currents that refuse to scale quadratically, and output resistance $r_o$ degraded severely by drain electric-field penetration.

**UC Berkeley EE 130 (undergraduate) / EE 230A (graduate)**—anchored by **Prof. Chenming Hu's** openly published textbook *Modern Semiconductor Devices for Integrated Circuits*—closes that gap directly. Written by the co-inventor of the 3D **FinFET** and longtime leader of the Berkeley BSIM compact-modeling group, the curriculum trims obsolete bipolar trivia and zeroes in on the exact device physics governing modern CMOS, RF, and memory chips: MOS capacitor electrostatics, subthreshold leakage thermodynamics, short-channel DIBL and velocity saturation, FinFET and Gate-All-Around (GAA) natural scaling lengths, and compact SPICE extraction.

## Core Technical Pillars

1. **MOS Capacitor Electrostatics and High- vs. Low-Frequency $C$-$V$ Diagnostics**
   Trace band bending and space-charge partitioning across **accumulation**, **depletion**, and **strong inversion** ($\phi_s \ge 2\phi_B$). Understand flatband voltage $V_{\text{FB}}$, body-effect coefficient $\gamma$, why high-frequency AC $C$-$V$ sweeps stay pinned near minimum depletion capacitance when thermal minority-carrier generation lags behind the signal, and how poly-gate depletion plus quantum inversion-charge centroid setback inflate Equivalent Oxide Thickness (EOT).
2. **The $60\text{ mV/dec}$ Subthreshold Swing Limit and Power-Leakage Scaling**
   Below threshold ($V_{GS} < V_{\text{th}}$), source electrons diffuse over the gate-controlled source-channel barrier via Boltzmann thermal activation, producing exponential subthreshold current $I_{DS} \propto \exp\!\left(\frac{q V_{GS}}{n k_B T}\right)$. Differentiating yields the room-temperature **Boltzmann subthreshold swing floor**:

   $$
   S = \left(\frac{d \log_{10} I_{DS}}{d V_{GS}}\right)^{-1} = \ln(10)\frac{k_B T}{q}\left(1 + \frac{C_{\text{dep}}}{C_{\text{ox}}}\right) \ge 60\text{ mV/dec}
   $$

   This single equation explains both why digital CMOS supply voltage $V_{DD}$ stalled around `0.6–0.8 V` (achieving a $10^5$ $I_{\text{on}}/I_{\text{off}}$ ratio demands at least $5 \times 60\text{ mV} = 300\text{ mV}$ of threshold headroom) and why ultra-low-power analog circuits bias in weak inversion to capture peak transconductance efficiency $g_m / I_D = \frac{q}{n k_B T} \approx 28\text{–}32\text{ V}^{-1}$.
3. **Nanoscale Short-Channel Physics: Velocity Saturation, $V_{\text{th}}$ Roll-Off, and DIBL**
   - **Velocity Saturation & Vertical-Field Mobility Degradation**: Once lateral channel field exceeds $\mathcal{E}_{\text{sat}} \approx 10^4\text{ V/cm}$ in silicon, optical-phonon scattering caps drift velocity at $v_{\text{sat}} \approx 10^7\text{ cm/s}$. Saturation current collapses from quadratic to **linear overdrive scaling** $I_{D,\text{sat}} = W C_{\text{ox}} v_{\text{sat}} (V_{GS} - V_{\text{th}} - V_{DS,\text{sat}})$, pinning $g_m$ flat.
   - **Charge Sharing & Drain-Induced Barrier Lowering (DIBL)**: As gate length $L$ shrinks toward source/drain depletion widths, high drain voltage $V_{DS}$ electrostatically lowers the source injection barrier ($\Delta V_{\text{th}} = -\eta V_{DS}$), spiking standby leakage and crushing intrinsic analog gain $g_m r_o$.
4. **Natural Scaling Length $\lambda$ and 3D Multi-Gate Electrostatics (FinFET & GAA Nanosheets)**
   Solving the 2D/3D channel Poisson equation yields the **natural electrostatic scaling length $\lambda$** (planar bulk $\lambda \propto \sqrt{t_{\text{si}} t_{\text{ox}}}$, tighter for double-gate FinFETs, and tightest for 4-sided Gate-All-Around nanosheets). Suppressing DIBL requires $L_g \ge (5\text{–}6)\lambda$—explaining the entire multi-decade industry roadmap from planar CMOS to FinFETs and 2 nm GAA transistors.

## Device Extraction & Circuit-Modeling Pitfalls

!!! warning "Watch Out for Long-Channel Square-Law Habits and Non-Monotonic $r_o(V_{DS})$ Curves"
    1. **Never size nanoscale analog stages with constant-$\mu_n C_{\text{ox}}$ hand equations**: In real BSIM4 silicon, vertical gate fields degrade surface mobility while output resistance $r_o = (\partial I_D / \partial V_{DS})^{-1}$ traces a non-monotonic hump across $V_{DS}$—governed sequentially by channel-length modulation (CLM), DIBL, and high-field substrate impact ionization. Extract $g_m/I_D$, $g_m r_o$, and $f_T$ lookup curves directly from SPICE (bridging cleanly into **Stanford EE 214B**).
    2. **Treating gate capacitances $C_{gs}, C_{gd}$ as bias-independent constants**: Across cutoff, triode, and saturation, gate-to-drain capacitance $C_{gd}$ jumps from tiny fringing overlap capacitance up to $\frac{1}{2} W L C_{\text{ox}}$, governing both Miller high-frequency pole splitting in amplifiers and gate-drive Miller plateaus in power switches.

!!! tip "Pair Every Textbook Chapter with a Live `ngspice` Sweep"
    Prof. Chenming Hu hosts all **8 complete PDF textbook chapters and Berkeley lecture slide decks** free of charge. After reading each chapter, run a 15-minute `ngspice` sweep on an open `SkyWater SKY130` transistor (`nfet_01v8`) so every physical curve in the book is verified on foundry compact models.

## Hands-On `ngspice` Lab: Short- vs. Long-Channel BSIM4 DIBL, Subthreshold Swing & $g_m/I_D$ Extraction

Save this standalone netlist as `sky130_mos_extract.cir` and run `ngspice sky130_mos_extract.cir` (it embeds a self-contained 130 nm BSIM4.8 model card so it executes out of the box anywhere, and includes the exact `.lib` line to swap in `SkyWater SKY130` `sky130_fd_pr__nfet_01v8`), extracting subthreshold swing $S$ (`mV/dec`), DIBL threshold shift, and weak-to-strong-inversion $g_m/I_D$:

```spice
* UCB EE 130 Lab: Short-Channel (L=150nm) vs Long-Channel (L=1um) BSIM4 Extraction in ngspice
* Uncomment below when running inside an environment with SKY130 PDK installed:
* .lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" tt

* Self-contained 130nm-class BSIM4.8 model card (velocity saturation vsat, DIBL eta0, CLM pclm)
.model nmos_130 nmos level=54 version=4.8.2 tox=4.1e-9 vth0=0.42
+ u0=0.038 vsat=1.1e5 eta0=0.085 dsub=0.52 nfactor=1.35 pclm=1.2

Vgs G 0 DC 0.0
Vds D 0 DC 0.05

* Instantiate W = 2 um devices: M_short (L = 0.15 um) vs M_long (L = 1.00 um)
Vd_s D Ds_s DC 0
Vd_l D Ds_l DC 0
M_short Ds_s G 0 0 nmos_130 W=2u L=0.15u
M_long  Ds_l G 0 0 nmos_130 W=2u L=1.00u

.control
  * Sweep Vgs across linear (Vds = 50 mV) and saturation (Vds = 1.8 V) to expose DIBL & gm/Id
  dc Vgs 0.0 1.8 0.01 Vds 0.05 1.8 1.75
  let id_short = i(Vd_s)
  let gm_short = deriv(id_short)
  let gmid_short = gm_short / id_short
  let ss_mv_dec = 1000.0 / deriv(log10(abs(id_short) + 1e-18))

  echo "=== L=150nm BSIM4 Subthreshold Swing (mV/dec) and gm/Id (1/V) Metrics ==="
  meas dc ss_subth FIND ss_mv_dec AT=0.25
  meas dc gmid_weak FIND gmid_short AT=0.25
  meas dc gmid_strong FIND gmid_short AT=1.20
  quit
.endc
.end
```

## Verified Open Resources & Foundry PDK Links

- **Chenming Hu's Official Open-Access Textbook & Lecture Slides (*Modern Semiconductor Devices for Integrated Circuits*—all 8 full PDF chapters)**: <https://www.eecs.berkeley.edu/~hu/Book-Chapters-and-Lecture-Slides-download.html>
- **UC Berkeley EE 130 Course Catalog & Archival Overview**: <https://www2.eecs.berkeley.edu/Courses/EE130/>
- **UC Berkeley BSIM Official Compact Model Technical Manuals (BSIM4 & BSIM-CMG Multi-Gate FinFET/GAA)**: <https://bsim.berkeley.edu/>
- **Open-Source 130 nm Foundry PDK & Simulation Stack**: `SkyWater SKY130 PDK` (<https://github.com/google/skywater-pdk>), pre-integrated container **[IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS)**, and **[ngspice](https://ngspice.sourceforge.io/)**.
