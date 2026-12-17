# MIT 6.728 / Stanford EE 222: Applied Quantum Physics for Electrical Engineers

> - **Institution & Instructors**: MIT / Peter L. Hagelstein, Terry P. Orlando (MIT 6.728) & Stanford University / David A. B. Miller (Stanford EE 222 / *Quantum Mechanics for Scientists and Engineers*)
> - **Prerequisites**: Linear Algebra—specifically eigenvalues and Hermitian matrices (MIT 18.06), Differential Equations (MIT 18.03), and Electromagnetic Waves (MIT 8.02)
> - **Lab & Simulation Stack**: Python (`NumPy` / `SciPy` `linalg.eigh_tridiagonal` for 1D finite-difference Schrödinger eigenstates and WKB/transfer-matrix tunneling)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 70–90 hours (lecture notes/videos + problem sets + Python quantum-well, gate-oxide tunneling, and two-level Bloch dynamics labs)

## Quantum Mechanics Built for Silicon, Lasers, and Quantum Hardware—Not Spherical Harmonics Drills

Physics-department quantum courses rightly spend months on 3D hydrogen-atom spherical harmonics, Laguerre polynomials, and scattering phase shifts—topics far removed from the daily needs of a hardware engineer trying to predict gate-oxide tunneling leakage in a `5 nm` CMOS node or optical gain in a `1550 nm` InGaAsP quantum-well laser.

This guide pairs two complementary open engineering curricula: **MIT OCW 6.728 (*Applied Quantum and Statistical Physics*, taught by Peter Hagelstein and superconducting-qubit pioneer Terry Orlando)** and **Stanford EE 222 (taught by optoelectronics authority David A. B. Miller alongside his textbook *Quantum Mechanics for Scientists and Engineers*)**. Both courses strip away mystical hand-waving and ground quantum states $|\psi\rangle$ and Hamiltonians $\hat{H}$ directly in **MIT 18.06 Hermitian matrix algebra and Fourier modes**, unlocking three core ECE domains within weeks:

- **Advanced CMOS Nanotransistors (bridging to UCB EE 130)**: Direct and Fowler-Nordheim quantum tunneling across ultrathin gate dielectrics, plus 2D subband energy quantization inside triangular MOS inversion layers and Gate-All-Around (GAA) nanosheets (which shifts threshold voltages upward and degrades effective gate capacitance).
- **Semiconductor Lasers, Modulators & Photodetectors (bridging to UBC Phot1x)**: How step-like 2D quantum-well density of states slashes laser threshold current, and how the Quantum-Confined Stark Effect (QCSE) enables ultrahigh-speed electro-absorption optical modulators.
- **Solid-State Spin & Superconducting Qubit Control**: Two-level Hamiltonian dynamics ($2 \times 2$ Pauli operators on the Bloch sphere), driven microwave Rabi oscillations, and Fermi's Golden Rule transition and decoherence rates.

## Core Technical Pillars

1. **1D Effective-Mass Schrödinger Equation and Finite Heterostructure Quantum Wells**
   Solve envelope-function eigenstates across semiconductor heterojunctions (such as $\text{GaAs}/\text{Al}_x\text{Ga}_{1-x}\text{As}$ or $\text{Si}/\text{SiO}_2$), enforcing wavefunction continuity $\psi(x^-)=\psi(x^+)$ alongside mass-weighted flux continuity $\frac{1}{m_L^*}\frac{d\psi}{dx} = \frac{1}{m_R^*}\frac{d\psi}{dx}$, and quantify evanescent wavefunction penetration into finite barriers.
2. **Quantum Barrier Tunneling, Transfer Matrices, and WKB Gate-Leakage Scaling**
   Below a barrier peak ($E < U(x)$), wavefunctions decay with wavenumber $\kappa(x) = \sqrt{2 m^* (U(x) - E)} / \hbar$ rather than vanishing abruptly. Evaluating the **Wentzel-Kramers-Brillouin (WKB)** transmission integral $T(E) \approx \exp\!\left(-2\int_{x_1}^{x_2} \kappa(x)\,dx\right)$ reveals immediately why shaving just `0.2 nm` (roughly a single atomic monolayer) off a thin $\text{SiO}_2$ gate dielectric multiplies standby gate leakage current by roughly **$10\times$**—the exact physical wall that forced the industry switch to High-$\kappa$ $\text{HfO}_2$ dielectrics.
3. **Dimensionality & Density of States (3D Bulk vs. 2D Well vs. 1D Wire vs. 0D Dot)**
   Derive how confining carriers from 3D bulk ($\propto \sqrt{E}$) into 2D quantum wells (staircase steps), 1D nanowires ($\propto 1/\sqrt{E}$ van Hove singularities), and 0D quantum dots (discrete $\delta$-spikes) concentrates carriers right at the band edge to maximize optical gain and sharp switching.
4. **Hermitian Operator Algebra, Perturbation Theory, Fermi's Golden Rule, and Two-Level Systems**
   Apply stationary perturbation theory to Stark electric-field polarizability, time-dependent perturbation theory (**Fermi's Golden Rule**) to photon absorption/stimulated emission and phonon scattering rates, and $2 \times 2$ density-matrix Bloch equations to coherent laser and qubit dynamics.

## Common Modeling & Discretization Pitfalls

!!! warning "Watch Out for Non-Hermitian Effective-Mass Discretization and Inversion-Layer Centroid Shifts"
    1. **Assuming $d\psi/dx$ is continuous across a heterojunction violates current conservation**: Across a $\text{Si}$ ($m^* \approx 0.19\,m_0$) to $\text{SiO}_2$ ($m^* \approx 0.50\,m_0$) interface, effective mass jumps abruptly. Discretizing $-\frac{\hbar^2}{2 m^*(x)}\frac{d^2\psi}{dx^2}$ naively yields a **non-symmetric matrix** with unphysical eigenvalues! Always discretize the self-adjoint **BenDaniel-Duke** kinetic operator $-\frac{\hbar^2}{2}\frac{d}{dx}\!\left(\frac{1}{m^*(x)}\frac{d\psi}{dx}\right)$ on staggered half-grid midpoints.
    2. **Ignoring quantum capacitance dark-space setback in nanoscale MOSFETs**: Quantum confinement pushes the inversion-charge wavefunction peak ~`1 nm` away from the $\text{Si}/\text{SiO}_2$ interface (where $\psi = 0$), adding ~`0.3 nm` of equivalent electrical oxide thickness (EOT) on top of physical $t_{\text{ox}}$ and raising $V_{\text{th}}$ by `100–200 mV`.

!!! tip "Recommended Study Sequence"
    Read Chapters 1–9 of David A. B. Miller's *Quantum Mechanics for Scientists and Engineers* first for intuitive operator framing, then work through the **MIT OCW 6.728** lecture notes and problem sets on coupled double-well splitting, WKB tunneling, and two-level statistical mechanics.

## Hands-On Python Lab: Variable-Mass 1D Quantum-Well Eigenstate & WKB Gate-Tunneling Solver

Run this self-contained 40-line `SciPy` script to solve all bound energy eigenstates of a `6 nm` $\text{GaAs}/\text{AlGaAs}$ finite quantum well via a Hermitian staggered-mass tridiagonal Hamiltonian (`linalg.eigh_tridiagonal`), and evaluate WKB direct tunneling transmission across a biased $\text{SiO}_2$ gate dielectric as thickness shrinks from `3.0 nm` down to `1.2 nm`:

```python
import numpy as np
from scipy import linalg

hbar = 1.054571817e-34
m0 = 9.1093837015e-31
q_e = 1.60217663e-19

# 1. Variable-effective-mass 1D Schrodinger solver: 6 nm GaAs well inside 0.30 eV AlGaAs barriers
N = 600
x = np.linspace(-12e-9, 12e-9, N)
dx = x[1] - x[0]
in_well = np.abs(x) <= 3.0e-9
U_J = np.where(in_well, 0.0, 0.30 * q_e)
m_eff = np.where(in_well, 0.067 * m0, 0.092 * m0)

# Self-adjoint BenDaniel-Duke half-grid finite-difference Hamiltonian
m_half = 0.5 * (m_eff[:-1] + m_eff[1:])
t_hop = (hbar**2) / (2.0 * m_half * dx**2)
diag = U_J[1:-1] + t_hop[:-1] + t_hop[1:]
off_diag = -t_hop[1:-1]

eigvals_J, _ = linalg.eigh_tridiagonal(diag, off_diag)
bound_eV = eigvals_J[eigvals_J < 0.30 * q_e] / q_e
print("Bound eigenstates in 6 nm GaAs/AlGaAs quantum well (eV):", np.round(bound_eV, 4))

# 2. WKB direct gate-oxide tunneling scaling across SiO2 (V_ox = 1.0 V, barrier height phi_B = 3.1 eV)
phi_B, V_ox, m_ox = 3.1 * q_e, 1.0 * q_e, 0.50 * m0
for tox_nm in [3.0, 2.2, 1.6, 1.2]:
    z = np.linspace(0, tox_nm * 1e-9, 1000)
    U_trap = phi_B - V_ox * (z / (tox_nm * 1e-9))  # Tilted trapezoidal oxide barrier
    kappa = np.sqrt(2.0 * m_ox * np.maximum(U_trap, 0.0)) / hbar
    T_wkb = np.exp(-2.0 * np.trapezoid(kappa, z))
    print(f"SiO2 physical thickness t_ox = {tox_nm:.1f} nm | WKB tunneling probability T ≈ {T_wkb:.3e}")
```

## Verified Open Resources & Textbooks

- **MIT OCW 6.728 Official Portal (*Applied Quantum and Statistical Physics*—full lecture note chapters, problem sets & exams)**: <https://ocw.mit.edu/courses/6-728-applied-quantum-and-statistical-physics-fall-2006/>
- **David A. B. Miller's Official Stanford Quantum Mechanics Teaching Portal (Stanford EE 222 / EE 223 notes & resources)**: <https://web.stanford.edu/group/dabmgroup/cgi-bin/dabm/teaching/quantum-mechanics/>
- **MIT OCW 6.974 Optoelectronics & Quantum Electronics Archive (laser rate equations, quantum-well gain & cavities)**: <https://ocw.mit.edu/courses/6-974-fundamentals-of-photonics-quantum-electronics-spring-2006/>
- **Recommended Companion Textbooks**:
  - David A. B. Miller, *Quantum Mechanics for Scientists and Engineers* (Cambridge University Press—written specifically for ECE and photonics students with linear-algebra prerequisites).
  - Supriyo Datta, *Quantum Transport: Atom to Transistor* (Cambridge University Press—connects matrix quantum mechanics directly to nanoscale MOSFET conductance).
