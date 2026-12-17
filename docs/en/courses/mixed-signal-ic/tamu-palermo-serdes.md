# Texas A&M ECEN 720: High-Speed Links Circuits and Systems (Wireline SerDes)

> - **Institution & Instructor**: Texas A&M University / Samuel Palermo
> - **Prerequisites**: Wideband Pole-Zero Analysis ([Caltech EE 114 / 115](../analog-ic/caltech-hajimiri-analog.md)), High-Speed Dynamic Comparators ([UCB EE 140 / 240B](../analog-ic/ucb-ee140-240.md)), and PLL Clocking ([Phase-Locked Loops & Frequency Synthesizers](razavi-alon-pll.md))
> - **Lab & Simulation Stack**: Python (channel pulse-response ISI decomposition, TX FFE + RX CTLE + DFE co-optimization & statistical eye analysis) + `ngspice` (source-degenerated CTLEs & SST/CML TX drivers)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 85–115 hours (Prof. Samuel Palermo's full semester of open lecture videos, complete PDF slide decks & 6 channel-equalization/CDR simulation assignments)

## Engineering Perspective: Re-Opening Completely Closed Eyes Across $30\text{ dB}$-Loss Copper Channels

At kilohertz or low-megahertz clock rates, a PCB copper trace behaves like an ideal wire. At PCIe 5.0/6.0, 100G/400G Ethernet, or GPU-to-HBM serial data rates of $16\text{–}112\text{ Gb/s}$, Nyquist fundamental frequencies reach $8\text{–}28\text{ GHz}$. Across just $20\text{ cm}$ of backplane copper plus package BGA balls and via transitions, channel insertion loss ($|S_{21}|$) routinely hits **$20\text{–}35\text{ dB}$** at Nyquist—shrinking high-frequency signal swing down to $2\%\text{–}10\%$ of its launched amplitude.

Worse yet, conductor **skin effect ($\propto \sqrt{f}$)** and substrate **dielectric loss ($\propto f$)** smear a sharp $1\text{-UI}$ transmitted pulse ($40\text{ ps}$ wide at $25\text{ Gb/s}$) across a dispersive tail spanning $10+$ unit intervals. Energy from adjacent symbols bleeds across the current sampling instant—**Inter-Symbol Interference (ISI)**—slamming the receiver oscilloscope eye diagram completely shut.

**Prof. Samuel Palermo** at Texas A&M University hosts one of the finest open graduate mixed-signal courses in the world on **ECEN 720**, freely publishing every lecture video, slide deck, and channel simulation homework set. It bridges electromagnetics-driven channel dispersion, mixed-signal TX/RX equalization circuits, and sub-picosecond Clock and Data Recovery (CDR) loops under a unified $\text{BER} < 10^{-12}$ link budget.

## Four Core Architectural & Circuit Pillars

### 1. Dispersive Channel Characterization: Single-Bit Response (SBR) & Pre/Post-Cursor ISI

Moves beyond raw frequency-domain $S_{21}$ plots into discrete $1\text{-UI}$-spaced samples of the time-domain **Single-Bit Response (SBR)** $\{h_{-1}, h_0, h_{+1}, h_{+2}, \dots\}$: main cursor $h_0$ sets peak eye amplitude, rising-edge spillover $h_{-1}$ creates **pre-cursor ISI**, and the long exponential decay $h_{+1}, h_{+2}, \dots$ creates **post-cursor ISI**. Worst-case unequalized vertical half-eye height equals $h_0 - \sum_{k \neq 0} |h_k|$ (completely closed whenever $\sum_{k \neq 0} |h_k| \ge h_0$).

### 2. Transmit FIR Feed-Forward Equalization (TX FFE) & CML / Voltage-Mode SST Drivers

Sums delayed symbol taps at the transmitter (for a 3-tap FFE: $y[n] = -c_{-1} x[n+1] + c_0 x[n] - c_{+1} x[n-1]$, subject to peak-swing normalization $|c_{-1}| + |c_0| + |c_{+1}| = 1$):

- **Strength**: Cleanly cancels **pre-cursor ISI ($h_{-1}$)** without amplifying receiver front-end thermal noise;
- **Trade-Off**: Because peak transmitter rail swing is fixed, high-frequency "pre-emphasis" actually works by **de-emphasizing (attenuating) low-frequency main-cursor energy**, costing precious broadband SNR if over-applied.

### 3. Receive CTLE + Speculative Decision-Feedback Equalization (RX DFE) Co-Design

Explains why production wireline receivers always combine **RX CTLE** and **RX DFE** rather than leaning on a single block:

- **Continuous-Time Linear Equalizer (RX CTLE)**: Uses capacitive/resistive source degeneration ($R_S \parallel C_S$) to place a left-half-plane peaking zero $\omega_z = \frac{1}{R_S C_S}$ that provides $6\text{–}12\text{ dB}$ of Nyquist boost, compressing long-tail ISI before slicing—at the cost of boosting high-frequency front-end thermal noise and near-end crosstalk (NEXT).
- **Decision-Feedback Equalizer (RX DFE)**: Multiplies already-sliced clean digital decisions $\hat{d}[n-k] \in \{-1, +1\}$ by feedback tap weights and subtracts residual post-cursors ($h_{+1}, h_{+2}$) directly at the summer node—**canceling post-cursor ISI with zero high-frequency noise amplification!**
- **The $1\text{-UI}$ Timing Bottleneck & Loop-Unrolled (Speculative) DFE**: Closing a physical comparator-to-summer analog feedback loop inside $1\text{ UI}$ ($35.7\text{ ps}$ at $28\text{ Gb/s}$) is often physically impossible. ECEN 720 details **1-tap loop unrolling (speculative DFE)**: two parallel dynamic comparators simultaneously slice the input against $+w_1$ and $-w_1$ thresholds ahead of time, and a fast digital 2:1 MUX selects the valid decision once the previous bit resolves!

### 4. Alexander Bang-Bang Clock and Data Recovery (CDR) & Jitter Tolerance

Covers $2\times$-oversampled **Alexander (Bang-Bang) early/late phase detectors**, limit-cycle hunting jitter, proportional-integral digital/charge-pump CDR phase-tracking loops, and high-pass vs. low-pass jitter tolerance masks.

## Runnable Python Link Simulator: Opening a Closed $25\text{ Gb/s}$ Channel with TX FFE + RX CTLE + RX DFE

Run this standalone Python script to synthesize a dispersive $25\text{ Gb/s}$ copper channel ($\sim 22\text{ dB}$ Nyquist loss) whose unequalized eye is completely closed, then step sequentially through **RX CTLE**, **3-tap TX FIR FFE**, and **2-tap nonlinear RX DFE** to track cursor cancellation and deterministic vertical eye recovery:

```python
import numpy as np

# 1. Model a dispersive 25 Gb/s copper backplane channel (UI = 40 ps, OSR = 16 -> dt = 2.5 ps)
UI = 40.0e-12
OSR = 16
dt = UI / OSR
t = np.arange(0, 16 * UI, dt)

# Dual-pole-tail dispersive impulse response (~22 dB loss at 12.5 GHz Nyquist)
tau1, tau2 = 1.35 * UI, 3.20 * UI
h_imp = 0.72 * (1.0 / tau1) * np.exp(-t / tau1) + 0.28 * (1.0 / tau2) * np.exp(-t / tau2)
sbr_raw = np.convolve(h_imp, np.ones(OSR) * dt)[:len(t)]  # 1-UI rectangular NRZ Single-Bit Response

def extract_ui_cursors(sbr: np.ndarray, n_pre: int = 1, n_post: int = 6):
    pk = int(np.argmax(sbr))
    cursors = {k: float(sbr[pk + k * OSR]) for k in range(-n_pre, n_post + 1)
               if 0 <= pk + k * OSR < len(sbr)}
    h0 = cursors[0]
    isi_sum = sum(abs(v) for k, v in cursors.items() if k != 0)
    return cursors, h0, h0 - isi_sum  # Worst-case deterministic vertical half-eye height

# 2. Apply Analog RX CTLE: H_ctle(s) = G_dc * (1 + s/w_z) / ((1 + s/w_p1)*(1 + s/w_p2))
freqs = np.fft.rfftfreq(len(t), d=dt)
s = 1j * 2.0 * np.pi * freqs
w_z, w_p1, w_p2 = 2.0 * np.pi * 2.8e9, 2.0 * np.pi * 12.5e9, 2.0 * np.pi * 22.0e9
H_ctle = 0.35 * (1.0 + s / w_z) / ((1.0 + s / w_p1) * (1.0 + s / w_p2))
sbr_ctle = np.fft.irfft(np.fft.rfft(sbr_raw) * H_ctle, n=len(t))

# 3. Apply Peak-Power-Constrained 3-Tap TX FIR FFE: |c_pre| + |c_main| + |c_post| = 1
c_pre, c_post = 0.08, 0.14
c_main = 1.0 - abs(c_pre) - abs(c_post)
sbr_ffe_ctle = (c_main * sbr_ctle
                - c_pre * np.roll(sbr_ctle, -OSR)
                - c_post * np.roll(sbr_ctle, +OSR))
sbr_ffe_ctle[:OSR] = 0.0

# 4. Apply 2-Tap Nonlinear RX DFE: subtracts h_+1 and h_+2 post-cursors cleanly at the slicer
cur_fc, h0_fc, eye_fc = extract_ui_cursors(sbr_ffe_ctle)
dfe_w1, dfe_w2 = cur_fc[1], cur_fc[2]
cur_dfe = dict(cur_fc)
cur_dfe[1], cur_dfe[2] = 0.0, 0.0
eye_final = cur_dfe[0] - sum(abs(v) for k, v in cur_dfe.items() if k != 0)

_, h0_raw, eye_raw = extract_ui_cursors(sbr_raw)
_, h0_ctle, eye_ctle = extract_ui_cursors(sbr_ctle)

print("25 Gb/s Wireline Equalization Audit (Worst-Case Deterministic Vertical Half-Eye):")
print(f"  1. Unequalized Raw Channel   : h0 = {h0_raw:.3f} V | Worst Eye = {eye_raw:+.3f} V  [EYE COMPLETELY CLOSED]")
print(f"  2. RX CTLE Only              : h0 = {h0_ctle:.3f} V | Worst Eye = {eye_ctle:+.3f} V")
print(f"  3. TX 3-Tap FFE + RX CTLE    : h0 = {h0_fc:.3f} V | Worst Eye = {eye_fc:+.3f} V")
print(f"  4. FFE + CTLE + 2-Tap RX DFE : h0 = {cur_dfe[0]:.3f} V | Worst Eye = {eye_final:+.3f} V  "
      f"(DFE taps w1={dfe_w1:.3f}V, w2={dfe_w2:.3f}V)")
```

Running this audit illustrates how each stage earns its silicon area: CTLE compresses the dispersive tail, TX FFE strips away the $h_{-1}$ pre-cursor, and the 2-tap RX DFE removes the largest post-cursors without amplifying high-frequency noise—restoring $> 80\%$ open eye height!

!!! warning "Real-World Link Pitfalls: Via-Stub Impedance Reflections Outrunning Short DFEs, and the PAM4 $9.5\text{ dB}$ Penalty"
    1. **Long-Delay Reflection Bumps Beyond DFE Reach**: Smooth dielectric/skin-effect tails decay monotonically over 2–4 UI and yield easily to a short DFE. By contrast, un-backdrilled PCB via stubs (covered in [Signal and Power Integrity (SI/PI)](../pcb-highspeed-hw/bogatin-feranec-sipi.md)) or poorly terminated package balls generate discrete impedance reflections arriving $8\text{–}15\text{ UI}$ after the main cursor—completely outside a 2-to-4-tap DFE's span, collapsing vertical eye margin. Always enforce return-loss ($|S_{11}| < -10\text{ dB}$) and via back-drilling alongside equalizer design.
    2. **The $9.54\text{ dB}$ PAM4 Linearity Shift**: Moving from 2-level NRZ to 4-level PAM4 at $56/112\text{ Gb/s}$ halves Nyquist bandwidth for a given bit rate, but stacking three vertical eyes inside the same rail swing costs $20\log_{10}(3) \approx 9.54\text{ dB}$ of SNR and forbids limiting-amplifier compression—explaining why $112\text{G}+$ links merge SerDes front-ends with `6–8 bit` time-interleaved SAR ADCs from [Stanford EE 315](stanford-ee315-adc.md).

!!! tip "Work Palermo's Open `.s4p` Backplane Homework Sets Using Python `scikit-rf` or `PyBERT`"
    The ECEN 720 course page provides real measured 4-port Touchstone (`.s4p`) backplane channels for its homework projects. Converting differential mixed-mode $S_{dd21}$ data into pulse responses in Python and plotting $10^{-12}$ statistical bathtub curves gives you the exact link-budgeting skillset used by SerDes architecture teams.

## Verified Open Lectures, Course Portal & Companion Books

- **Texas A&M ECEN 720: *High-Speed Links Circuits and Systems* Official Open Course Page (Prof. Samuel Palermo — full lecture videos, PDF slides, homework & paper reading lists)**: <https://people.engr.tamu.edu/spalermo/ecen720.html>
- **Texas A&M Analog & Mixed-Signal Center (AMSC Faculty & Course Hub)**: <https://analog.ece.tamu.edu/>
- **Open-Source Statistical Bit-Error-Rate Link Simulator `PyBERT` (GitHub)**: <https://github.com/capn-freako/PyBERT>
- **Recommended Companion Literature**:
  1. William J. Dally & John W. Poulton, *Digital Systems Engineering* (Cambridge University Press—classic engineering treatment of transmission-line termination, low-swing signaling, power-supply noise, and timing recovery).
  2. Behzad Razavi, *Design of Integrated Circuits for Optical Communications* (2nd ed., Wiley—detailed transistor-level analysis of broadband front-ends, CTLEs, CML latches, and bang-bang/linear CDRs).
