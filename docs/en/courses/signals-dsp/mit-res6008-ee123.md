# MIT RES.6-008 & UCB EE 123: Digital Signal Processing

> - **Institution & Instructors**: MIT (Alan V. Oppenheim) & UC Berkeley (Miki Lustig)
> - **Prerequisites**: Signals & Systems ([MIT RES.6-007 & UCB EE 120](mit-res6007.md)), Linear Algebra ([MIT 18.06](../math-physics/mit-1806.md)), Scientific Python fundamentals
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy.signal`, `PyWavelets`), Jupyter Notebook, USD 30 USB `RTL-SDR` receiver dongle + dipole antenna
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 85–110 hours (20 theoretical lectures + 6 end-to-end Jupyter / over-the-air radio & sparse imaging labs)

## Course Positioning: Oppenheim's Discrete-Time Rigor Meets Live Over-the-Air Radio

Many university DSP courses spend an entire semester drawing radix-2 butterfly diagrams and solving bilinear-transform equations on paper, yet leave students unprepared when handed a streaming `2.4 MS/s` complex IQ buffer from an ADC: *How do you decimate by 50x without burning 98% of your CPU cycles on discarded samples? Why does naive block-FFT filtering produce periodic clicking artifacts every 20 ms? Why did an 8th-order narrowband Butterworth IIR filter explode to `NaN` within ten frames?*

Pairing **MIT RES.6-008** with **UC Berkeley EE 123** gives self-learners a complete bridge from discrete-time theory to real-time RF and imaging pipelines:

1. **Theoretical Spine (MIT RES.6-008 + Oppenheim & Schafer)**: Master minimum-phase and all-pass decompositions, bilinear-transform frequency pre-warping ($\omega_a = \frac{2}{T_s}\tan\frac{\Omega_d}{2}$), Chebyshev equiripple FIR synthesis via the Parks-McClellan (Remez Alternation) theorem, **polyphase multirate decimation and interpolation filterbanks**, finite-wordlength quantization noise ($\text{SNR}_{\text{ADC}} \approx 6.02 B + 1.76\text{ dB}$), and oversampled $\Delta\Sigma$ noise shaping.
2. **Hands-On Laboratory Spine (UCB EE 123 by Miki Lustig)**: One of the most practical undergraduate ECE lab sequences published openly online. Using a **USD 30 USB RTL-SDR** dongle (or Berkeley's pre-recorded raw IQ capture files if you do not yet own hardware) inside Jupyter Notebooks, you design multirate decimators to demodulate **live commercial stereo FM broadcasts + 57 kHz digital RDS station subcarriers**, build a real-time **1200-baud AFSK APRS amateur-radio packet transceiver**, and conclude with **2D wavelet compression and [Compressed Sensing MRI recovery](medical-imaging-mri-dsp.md)**.

## Technical Architecture & Lab Progression

| Module | Core Algorithms & Hardware Constraints | UCB EE 123 Hands-On Lab Deliverable |
| :--- | :--- | :--- |
| **Streaming Block FFT & Time-Frequency** | Circular vs. linear convolution, `Overlap-Add` / `Overlap-Save` state continuity, STFT spectrograms | Laptop acoustic sonar pulse-compression rangefinder using speaker/microphone chirp echoes |
| **Optimal FIR & Numerically Robust IIR** | Kaiser windows vs. Parks-McClellan (`remez`) equiripple FIR; cascaded Second-Order Sections (SOS) | Baseband channelizers & narrowband tone decoders immune to polynomial root instability |
| **Polyphase Multirate Filterbanks** | Noble identities, $M$-fold MAC reduction via polyphase commutators, half-band & multiplier-free CIC chains | Stepping `2.4 MS/s` wideband RTL-SDR IQ captures cleanly down to `240 kS/s` IF and `48 kHz` audio |
| **Wavelets & Sparse Reconstruction** | Perfect-reconstruction quadrature mirror filterbanks (DWT), soft-thresholding, $\ell_1$ sparsity intro | Multiresolution wavelet denoising & undersampled $k$-space MRI reconstruction preview |

## Two Real-Time DSP Pitfalls That Break Production Systems

!!! warning "Direct-Form High-Order IIR Divergence & Unpadded Block-FFT Boundary Clicks"
    1. **Never deploy high-order expanded polynomials `(b, a)` for narrowband IIR filters.** Once filter order exceeds 4 and cutoff $f_c \ll f_s$ (clustering poles tightly near $z = 1$), denominator root locations become severely ill-conditioned under IEEE-754 floating-point or embedded fixed-point rounding, nudging poles outside $|z| = 1$ and blowing outputs up to `NaN`. Always synthesize and execute cascaded biquads via `output='sos'` and `scipy.signal.sosfilt(..., zi=state)`.
    2. **Never multiply unpadded equal-length block FFTs (`ifft(fft(x_blk) * fft(h))`) across continuous streams.** Linearly convolving an $L$-sample block with an $M$-tap FIR filter yields $L + M - 1$ samples. Omitting zero-padding to $N_{\text{fft}} \ge L + M - 1$ and failing to carry the $(M - 1)$-sample transient tail across blocks (`Overlap-Add` or `Overlap-Save`) wraps circular aliasing spikes onto every buffer boundary!

The self-contained Python benchmark below implements **glitch-free streaming `Overlap-Add` fast convolution + polyphase rational decimation (`resample_poly`) + multiplier-lean polar FM discrimination**, verifying machine-precision agreement ($< 10^{-12}$) against continuous linear filtering:

```python
import numpy as np
from scipy import signal

rng = np.random.default_rng(7)
fs_iq, decim = 240_000.0, 5  # Step 240 kS/s complex baseband IQ stream down 5x to 48 kHz audio
# 1. Design a 63-tap Parks-McClellan equiripple channel-selection / anti-aliasing FIR filter
h_fir = signal.remez(numtaps=63, bands=[0, 16e3, 22e3, fs_iq / 2], desired=[1.0, 0.0], fs=fs_iq)

# 2. Streaming Overlap-Add block convolution across 512-sample DMA buffers (zero boundary clicks!)
L_blk, M_tap = 512, len(h_fir)
N_fft = 1024  # Power-of-two FFT length satisfying N_fft >= L_blk + M_tap - 1 = 574
H_f = np.fft.fft(h_fir, n=N_fft)
iq_stream = np.exp(1j * np.cumsum(0.15 * np.sin(2 * np.pi * 1e3 * np.arange(4096) / fs_iq))) + 0.02 * rng.standard_normal(4096)

tail = np.zeros(M_tap - 1, dtype=np.complex128)
blocks_out = []
for idx in range(0, len(iq_stream), L_blk):
    blk = iq_stream[idx : idx + L_blk]
    y_lin = np.fft.ifft(np.fft.fft(blk, n=N_fft) * H_f)[: len(blk) + M_tap - 1]
    y_lin[: M_tap - 1] += tail
    blocks_out.append(y_lin[: len(blk)])
    tail = y_lin[len(blk) :]

iq_stream_filt = np.concatenate(blocks_out)
iq_ref_filt = signal.lfilter(h_fir, [1.0], iq_stream)
print(f"Max streaming Overlap-Add error vs. continuous lfilter: {np.max(np.abs(iq_stream_filt - iq_ref_filt)):.2e}")

# 3. Delay-and-conjugate-multiply polar FM discriminator + polyphase 5x decimation
fm_demod_240k = np.angle(iq_stream_filt[1:] * np.conj(iq_stream_filt[:-1]))
audio_48k = signal.resample_poly(fm_demod_240k, up=1, down=decim)
print(f"Decimated audio output length: {len(audio_48k)} samples (@ {fs_iq / decim / 1e3:.0f} kHz)")
```

## Nine-Week Self-Study Roadmap

1. **Weeks 1–4 (Discrete-Time Theory & Polyphase Decomposition)**: Watch Oppenheim's MIT RES.6-008 lectures alongside Chapters 4, 5, 7, 8, and 9 of *Discrete-Time Signal Processing*. Derive the **Noble Identities** by hand until it is second nature why commuting an $M$-fold downsampler ahead of $M$ polyphase sub-filters reduces multiply-accumulate power by a factor of $M$.
2. **Weeks 5–6 (Hardware-Free Acoustic Sonar & Packet Warmup)**: Run UCB EE 123 Labs 1 and 2 using only your laptop's built-in speaker and microphone—building a linear-chirp matched-filter acoustic rangefinder (a direct precursor to [FMCW Millimeter-Wave Radar DSP](fmcw-radar-array-dsp.md)) and an STFT/AFSK audio packet modulator.
3. **Weeks 7–9 (Over-the-Air RTL-SDR & Sparse Imaging Labs)**: Complete UCB EE 123 Labs 3, 4, and 5: live wideband stereo FM + 19 kHz pilot recovery + 57 kHz RDS decoding, real-time APRS packet clock recovery (leading naturally into [UMD PySDR Synchronization](../communications-wireless/pysdr-lichtman.md)), and wavelet sparse image recovery (connecting straight into [Medical Imaging & Compressed Sensing](medical-imaging-mri-dsp.md)).

## Curated Textbooks & Open Courseware Links

- **UC Berkeley Hands-On Lab Portal**: [UCB EE 123 Digital Signal Processing (Miki Lustig)](https://inst.eecs.berkeley.edu/~ee123/) (complete lecture slides, Labs 1–5 Jupyter Notebooks, and downloadable real-world `.npy`/`.raw` RF IQ capture files)
- **MIT OpenCourseWare Theory Portal**: [MIT RES.6-008 Digital Signal Processing (Alan V. Oppenheim)](https://ocw.mit.edu/courses/res-6-008-digital-signal-processing-spring-2011/) (20 full video lectures, study guide, and worked assignments)
- **Recommended Textbooks**:
    - **Foundational Theory Reference**: Alan V. Oppenheim & Ronald W. Schafer, *Discrete-Time Signal Processing* (3rd Edition, Pearson)
    - **Practical Implementation Companion**: Richard G. Lyons, *Understanding Digital Signal Processing* (3rd Edition, Prentice Hall)—clear, hardware-grounded explanations of CIC decimators, quadrature mixing, CORDIC, and fixed-point FFT scaling.
- **Software & Hardware Driver Docs**: [SciPy `scipy.signal` Reference](https://docs.scipy.org/doc/scipy/reference/signal.html) and [pyrtlsdr Python Driver](https://github.com/pyrtlsdr/pyrtlsdr)
