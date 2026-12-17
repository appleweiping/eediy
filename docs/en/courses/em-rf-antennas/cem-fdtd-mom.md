# Computational Electromagnetics (CEM): Writing FDTD & Method of Moments from Scratch

> - **Open Textbook & Curriculum**: Washington State University (John B. Schneider, *Understanding the FDTD Method* free open textbook) + Classical Harrington Thin-Wire Method of Moments (MoM)
> - **Prerequisites**: Maxwell's Curl & Integral Equations ([MIT 6.013](mit-6013.md)), Central Finite-Difference Approximations, Dense/Sparse Linear Algebra ([MIT 18.06](../math-physics/mit-1806.md)), Vectorized Python `NumPy`
> - **Lab & Simulation Stack**: Pure Python (`NumPy`, `SciPy`, `Matplotlib`; optional `Numba` / `CuPy` GPU acceleration), cross-referenced against open-source engines `openEMS` (RF FDTD) and MIT `Meep` (photonics FDTD)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 80–105 hours (Schneider Chapters 1–11 coded from scratch + 1D/2D Yee-grid FDTD with TF/SF & PML absorbing boundaries + 50-line `NumPy` thin-wire electrostatic & dipole-scattering Method of Moments solver)

## Course Positioning: Looking Under the Hood of HFSS, CST, Momentum, and `openEMS`

Anyone who has run a commercial or open-source electromagnetic field solver eventually wonders: why do wideband antenna engineers reach for **Finite-Difference Time-Domain (FDTD)**, planar RFIC/wire-antenna designers prefer the **Method of Moments (MoM)**, and high-Q cavity filter designers rely on the **Finite Element Method (FEM)**? Why does enlarging your time step by $1\%$ suddenly blow field arrays up to `NaN` in thirty steps? And how can ten lines of damping coefficients at the edge of a `NumPy` array—a **Perfectly Matched Layer (PML)**—trick outgoing electromagnetic waves into believing they are radiating into infinite empty space without a trace of reflection?

Just as every computer-graphics engineer writes a 100-line ray tracer before trusting Unreal Engine, the fastest way to master computational electromagnetics is to **write both a time-domain differential Maxwell solver (FDTD) and a frequency-domain boundary-integral solver (MoM) from scratch in pure `NumPy`**.

Freely published online by **Prof. John B. Schneider** at Washington State University, ***Understanding the FDTD Method*** is one of the clearest open textbooks in engineering: every mathematical concept maps immediately to clean, working code, stripping away all mystery from Yee's staggered grid, numerical dispersion, Total-Field/Scattered-Field (TF/SF) plane-wave injection, and absorbing boundary conditions. Pairing Schneider's FDTD curriculum with **Roger Harrington's pulse-basis point-matching Method of Moments** puts two of the three pillars of modern EM EDA directly at your fingertips in under 150 lines of Python.

## Comparing the Three Pillars of Computational Electromagnetics

| Numerical Paradigm | Discretized Equations & Core Mechanism | Scaling & Ideal Hardware Workload | Representative Engines |
| :--- | :--- | :--- | :--- |
| **Finite-Difference Time-Domain (FDTD)**<br>*(From-Scratch Engine 1)* | Directly discretizes time-domain Maxwell curl PDEs on **Kane Yee's (1966) half-cell staggered space-time leapfrog grid**—explicit matrix-free stepping! | $O(N_{\text{cells}})$ memory; **one broadband pulse transient + FFT yields $S(f)$ across hundreds of frequencies at once**. Ideal for wideband antennas, photonics & radar cross-section | **`openEMS`**, **MIT `Meep`**, `gprMax`, CST Time-Domain |
| **Method of Moments (MoM / BEM)**<br>*(From-Scratch Engine 2)* | Uses free-space **Green's functions ($G(\mathbf{r},\mathbf{r}') = \frac{e^{-jkR}}{4\pi R}$)** to solve surface integral equations for unknown conductor currents—radiation boundary at $\infty$ is satisfied analytically! | Meshes *only* metal/dielectric surfaces (zero air-box mesh!), yielding a **dense complex impedance system $Z I = V$** ($O(N^3)$ direct solve; $O(N\log N)$ via Fast Multipole MLFMM) | Open `NEC2` (wire/Yagi antennas), Keysight ADS Momentum, FEKO |
| **Finite Element Method (FEM)**<br>*(Architectural Context)* | Solves frequency-domain vector wave equation $\nabla \times (\mu_r^{-1}\nabla\times\mathbf{E}) - k_0^2 \varepsilon_r \mathbf{E} = -j\omega\mu_0\mathbf{J}$ on unstructured tetrahedra using curl-conforming Nedelec edge elements | Assembles a large **sparse complex linear system $A x = b$**; unstructured tetrahedra conform cleanly to curved waveguides, high-Q cavities & IC package vias | Open **AWS `Palace`**, `Elmer FEM`, Ansys HFSS |

## Three Non-Negotiable Numerical Physics Rules in CEM

!!! warning "Three Classic Failure Modes When Coding Your First EM Solvers"
    1. **Violating the Courant-Friedrichs-Lewy (CFL) stability limit causes instant exponential blow-up**: Because Yee's leapfrog update is explicit, numerical information can propagate at most one grid cell per step ($\Delta x / \Delta t$), which must stay faster than physical wave propagation speed $c$. On a uniform $D$-dimensional grid ($\Delta x = \Delta y = \Delta z = \Delta$), **stability strictly requires Courant number $S_c = \frac{c\Delta t}{\Delta} \le \frac{1}{\sqrt{D}}$** ($1.0$ in 1D, $1/\sqrt{2} \approx 0.7071$ in 2D, $1/\sqrt{3} \approx 0.5773$ in 3D). Setting $S_c = 0.58$ in 3D overflows 64-bit floats to `inf` within dozens of steps!
    2. **Injecting waves with a "Hard Source" (`Ez[src] = pulse(t)`) creates an accidental metallic mirror**: Clamping an electric-field array index to a prescribed function of time forces $E_z = 0$ at that node once the pulse finishes—acting as a **100% reflecting Perfect Electric Conductor (PEC) wall** to any wave bouncing back from your target! Always excite via an additive **soft current source (`Ez[src] += pulse(t)`)** or a unidirectional **Total-Field / Scattered-Field (TF/SF)** Huygens boundary.
    3. **Coarse-mesh Numerical Dispersion makes numerical vacuum dispersive and anisotropic**: In continuous free space, all frequencies travel at $c$ in every direction. On a discrete Yee grid coarser than $\sim 10$ cells per wavelength ($\Delta > \lambda / 10$), shorter wavelengths lag behind longer wavelengths and diagonal $45^\circ$ waves outrun axis-aligned waves! Always resolve the shortest guided wavelength inside your highest-permittivity dielectric by at least **$\lambda_{\min} / \Delta \ge 15\text{–}20$ cells**.

Run this self-contained 70-line pure `NumPy` script containing **two complete electromagnetic field solvers**: **Engine 1 is a 1D Yee-grid FDTD full-wave solver** with exact absorbing boundaries that fires a wideband pulse through an $\varepsilon_r = 4$ dielectric radome slab and extracts its exact zero-reflection half-wave resonance at `2.50 GHz` via FFT; **Engine 2 is a thin-wire Method of Moments (MoM) integral-equation solver ($Z q = V$)** computing free-space self-capacitance and reproducing classic singular charge crowding at wire tips:

```python
import numpy as np

# === Engine 1: 30-Line 1D Yee Leapfrog FDTD Full-Wave Solver (Dielectric Radome Slab S11 Spectrum) ===
c0, eps0, mu0 = 299_792_458.0, 8.854187817e-12, 4e-7 * np.pi
Nx = 400
dx = 1.0e-3               # 1.0 mm grid resolution
dt = dx / c0              # 1D Courant magic time-step Sc = c0 * dt / dx = 1.0
Ez = np.zeros(Nx)
Hy = np.zeros(Nx - 1)

# Insert a d = 30 mm dielectric radome slab with er = 4.0 (refractive index n = 2.0) across cells [200:230]
# Analytic theory predicts total reflection cancellation (|S11| = 0) at half-wave resonance f = c0/(2*n*d) = 2.498 GHz!
er = np.ones(Nx)
er[200:230] = 4.0
ceze_h = dt / (eps0 * er * dx)
chyh_e = dt / (mu0 * dx)

inc_trace, refl_trace = [], []
ez_left_old, ez_right_old = 0.0, 0.0

for n in range(1400):
    # 1. Half-step staggered magnetic update Hy[i + 1/2]
    Hy += chyh_e * (Ez[1:] - Ez[:-1])
    left_buf, right_buf = Ez[1], Ez[-2]
    # 2. Electric update Ez[i] + exact 1D Mur absorbing outer boundaries
    Ez[1:-1] += ceze_h[1:-1] * (Hy[1:] - Hy[:-1])
    Ez[0], Ez[-1] = ez_left_old, ez_right_old
    ez_left_old, ez_right_old = left_buf, right_buf

    # Additive soft Ricker/Gaussian-derivative wideband pulse at cell 80
    tau = (n - 60.0) / 18.0
    Ez[80] += -tau * np.exp(-0.5 * tau**2)
    # Probe at cell 140 separates pure incident wave (n < 250) from slab-reflected wave (n >= 250)
    inc_trace.append(Ez[140] if n < 250 else 0.0)
    refl_trace.append(Ez[140] if n >= 250 else 0.0)

freqs = np.fft.rfftfreq(len(inc_trace), dt)
S11_mag = np.abs(np.fft.rfft(refl_trace)) / (np.abs(np.fft.rfft(inc_trace)) + 1e-15)
i_qtr  = np.argmin(np.abs(freqs - 1.25e9))  # Quarter-wave peak reflection (analytic |Gamma| = (4-1)/(4+1) = 0.600)
i_half = np.argmin(np.abs(freqs - 2.50e9))  # Half-wave transparent window (analytic |Gamma| = 0.000)
print(f"[1D FDTD Radome] 1.25 GHz (lambda/4 peak) |S11| = {S11_mag[i_qtr]:.3f} (exact 0.600) | "
      f"2.50 GHz (lambda/2 radome window) |S11| = {S11_mag[i_half]:.4f} (exact 0.0000)")

# === Engine 2: 25-Line Thin-Wire Method of Moments (MoM) Integral-Equation Solver (Z * q = V) ===
# Solve charge distribution and capacitance of a 1.0 m metallic rod (radius a = 1.0 mm) held at V = 1.0 V
L_rod, a_rad, M = 1.0, 1.0e-3, 50
dl = L_rod / M
z_mid = (np.arange(M) + 0.5) * dl
Z_mom = np.zeros((M, M))

for m in range(M):
    for k in range(M):
        if m == k:
            # Analytic self-term integral of cylindrical Green's kernel across segment dl
            num = 0.5 * dl + np.sqrt((0.5 * dl)**2 + a_rad**2)
            den = -0.5 * dl + np.sqrt((0.5 * dl)**2 + a_rad**2)
            Z_mom[m, k] = np.log(num / den) / (4.0 * np.pi * eps0)
        else:
            r_mk = np.hypot(z_mid[m] - z_mid[k], a_rad)
            Z_mom[m, k] = dl / (4.0 * np.pi * eps0 * r_mk)

q_line = np.linalg.solve(Z_mom, np.ones(M))  # Pulse-basis point-matching line charge density (C/m)
C_self_pf = np.sum(q_line * dl) * 1e12
print(f"[MoM Integral Eq] 1 m Wire Free-Space Capacitance = {C_self_pf:.2f} pF | "
      f"End-tip vs. center charge crowding ratio = {q_line[0] / q_line[M // 2]:.2f}x")
```

## Three-Stage Self-Study Roadmap

1. **Weeks 1–3 (1D FDTD, Lossy Media & Total-Field/Scattered-Field Boundaries)**: Work through Chapters 1–5 of John Schneider's free *Understanding the FDTD Method*. Build a modular 1D Python solver supporting conductive losses $\sigma$, unidirectional TF/SF plane-wave injection, and FFT reflection/transmission extraction cross-checked to four decimal places against [Pozar's](pozar-microwave-skrf.md) cascaded $[ABCD]$ matrices.
2. **Weeks 4–6 (Vectorized 2D $\text{TM}_z / \text{TE}_z$ FDTD, Dispersion & Perfectly Matched Layers)**: Study Schneider Chapters 8–11. Use slice-vectorized `NumPy` arrays (running $> 1{,}000$ steps/second on a $400 \times 400$ 2D grid without slow Python `for` loops!) to animate cylindrical radar scattering, dielectric lens focusing, and waveguide bends, adding a **split-field or Convolutional Perfectly Matched Layer (CPML)** achieving $< -60\text{ dB}$ boundary reflection across grazing angles.
3. **Weeks 7–9 (Full-Wave Pocklington Thin-Wire Dipole MoM & Open-Engine Code Reading)**: Upgrade the electrostatic MoM matrix above by replacing the static kernel $\frac{1}{4\pi\varepsilon_0 R}$ with the retarded Helmholtz Green's function $\frac{e^{-jk_0 R}}{4\pi R}$ in Pocklington's integral equation ($Z I = V$ driven by a delta-gap center voltage `V[M//2] = 1.0`)—recovering a half-wave dipole's classic $Z_{\text{in}} \approx 73 + j42.5\ \Omega$ input impedance and sinusoidal standing-wave current in 60 lines of Python! Afterward, inspect the C++/Python internals of **`openEMS`** or MIT's **[`Meep`](https://meep.readthedocs.io/)**.

## Curated Free Textbooks & Open-Source CEM Engines

- **Primary Free Open Textbook (Prof. John B. Schneider, WSU)**: [Understanding the FDTD Method — Complete Free PDF & HTML Book (`eecs.wsu.edu/~schneidj/ufdtd/`)](https://eecs.wsu.edu/~schneidj/ufdtd/)
- **Comprehensive CEM Graduate Textbooks**:
    - David B. Davidson, *Computational Electromagnetics for RF and Microwave Engineering* (2nd Edition, Cambridge University Press)—covers FDTD, MoM, and edge-element FEM under one roof with crystal-clear engineering examples.
    - Roger F. Harrington, *Field Computation by Moment Methods* (IEEE Press)—the concise classic that launched boundary-integral MoM in electromagnetics.
    - Allen Taflove & Susan C. Hagness, *Computational Electrodynamics: The Finite-Difference Time-Domain Method* (3rd Edition, Artech House).
- **Production Open-Source Full-Wave Solvers to Study**:
    - MIT Open-Source Photonics & Wave FDTD Engine: [NanoComp/meep (`meep.readthedocs.io`)](https://meep.readthedocs.io/)
    - 3D RF & Antenna FDTD Solver: [thliebig/openEMS](https://github.com/thliebig/openEMS)
    - AWS Open-Source Parallel 3D Finite-Element (FEM) EM Solver: [awslabs/palace](https://github.com/awslabs/palace)
