# UBC ELEC 413 / edX Phot1x: Silicon Photonics Design, Fabrication and Data Analysis

> - **Institution & Instructors**: University of British Columbia (UBC) / Lukas Chrostowski & Michael Hochberg
> - **Prerequisites**: Electromagnetics & Guided Waves (MIT 8.02 / 6.013), complex transfer matrices, and scientific Python
> - **Lab & Simulation Stack**: Open-source `KLayout` + `SiEPIC-Tools` + `SiEPIC_EBeam_PDK` (photonic layout, DRC & circuit verification), MIT `Meep` (open-source FDTD wave solver), and Python
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 75–95 hours (Phot1x modules + textbook chapters + `KLayout SiEPIC` GDSII interferometer/microring layout & wafer spectrum analysis)

## Designing and Taping Out Optical Circuits on CMOS-Compatible SOI Wafers

As AI cluster interconnects scale past `800G`, `1.6T`, and `3.2T` per lane, copper trace skin-effect and dielectric losses hit hard thermodynamic walls—pushing **Silicon Photonics (SiPh)** and **Co-Packaged Optics (CPO)** to the center of high-speed transceivers, chip-scale FMCW LiDARs, and integrated quantum optics. Traditional guided-wave optics courses often stop at analytical slab-waveguide transcendental equations, leaving students unsure how an actual silicon photonic chip is laid out in GDSII, coupled to optical fibers, or debugged against wafer lithography variations.

Created at the University of British Columbia by **Lukas Chrostowski** and **Michael Hochberg**, **UBC ELEC 413 / edX Phot1x** (paired with their textbook *Silicon Photonics Design: From Devices to Systems*) pioneered an **open-PDK, tape-out-driven pedagogy**. You progress through the complete silicon photonics engineering loop: **waveguide and coupler physics $\rightarrow$ scattering-matrix circuit synthesis $\rightarrow$ GDSII mask layout and automated DRC inside free `KLayout + SiEPIC-Tools` $\rightarrow$ statistical data analysis of real measured wafer transmission spectra.**

## Core Technical Pillars

1. **`220 nm` Silicon-on-Insulator (SOI) Strip Waveguides and Waveguide Dispersion**
   High index contrast between crystalline silicon ($n_{\text{Si}} \approx 3.48$, transparent across the `1310 nm` / `1550 nm` telecom bands) and $\text{SiO}_2$ cladding ($n_{\text{SiO}_2} \approx 1.44$) confines single-mode TE light inside compact `500 nm × 220 nm` nanowires capable of `5 um`-radius bends. Crucially, strong geometric confinement creates massive waveguide dispersion, separating the phase **effective index $n_{\text{eff}}(\lambda) \approx 2.44$** from the envelope **group index $n_g = n_{\text{eff}} - \lambda \frac{dn_{\text{eff}}}{d\lambda} \approx 4.19$**.
2. **Power Splitters & Fiber Interfaces: Y-Branches, Directional Couplers, MMIs, and Grating Couplers**
   Derive evanescent even/odd supermode beating across parallel waveguides ($\kappa^2 = \sin^2\!\left(\frac{\pi \Delta n_{\text{eff}}}{\lambda} L_c\right)$), fabrication-tolerant Multimode Interference (MMI) splitters, and sub-wavelength surface Grating Couplers that diffract `10 um`-diameter single-mode fiber beams vertically into `220 nm` planar waveguides.
3. **Interferometric Filters: Mach-Zehnder Interferometers (MZIs) and Microring Resonators (MRRs)**
   Use $2 \times 2$ complex scattering matrices to model imbalanced MZIs ($\Delta L$ delay arms) and all-pass / add-drop microring resonators—connecting round-trip loss $a$, self-coupling $t$, Free Spectral Range $\text{FSR} = \frac{\lambda^2}{n_g L_{\text{rt}}}$, Finesse, loaded quality factor $Q$, and the **critical coupling condition ($t = a$)** where on-resonance transmission drops to zero.
4. **Active Carrier-Depletion Modulators, Ge-on-Si Photodetectors, and Wafer Variability**
   Because unstrained crystalline silicon is centrosymmetric (zero linear Pockels effect), high-speed modulation harnesses the **free-carrier plasma dispersion effect** inside reverse-biased lateral PN rib waveguides (Mach-Zehnder and microring modulators), paired with TiN / doped-Si thermo-optic phase tuners ($\text{dn/dT} \approx 1.86 \times 10^{-4}\text{ K}^{-1}$) and epitaxial Germanium-on-Silicon high-speed PIN/avalanche photodiodes.

## Four Classic Silicon Photonics Design & Layout Pitfalls

!!! warning "Watch Out for the $n_{\text{eff}}$-vs-$n_g$ FSR Error and Sub-Nanometer Phase Randomization"
    1. **Plugging $n_{\text{eff}}$ instead of group index $n_g$ into FSR formulas**: This is the single most common first-tape-out blunder in silicon photonics! In a `500 nm × 220 nm` SOI strip waveguide near `1550 nm`, $n_{\text{eff}} \approx 2.44$ whereas $n_g \approx 4.19$. Computing $\text{FSR} = \frac{\lambda^2}{n_g \Delta L}$ with $n_{\text{eff}}$ causes your fabricated channel spacing to miss specifications by **over 70%**!
    2. **Assuming uncalibrated silicon waveguides preserve absolute optical phase**: Just **`1 nm` of waveguide width or SOI thickness variation** shifts $n_{\text{eff}}$ by $\sim 10^{-3}$—scrambling optical phase across $2\pi$ after barely `1.5 mm` of propagation! Practical microrings and resonant switches always require closed-loop **thermo-optic heaters** to lock resonance wavelengths.
    3. **Manual polygon vertex dragging breaking waveguide port snapping in GDSII**: Inside `KLayout`, always route using `SiEPIC-Tools` automated Waveguide paths and run `SiEPIC` connectivity/DRC verification; a `1 nm` off-grid gap or angular mismatch triggers spurious reflections and foundry DRC rejections.

!!! tip "100% Free Open-Source Photonics EDA Workflow (`KLayout SiEPIC` + MIT `Meep`)"
    You do not need expensive proprietary optical suites to complete this curriculum. **`KLayout` + `SiEPIC-Tools` + `SiEPIC_EBeam_PDK`** provides free schematic-driven photonic layout, automated DRC, and compact-model frequency-domain circuit verification out of the box, while **MIT `Meep`** (`conda install -c conda-forge pymeep`) runs full-wave 2D/3D Maxwell FDTD simulations of bends, couplers, and gratings in Python.

## Hands-On Python Lab: Dispersion-Aware SOI Microring Critical Coupling & Thermo-Optic Tuning

Run this standalone Python script—parameterized directly with `SiEPIC_EBeam_PDK`'s `500 nm × 220 nm` TE strip-waveguide dispersion constants—to simulate an $R = 10\,\mu\text{m}$ all-pass SOI microring resonator across under-coupled, **critically coupled ($> 40\text{ dB}$ extinction)**, and over-coupled bus gaps, verifying group-index FSR and $+15\text{ K}$ thermo-optic resonance tuning:

```python
import numpy as np

# SiEPIC 220nm x 500nm TE SOI strip waveguide dispersion parameters around lambda0 = 1550 nm
lam0 = 1.55e-6
neff0, ng0 = 2.445, 4.190
dn_dlam = -(ng0 - neff0) / lam0           # First-order dispersion slope dn_eff / d(lambda)
dn_dT = 1.86e-4                           # Silicon thermo-optic coefficient (K^-1)

R = 10.0e-6                               # Microring radius = 10 um (circumference ~62.83 um)
L_rt = 2.0 * np.pi * R
alpha_dB_cm = 2.5                         # Propagation loss = 2.5 dB/cm
a_rt = 10.0 ** (-(alpha_dB_cm * (L_rt * 100.0)) / 20.0)  # Round-trip field transmission (~0.9982)

lams = np.linspace(1.540e-6, 1.560e-6, 80001)

def ring_through_db(t_self, dT=0.0):
    neff = neff0 + dn_dlam * (lams - lam0) + dn_dT * dT
    phi = (2.0 * np.pi / lams) * neff * L_rt
    H = (t_self - a_rt * np.exp(1j * phi)) / (1.0 - t_self * a_rt * np.exp(1j * phi))
    return 20.0 * np.log10(np.abs(H) + 1e-12)

for regime, t_val in [("Under-coupled (t > a)", 0.9995), ("Critically coupled (t = a)", a_rt), ("Over-coupled (t < a)", 0.9850)]:
    T_db = ring_through_db(t_val)
    print(f"{regime:26s} | Peak resonance extinction: {-np.min(T_db):6.2f} dB")

T_crit = ring_through_db(a_rt, dT=0.0)
T_warm = ring_through_db(a_rt, dT=15.0)
dips = lams[np.where((T_crit[1:-1] < T_crit[:-2]) & (T_crit[1:-1] < T_crit[2:]) & (T_crit[1:-1] < -20.0))[0] + 1]
dips_warm = lams[np.where((T_warm[1:-1] < T_warm[:-2]) & (T_warm[1:-1] < T_warm[2:]) & (T_warm[1:-1] < -20.0))[0] + 1]
fsr_sim_nm = (dips[1] - dips[0]) * 1e9
fsr_ng_nm = (lam0**2 / (ng0 * L_rt)) * 1e9
shift_nm = (dips_warm[np.argmin(np.abs(dips_warm - (dips[0] + 1e-9)))] - dips[0]) * 1e9
print(f"Simulated FSR = {fsr_sim_nm:.3f} nm | Group-index FSR = {fsr_ng_nm:.3f} nm (naive neff formula gives {(lam0**2/(neff0*L_rt))*1e9:.2f} nm!)")
print(f"Thermo-optic resonance red-shift for +15 K heater delta = {shift_nm:+.3f} nm")
```

## Verified Open Resources & Open Photonics PDK Repos

- **UBCx Silicon Photonics Curriculum Portal on edX (`Phot1x`)**: <https://www.edx.org/school/ubcx>
- **`SiEPIC-Tools` Open-Source Photonic Layout, Verification & Circuit Simulation Plugin for `KLayout`**: <https://github.com/SiEPIC/SiEPIC-Tools>
- **`SiEPIC_EBeam_PDK` Open `220 nm` SOI Photonic Process Design Kit**: <https://github.com/SiEPIC/SiEPIC_EBeam_PDK>
- **MIT `Meep` Open-Source FDTD Electromagnetic & Photonic Wave Simulation Package**: <https://github.com/NanoComp/meep> (Documentation & waveguide tutorials: <https://meep.readthedocs.io/>)
- **Primary Textbook**: Lukas Chrostowski & Michael Hochberg, *Silicon Photonics Design: From Devices to Systems* (Cambridge University Press).
