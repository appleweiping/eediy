# Semiconductors, Photonics & MEMS: Chapter Guide & Device-to-System Map

For software engineers or high-level digital logic designers, a MOSFET, a high-speed photodiode, or a capacitive inertial accelerometer often looks like an abstract schematic symbol or an I2C register address. Yet the moment you step into **analog/RF IC design, wide-bandgap power electronics, co-packaged optical interconnects (Silicon Photonics), or precision sensor front-ends (AFEs)**, device physics dictates every architectural trade-off:

- Why does the textbook square-law equation $I_D = \frac{1}{2}\mu_n C_{\text{ox}}\frac{W}{L}(V_{GS}-V_{\text{th}})^2$ fail completely below `180 nm`, forcing modern analog designers to size circuits via $g_m / I_D$ lookup tables shaped by **velocity saturation, mobility degradation, and Drain-Induced Barrier Lowering (DIBL)**?
- Why did thinning $\text{SiO}_2$ gate dielectrics below `1.5 nm` trigger exponential **quantum-mechanical gate tunneling leakage**, driving the industry shift to High-$\kappa$ Metal Gates (HKMG), 3D FinFETs, and Gate-All-Around (GAA) nanosheets?
- How do `800G / 1.6T` datacenter optical transceivers and chip-scale LiDAR engines guide, split, and modulate `1550 nm` infrared laser beams inside `220 nm`-thick Silicon-on-Insulator (SOI) waveguides fabricated with CMOS lithography?
- Why does a micro-machined capacitive MEMS accelerometer or RF switch abruptly snap shut and short out above a critical electrostatic **pull-in voltage $V_{\text{PI}}$**?

The **five courses** in this chapter connect solid-state band theory, applied quantum mechanics, modern BSIM compact transistor models, silicon photonics PDKs, and electromechanical transducers—backed entirely by zero-license open simulation stacks (**`nanoHUB`**, **`Python`**, **`ngspice + SkyWater SKY130`**, **`KLayout SiEPIC-Tools`**, and **MIT `Meep` FDTD**).

---

## Comparison of the Five Core Device & Microsystem Courses

| Course | Core Physical Models & Device Scope | Open Simulation & Lab Stack | Prerequisites | Target Engineering Tracks |
| :--- | :--- | :--- | :--- | :--- |
| **[Purdue ECE 606 · Solid State & Semiconductor Fundamentals](purdue-ece606-nanohub.md)** | Energy bands, Fermi-Dirac statistics, drift-diffusion transport, SRH/Auger recombination, 1D Poisson-Boltzmann PN/heterojunction electrostatics | Free browser-based `nanoHUB` `ABACUS` TCAD tools + Python 1D nonlinear Poisson solver | Multivariable calculus (MIT 18.02), E&M (MIT 8.02), ODEs (MIT 18.03) | **Universal starting point for all device physics**; essential before CMOS, power, photonic, or sensor courses |
| **[MIT 6.728 · Applied Quantum Physics for EEs](mit-6728-quantum.md)** | Finite potential wells, WKB gate-oxide tunneling leakage, 1D/2D/3D density of states, two-level laser gain & quantum hardware Hamiltonians | Python (`scipy.linalg.eigh`) 1D finite-difference Schrödinger eigenstate & barrier tunneling solver | Linear algebra eigenvalues (MIT 18.06), ODEs (MIT 18.03), wave basics | **Nanoscale transistors, optoelectronics/lasers, and quantum engineering hardware** |
| **[UCB EE 130 · Integrated-Circuit Devices](ucb-ee130-devices.md)** | Chenming Hu's open textbook curriculum: MOS capacitor high/low-freq $C$-$V$, short-channel $V_{\text{th}}$ roll-off, DIBL, $60\text{ mV/dec}$ subthreshold limit, FinFET/GAA, BSIM4 | `ngspice` + open-source `SkyWater SKY130 PDK` BSIM4 $I$-$V$, $C$-$V$, and $g_m/I_D$ extraction | Semiconductor fundamentals (Purdue ECE 606 or PN-junction basics) + basic circuits | **Mandatory bridge for analog, mixed-signal, RF, and VLSI digital IC designers** |
| **[UBC Phot1x · Silicon Photonics Design & Fabrication](ubc-siepic-photonics.md)** | `220 nm` SOI strip waveguides, directional couplers, microring resonators (MRRs), Mach-Zehnder modulators (MZMs), grating couplers & wafer test analysis | `KLayout` + `SiEPIC-Tools` + `SiEPIC_EBeam_PDK` layout flow & MIT `Meep` FDTD wave simulation | Electromagnetics & guided waves (MIT 8.02 / 6.013), scientific Python | **High-speed optical interconnects, integrated photonics, and solid-state LiDAR** |
| **[MIT 6.777J · MEMS & Microsensors](mit-mems-sensors.md)** | Bulk/surface micromachining, electrostatic comb/parallel-plate actuation & pull-in instability $V_{\text{PI}}$, capacitive/piezoresistive sensing, lumped SPICE macromodels | Python / `ngspice` coupled electromechanical pull-in & capacitive readout simulation | Electrostatic energy (MIT 8.02), 2nd-order resonance (MIT 18.03), linear circuits | **MEMS sensor design, precision analog front-ends (AFEs), inertial IMUs, and biomedical microsystems** |

---

## How Device Physics Connects to Downstream Hardware Disciplines

Rather than treating these five subjects as isolated physics electives, match your sequence to your downstream system focus:

1. **Analog, Mixed-Signal & Power Management IC Design**
   Follow **`Purdue ECE 606 (Bands, Carrier Transport & PN Junctions) -> UCB EE 130 (Full Course)`**. Understanding why body bias shifts threshold voltage, why deep-submicron output resistance $r_o$ exhibits a non-monotonic hump across $V_{DS}$ (combining channel-length modulation, DIBL, and substrate impact ionization), and how BJT $V_{BE}$ negative temperature coefficients cancel $\Delta V_{BE} \propto \frac{kT}{q}\ln N$ PTAT slopes in bandgap references gives you a massive head start before opening Razavi or **Stanford EE 214B ($g_m/I_D$ design)**.
2. **RF/Millimeter-Wave ICs & High-Speed Optical Transceivers**
   Follow **`Purdue ECE 606 -> MIT 6.728 (Quantum Wells & Two-Level Optical Transitions) -> UBC Phot1x`**, supplemented by the high-frequency parasitic capacitance and transit-frequency ($f_T$) modules of **UCB EE 130**. In modern `112G / 224G` links, the CMOS transimpedance amplifier (TIA) / modulator driver and the silicon photonic ring or Mach-Zehnder modulator must be co-designed as a single coupled electro-optic circuit.
3. **Precision Sensor Front-Ends, Instrumentation & Robotics Perception Hardware**
   Follow **`Purdue ECE 606 -> MIT 6.777J (MEMS)`**, then step directly into **[TI Precision Labs: Op Amps](../circuits/ti-precision-labs-opamps.md)** in Chapter 3. Deriving a capacitive accelerometer's femtofarad ($\text{fF}$) sensitivity, Brownian thermo-mechanical noise floor ($\sqrt{4 k_B T b}$), and parasitic bond-pad shunt capacitance clarifies every design decision inside low-noise charge and instrumentation amplifiers.
4. **Advanced CMOS Process R&D, TCAD & Quantum Control Hardware**
   Complete **`Purdue ECE 606 -> MIT 6.728 -> UCB EE 130`** end to end. Self-consistently coupling 1D Poisson electrostatics with 1D Schrödinger eigenstate confinement is the exact numerical engine behind 2D electron gas (GaN/III-V HEMT) and Gate-All-Around nanosheet modeling.

---

## Self-Study Guardrails for Device & Microsystem Courses

!!! warning "Pitfall 1: Memorizing Equations Without Anchoring Physical Orders of Magnitude"
    Device physics spans twenty orders of magnitude—from `1e-19 C` elementary charge and `1e-15 F` femtofarad sensor shifts up to `1e20 cm^-3` degenerate source/drain doping. Memorize five room-temperature Silicon benchmarks early so sanity checks become automatic: thermal voltage $k_B T / q \approx 25.85\text{ mV}$, silicon bandgap $E_g \approx 1.12\text{ eV}$, intrinsic carrier density $n_i \approx 1.0 \times 10^{10}\text{ cm}^{-3}$, oxide permittivity $\varepsilon_{\text{ox}} \approx 3.9\,\varepsilon_0$, and silicon permittivity $\varepsilon_{\text{si}} \approx 11.7\,\varepsilon_0$.

!!! tip "Pitfall 2: Replace Proprietary TCAD & Optical Suites with Open Cloud/Local Workflows"
    Commercial TCAD and multiphysics licenses cost tens of thousands of dollars per seat. Every workflow in this chapter runs free of charge: Purdue's **`nanoHUB.org`** executes real drift-diffusion and quantum transport solvers inside your browser, **`ngspice` + `SkyWater SKY130`** characterizes foundry BSIM4 transistors locally, and **`KLayout SiEPIC-Tools` + `Meep`** takes photonic circuits from full-wave FDTD straight to fabrication-ready GDSII layout.
