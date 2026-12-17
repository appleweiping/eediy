# MIT 6.777J / Senturia: Microelectromechanical Systems (MEMS) & Microsensors

> - **Institution & Instructors**: MIT / Stephen D. Senturia, Martin A. Schmidt, Jeffrey H. Lang (MIT 6.777J / 2.751J)
> - **Prerequisites**: Electrostatic Energy & Forces (MIT 8.02), Second-Order Resonant ODEs (MIT 18.03), and Linear Two-Port Equivalent Circuits (MIT 6.002)
> - **Lab & Simulation Stack**: Python (`NumPy` / `SciPy` electromechanical pull-in bifurcation & Brownian noise simulation) + `ngspice` / `LTspice` (lumped electromechanical SPICE macromodels)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 65–85 hours (MIT OCW 6.777J lecture modules & design problem sets + Senturia textbook core chapters + electromechanical Python/SPICE simulation labs)

## Translating Silicon Micro-Beams, Comb Drives, and Proof Masses Straight into SPICE Netlists

Six-axis inertial measurement units (IMUs) inside smartphones and drones, MEMS microphones in wireless earbuds, automotive crash accelerometers, 5G RF acoustic filters (BAW / FBAR), and optical phased-array micromirrors are all lithographically micromachined **coupled electromechanical transducers**. Circuit designers who treat a MEMS sensor as an isolated static resistor or fixed capacitor routinely run into harsh surprises on real silicon—snapping micro-plates permanently shut during self-test voltage sweeps or saturating front-end preamplifiers on undamped mechanical high-$Q$ resonances.

Developed at MIT by microsystems pioneer **Stephen D. Senturia** alongside **Martin Schmidt** and **Jeffrey Lang**, **MIT 6.777J (jointly listed as 2.751J and paired with Senturia's textbook *Microsystem Design*)** equips electrical engineers with a unifying modeling framework: **energy-conserving lumped equivalent circuits across coupled physical domains**. By mapping proof mass $m$, flexure stiffness $k$, squeeze-film air damping $b$, and electrostatic/piezoelectric coupling directly into inductors, capacitors, resistors, and electromechanical transformers, you can simulate the mechanical microstructure and its CMOS charge-readout amplifier together inside a single **`ngspice` / `LTspice`** netlist.

## Core Technical Pillars

1. **Bulk & Surface Micromachining Flows, Residual Stress, and Release Stiction**
   Understand how standard IC lithography combines with anisotropic wet etching (KOH stopping cleanly on silicon $\langle 111\rangle$ planes at $54.7^\circ$), Bosch **Deep Reactive-Ion Etching (DRIE)** for high-aspect-ratio vertical trenches, and sacrificial $\text{SiO}_2$ hydrofluoric-acid release to suspend movable polysilicon beams—while accounting for thin-film stress gradients and capillary **release stiction**.
2. **Electrostatic Actuation: Parallel-Plate Pull-In Instability ($V_{\text{PI}}$) vs. Lateral Comb Drives**
   Differentiating co-energy $W_e^*(x, V) = \frac{1}{2} C(x) V^2$ yields electrostatic force $F_e = \frac{1}{2}\frac{\partial C}{\partial x} V^2$:
   - **Normal Parallel-Plate Pull-In ($V_{\text{PI}}$)**: As a movable electrode closes an initial gap $g_0$ by displacement $x$, electrostatic attraction grows nonlinearly as $1/(g_0 - x)^2$ whereas mechanical spring restoring force grows only linearly as $k x$. Beyond exactly one-third of the initial gap (**critical pull-in displacement $x_{\text{PI}} = \frac{1}{3}g_0$, leaving gap $\frac{2}{3}g_0$**), negative electrostatic stiffness overwhelms mechanical stiffness and the plate snaps catastrophically onto the bottom electrode at the **pull-in voltage**:

     $$
     V_{\text{PI}} = \sqrt{\frac{8 k g_0^3}{27 \varepsilon_0 A}}
     $$

   - **Lateral Interdigitated Comb Drives**: Because finger overlap capacitance scales linearly with stroke ($\frac{\partial C}{\partial x} = \text{const}$), lateral drive force is independent of displacement $x$, eliminating normal pull-in along the stroke axis and enabling large-amplitude gyroscope resonators.
3. **Capacitive, Piezoresistive & Piezoelectric Transduction and Squeeze-Film Damping**
   Analyze silicon piezoresistive Wheatstone pressure bridges, differential three-plate capacitive accelerometers (canceling even-order nonlinearity so $\Delta C / C_0 \propto x / g_0$), and viscous **squeeze-film gas damping** ($b \propto \mu_{\text{air}} L W^3 / g_0^3$)—explaining why vibratory gyroscopes require wafer-level vacuum packaging ($Q > 10{,}000$) whereas shock accelerometers use atmospheric gas damping for near-critical step response.
4. **Small-Signal Electromechanical Equivalent Circuits and Brownian Thermo-Mechanical Noise**
   Linearizing around a DC bias $V_{\text{DC}}$ exposes **electrostatic spring softening**: $k_{\text{eff}} = k_m - \frac{\varepsilon_0 A V_{\text{DC}}^2}{g_{\text{eq}}^3}$, which tunes mechanical resonant frequency downward as bias rises and vanishes right at $V_{\text{DC}} = V_{\text{PI}}$. Furthermore, by the statistical fluctuation-dissipation theorem, mechanical air damping $b$ injects white random molecular collision forces $S_F(f) = 4 k_B T b$ (**Brownian thermo-mechanical noise**)—the exact mechanical counterpart of $4kTR$ resistor noise setting the fundamental $\mu g/\sqrt{\text{Hz}}$ resolution floor of miniature accelerometers and MEMS microphones.

## Common MEMS & Analog-Interface Pitfalls

!!! warning "Watch Out for Dynamic Step Pull-In Below $V_{\text{PI}}$ and Picofarad Pad Parasitics"
    1. **Abrupt step biases trigger dynamic pull-in well below static $V_{\text{PI}}$**: Applying an un-ramped voltage step to an underdamped micro-beam causes transient overshoot that crosses the $x = g_0 / 3$ saddle-node instability at roughly **91% of static $V_{\text{PI}}$** (and far lower under resonant AC excitation), shorting electrodes unless dielectric stand-off dimples are designed in.
    2. **Routing bare MEMS capacitive electrodes across long PCB traces**: Full-scale differential capacitance shifts inside a MEMS inertial sensor are often just $\Delta C \approx 10\text{–}50\text{ fF}$, whereas a `1 cm` PCB trace adds `5–10 pF` of stray shunt capacitance—attenuating voltage sensitivity by $200\times$! Co-package or wire-bond low-input-capacitance charge/transimpedance readout stages right next to the sense die (connecting directly to **[TI Precision Labs](../circuits/ti-precision-labs-opamps.md)** and **[UCB EECS 16A](../circuits/ucb-ee16ab.md)**).

!!! tip "How to Navigate MIT 6.777J Efficiently"
    Use the **25 lecture slide decks and problem sets on MIT OCW 6.777J** as your roadmap while reading Chapters 5, 6, 9, and 10 of Senturia's *Microsystem Design* (lumped conjugate variables, electrostatic pull-in bifurcations, squeeze-film damping, and coupled sensor-circuit noise analysis).

## Hands-On Python Lab: Electrostatic Pull-In Bifurcation, Spring Softening & Brownian Noise Floor

Run this 40-line `SciPy` script to characterize a `10 ug` micromachined silicon capacitive accelerometer ($g_0 = 2.0\,\mu\text{m}$, $k_m = 2.5\text{ N/m}$): verify theoretical $V_{\text{PI}}$, track equilibrium gap closure and electrostatic resonant-frequency softening right up to `99.9%` of pull-in collapse, and compute the room-temperature Brownian thermo-mechanical noise floor in $\mu g/\sqrt{\text{Hz}}$:

```python
import numpy as np
from scipy import optimize

# Micromachined capacitive accelerometer physical parameters
eps0 = 8.854187817e-12
kB, T = 1.380649e-23, 300.0
m = 1.0e-8            # Proof mass m = 10 ug (1e-8 kg)
k_m = 2.5             # Folded-flexure mechanical stiffness k = 2.5 N/m
g0 = 2.0e-6           # Zero-bias nominal gap g0 = 2.0 um
A = 400e-6 * 400e-6   # Electrode overlap area = 400 um x 400 um
Q_mech = 5.0          # Atmospheric squeeze-film mechanical Q = 5

w0 = np.sqrt(k_m / m)
f0 = w0 / (2.0 * np.pi)
b_damp = np.sqrt(k_m * m) / Q_mech

# 1. Analytical pull-in voltage V_PI vs exact numerical force-balance root tracking
V_pi_exact = np.sqrt(8.0 * k_m * (g0**3) / (27.0 * eps0 * A))
print(f"Unbiased mechanical resonance f0 = {f0/1e3:.2f} kHz | Analytical pull-in V_PI = {V_pi_exact:.4f} V")

for frac in [0.25, 0.60, 0.90, 0.999]:
    V_dc = frac * V_pi_exact
    # Solve k_m * x = 0.5 * eps0 * A * V_dc^2 / (g0 - x)^2 on the stable branch x in [0, g0/3)
    f_bal = lambda x: k_m * x - 0.5 * eps0 * A * (V_dc**2) / ((g0 - x) ** 2)
    x_eq = optimize.brentq(f_bal, 0.0, g0 / 3.0 - 1e-12)
    g_eq = g0 - x_eq
    # Electrostatic negative spring stiffness softens effective k_eff -> 0 as V_dc -> V_PI
    k_eff = k_m - eps0 * A * (V_dc**2) / (g_eq**3)
    f_eff = np.sqrt(max(k_eff, 0.0) / m) / (2.0 * np.pi)
    print(f"V_DC = {frac*100:5.1f}% V_PI ({V_dc:5.3f} V) | Normalized travel x/g0 = {x_eq/g0:.4f} | Softened f_res = {f_eff/1e3:5.2f} kHz")

# 2. Brownian thermo-mechanical noise floor a_n = sqrt(4 * kB * T * b) / m in ug / sqrt(Hz)
g_earth = 9.80665
a_noise_ug = (np.sqrt(4.0 * kB * T * b_damp) / m) / (g_earth * 1e-6)
print(f"300 K Brownian thermo-mechanical noise floor = {a_noise_ug:.2f} ug/sqrt(Hz)")
```

## Verified Open Resources & Textbooks

- **MIT OCW 6.777J / 2.751J Official Portal (*Design and Fabrication of Microelectromechanical Devices*—25 full lecture decks, problem sets & sensor design projects)**: <https://ocw.mit.edu/courses/6-777j-design-and-fabrication-of-microelectromechanical-devices-spring-2007/>
- **MIT OCW 2.674 Micro/Nano Engineering Laboratory Archive**: <https://ocw.mit.edu/courses/2-674-micro-nano-engineering-laboratory-spring-2016/>
- **Purdue `nanoHUB` MEMS / NEMS Interactive Simulation & Lecture Collection**: <https://nanohub.org/>
- **Open Electromechanical Circuit & Scientific Solvers**: `ngspice` (<https://ngspice.sourceforge.io/>) and `SciPy` (<https://scipy.org/>)
- **Recommended Companion Textbooks**:
  - Stephen D. Senturia, *Microsystem Design* (Springer—written directly for MIT 6.777J; definitive treatment of lumped electromechanical macromodels, pull-in bifurcations, and coupled noise).
  - Ville Kaajakari, *Practical MEMS* (Small Gear Publishing—concise industry-oriented guide covering commercial capacitive accelerometers, Coriolis gyroscopes, RF FBAR resonators, and low-noise readout ASIC specifications).
