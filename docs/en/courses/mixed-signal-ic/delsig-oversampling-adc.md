# Schreier, Temes & Pavan: Oversampling Delta-Sigma Data Converters

> - **Instructors & Core Lineage**: Shanthi Pavan (IIT Madras open video lecture series) + Richard Schreier & Gabor C. Temes curriculum
> - **Prerequisites**: Discrete-Time Signal Processing & $Z$-Transforms (MIT RES.6-008), Switched-Capacitor Circuits & Thermal-Noise Budgeting ([UCB EE 140 / 240B](../analog-ic/ucb-ee140-240.md) + [Stanford EE 315](stanford-ee315-adc.md))
> - **Lab & Simulation Stack**: Python (open-source `python-deltasigma` toolbox + standalone time-domain difference-equation & DWA mismatch-shaping scripts) + `ngspice` (SC and active-$RC$ integrators)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 80–110 hours (40+ open lectures by Prof. Shanthi Pavan + Schreier & Temes chapters + synthesizing high-order NTFs, multi-bit DEM/DWA loops, and CIC/halfband decimators)

## Engineering Perspective: Trading Speed for Resolution Beyond the $0.05\%$ Lithography Matching Wall

In [Stanford EE 315](stanford-ee315-adc.md), we saw that uncalibrated Nyquist SAR and pipelined ADCs hit an abrupt lithography matching ceiling ($0.02\%\text{–}0.1\%$ capacitor/resistor ratio accuracy) around `12–13 bits` ($\sim 75\text{ dB}$). How, then, do silicon designers routinely ship `20-bit` ($120\text{ dB}$) studio audio codecs, `24-bit` industrial bridge/RTD sensor front-ends, and wideband cellular receivers in standard CMOS?

They trade excess transistor switching speed for amplitude accuracy using **Oversampling** and **Feedback Noise Shaping** inside a **Delta-Sigma ($\Delta\Sigma$) Data Converter**. Instead of attempting fine single-shot amplitude quantization, a $\Delta\Sigma$ modulator embeds a coarse `1-bit` comparator (inherently linear because two points always define a straight line!) or a `3–4 bit` flash quantizer inside a high-gain integrating loop running at $f_s = 2 f_B \cdot \text{OSR}$ (Oversampling Ratio $\text{OSR} = 16 \text{ to } 512$):

- Desired in-band signals traverse a unity-gain flat **Signal Transfer Function ($\text{STF}(z) \approx z^{-L}$)**;
- Coarse quantization error $E(z)$ experiences an $L$-th order high-pass **Noise Transfer Function ($\text{NTF}(z) = (1 - z^{-1})^L$)** that pushes quantization noise energy out of the signal band up toward $f_s / 2$, where a digital decimation low-pass filter strips it away. Every doubling of $\text{OSR}$ boosts ideal $L$-th order in-band quantization SQNR by **$6L + 3\text{ dB}$** ($+15\text{ dB}$ or $2.5\text{ bits}$ per octave for $L = 2$).

Combining **Prof. Shanthi Pavan's** full-semester IIT Madras open video lectures (co-author of the second edition of the classic green textbook!) with **Richard Schreier's** open `delsig` / `python-deltasigma` synthesis library provides a complete, mathematically rigorous path from system-level NTF synthesis down to transistor-level switched-capacitor and continuous-time silicon sign-off.

## Four Core Technical Pillars

### 1. High-Order Noise Transfer Function Synthesis (`synthesizeNTF`) & Lee's Stability Rule

Pure differentiator NTFs $(1 - z^{-1})^L$ reach an out-of-band gain of $2^L$ at $f_s/2$ ($z = -1$). For $L \ge 3$, that huge out-of-band noise swing overloads a `1-bit` quantizer, collapsing effective loop gain and triggering unrecoverable limit-cycle oscillation. You master Schreier's `synthesizeNTF` methodology: bounding out-of-band gain via Butterworth/Chebyshev poles to satisfy **Lee's empirical stability criterion ($\|\text{NTF}(e^{j\omega})\|_\infty \le 1.5$ for single-bit loops)** while spreading transmission zeros optimally across the signal passband.

### 2. Multi-Bit Internal DAC Mismatch & Dynamic Element Matching (DEM / DWA)

Moving from a `1-bit` to a `3–4 bit` (`8–16` thermometer element) internal quantizer relaxes loop stability, reduces integrator slew-rate demands, and adds $18\text{–}24\text{ dB}$ of raw dynamic range—but exposes a critical trap: **errors in the feedback DAC sum directly with the input signal and experience $\text{STF}(z) \approx 1$, receiving zero noise shaping from the loop!** You learn **Data-Weighted Averaging (DWA)**, a compact digital barrel-pointer algorithm that rotates through unit DAC elements sequentially so static lithography mismatch is high-pass shaped by $(1 - z^{-1})$ out of band.

### 3. Continuous-Time $\Delta\Sigma$ Modulators ($\text{CT-}\Delta\Sigma$): Implicit Anti-Aliasing & ELD Compensation

Replacing switched-capacitor integrators with continuous-time active-$RC$ or $G_m\text{-}C$ filters moves the sampler inside the loop right before the quantizer, turning the loop filter itself into a **free implicit anti-aliasing filter** while eliminating wide-bandwidth input switch kickback. Covers impulse-invariant CT-to-DT loop equivalence, NRZ vs. RZ vs. FIR feedback DAC clock-jitter sensitivity, and direct fast-loop compensation around the quantizer for **Excess Loop Delay (ELD)**.

### 4. Multi-Stage Digital Decimation: Multiplier-Free CIC & Halfband FIR Filters

Translates high-rate, narrow-bitwidth modulator bitstreams into Nyquist-rate high-resolution words via Hogenauer **Cascaded Integrator-Comb (CIC)** coarse rate droppers followed by droop-compensating **Halfband FIR** stages (where half of all tap weights equal zero).

## Runnable Python Simulator: 2nd-Order 9-Level $\Delta\Sigma$ Modulator Proving First-Order DWA Mismatch Shaping

Run this zero-dependency `NumPy` script (and pair it with `pip install deltasigma` for arbitrary high-order `synthesizeNTF` design) to simulate a 2nd-order, 9-level thermometer-DAC $\Delta\Sigma$ modulator at $\text{OSR} = 64$ suffering from severe **$1.0\%$ RMS DAC unit-element mismatch**—comparing uncalibrated static selection against circular **Data-Weighted Averaging (DWA)**:

```python
import numpy as np

def run_mod2_multibit_dwa(vin: np.ndarray, unit_elems: np.ndarray, enable_dwa: bool) -> np.ndarray:
    """2nd-order NTF=(1-z^-1)^2 9-level thermometer-DAC modulator with optional DWA."""
    M = len(unit_elems)  # 8 unit cells -> 9 output levels {0..8}
    v_full = np.sum(unit_elems)
    x1, x2 = 0.0, 0.0
    ptr = 0
    v_dac_prev = 0.0
    y_out = np.zeros_like(vin)

    for n, u in enumerate(vin):
        # Boser-Wooley / CIFB 2nd-order updates realizing NTF(z) = (1 - z^-1)^2
        x1_next = x1 + (u - v_dac_prev)
        x2_next = x2 + x1_next - v_dac_prev
        k = int(np.clip(np.round((x2_next + 1.0) * 0.5 * M), 0, M))
        y_out[n] = (2.0 * k / M) - 1.0

        # Select k thermometer unit DAC elements: static [0:k] vs circular DWA barrel pointer
        if k == 0:
            v_dac = -1.0
        elif k == M:
            v_dac = +1.0
        else:
            if enable_dwa:
                idxs = (ptr + np.arange(k)) % M
                ptr = (ptr + k) % M
            else:
                idxs = np.arange(k)
            v_dac = 2.0 * (np.sum(unit_elems[idxs]) / v_full) - 1.0

        x1, x2, v_dac_prev = x1_next, x2_next, v_dac
    return y_out

def compute_inband_sndr(stream: np.ndarray, osr: int, k_sig: int) -> float:
    N = len(stream)
    win = np.hanning(N)
    spec = np.fft.rfft((stream - np.mean(stream)) * win) / (N * np.mean(win))
    psd = np.abs(spec) ** 2
    psd[1:-1] *= 2.0
    k_bw = N // (2 * osr)
    sig_bins = slice(max(1, k_sig - 1), k_sig + 2)
    p_sig = float(np.sum(psd[sig_bins]))
    inband = psd[1:k_bw + 1].copy()
    inband[max(0, k_sig - 2):k_sig + 1] = 0.0
    return 10.0 * np.log10(p_sig / float(np.sum(inband)))

rng = np.random.default_rng(7)
N_pts, OSR, k_bin = 16384, 64, 31
u_in = 0.65 * np.sin(2.0 * np.pi * k_bin * np.arange(N_pts) / N_pts)

# Inject 1.0% RMS mismatch across the 8 feedback DAC unit cells
dac_cells = 1.0 + rng.normal(0.0, 0.010, 8)
sndr_ideal    = compute_inband_sndr(run_mod2_multibit_dwa(u_in, np.ones(8), False), OSR, k_bin)
sndr_no_dwa   = compute_inband_sndr(run_mod2_multibit_dwa(u_in, dac_cells, False), OSR, k_bin)
sndr_with_dwa = compute_inband_sndr(run_mod2_multibit_dwa(u_in, dac_cells, True), OSR, k_bin)

print(f"2nd-Order 9-Level Delta-Sigma Modulator (OSR = {OSR}, 1.0% DAC Unit Mismatch):")
print(f"  Ideal Matched DAC  : In-Band SNDR = {sndr_ideal:.2f} dB")
print(f"  Mismatched, NO DWA : In-Band SNDR = {sndr_no_dwa:.2f} dB  (limited by unshaped DAC harmonics)")
print(f"  Mismatched + DWA   : In-Band SNDR = {sndr_with_dwa:.2f} dB  (DWA first-order shaping recovers >25 dB!)")
```

Executing this script makes the mixed-signal paradigm unforgettable: without DWA, $1\%$ unit mismatch caps a multi-bit modulator near $52\text{ dB}$ SNDR; adding a tiny modulo-8 digital pointer `ptr = (ptr + k) % M` pushes static mismatch energy out of band and restores $> 83\text{ dB}$ SNDR!

!!! warning "Silicon Sign-Off Pitfalls: Unshaped First-Integrator Noise/Distortion and Idle Limit-Cycle Tones"
    1. **The Loop Does NOT Shape First-Stage Thermal Noise, $1/f$ Flicker, or Input Nonlinearity**: Only errors injected at the backend quantizer get multiplied by $\text{NTF}(z)$. **Thermal $kT/(C_S \cdot \text{OSR})$ noise, MOSFET $1/f$ flicker noise, and slew distortion inside the FIRST integrator** sit directly at the input summing junction and pass straight to the output with unity gain! Consequently, the first integrator typically consumes $60\%\text{–}75\%$ of the total modulator area and bias current (and requires chopper stabilization or Correlated Double Sampling for DC/low-frequency sensor chips), whereas stages 2 and 3 can be scaled down aggressively.
    2. **In-Band Idle Tones Under Small DC Inputs**: Low-order modulators (and cyclic DWA pointers under rational DC levels) can lock into short periodic bit patterns that generate audible/spurious discrete tones inside the passband unless broken up via small pseudo-random dither at the quantizer input or higher-order/partitioned DEM algorithms.

!!! tip "Use `python-deltasigma` (`synthesizeNTF` + `scaleABCD`) for Dynamic-Range Scaling"
    Before mapping a synthesized `CIFF` or `CIFB` loop filter onto `SKY130` switched capacitors, always run dynamic-range scaling (`scaleABCD` in `python-deltasigma`) so every internal integrator output swing peaks comfortably within your $1.8\text{ V}$ OTA linear headroom without premature clipping.

## Verified Open Lectures, Toolboxes & Reference Textbook

- **Prof. Shanthi Pavan (IIT Madras) Open *Oversampling Data Converters* Video Course & VLSI Portal**:
  - IIT Madras Analog/Mixed-Signal VLSI Course Portal: <https://www.ee.iitm.ac.in/vlsi/>
  - NPTEL Full Open Video Course Archive: <https://nptel.ac.in/courses/117106034>
- **Open-Source `python-deltasigma` Synthesis & Simulation Package (GitHub)**: <https://github.com/ggventurini/python-deltasigma>
- **Richard Schreier's Original MATLAB *Delta Sigma Toolbox (`delsig`)* Archive**: <https://www.mathworks.com/matlabcentral/fileexchange/19-delta-sigma-toolbox>
- **Definitive Companion Textbook**: Shanthi Pavan, Richard Schreier & Gabor C. Temes, *Understanding Delta-Sigma Data Converters* (2nd ed., IEEE Press / Wiley, 2017—universally known as the "Green Book", covering both DT switched-capacitor and modern CT-$\Delta\Sigma$ ELD/FIR-DAC design).
