# MIT RES.6-008 & UCB EE 123: Digital Signal Processing

> - **Institution & Instructors**: MIT (Alan V. Oppenheim) & UC Berkeley (Miki Lustig)
> - **Prerequisites**: Signals & Systems (MIT RES.6-007 / UCB EE 120), Linear Algebra, Scientific Python fundamentals
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy.signal`, `PyWavelets`), Jupyter Notebook, $30 USB `RTL-SDR` dongle + dipole antenna
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 85–110 hours (20 theory lectures + 6 end-to-end Jupyter / live RTL-SDR radio & imaging labs)

## Course Positioning: Oppenheim's Theoretical Depth Meets Live Over-the-Air Radio

Too many university DSP classes reduce the subject to memorizing radix-2 FFT butterfly diagrams and bilinear-transform algebra on paper—leaving students helpless when confronted with a streaming `2.4 MS/s` complex IQ buffer, block-boundary clicking artifacts, or fixed-point IIR coefficient overflow.

Pairing **MIT RES.6-008** with **UC Berkeley EE 123** gives self-learners the strongest possible theory-to-hardware DSP training available online:

1. **Theoretical Backbone (MIT RES.6-008 + Oppenheim & Schafer)**: Master minimum-phase and all-pass system decompositions, bilinear transform frequency pre-warping, minimax equiripple FIR synthesis (Parks-McClellan / Alternation Theorem), polyphase multirate decimation/interpolation filterbanks, and finite-wordlength quantization noise shaping.
2. **Hands-On Laboratory Spine (UCB EE 123 by Miki Lustig)**: Arguably the most exhilarating undergraduate ECE lab sequence on the internet. Armed with an inexpensive USB **RTL-SDR** receiver and Jupyter Notebooks, you capture real over-the-air RF spectrum, design your own multirate decimators to demodulate **stereo commercial FM radio + 57 kHz digital RDS subcarriers**, build a real-time **1200-baud AFSK APRS packet transceiver** capable of decoding amateur radio beacons (even from the International Space Station), and finish with **wavelet denoising and Compressed Sensing MRI reconstruction**.

## Technical Architecture & Lab Progression

| Module | Core Algorithms & Architectural Ideas | UCB EE 123 Hands-On Lab Deliverable |
| :--- | :--- | :--- |
| **Streaming FFT & Time-Frequency** | Circular vs. linear convolution, Overlap-Add / Overlap-Save streaming, STFT spectrograms | Laptop acoustic sonar pulse-compression radar using speaker/mic chirp echoes |
| **Optimal FIR & Robust IIR Design** | Kaiser windows vs. Parks-McClellan (`remez`) equiripple FIR; cascaded Second-Order Sections (SOS) | Real-time baseband channelizers & audio tone decoders without pole instability |
| **Polyphase Multirate Systems** | Noble identities, polyphase commutator structures, half-band & CIC decimation chains | Efficiently stepping `2.4 MS/s` RTL-SDR captures down to `240 kS/s` IF and `48 kHz` audio |
| **Wavelets & Sparse Recovery** | Perfect-reconstruction quadrature mirror filterbanks (DWT), soft-thresholding, L1 sparsity | Wavelet image compression & undersampled MRI k-space compressed sensing recovery |

## Battle-Tested DSP Engineering Pitfalls

!!! danger "Two Classic DSP Bugs That Break Real-Time Systems"
    1. **Never deploy high-order transfer-function `(b, a)` polynomials for narrowband IIR filters.** When filter order exceeds 4 or cutoff `f_c << f_s`, polynomial root locations become wildly ill-conditioned under floating-point or fixed-point rounding, sending poles outside `|z| = 1` and exploding the output to `NaN`. Always synthesize and run cascaded biquads via `output='sos'` and `scipy.signal.sosfilt(..., zi=state)`.
    2. **Never multiply unpadded block FFTs (`ifft(fft(x) * fft(h))`) across continuous sample streams.** Convolving an `N`-sample buffer with an `M`-tap impulse response produces `N + M - 1` samples; omitting zero-padding and inter-block overlap state (`Overlap-Add` / `Overlap-Save` or stateful `lfilter`/`sosfilt` initial conditions `zi`) causes circular wrap-around clicks at every buffer boundary.

Below is the exact pattern used in UCB EE 123 Lab 3 to build an equiripple channel-selection FIR filter and a multiplier-lean polar FM discriminator on complex baseband IQ samples:

```python
import numpy as np
from scipy import signal

# 1. 64-tap Parks-McClellan equiripple FIR channel filter (fs = 240 kHz, passband 80 kHz, stopband 105 kHz)
h_chan = signal.remez(numtaps=64, bands=[0, 80e3, 105e3, 120e3], desired=[1, 0], fs=240e3)

# 2. Delay-and-conjugate-multiply FM polar discriminator: phase difference per sample == instantaneous frequency
def fm_polar_demod(iq_stream: np.ndarray) -> np.ndarray:
    iq_filt = signal.lfilter(h_chan, [1.0], iq_stream)
    return np.angle(iq_filt[1:] * np.conj(iq_filt[:-1]))
```

## Recommended Self-Study Execution Plan

1. **Weeks 1–4 (Core Theory & Polyphase Intuition)**: Watch Oppenheim's MIT RES.6-008 lectures alongside Chapters 4, 5, 7, 8, and 9 of *Discrete-Time Signal Processing*. Make sure you can derive the Noble Identities from scratch—understanding why pushing a downsampler ahead of polyphase sub-filters cuts multiply-accumulate (MAC) power by a factor of `M`.
2. **Weeks 5–6 (Acoustic Hardware-Free Warmup)**: Run UCB EE 123 Labs 1 and 2 using only your laptop's built-in microphone and speakers (chirp matched-filter rangefinder + STFT/AFSK packet framing).
3. **Weeks 7–9 (Live SDR & Wavelet Labs)**: Complete UCB EE 123 Labs 3, 4, and 5. Note that Miki Lustig's course website provides **pre-recorded raw IQ capture files** for every radio lab—so you can validate your stereo FM and APRS decoders immediately even while waiting for an RTL-SDR dongle to ship.

## Curated Textbooks & Open Courseware Links

- **UC Berkeley Hands-On Lab Portal**: [UCB EE 123 Digital Signal Processing (Miki Lustig)](https://inst.eecs.berkeley.edu/~ee123/) (full lecture slides, Labs 1–5 Jupyter Notebooks, and downloadable real-world IQ `.npy`/`.raw` test captures)
- **MIT OpenCourseWare Theory Portal**: [MIT RES.6-008 Digital Signal Processing (Alan V. Oppenheim)](https://ocw.mit.edu/courses/res-6-008-digital-signal-processing-spring-2011/) (20 full video lectures, study guide, and worked assignments)
- **Essential Textbooks**:
    - **Canonical Reference**: Alan V. Oppenheim & Ronald W. Schafer, *Discrete-Time Signal Processing* (3rd Edition, Pearson)
    - **Practitioner's Companion**: Richard G. Lyons, *Understanding Digital Signal Processing* (3rd Edition, Prentice Hall)—unbeatable practical clarity on CIC filters, quadrature mixing, CORDIC, and real-world FFT tricks.
- **Software Documentation**: [SciPy `scipy.signal` Reference](https://docs.scipy.org/doc/scipy/reference/signal.html) and [pyrtlsdr Python Driver](https://github.com/pyrtlsdr/pyrtlsdr)
