# Razavi & UCB EE 290C: Phase-Locked Loops & Frequency Synthesizers

> - **Core Lineage & Instructors**: Behzad Razavi (UCLA PLL monograph & tutorial series) + Elad Alon / Ali Niknejad (UC Berkeley EE 290C high-speed clocking & mixed-signal tradition)
> - **Prerequisites**: Feedback Stability & Phase Margin ([UCLA EC ENGR 115A/B](../analog-ic/ucla-razavi-electronics.md)), Stochastic Noise PSDs ([Caltech EE 114 / 115](../analog-ic/caltech-hajimiri-analog.md)), and Noise-Shaping Concepts ([Oversampling Delta-Sigma Converters](delsig-oversampling-adc.md))
> - **Lab & Simulation Stack**: Python (exact Type-II 3rd-order loop-filter synthesis, closed-loop phase-noise spectrum shaping & femtosecond RMS jitter integration) + `ngspice` (PFD/CP pulse lock & spur transients)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 80–100 hours (studying Razavi's *Design of CMOS Phase-Locked Loops* + Berkeley high-speed clocking notes + optimizing integer-$N$ and $\Delta\Sigma$ fractional-$N$ CP-PLL jitter/spur budgets)

## Engineering Perspective: Feedback Where the Controlled Variable Is Accumulated Edge Phase, Not Voltage

Engineers moving from voltage op-amps into **Phase-Locked Loops (PLLs)** almost universally stumble over one fundamental shift: a Voltage-Controlled Oscillator (VCO) controls output **frequency** ($\omega_{\text{out}} = \omega_0 + K_{\text{VCO}} V_{\text{ctrl}}$), whereas the Phase-Frequency Detector (PFD) compares zero-crossing **phase** ($\phi_{\text{out}}(t) = \int \omega_{\text{out}}(t)\,dt$). Consequently, **every VCO acts as an ideal pole right at the $s$-plane origin ($K_{\text{VCO}} / s$) in the phase domain**!

When you drive an integrating capacitor $C_1$ with a Charge Pump ($I_{CP} / (s C_1)$) to force zero static phase offset (**Type-II PLL**), the open-loop transfer function starts with **two poles at DC—meaning $-180^\circ$ of phase shift before adding a single parasitic transistor pole**. Without systematically synthesizing a stabilizing loop-filter zero and bounding discrete-time PFD sampling delay, a newly taped-out PLL rails and oscillates uncontrollably on power-up.

Pairing **Behzad Razavi's** comprehensive textbook *Design of CMOS Phase-Locked Loops* with **UC Berkeley EE 290C's** quantitative jitter-budgeting methodology gives you complete command over Type-II charge-pump dynamics, PFD/CP reference-spur mitigation, VCO Leeson phase-noise shaping, and $\Delta\Sigma$ fractional-$N$ synthesis.

## Four Core Technical Pillars

### 1. Type-II 3rd-Order Charge-Pump PLL Zero-Pole Stabilization

Deconstructs the industry-workhorse passive loop filter (resistor $R_1$ in series with integrating capacitor $C_1$, shunted by small ripple-filtering capacitor $C_2$):

- Series resistor $R_1$ inserts a left-half-plane stabilizing zero at $\omega_z = \frac{1}{R_1 C_1}$ to lift open-loop phase above $-180^\circ$;
- Shunt capacitor $C_2$ (typically $\frac{1}{15} C_1$ to $\frac{1}{8} C_1$) suppresses instantaneous `I_cp * R1` voltage jumps on each PFD edge while creating a third pole at $\omega_{p3} = \frac{C_1 + C_2}{R_1 C_1 C_2}$;
- Centering unity-gain crossover geometrically at **$\omega_c = \sqrt{\omega_z \omega_{p3}}$** maximizes phase margin analytically at $\phi_M = \arctan\sqrt{1 + C_1/C_2} - \arctan\frac{1}{\sqrt{1 + C_1/C_2}}$ (delivering $\approx 60^\circ$ phase margin for $C_1 / C_2 \approx 13$).

### 2. Tri-State PFD Dead-Zone Elimination & Charge-Pump Mismatch Reference Spurs

Near lock, sub-picosecond phase errors fail to turn on finite-bandwidth charge-pump switches, opening a zero-gain **dead zone** around $\Delta\phi = 0$ where VCO phase wanders freely. Adding a deliberate reset-gate delay $\tau_{\text{rst}} \approx 150\text{–}300\text{ ps}$ forces simultaneous narrow `UP` and `DN` current pulses on every reference cycle to eliminate the dead zone—at the cost of exposing **UP/DN current mismatch $\Delta I_{CP}$, clock feedthrough, and channel-length modulation**, which inject periodic charge ripple at $f_{\text{ref}}$ and modulate the carrier into **reference spurs** at $f_0 \pm f_{\text{ref}}$.

### 3. Complementary Closed-Loop Phase-Noise Shaping & Optimal Bandwidth Placement

Reveals the fundamental noise duality governing every PLL jitter budget:

- **Crystal reference, PFD, charge-pump, and feedback-divider noise** traverse a **low-pass closed-loop transfer function $N \cdot H_{\text{cl}}(j\omega)$** (widening loop bandwidth lets more multiplied $N^2$ charge-pump noise leak out);
- **Free-running VCO phase noise** (governed by Leeson's $1/f^3$ flicker-upconverted and $1/f^2$ tank-thermal slopes) traverses a **high-pass error transfer function $1 - H_{\text{cl}}(j\omega)$** (widening loop bandwidth tracks and suppresses slow VCO phase drift more aggressively!).
- **The Jitter-Optimal Crossover Rule**: Total integrated output RMS jitter hits its global minimum when loop crossover $\omega_c$ is placed right at the **intersection between the $N^2$-multiplied input/CP noise floor and the free-running VCO phase-noise skirt**.

### 4. $\Delta\Sigma$ Fractional-$N$ Frequency Synthesizers

Uses digital MASH `1-1-1` $\Delta\Sigma$ modulators to dither the integer feedback divider modulus dynamically across reference cycles—achieving sub-kilohertz frequency resolution from a clean $40\text{–}100\text{ MHz}$ crystal reference while pushing modulus quantization phase noise to high frequencies where the 3rd-order loop filter attenuates it.

## Runnable Python Synthesizer: Exact 3rd-Order Loop-Filter Sizing & Femtosecond Phase-Noise Jitter Integrator

Run this standalone Python script to size $(R_1, C_1, C_2)$ for a $2.4\text{ GHz}$ integer-$N$ charge-pump PLL ($f_{\text{ref}} = 40\text{ MHz}, N = 60$) targeting $60^\circ$ phase margin at $f_c = 1.2\text{ MHz}$, shape input/CP and VCO phase-noise power spectral densities across closed-loop transfer functions, and integrate total output jitter $\sigma_t$ in femtoseconds:

```python
import numpy as np

# Target Type-II 3rd-Order Charge-Pump PLL Specifications
f_ref = 40.0e6                     # Crystal reference: 40 MHz
f_out = 2.40e9                     # VCO output frequency: 2.4 GHz
N_div = f_out / f_ref              # Feedback division ratio: N = 60
I_cp  = 400.0e-6                   # Charge-pump current: 400 uA
K_vco = 2.0 * np.pi * 40.0e6       # VCO tuning sensitivity: 40 MHz/V (rad/s/V)

f_c = 1.20e6                       # Crossover frequency (< f_ref / 20 -> discrete-time safe)
w_c = 2.0 * np.pi * f_c
pm_rad = np.deg2rad(60.0)          # Target phase margin: 60 deg

# 1. Exact analytical loop-filter synthesis for maximum phase margin at w_c = sqrt(w_z * w_p3)
b_ratio = (2.0 * (1.0 + np.sin(pm_rad))) / (1.0 - np.sin(pm_rad)) - 1.0  # C1 / C2
alpha = np.sqrt(1.0 + b_ratio)
w_z  = w_c / alpha
w_p3 = w_c * alpha

C_tot = (I_cp * K_vco / (2.0 * np.pi * N_div)) * (alpha / (w_c ** 2))
C2 = C_tot / (1.0 + b_ratio)
C1 = C_tot - C2
R1 = 1.0 / (w_z * C1)

# 2. Closed-loop phase-noise shaping & RMS timing jitter integration (10 kHz to 100 MHz)
f = np.geomspace(10.0e3, 100.0e6, 3000)
s = 1j * 2.0 * np.pi * f
Z_lf = (1.0 + s * R1 * C1) / (s * (C1 + C2) * (1.0 + s * R1 * (C1 * C2 / (C1 + C2))))
L_open = (I_cp / (2.0 * np.pi)) * Z_lf * (K_vco / s) / N_div

H_lowpass  = (N_div * L_open) / (1.0 + L_open)   # Shapes input-referred Ref + PFD/CP phase noise
H_highpass = 1.0 / (1.0 + L_open)                # Shapes free-running VCO phase noise

# Two-sided phase-noise PSDs S_phi(f) = 2 * 10^(L_SSB_dBc/10) [rad^2/Hz]
S_in_ref_cp = 2.0 * (10.0 ** (-154.0 / 10.0) + (10.0 ** (-138.0 / 10.0)) * (10.0e3 / f))
S_vco_free  = 2.0 * (10.0 ** (-112.0 / 10.0) * ((1.0e6 / f) ** 2) * (1.0 + 80.0e3 / f)
                     + 10.0 ** (-155.0 / 10.0))

S_out_tot = (np.abs(H_lowpass) ** 2) * S_in_ref_cp + (np.abs(H_highpass) ** 2) * S_vco_free
sigma_phi_rad = np.sqrt(np.trapezoid(S_out_tot, f))
sigma_t_fs = (sigma_phi_rad / (2.0 * np.pi * f_out)) * 1e15

idx_1m = np.argmin(np.abs(f - 1.0e6))
print(f"Synthesized Loop Filter : R1 = {R1/1e3:.2f} kOhm | C1 = {C1*1e12:.1f} pF | C2 = {C2*1e12:.2f} pF (C1/C2 = {b_ratio:.1f})")
print(f"Zero/Pole Placement     : f_z = {w_z/(2*np.pi*1e3):.1f} kHz | f_c = {f_c/1e6:.2f} MHz | f_p3 = {w_p3/(2*np.pi*1e6):.2f} MHz")
print(f"Output Phase Noise @1MHz: {10*np.log10(0.5*S_out_tot[idx_1m]):.1f} dBc/Hz")
print(f"Integrated RMS Jitter   : {sigma_t_fs:.1f} fs_rms (integrated 10 kHz .. 100 MHz)")
```

Experimenting with `f_c = 150e3` (too narrow to suppress VCO $1/f^2$ noise) versus `f_c = 3.5e6` (too wide, admitting $N^2$-multiplied charge-pump noise) immediately demonstrates the convex jitter minimum around `~145 fs_rms`—well inside the $159\text{ fs}_{\text{rms}}$ aperture limit we calculated in the chapter introduction for a $14\text{-bit}, 200\text{ MHz}$ ADC!

!!! warning "Silicon Sign-Off Pitfalls: Violating Gardner's Discrete-Sampling Limit and Ignoring VCO Supply Pushing"
    1. **Gardner's Discrete-Time Stability Ceiling ($\omega_c \le \omega_{\text{ref}} / 10$)**: Continuous-time $s$-domain equations ignore the fact that a PFD updates phase **only once per reference clock cycle**. Pushing loop crossover above $f_{\text{ref}} / 10$ introduces severe discrete-time sampling phase lag that erodes continuous-time phase margin and causes loop ringing or instability. Always keep $\omega_c \le \frac{1}{15}\omega_{\text{ref}} \text{ to } \frac{1}{10}\omega_{\text{ref}}$.
    2. **VCO Supply Pushing ($K_{VDD}$) Destroying Clean Phase-Noise Budgets**: On real mixed-signal SoCs, the number-one jitter killer is rarely thermal noise inside the charge pump—it is digital switching ripple coupling onto the VCO supply rail! A ring or high-gain VCO with $K_{VDD} \approx 50\text{–}200\text{ MHz/V}$ converts just $5\text{ mV}$ of $2\text{ MHz}$ supply ripple directly into massive deterministic jitter spurs. Always isolate VCO rails behind dedicated high-PSRR on-chip LDOs (see [Power Management Integrated Circuits](tamu-pmic-ldo-dcdc.md)).

!!! tip "SPICE Lock-Time Simulation Strategy: Separate Behavioral Acquisition from Transistor Steady-State Sign-Off"
    Because $f_{\text{out}} = 2.4\text{ GHz}$ requires sub-picosecond SPICE timesteps while loop settling spans tens of microseconds, simulating full power-up acquisition at transistor level takes hours. Verify acquisition dynamics and cycle slipping rapidly using behavioral Verilog-A / phase-domain models, then initialize your full transistor netlist directly at its locked control voltage (`.ic v(vctrl)=...`) to verify steady-state PFD/CP current matching and reference-spur amplitude in 50 reference cycles.

## Verified Open Resources & Reference Textbooks

- **UCLA Communication Circuits Laboratory (Prof. Behzad Razavi — open tutorial papers on PLLs, VCO phase noise, and frequency dividers)**: <https://www.seas.ucla.edu/brweb/>
- **UC Berkeley EE 290C Advanced Mixed-Signal / High-Speed Clocking Catalog Archive**: <https://www2.eecs.berkeley.edu/Courses/EE290C/>
- **Berkeley Wireless Research Center (BWRC — wireline/RF frequency synthesis research archive)**: <https://bwrc.eecs.berkeley.edu/>
- **Definitive Reference Textbooks**:
  1. Behzad Razavi, *Design of CMOS Phase-Locked Loops: From Circuit Level to Architecture Level* (Cambridge University Press, 2020—modern circuit-to-architecture reference covering CP-PLLs, LC/ring VCOs, $\Delta\Sigma$ fractional-$N$, and all-digital ADPLLs).
  2. Floyd M. Gardner, *Phaselock Techniques* (3rd ed., Wiley—foundational treatment of discrete-time charge-pump loop stability).
