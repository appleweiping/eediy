# Stanford EE 214B: Advanced Analog Integrated Circuits (`gm/Id` Methodology & Open SKY130 Flow)

> - **Institution & Instructor**: Stanford University / Boris Murmann
> - **Prerequisites**: Microelectronic Device Physics ([MIT 6.012](mit-6012.md)) and Transistor-Level Amplifiers, Feedback & Noise ([UCLA EC ENGR 115A/B](ucla-razavi-electronics.md) + [Caltech EE 114 / 115](caltech-hajimiri-analog.md))
> - **Lab & Simulation Stack**: `xschem` + `ngspice` + `SkyWater SKY130` open $130\text{ nm}$ PDK + Python (`NumPy` pre-computed `gm/Id` lookup tables; turnkey setup via `IIC-OSIC-TOOLS`)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 75–100 hours (mastering `gm/Id` sizing theory + sweeping SKY130 BSIM4 lookup tables + sizing and verifying a low-noise wideband OTA across PVT corners)

## Engineering Perspective: Ending the Split Between Broken Square-Law Hand Math and Blind SPICE Tweaking

Every junior IC engineer encounters the same reality check when transitioning from classroom problem sets to an industrial PDK: hand dimensions calculated with the textbook square-law equation $g_m = \sqrt{2\mu_n C_{\text{ox}}(W/L)I_D}$ and $V_{ov} = 2I_D / g_m$ miss BSIM4 SPICE simulation by **$200\%$ to $400\%$**.

As [MIT 6.012](mit-6012.md) showed physically, $1.8\text{ V}$ down to $0.8\text{ V}$ CMOS supplies leave too little headroom for deep strong-inversion biasing on every transistor. Signal-path differential pairs routinely operate in **moderate inversion ($V_{GS} \approx V_{th}$)** or **weak inversion** to maximize transconductance per microamp, while short-channel current sources experience **velocity saturation**, vertical-field mobility degradation, and DIBL. When hand equations fail, undisciplined designers fall back on "SPICE monkey" trial-and-error—dragging $W$ and $L$ sliders randomly without understanding the Pareto frontier.

**Boris Murmann's Stanford EE 214B** bridges analytical circuit theory and real sub-micron silicon through **systematic $g_m / I_D$ lookup-table sizing**. You preserve 100% rigorous circuit-level analytical equations (ZVTC bandwidth budgets, $kT/C$ noise limits, and phase-margin ratios) while querying pre-characterized SPICE BSIM4 device tables in Python to translate circuit specs into physical `(W, L)` dimensions that match first-pass SPICE simulations within **$< 5\%$**.

## Core Methodology: Four Width-Invariant Normalized Figures of Merit

Once channel length $L$ and drain-source bias $V_{DS}$ are chosen, a MOSFET's inversion level is uniquely parameterized by its **transconductance efficiency $g_m / I_D$** (ranging from $\sim 5\text{ V}^{-1}$ in strong inversion up to $\sim 26\text{–}28\text{ V}^{-1}$ in weak inversion). Four normalized charts—independent of total gate width $W$ to first order—govern every sizing decision:

1. **Transconductance Efficiency ($g_m / I_D$)**: Small-signal transconductance bought per unit bias current (the power-efficiency axis).
2. **Intrinsic Transit Frequency ($f_T = \frac{g_m}{2\pi C_{gg}}$)**: Pushing into high $g_m/I_D$ saves bias current for a fixed $g_m$ target, but expands required gate width and self-loading capacitance, dropping $f_T$ steeply. Plotting $(g_m/I_D) \cdot f_T$ exposes the **moderate-inversion sweet spot ($g_m/I_D \approx 12\text{–}18\text{ V}^{-1}$)** balancing speed and power.
3. **Intrinsic Stage Gain ($g_m r_o = g_m / g_{ds}$)**: Read directly across candidate channel lengths $L$ to meet open-loop DC gain specifications deterministically.
4. **Normalized Current Density ($J_D = I_D / W$)**: Once circuit noise and Gain-Bandwidth Product ($\text{GBW} = \frac{g_m}{2\pi C_{\text{tot}}}$) fix required $g_m$, choosing $g_m / I_D$ sets branch current $I_D = \frac{g_m}{g_m/I_D}$, and interpolating $J_D$ yields physical gate width in a single step: **$W = I_D / J_D$**.

## Runnable Python Sizing Script: Self-Consistent `SKY130`-Calibrated Low-Noise OTA Synthesis

Run this standalone Python script—using a lookup slice calibrated to `SkyWater SKY130` $1.8\text{ V}$ NMOS devices ($L = 0.50\ \mu\text{m}, V_{DS} = 0.60\text{ V}$)—to size an OTA differential pair for $C_{L,\text{ext}} = 2.0\text{ pF}$ and $\text{GBW} = 100\text{ MHz}$ while automatically converging output drain self-loading ($C_{dd}$) and auditing integrated thermal noise:

```python
import numpy as np

# Calibrated 1D lookup slice for SKY130 nfet_01v8 (L = 0.50 um, V_DS = 0.60 V, T = 300 K)
gm_id_lut = np.array([6.0,  9.0,  12.0, 15.0, 18.0, 21.0, 24.0])          # V^-1
jd_lut    = np.array([48.0, 19.5, 8.60, 3.85, 1.62, 0.62, 0.21])          # uA/um (I_D / W)
ft_lut    = np.array([15.2, 11.4, 7.80, 4.95, 2.90, 1.55, 0.72]) * 1e9    # Hz
gmro_lut  = np.array([38.0, 46.0, 53.0, 58.0, 62.0, 65.0, 67.0])          # V/V
cdd_w_lut = np.array([1.45, 1.42, 1.40, 1.38, 1.37, 1.36, 1.35]) * 1e-15  # F/um (extrinsic C_dd/W)

# Target OTA Specifications
C_L_ext = 2.0e-12          # External capacitive load: 2.0 pF
GBW_target = 100.0e6       # Target unity-gain bandwidth: 100 MHz
gm_id_choice = 15.0        # Moderate-inversion operating point: 15 V^-1
mirror_gm_ratio = 0.40     # Active-load mirror biased at gm/Id = 6 V^-1 -> (6/15) = 0.40

# Query normalized metrics at chosen gm/Id
J_D = np.interp(gm_id_choice, gm_id_lut, jd_lut) * 1e-6       # A/um
f_T = np.interp(gm_id_choice, gm_id_lut, ft_lut)              # Hz
A_intr = np.interp(gm_id_choice, gm_id_lut, gmro_lut)         # V/V
cdd_per_um = np.interp(gm_id_choice, gm_id_lut, cdd_w_lut)    # F/um

# Fixed-point loop accounting for transistor output drain self-loading (~2 * C_dd)
C_tot = C_L_ext
for _ in range(8):
    gm_req = 2.0 * np.pi * GBW_target * C_tot
    I_D_branch = gm_req / gm_id_choice
    W_um = I_D_branch / J_D
    C_tot = C_L_ext + 2.0 * cdd_per_um * W_um

# Integrated output thermal noise variance: (2 * kT * gamma / C_tot) * (1 + gm_load/gm_in)
k_B, T, gamma_n = 1.380649e-23, 300.0, 0.85
vn_out_rms = np.sqrt((k_B * T / C_tot) * 2.0 * gamma_n * (1.0 + mirror_gm_ratio))
W_finger = 5.0
N_fingers = int(np.ceil(W_um / W_finger))

print(f"Operating point        : L = 0.50 um, gm/Id = {gm_id_choice:.1f} V^-1 (f_T = {f_T/1e9:.2f} GHz, gm*ro = {A_intr:.1f})")
print(f"Required input-pair gm : {gm_req*1e3:.3f} mS  (C_tot incl. drain self-loading = {C_tot*1e12:.3f} pF)")
print(f"Branch current I_D     : {I_D_branch*1e6:.1f} uA (Tail current = {2*I_D_branch*1e6:.1f} uA)")
print(f"Physical gate width W  : {W_um:.1f} um -> Instantiate as {N_fingers} fingers x {W_finger:.1f} um")
print(f"Integrated thermal RMS : {vn_out_rms*1e6:.1f} uV_rms")
```

Practicing this workflow no longer requires USD 50,000 commercial EDA seats or NDA-locked foundry kits. Using **IIC-OSIC-TOOLS** (`xschem` + `ngspice` + open-source `SkyWater SKY130`), you can sweep full 4D BSIM4 tables across `(L, V_GS, V_DS, V_SB)` on any laptop and take your sized OTA straight through TT/SS/FF corner verification.

!!! warning "Layout & Lookup-Table Pitfall: Scale Width via Unit-Finger Multiplicity, Never by Stretching Single-Finger Width"
    Width invariance of $J_D = I_D / W$ holds in BSIM4 **only when you preserve the exact unit-finger width $W_{\text{finger}}$ used during table characterization** (for example, $W_{\text{finger}} = 5\ \mu\text{m}$) and scale total width via finger count `nf` or parallel multiplier `M` ($W = M \cdot W_{\text{finger}}$). Stretching a single gate finger to $W = 100\ \mu\text{m}$ changes Shallow-Trench-Isolation (STI) mechanical stress, Well Proximity Effect (WPE), junction perimeter-to-area ratios, and distributed polysilicon gate resistance—breaking lookup-table accuracy and degrading high-frequency noise.

!!! tip "Golden Bias-Allocation Rule: High $g_m/I_D$ for Signal Transconductors, Low $g_m/I_D$ for Current Mirrors"
    Combine [Caltech EE 114 / 115](caltech-hajimiri-analog.md)'s noise referral with EE 214B: because an active-load mirror shares the same DC branch current $I_D$ as the input device, its excess thermal-noise factor $(g_{m,\text{load}}/g_{m,\text{in}})^2$ simplifies directly to **$\left[\frac{(g_m/I_D)_{\text{load}}}{(g_m/I_D)_{\text{in}}}\right]^2$**! Biasing input pairs at $g_m/I_D \in [15, 22]\text{ V}^{-1}$ while biasing current mirrors at $g_m/I_D \in [5, 8]\text{ V}^{-1}$ (subject to $V_{DS,\text{sat}} \approx \frac{2}{g_m/I_D}$ headroom) minimizes both mirror noise and $V_{th}$-mismatch current errors simultaneously.

## Verified Open Resources, Code & Reference Book

- **Official Companion Repository (`Book-on-gm-ID-design` by Boris Murmann — lookup-table sweep scripts & sizing examples)**: <https://github.com/bmurmann/Book-on-gm-ID-design>
- **Boris Murmann's GitHub Profile (open-PDK analog IC starter templates for `SKY130` & `GF180MCU`)**: <https://github.com/bmurmann>
- **Primary Reference Monograph**: Paul G. A. Jespers & Boris Murmann, *Systematic Design of Analog CMOS Circuits: Using Pre-Computed Lookup Tables* (Cambridge University Press, 2017)—a focused, practical 300-page guide to Pareto-optimal sizing from intrinsic gain stages to folded-cascode and two-stage OTAs.
- **Open-Source Analog Silicon Toolchain**:
  - **IIC-OSIC-TOOLS Turnkey Container & Build**: <https://github.com/iic-jku/IIC-OSIC-TOOLS>
  - **SkyWater SKY130 Open PDK Documentation**: <https://skywater-pdk.readthedocs.io/>
  - **Xschem Schematic Capture**: <https://xschem.sourceforge.io/stefan/index.html>
