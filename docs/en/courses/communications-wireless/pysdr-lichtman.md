# UMD PySDR: Software-Defined Radio and Synchronization Using Python

> - **Institution & Author**: University of Maryland, College Park (Marc Lichtman, open interactive textbook `pysdr.org`)
> - **Prerequisites**: Digital Signal Processing & Multirate Filterbanks ([MIT RES.6-008 & UCB EE 123](../signals-dsp/mit-res6008-ee123.md)), Digital Communications Baseband ([MIT 6.02 & 6.450](mit-602-6450.md))
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy`, `Matplotlib`), optional `RTL-SDR` (USD 30 RX) or `ADI ADALM-Pluto / PlutoSDR` (USD 150–220 full-duplex TX/RX via `pyadi-iio`)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 50–70 hours (14 interactive online chapters + 5 end-to-end timing recovery, Costas PLL, & live QPSK transceiver labs)

## Course Positioning: Mastering the 70% of Modem Engineering That Textbooks Assume Away—Synchronization

Open almost any university digital communications exam and the first sentence reads: *"Assume ideal carrier frequency, carrier phase, and symbol timing recovery at the receiver."* Ask any engineer who has actually brought up a satellite telemetry link, UAV video modem, or Wi-Fi/5G baseband ASIC, and they will tell you the exact opposite reality: **slicing constellations and running FEC accounts for roughly 30% of receiver bring-up effort, while the remaining 70% is spent acquiring and tracking unknown symbol arrival timing (SFO), carrier frequency offset (CFO), and phase jitter in low-SNR hardware!**

Authored and actively maintained by University of Maryland professor **Marc Lichtman**, **`PySDR: A Guide to SDR and DSP using Python` (`pysdr.org`)** fills this gap cleanly. Instead of hiding receiver loops inside opaque drag-and-drop GUI blocks, Lichtman writes every RF front-end impairment compensator, fractional-delay timing interpolator, and Costas carrier phase-locked loop in **transparent, 30-line pure Python scripts** that move seamlessly from synthetic waveforms to live over-the-air `PlutoSDR` and `RTL-SDR` streams.

Completing `PySDR` gives you direct engineering command over:

- Why direct-conversion (Zero-IF) quadrature RF mixers suffer from **LO leakage DC spikes** and **I/Q amplitude-phase imbalance mirror images**—and how offset tuning eliminates DC corruption.
- How a **Mueller & Müller (M&M)** or **Gardner** timing error detector paired with polyphase / Farrow fractional interpolation locks onto maximum eye opening when TX and RX crystal clocks run asynchronously.
- Why large crystal Carrier Frequency Offsets require a two-stage architecture: **4th-power ($r^4[n]$) FFT coarse frequency acquisition** ahead of matched filtering, followed by a **2nd-order proportional-integral (PI) Costas loop** and frame Unique Word ambiguity resolution.

## End-to-End Software-Defined Receiver Pipeline

| Receiver Stage | Physical Hardware Impairment | Core DSP & Closed-Loop Algorithm |
| :--- | :--- | :--- |
| **Quadrature Zero-IF Front-End** | Mixer LO self-mixing creates DC spike; I/Q gain & $90^\circ$ phase mismatch creates $-f_0$ spectral mirror; PA compression creates $\text{IMD}_3$ | Low-IF offset tuning, DC notch/mean removal, blind Gram-Schmidt I/Q orthogonalization |
| **Matched Pulse Shaping** | Rectangular pulses spill $-13\text{ dB}$ sidelobes into adjacent channels; bandlimiting smears symbols (ISI) | Split TX + RX **Root-Raised-Cosine (RRC)** filters ($\beta \in [0.2, 0.5]$) achieving zero-ISI at maximum AWGN SNR |
| **Symbol Timing Recovery** | Asynchronous ADC clock drift (ppm-level SFO) & unknown propagation fractional delay $\tau \in [0, T_{\text{sym}})$ | $16\times$ polyphase / cubic Farrow interpolator driven by **Mueller & Müller** (1 sps decision-directed) or **Gardner** (2 sps) TED |
| **Carrier Frequency & Phase Sync** | Crystal tolerance & Doppler shift spin baseband symbols via $e^{j(2\pi \Delta f t + \theta_0)}$ | 4th-power $r^4[n]$ FFT coarse frequency wipe + **2nd-order PI Costas PLL** + Unique Word / differential $\pi/2$ ambiguity resolver |

## Three Over-the-Air SDR Bring-Up Pitfalls

!!! warning "Three Classic Failure Modes When Debugging Live QPSK Transceivers"
    1. **Running the fine Costas PLL *before* coarse CFO correction or symbol timing recovery**: A decision-directed QPSK Costas loop has a $\pi/2$-periodic S-curve and a narrow pull-in range (typically $1\%\text{–}3\%$ of the symbol rate). If uncompensated CFO exceeds a few percent of symbol rate, not only will the Costas loop cycle-slip endlessly, the upstream RRC matched filter itself suffers severe frequency mismatch loss! Always enforce the canonical order: **Coarse $r^4$ FFT CFO wipe (prior to matched filtering!) → RX Matched RRC Filter → Symbol Timing Recovery (downsampling to 1 sample/symbol) → 1-sps Fine Costas Carrier Loop**.
    2. **Forgetting QPSK's 4-fold ($90^\circ$) Costas lock ambiguity**: Because a QPSK constellation looks identical under $0^\circ, 90^\circ, 180^\circ,$ and $270^\circ$ rotations, a Costas loop locks happily onto *any* of those four equilibria with zero phase error—meaning raw Costas outputs have a $75\%$ chance of scrambling I/Q bit polarity! Always correlate against a known **Unique Word (Barker / Zadoff-Chu preamble)** to rotate the frame onto true phase alignment (or apply differential quadrant encoding).
    3. **Driving full-scale `1.0` digital IQ amplitudes into `PlutoSDR` TX DACs**: Filtered RRC QPSK waveforms exhibit $3.5\text{–}5\text{ dB}$ Peak-to-Average Power Ratio (PAPR). Scaling peak or RMS samples too close to `1.0` clips the RF power amplifier, causing dramatic spectral regrowth and collapsing RX Error Vector Magnitude (EVM). Keep peak digital TX magnitudes around `0.5–0.7` and separate benchtop TX/RX antennas (or insert a $20\text{–}30\text{ dB}$ coax attenuator) so the RX LNA never saturates.

## Python Simulation: Full Closed-Loop QPSK Recovery Across Fractional Timing Shift & Large CFO

This self-contained `NumPy` script implements the complete synchronization chain from `PySDR` Chapters 7–8—**4th-power FFT coarse CFO wipe + 16x interpolated Mueller & Müller timing loop + 2nd-order QPSK Costas PLL + 32-symbol Unique Word $90^\circ$ phase-ambiguity alignment**—recovering a 600-symbol QPSK payload at zero symbol errors across an unknown $+3.35$-sample fractional delay and a $+1{,}235\text{ Hz}$ ($12.35\%$ symbol-rate) carrier offset:

```python
import numpy as np

rng = np.random.default_rng(108)
sps, fs = 8, 80_000.0  # Symbol rate Rs = 10 kSym/s, ADC sample rate fs = 80 kS/s (8 samples/symbol)

# 1. Build QPSK frame: 40-symbol loop-lock preamble + 32-symbol Unique Word + 600 random payload symbols
warmup = np.exp(1j * (np.pi / 4.0 + (np.pi / 2.0) * rng.integers(0, 4, size=40)))
uw_syms = np.exp(1j * (np.pi / 4.0 + (np.pi / 2.0) * rng.integers(0, 4, size=32)))
payload_syms = np.exp(1j * (np.pi / 4.0 + (np.pi / 2.0) * rng.integers(0, 4, size=600)))
tx_syms = np.concatenate([warmup, uw_syms, payload_syms, np.zeros(8)])

t_f = np.arange(-48, 49, dtype=np.float64) / sps
den = np.where(np.isclose(1.0 - (0.7 * t_f) ** 2, 0.0), 1e-12, 1.0 - (0.7 * t_f) ** 2)
h_rrc = np.sinc(t_f) * np.cos(np.pi * 0.35 * t_f) / den
h_rrc /= np.sqrt(np.sum(h_rrc**2))

up = np.zeros(len(tx_syms) * sps, dtype=np.complex128)
up[::sps] = tx_syms
tx_bb = np.convolve(up, h_rrc, mode="same")

# 2. Apply realistic channel impairments: +3.35-sample fractional delay, +1235 Hz CFO, 1.9 rad phase & AWGN
t_sec = np.arange(len(tx_bb)) / fs
idx_shift = np.arange(len(tx_bb)) - 3.35
delayed = np.interp(idx_shift, np.arange(len(tx_bb)), tx_bb.real, left=0, right=0) + 1j * np.interp(
    idx_shift, np.arange(len(tx_bb)), tx_bb.imag, left=0, right=0
)
rx_raw = delayed * np.exp(1j * (2 * np.pi * 1235.0 * t_sec + 1.9)) + 0.08 * (
    rng.standard_normal(len(tx_bb)) + 1j * rng.standard_normal(len(tx_bb))
)

# 3. 4th-power (r^4) FFT coarse CFO estimation & derotation ahead of RX matched filtering
n_fft = 65536
freqs4 = np.fft.fftshift(np.fft.fftfreq(n_fft, d=1.0 / fs))
cfo_est = freqs4[np.argmax(np.abs(np.fft.fftshift(np.fft.fft(rx_raw**4, n=n_fft))))] / 4.0
rx_mf = np.convolve(rx_raw * np.exp(-1j * 2 * np.pi * cfo_est * t_sec), h_rrc, mode="same")

# 4. 16x fractional interpolation + joint 2nd-order PI Costas derotation & decision-directed Mueller & Mueller TED
grid_16x = np.linspace(0, len(rx_mf) - 1, len(rx_mf) * 16)
rx_16x = np.interp(grid_16x, np.arange(len(rx_mf)), rx_mf.real) + 1j * np.interp(
    grid_16x, np.arange(len(rx_mf)), rx_mf.imag
)
mu, i_in = 0.0, 0
phase, freq = 0.0, 0.0
alpha, beta_loop = 0.12, 0.004
out_syms, out_rail = [], []
while i_in + int(mu * 16) < len(rx_16x) and i_in < len(rx_mf) - sps:
    v = rx_16x[i_in * 16 + int(mu * 16)] * np.exp(-1j * phase)
    rail = (np.sign(v.real) + 1j * np.sign(v.imag)) / np.sqrt(2.0)
    out_syms.append(v)
    out_rail.append(rail)
    p_err = np.sign(v.real) * v.imag - np.sign(v.imag) * v.real
    freq += beta_loop * p_err
    phase += freq + alpha * p_err
    if len(out_syms) >= 3:
        mm_err = np.real(np.conj(out_rail[-1]) * out_syms[-2] - np.conj(out_rail[-2]) * out_syms[-1])
        mu += sps - 0.30 * mm_err
    else:
        mu += sps
    i_in += int(np.floor(mu))
    mu -= np.floor(mu)
syms_locked = np.array(out_syms)

# 5. Correlate against 32-symbol Unique Word to locate payload boundary & resolve 90-degree Costas ambiguity
corrs = [np.vdot(uw_syms, syms_locked[off : off + 32]) for off in range(25, 55)]
best_idx = int(np.argmax(np.abs(corrs)))
best_off = 25 + best_idx
rot_fix = np.exp(-1j * (np.round(np.angle(corrs[best_idx]) / (np.pi / 2.0)) * (np.pi / 2.0)))
rx_payload = syms_locked[best_off + 32 : best_off + 32 + 600] * rot_fix

qpsk_slice = lambda z: (np.sign(z.real) + 1j * np.sign(z.imag)) / np.sqrt(2.0)
ser = np.mean(np.abs(qpsk_slice(rx_payload) - payload_syms) > 1e-3)
print(f"Coarse CFO: {cfo_est:.2f} Hz (true 1235.00 Hz) | Post-M&M + Costas + UW 600-Symbol Payload SER: {ser:.5f}")
```

## Five-Week Self-Study & Live RF Plan

1. **Weeks 1–2 (IQ Baseband, Noise Budgets & RRC Eye Diagrams)**: Work through `pysdr.org` chapters on *Frequency Domain*, *IQ Sampling*, *Pulse Shaping*, and *Noise and dB*, plotting eye diagrams at varying roll-off factors $\beta$.
2. **Weeks 3–4 (Closing Timing & Carrier Loops Under Stress)**: Study the *Synchronization* and *Multipath Fading* chapters. Stress-test the reference script above by adding a $+25\text{ ppm}$ continuous sample-rate drift (`scipy.signal.resample`) and lowering SNR until you observe cycle slips, tuning loop gains $(\alpha, \beta_{\text{loop}})$ to balance pull-in speed against steady-state phase jitter.
3. **Week 5 (Live Over-the-Air `PlutoSDR` Loopback)**: Follow the *PlutoSDR in Python (`pyadi-iio`)* chapter to transmit your framed QPSK packet across an unlicensed ISM band between two whip antennas and decode live ASCII text frames in real time.

## Curated Textbooks & Open-Source SDR Links

- **Official Interactive Open Textbook**: [PySDR: A Guide to SDR and DSP using Python (Marc Lichtman, UMD)](https://pysdr.org/)
- **Textbook Source & Code Repository**: [pysdr/pysdr on GitHub](https://github.com/pysdr/pysdr)
- **Hardware-Grade Digital Receiver Synchronization Textbooks**:
    - Michael Rice, *Digital Communications: A Discrete-Time Approach* (Pearson)—the clearest engineering treatment of Farrow polynomial fractional interpolators and closed-form damping/bandwidth tuning of discrete-time 2nd-order PLLs.
    - Heinrich Meyr, Marc Moeneclaey, & Stefan A. Fechtel, *Digital Communication Receivers: Synchronization, Channel Estimation, and Signal Processing* (Wiley)—comprehensive ASIC design reference for timing and carrier estimation bounds.
- **Hardware Drivers & Ecosystem**: [ADI `pyadi-iio` Python Documentation](https://analogdevicesinc.github.io/pyadi-iio/) and [GNU Radio Tutorials Wiki](https://wiki.gnuradio.org/index.php/Tutorials)
