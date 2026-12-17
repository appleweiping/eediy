# Open-Source 3D EM, RF Network & Magnetics Simulation: `openEMS`, `scikit-rf` & `FEMM`

Whenever signal frequencies climb past several hundred megahertz into the microwave regime—or whenever a switching converter's ferrite core enters non-uniform magnetic saturation near an air gap—lumped-element [SPICE circuit netlists](spice-simulation.md) hit their physical limits. Kirchhoff's circuit approximations cannot see electromagnetic waves radiating off a microstrip patch antenna into free space, nor can they predict eddy-current copper heating caused by fringing magnetic flux bulging out of a gapped inductor core.

For decades, 3D full-wave electromagnetics, microwave S-parameter synthesis, and magnetics finite-element analysis (FEA) were locked inside expensive proprietary suites (Ansys HFSS / Maxwell, CST Studio, Keysight ADS). Today, an open-source multiphysics triad—**`openEMS` (3D full-wave FDTD solver)**, **`scikit-rf` (Python microwave network & Smith-chart toolkit)**, and **`FEMM` (2D/axisymmetric magnetics & electrostatics FEA)**—lets you script Maxwell's equations directly from Python across antenna design, RF matching, and power magnetics.

---

## 1. 3D Full-Wave FDTD Electromagnetics with `openEMS` (Python `CSXCAD`)

Developed at the University of Duisburg-Essen by Dr. Thorsten Liebig's group and pre-installed inside the [IIC-OSIC-TOOLS container](env-git-makefile.md), **[openEMS](https://www.openems.de/)** solves time-domain Maxwell curl equations across 3D staggered Yee grids using the **Equivalent-Circuit Finite-Difference Time-Domain (EC-FDTD)** method (anchoring [Balanis & openEMS Antenna Design](../courses/em-rf-antennas/antenna-openems.md) and [Computational Electromagnetics](../courses/em-rf-antennas/cem-fdtd-mom.md)).

Unlike GUI-bound EM tools, **100% of `openEMS` geometry construction, dielectric assignment, port excitation, and graded meshing is scripted in native Python**. Because FDTD injects a broadband Gaussian time pulse and applies an FFT to port voltages and currents, a single simulation run yields broadband S-parameters ($S_{11}, S_{21}$) across gigahertz of bandwidth!

### Four FDTD Meshing Rules That Make or Break Accuracy

Ninety-five percent of inaccurate `openEMS` resonant frequencies stem from careless Yee-grid meshing:

1. **Maximum Cell Size ($\lambda / 20$ Rule)**: Keep maximum grid spacing strictly below $\Delta_{\max} \le \frac{c_0}{20 \cdot f_{\max}\sqrt{\varepsilon_r}}$ everywhere inside dielectrics and surrounding air to suppress numerical phase-velocity dispersion.
2. **Smooth Cell Grading Ratio (`<= 1.3–1.5`)**: When transitioning from `0.1 mm` trace-edge resolution out to `4 mm` air-box cells, call `SmoothMeshLines` so adjacent cell widths never jump abruptly by $10\times$ (which triggers artificial internal grid reflections).
3. **The Planar Metal Edge "Thirds Rule"**: Surface current crowds sharply along thin copper microstrip edges. Never place a mesh line directly on top of a metal edge—instead, place one fine mesh line $1/3\,\Delta$ *inside* the copper edge and two lines $2/3\,\Delta$ *outside* the copper edge to capture edge singularity capacitance accurately.
4. **Absorbing Boundary Air Clearance**: Pad your radiating antenna by at least $\lambda_0 / 4$ to $\lambda_0 / 2$ of free space before hitting outer **`PML_8` (8-layer Perfectly Matched Layer)** boundaries, and inspect exported `.vtk` near-field animations and 3D far-field radiation patterns in **[ParaView](https://www.paraview.org/)**.

---

## 2. Microwave Network Analysis & Impedance Matching with `scikit-rf` (`skrf`)

For [Pozar Microwave Engineering](../courses/em-rf-antennas/pozar-microwave-skrf.md) and [UCLA Razavi RFIC](../courses/em-rf-antennas/ucla-razavi-rfic.md), **[scikit-rf](https://scikit-rf.org/)** (`pip install scikit-rf matplotlib`) replaces proprietary S-parameter workbenches and connects seamlessly to real Touchstone `.s1p` / `.s2p` measurements exported from a [calibrated NanoVNA](bench-debugging.md).

In a dozen lines of Python, `scikit-rf` loads multi-port Touchstone files, cascades transmission lines and vendor SMD inductor/capacitor models, checks Rollett unconditional amplifier stability ($K > 1$ and $|\Delta| < 1$), plots vector Smith charts, and computes synthetic Time-Domain Reflectometry (TDR) impedance profiles.

### Runnable `scikit-rf` L-Network Impedance Matching & VSWR Verification Script

The self-contained Python script below takes a mismatched `2.45 GHz` antenna impedance ($Z_L = 18 - j24\,\Omega$), synthesizes an analytical lossless **L-section LC matching network** to $50\,\Omega$, builds the full cascaded RF circuit in `scikit-rf`, and verifies broadband $S_{11}$ return loss and VSWR:

```python
import numpy as np
import skrf as rf

# 1. Define 2.0 GHz to 3.0 GHz sweep and 50 Ohm reference transmission media
freq = rf.Frequency(start=2.0, stop=3.0, npoints=201, unit="GHz")
media = rf.DefinedGammaZ0(freq, z0=50.0)

# 2. Target measured antenna input impedance Z_L = 18 - j24 Ohm at f0 = 2.45 GHz
f0 = 2.45e9
w0 = 2 * np.pi * f0
r_l, x_l = 18.0, -24.0
z0 = 50.0

# 3. Compute lossless L-match values transforming R_L < Z0 up to 50 Ohm (series L at load + shunt C at 50 Ohm port)
q_match = np.sqrt(z0 / r_l - 1.0)
x_series_needed = q_match * r_l - x_l          # Cancels -j24 capacitive reactance and adds +j*Q*R_L
b_shunt_needed  = q_match / z0

l_series_nh = (x_series_needed / w0) * 1e9
c_shunt_pf  = (b_shunt_needed / w0) * 1e12
print(f"Matched @ 2.45 GHz -> Series L = {l_series_nh:.2f} nH, Shunt C = {c_shunt_pf:.2f} pF")

# 4. Assemble 1-port cascaded RF circuit in scikit-rf and verify S11 & VSWR
port1 = rf.Circuit.Port(freq, name="Port1", z0=50.0)
c_p   = media.capacitor(c_shunt_pf * 1e-12, name="C_shunt")
l_s   = media.inductor(l_series_nh * 1e-9, name="L_series")
gnd   = rf.Circuit.Ground(freq, name="GND")
# Model complex antenna load at 2.45 GHz (18 Ohm in series with 2.71 pF)
ant_load = media.resistor(r_l) ** media.capacitor(1.0 / (w0 * abs(x_l))) ** media.short()
ant_load.name = "Antenna"

cnx = [
    [(port1, 0), (c_p, 0), (l_s, 0)],
    [(c_p, 1), (gnd, 0)],
    [(l_s, 1), (ant_load, 0)],
]
matched_ntwk = rf.Circuit(cnx).network
idx_f0 = np.argmin(np.abs(freq.f - f0))
print(f"S11 @ 2.45 GHz = {matched_ntwk.s_db[idx_f0, 0, 0]:.2f} dB, VSWR = {matched_ntwk.s_vswr[idx_f0, 0, 0]:.3f}")

# Uncomment in an interactive session to render a publication-ready Smith chart:
# matched_ntwk.plot_s_smith(m=0, n=0)
```

---

## 3. 2D/Axisymmetric Magnetics & Motor FEA with `FEMM` (`pyfemm`)

When designing custom gapped ferrite inductors and planar transformers in [CU Boulder Power Electronics](../courses/power-energy/cuboulder-ecen5797.md) or analyzing stator/rotor flux saturation in [MIT 6.685 Electric Machines](../courses/power-energy/mit-6685-electric-machines.md) and [PMSM/BLDC FOC Motor Control](../courses/robotics-perception/foc-motor-control.md), David Meeker's free **[FEMM 4.2 (Finite Element Method Magnetics)](https://www.femm.info/)** (native on Windows, smooth under Wine on Linux/WSL2, scriptable via `pip install pyfemm`) provides instant physical clarity.

### Why Power & Motor Engineers Rely on `FEMM`

1. **Visualizing Air-Gap Fringing Flux Eddy Losses**:
   High-permeability ferrite cores ($\mu_r \approx 2000$) require a discrete center-leg air gap (`0.3–1.0 mm`) to store magnetic energy without saturating under DC bias. Paper reluctance equations miss a deadly geometric effect: **magnetic flux lines bulge outward around the air gap (*fringing flux*)** and slice straight through nearby copper turns, inducing intense localized high-frequency eddy-current heating! One axisymmetric `100 kHz` harmonic solve in `FEMM` immediately reveals the required bobbin keep-out zone around the air gap.
2. **Scripting Nonlinear Core Saturation $L(I)$ & Cogging Torque via `pyfemm`**:
   `FEMM` ships with nonlinear $B\text{-}H$ curves for electrical silicon steels (`M-19`), `NdFeB` permanent magnets, and power ferrites:

```python
# Automated pyfemm sweep extracting effective inductance roll-off across DC bias saturation
import femm

femm.openfemm(1)  # 1 = run minimized/headless without stealing window focus
femm.opendocument("gapped_ee25_inductor.fem")

for i_dc in [1.0, 3.0, 6.0, 10.0, 15.0]:
    femm.mi_modifycircprop("PrimaryWinding", 1, i_dc)
    femm.mi_analyze(1)
    femm.mi_loadsolution()
    # Extract winding current, voltage drop, and total flux linkage Psi -> L_eff = Psi / I
    curr, volt, flux_linkage = femm.mo_getcircuitproperties("PrimaryWinding")
    print(f"I_DC = {curr:5.1f} A -> Flux = {flux_linkage*1e3:6.3f} mWb -> L_eff = {(flux_linkage/curr)*1e6:6.2f} uH")

femm.closefemm()
```

!!! tip "Bridging Field Solvers Back into Circuit Simulation"
    Use **`FEMM`** to extract nonlinear flux-vs-current $L(i)$ saturation tables and high-frequency winding resistance $R_{ac}(f)$ to plug back into **[`LTspice` / `ngspice`](spice-simulation.md)** converter transient models; on the RF side, export broadband `.s2p` Touchstone matrices of PCB vias and microstrip filters from **`openEMS`** straight into **`scikit-rf`**—delivering an end-to-end multiphysics flow with zero commercial license barriers.

---

## Official Documentation & Primary References

- **openEMS 3D FDTD Electromagnetic Field Solver & Python Tutorials**: [docs.openems.de](https://docs.openems.de/)
- **scikit-rf Open-Source RF/Microwave Engineering in Python**: [scikit-rf.readthedocs.io](https://scikit-rf.readthedocs.io/)
- **FEMM 4.2 Magnetics, Electrostatics & Heat-Flow FEA Manual**: [femm.info](https://www.femm.info/wiki/HomePage)
- **ParaView 3D Scientific Visualization Engine**: [paraview.org](https://www.paraview.org/)
