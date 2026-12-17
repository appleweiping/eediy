# Purdue ECE 606 / nanoHUB: Solid State and Semiconductor Fundamentals

> - **Institution & Instructors**: Purdue University / Mark S. Lundstrom (co-founder of `nanoHUB` and pioneer of nanoscale transistor transport modeling)
> - **Prerequisites**: Multivariable Calculus (MIT 18.02), Electricity & Magnetism—specifically Gauss's law and electrostatic potential (MIT 8.02), and Ordinary Differential Equations (MIT 18.03)
> - **Lab & Simulation Stack**: Free browser-based `nanoHUB.org` TCAD suite (`ABACUS` / `PN Junction Lab`) + Python (`NumPy` / `SciPy` 1D Poisson-Boltzmann solver)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 65–85 hours (full lecture series + 5 `nanoHUB` interactive device simulation labs + 1D numerical Poisson band-diagram project)

## Reading Energy Band Diagrams Like Circuit Schematics

Many traditional solid-state courses lose electrical engineers during the first two months by getting bogged down in 3D reciprocal-lattice crystallography and abstract Boltzmann collision integrals before a single PN junction appears. **Purdue ECE 606**, taught by **Mark Lundstrom** and hosted openly on **`nanoHUB.org`**, organizes semiconductor physics around one deeply practical engineering skill: **drawing and reading real-space Energy Band Diagrams ($E_c(x), E_v(x), E_{Fn}(x), E_{Fp}(x)$) under arbitrary doping, heterojunction offsets, bias voltages, and optical illumination.**

From a pedagogical standpoint, Lundstrom bridges classical macroscopic **drift-diffusion transport** and modern **nanoscale quasi-ballistic Landauer intuition** effortlessly. Once you internalize his rules linking band curvature to space-charge density (via Poisson's equation), band slope to electric field, and quasi-Fermi-level gradients to net carrier currents, every downstream device—from silicon solar cells and III-V laser heterostructures to short-channel FinFETs in **UCB EE 130**—becomes visually transparent.

## Core Technical Pillars

1. **Energy Bands, Effective Mass, Density of States $g(E)$, and Fermi-Dirac Statistics**
   Understand how periodic crystal potentials collapse into effective carrier masses $m_n^*, m_p^*$ and effective band-edge densities of states $N_C, N_V$; combine $g(E)$ with the Fermi-Dirac occupancy factor $f(E) = \frac{1}{1 + \exp((E - E_F)/k_B T)}$ to recover non-degenerate Boltzmann statistics ($np = n_i^2$) and see why spatial invariance of $E_F$ ($dE_F/dx = 0$) is the universal signature of thermal equilibrium.
2. **Drift-Diffusion Transport, Einstein's Relation, and Quasi-Fermi Levels**
   Coupling electric-field drift with concentration-gradient diffusion via Einstein's relation ($D / \mu = k_B T / q$) collapses electron and hole currents into compact quasi-Fermi-level gradients:

   $$
   J_n(x) = \mu_n n(x) \frac{d E_{Fn}(x)}{dx}, \qquad J_p(x) = \mu_p p(x) \frac{d E_{Fp}(x)}{dx}
   $$

   This single expression clarifies a perennial beginner confusion: **bent energy bands alone drive zero net current—net current flows if and only if the quasi-Fermi level $E_{Fn}(x)$ or $E_{Fp}(x)$ tilts spatially.**
3. **Generation-Recombination Physics (SRH, Radiative, and Auger) & Continuity**
   Contrast deep-level trap-assisted **Shockley-Read-Hall (SRH) recombination** (which sets minority-carrier lifetime and dark leakage in indirect-bandgap silicon), direct band-to-band radiative recombination (LEDs and laser diodes), and high-injection three-carrier **Auger recombination** (efficiency droop in high-power LEDs and concentrated photovoltaics).
4. **Coupled Poisson–Drift–Diffusion Equations across PN, Schottky, and Heterojunctions**
   Assemble the full semiconductor device PDE system—Poisson's electrostatic equation $\frac{d^2\phi}{dx^2} = -\frac{q}{\varepsilon_s}(p - n + N_D^+ - N_A^-)$ paired with electron and hole continuity. Compare hand-derived depletion-approximation results ($V_{\text{bi}}$, depletion width $W$, varactor junction capacitance $C_j(V_R)$) against exact self-consistent numerical profiles, high-level injection, Zener tunneling breakdown, and impact-ionization avalanche breakdown.

## Common Device-Physics & Modeling Pitfalls

!!! warning "Watch Out for Band-vs-Potential Sign Inversions and Degenerate Doping Breakdown"
    1. **Electron energy $E_c(x)$ bends OPPOSITE to electrostatic potential $\phi(x)$**: Because an electron carries charge $-q$, conduction-band energy obeys $E_c(x) = \text{const} - q\phi(x)$. **Regions of higher positive voltage $\phi$ pull energy bands downward** (electrons roll downhill in $E_c$, whereas holes float uphill toward peaks in $E_v$), and electric field points up the band slope: $\mathcal{E}(x) = -\frac{d\phi}{dx} = +\frac{1}{q}\frac{dE_c}{dx}$. Flipping this minus sign inverts space-charge curvature in every sketch!
    2. **Applying non-degenerate Boltzmann formulas inside heavily doped $n^+/p^+$ contact regions**: Once donor or acceptor doping exceeds $\sim 10^{19}\text{ cm}^{-3}$ in silicon, $E_F$ pushes near or inside the band edge. Non-degenerate Boltzmann exponentials dramatically miscalculate carrier densities there; accurate solvers require full Fermi-Dirac $F_{1/2}(\eta)$ integrals and heavy-doping bandgap narrowing.

!!! tip "Run Cloud TCAD Instantly Inside Your Browser with `nanoHUB` ABACUS"
    Create a free account at **`nanoHUB.org`** and launch the **ABACUS** interactive toolset (powered under the hood by industrial drift-diffusion solvers). Sweep doping asymmetries, minority-carrier lifetimes, and forward/reverse biases interactively to benchmark your hand-drawn band diagrams against exact numerical PDE solutions in seconds.

## Hands-On Python Lab: Self-Consistent 1D Nonlinear Poisson-Boltzmann PN Junction Solver

Textbook depletion approximations pretend space charge drops abruptly from $q N_D$ to zero at a razor-sharp edge, ignoring thermal Debye-length ($L_D$) carrier tails. Run this 40-line `SciPy` Newton-Raphson boundary-value solver to compute the exact room-temperature electrostatic potential $\phi(x)$ and peak built-in electric field across an asymmetric silicon $p^+$-$n$ junction:

```python
import numpy as np
from scipy import sparse
from scipy.sparse import linalg as spla

# Self-consistent 1D nonlinear Poisson-Boltzmann solver for a 300 K Silicon p+ - n junction
q = 1.60217663e-19
kB, T = 1.380649e-23, 300.0
Vt = kB * T / q                       # Thermal voltage ~25.85 mV
eps_si = 11.7 * 8.854187817e-12       # Permittivity of Silicon (F/m)
ni = 1.0e10 * 1e6                     # Intrinsic carrier concentration (m^-3)

# Spatial mesh [-0.4 um, +0.8 um]: p+ side Na = 1e17 cm^-3 (x < 0), n side Nd = 1e16 cm^-3 (x >= 0)
N = 601
x = np.linspace(-0.4e-6, 0.8e-6, N)
dx = x[1] - x[0]
dop = np.where(x < 0.0, -1e17 * 1e6, 1e16 * 1e6)  # Net ionized doping Nd+ - Na- (m^-3)

# Charge-neutral ohmic boundary potentials referenced to intrinsic Fermi level
phi = Vt * np.arcsinh(dop / (2.0 * ni))

# Newton-Raphson iteration on d2(phi)/dx2 + (q/eps_si)*(ni*exp(-phi/Vt) - ni*exp(phi/Vt) + dop) = 0
for it in range(30):
    n_c = ni * np.exp(phi[1:-1] / Vt)
    p_c = ni * np.exp(-phi[1:-1] / Vt)
    res = (phi[:-2] - 2.0 * phi[1:-1] + phi[2:]) / dx**2 + (q / eps_si) * (p_c - n_c + dop[1:-1])
    if np.max(np.abs(res)) * dx**2 < 1e-11:
        break
    main_diag = -2.0 / dx**2 - (q / (eps_si * Vt)) * (p_c + n_c)
    off_diag = np.ones(N - 3) / dx**2
    J = sparse.diags([off_diag, main_diag, off_diag], offsets=[-1, 0, 1], format="csc")
    phi[1:-1] -= spla.spsolve(J, res)

E_field = -np.gradient(phi, dx)
V_bi = phi[-1] - phi[0]
E_depl = np.sqrt(2.0 * q * V_bi / eps_si / (1.0 / 1e23 + 1.0 / 1e22))
print(f"Newton converged in {it} iterations | Built-in potential V_bi = {V_bi:.4f} V")
print(f"Self-consistent peak |E_max| = {np.max(np.abs(E_field))/1e6:.3f} MV/m (abrupt depletion estimate: {E_depl/1e6:.3f} MV/m)")
```

## Verified Open Resources & Textbooks

- **Purdue ECE 606 Complete Open Course Portal on `nanoHUB` (39 full lecture videos by Mark Lundstrom, downloadable slide decks & assignments)**: <https://nanohub.org/courses/ECE606>
- **nanoHUB-U Modular Short Course — *Semiconductor Fundamentals***: <https://nanohub.org/courses/SF>
- **`nanoHUB` ABACUS Interactive Semiconductor TCAD Simulation Suite**: <https://nanohub.org/resources/abacus>
- **Recommended Companion Textbooks**:
  - Robert F. Pierret, *Semiconductor Device Fundamentals* (Addison-Wesley—Purdue's classic text aligned directly with ECE 606's band-diagram pedagogy).
  - Mark Lundstrom, *Fundamentals of Nanotransistors* (World Scientific—extends ECE 606 into ballistic Landauer and nanoscale MOSFET transport).
