# UCLA Razavi RF & PySDR: RF Microelectronics & Software-Defined Radio

> - **Institution & Instructors**: UCLA (Behzad Razavi) & University of Maryland (Marc Lichtman, author of `PySDR`)
> - **Prerequisites**: Analog Microelectronics (MOSFET small-signal & noise models), Signals & Systems, Transmission Lines & Smith Charts (MIT 6.013)
> - **Lab & Simulation Stack**: Python (`PySDR` stack, `NumPy`, `SciPy`), `LTspice` / `NGspice`, `GNU Radio`, $30 `RTL-SDR` / `PlutoSDR` & `NanoVNA`
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 95–125 hours (Razavi *RF Microelectronics* core chapters + complete `PySDR` interactive labs + SPICE/SDR transceiver experiments)

## Course Positioning: Where CMOS RF Transceiver Silicon Meets Complex IQ Baseband

Inside every modern wireless SoC (Wi-Fi 7, Bluetooth LE, 5G cellular, GNSS, and automotive radar), the historic boundary between "analog RF circuit design" and "digital SDR baseband DSP" vanishes right at the **Direct-Conversion (Zero-IF) quadrature IQ mixer**. An RF IC designer who doesn't understand OFDM Peak-to-Average Power Ratio (PAPR) or image-rejection calibration cannot specify PA backoff or LO phase noise; conversely, an SDR engineer who ignores cascaded Friis Noise Figure and third-order intercept (`IIP3`) is powerless when a strong out-of-band cellular blocker saturates the LNA/ADC front-end ahead of every digital filter.

Pairing **Behzad Razavi's legendary UCLA *RF Microelectronics* curriculum** with **Marc Lichtman's open-access interactive guide `PySDR`** gives self-learners both sides of the transceiver coin:

- **Top-Down System & Live IQ Baseband (`PySDR`)**: Crystal-clear visual animations and concise Python labs covering complex quadrature IQ sampling, power spectral density, `dBm / dBW` link budgets, thermal noise floors (`-174 dBm/Hz`), pulse shaping, and live over-the-air captures with a $30 RTL-SDR.
- **Bottom-Up Silicon Transceiver Architecture (Razavi RF IC)**: Deep circuit-level mastery of **1 dB compression & `IIP3` desensitization**, **inductively degenerated Low-Noise Amplifiers (LNAs)**, **active/passive Gilbert mixers**, **LC cross-coupled VCO phase noise**, **Type-II charge-pump PLL frequency synthesizers**, and **Zero-IF vs. Low-IF transceiver architectures**.

## Core Transceiver Architecture & Block-Level Metrics

| RF Domain | Key Equations, Topologies & Bottlenecks | Hands-On Verification |
| :--- | :--- | :--- |
| **Nonlinearity & Blocker Desensitization** | `P_1dB`, `IIP3` (`≈ P_1dB + 9.6 dB` for weak cubic compression), two-tone `2*f_1 - f_2` in-band IM3 spurs | Python polynomial baseband testbench + SPICE two-tone transient FFT |
| **Cascaded Noise & Link Budget** | Friis cascade `F_tot = F_1 + (F_2 - 1)/G_1 + ...`, Noise Figure `NF = 10 log10(F)`, Spurious-Free Dynamic Range (SFDR) | End-to-end Python BLE / Wi-Fi receiver sensitivity & dynamic-range calculator |
| **RF Front-End Silicon Blocks** | Source-inductor degenerated CS LNA (synthesizing noiseless `50 Ω` real input impedance!), double-balanced Gilbert mixer | `LTspice` / `NGspice` simulation of `2.4 GHz` LNA `S11`, gain, & `.noise` |
| **LO Phase Noise & PLL Synthesizers** | Leeson's VCO phase noise skirt (`dBc/Hz`), reciprocal mixing, Type-II charge-pump PLL loop bandwidth vs. reference spurs | Simulating weak-channel burial under reciprocal mixing from a noisy LO + strong interferer |

## Three Hard-Earned RF Transceiver Design Truths

!!! danger "Three Real-World RF Traps That Defeat Pure Digital Intuition"
    1. **Cranking LNA gain too high destroys blocker immunity (`IIP3`)**: While Friis's equation rewards high first-stage gain `G_1` to suppress downstream mixer/ADC noise figure, the **cascaded linearity equation works in reverse**—excessive front-end gain drives downstream mixers hard into compression, collapsing system `IIP3`! Great receiver engineering is a delicate AGC balancing act between sensitivity (low `NF`) and out-of-band blocker tolerance (high `IIP3`).
    2. **Direct-Conversion (Zero-IF) simplicity comes with four analog demons**: Eliminating bulky off-chip SAW IF filters by mixing straight down to `0 Hz` immediately exposes the baseband to **LO self-mixing DC offsets**, **I/Q gain & phase mismatch image leakage**, **MOSFET `1/f` flicker noise**, and **even-order `IIP2` distortion**. That stubborn spike sitting right at `0 Hz` center frequency on an uncalibrated RTL-SDR or PlutoSDR waterfall is direct physical proof of Razavi Chapter 4!
    3. **Blindly applying matched `50 Ω` Friis power formulas inside an integrated chip**: On-chip stages (e.g., an LNA driving the capacitive gate of an on-die mixer across `50 μm` of metal) are *voltage-coupled*, not conjugate-matched to `50 Ω`! Always compute internal IC cascades via input-referred voltage noise spectral densities as derived by Razavi.

Run this 20-line Python testbench right alongside Razavi Chapter 2 to watch **two out-of-band blockers (`11 MHz` and `12 MHz`) mix through cubic front-end nonlinearity (`2*11 - 12 = 10 MHz`) to corrupt a weak desired signal at `10 MHz`**:

```python
import numpy as np

fs, N = 100e6, 100_000
t = np.arange(N) / fs
# Desired weak -80 dBV signal at 10 MHz + two strong -20 dBV adjacent blockers at 11 MHz & 12 MHz
v_in = 1e-4 * np.cos(2 * np.pi * 10e6 * t) + 0.1 * (np.cos(2 * np.pi * 11e6 * t) + np.cos(2 * np.pi * 12e6 * t))

# Weakly nonlinear front-end stage: v_out = g1 * v_in - g3 * v_in^3
v_out = 10.0 * v_in - 80.0 * (v_in**3)
freqs = np.fft.rfftfreq(N, 1 / fs)
spec_db = 20 * np.log10(np.abs(np.fft.rfft(v_out * np.hanning(N))) / (N / 4) + 1e-15)
i10, i11 = np.argmin(np.abs(freqs - 10e6)), np.argmin(np.abs(freqs - 11e6))
print(f"11 MHz blocker out: {spec_db[i11]:.1f} dBV | 10 MHz bin corrupted by IM3 product: {spec_db[i10]:.1f} dBV (ideal linear target: -60.0 dBV)")
```

## Recommended Self-Study Execution Sequence

1. **Weeks 1–2 (`PySDR` Interactive Ramp)**: Work straight through `PySDR` online (Frequency Domain, IQ Sampling, Noise & dB, Link Budgets, and RTL-SDR chapters). Capture live spectrum and deliberately overload the RTL-SDR LNA gain slider to observe real-time ADC clipping and intermodulation ghost spurs across the waterfall!
2. **Weeks 3–6 (Razavi RF System Metrics & Transceiver Architectures)**: Study Chapters 2 and 4 of Behzad Razavi's *RF Microelectronics* (2nd Edition). Build a Python transceiver cascade budget solver tracking cumulative gain, `NF`, `IIP3`, and `SFDR` stage-by-stage from antenna to ADC.
3. **Weeks 7–10 (Circuit-Level LNA, Mixer & PLL Simulation)**: Study Chapters 5, 6, 8, and 9. Simulate an inductively degenerated `2.4 GHz` LNA and a Type-II third-order charge-pump PLL lead-lag loop filter in `LTspice` or `SKY130 + NGspice`, verifying phase margin against closed-loop settling and reference spur suppression.

## Curated Textbooks & Open Resources

- **Free Interactive SDR & IQ Textbook**: [PySDR: A Guide to SDR and DSP using Python (Marc Lichtman)](https://pysdr.org/)
- **Prof. Behzad Razavi's Official UCLA Portal**: [UCLA Communication Circuits Laboratory — Behzad Razavi](https://www.seas.ucla.edu/brweb/)
- **Canonical RFIC Textbooks**:
    - Behzad Razavi, *RF Microelectronics* (2nd Edition, Prentice Hall, 2011)—unrivaled pedagogical clarity linking transceiver system specs directly to CMOS transistor topologies.
    - Thomas H. Lee, *The Design of CMOS Radio-Frequency Integrated Circuits* (2nd Edition, Cambridge University Press)—a brilliant, historically rich companion especially prized for narrowband LNA optimization and time-variant phase-noise theory.
- **Open-Source SDR & Bench Measurement Ecosystem**:
    - [GNU Radio Software Radio Toolkit](https://gnuradio.org/)
    - [NanoVNA Pocket Vector Network Analyzer Project](https://nanovna.com/)
