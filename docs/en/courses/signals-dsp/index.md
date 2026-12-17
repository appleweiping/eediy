# Signals, Statistical DSP & Radar/Imaging Overview

Across electrical and computer engineering, **Signal Processing** sits at the junction between analog physical transducers and digital intelligence. Looking downward, it dictates the anti-aliasing filter budgets, sampling clocks, and quantization noise floors of ADC/DAC mixed-signal front-ends; looking upward, it supplies the core mathematical engine behind software-defined radio modems, feedback state estimators, 77 GHz automotive radar arrays, and clinical MRI/CT scanners.

Many traditional university curricula inadvertently fragment this discipline into disconnected formula drills: an undergraduate *Signals and Systems* class focused on evaluating piecewise convolution integrals by hand, followed by a *DSP* lecture memorizing radix-2 FFT butterfly diagrams on paper. When self-learners first confront streaming real-time ADC buffers, noisy non-stationary sensor streams, multi-antenna radar echoes, or undersampled physical measurements, they often struggle to connect textbook transforms to working code.

This chapter organizes six carefully sequenced courses along a progressive engineering arc: **deterministic continuous/discrete LTI transforms → distributional & multidimensional Fourier geometry → real-time streaming DSP & live SDR radio → stochastic PSD, Wiener, and Kalman inference → millimeter-wave FMCW radar & array super-resolution → tomographic medical imaging & compressed sensing reconstruction**.

---

## Comparative Guide to All Six Courses

| Course | Core Mathematical & Algorithmic Spine | Software & Hardware Lab Stack | Difficulty / Workload | Primary Engineering & Research Payoffs |
| :--- | :--- | :--- | :--- | :--- |
| **[MIT RES.6-007 & UCB EE 120 · Signals & Systems](mit-res6007.md)** | Continuous/discrete LTI convolution, the four Fourier transforms, Nyquist sampling, Laplace & Z-plane Region of Convergence (ROC) | Python (`NumPy`, `SciPy.signal`) + UCB EE 120 Jupyter labs | 🌟🌟🌟<br>70–90 h | Analog/digital pole-zero synthesis, ADC anti-aliasing budgets, closed-loop stability fundamentals |
| **[Stanford EE 261 · The Fourier Transform](stanford-ee261.md)** | Hilbert orthogonal projections, distributions & Dirac comb $\text{III}_T(t)$, Poisson summation, window leakage, 2D spatial frequencies | Python (`scipy.fft`) + Osgood's 420-page open lecture book | 🌟🌟🌟🌟<br>55–75 h | High-dynamic-range spectrum analysis, optical aperture diffraction, 2D image spectra & tomography prep |
| **[MIT RES.6-008 & UCB EE 123 · Digital Signal Processing](mit-res6008-ee123.md)** | Streaming Overlap-Add/Save FFTs, Parks-McClellan FIR, cascaded-SOS IIR, polyphase multirate filterbanks, wavelets | Python + USD 30 USB `RTL-SDR` dongle capturing live RF spectrum | 🌟🌟🌟🌟<br>85–110 h | Real-time audio/baseband pipelines, live stereo FM + 57 kHz RDS decoding, 1200-baud APRS packet radio |
| **[MIT 6.011 · Statistical DSP, Wiener & Kalman](mit-6011-stat-dsp.md)** | WSS random processes, Wiener-Khinchin PSD $S_{xx}(j\omega)$, Welch periodogram trade-offs, causal/non-causal Wiener & discrete Kalman filtering | Python (`scipy.signal.welch`, `scipy.linalg`) stochastic estimators | 🌟🌟🌟🌟<br>75–95 h | Weak-signal extraction in colored noise, acoustic echo cancellation, inertial/GNSS sensor fusion |
| **[TI mmWave · Array Processing & FMCW Radar DSP](fmcw-radar-array-dsp.md)** | Chirp beat frequency $f_b = \frac{2SR}{c}$, fast/slow-time 2D-FFT Range-Doppler maps, CA-CFAR detection, ULA steering & Capon/MUSIC DoA | Python 3D radar data-cube simulator / optional TI IWR6843 / AWR1843 EVM | 🌟🌟🌟🌟<br>65–85 h | 77 GHz automotive ADAS radar, vital-sign sensing, acoustic beamforming & spatial spectrum estimation |
| **[Stanford EE 369B & UCB EE 123 · Medical Imaging & Compressed Sensing](medical-imaging-mri-dsp.md)** | CT Radon projection-slice theorem & Filtered Back-Projection, MRI 2D $k$-space gradients, incoherent aliasing & $\ell_1$/TV FISTA reconstruction | Python (`NumPy`, `PyWavelets`, `SigPy`) tomography & sparse MRI notebooks | 🌟🌟🌟🌟🌟<br>70–95 h | Clinical MRI/CT/ultrasound reconstruction, non-destructive testing, ill-posed physical inverse problems |

---

## Three Essential Mindset Shifts for Self-Learners

1. **From Infinite Analytical Integrals to Finite Windowed Buffers and Stateful Streams**: Paper homework assumes $t \in (-\infty, +\infty)$, whereas real hardware hands you $N = 1024$ samples per DMA interrupt. Through [Stanford EE 261](stanford-ee261.md) and [UCB EE 123](mit-res6008-ee123.md), train yourself to distinguish zero-padding interpolation from true physical frequency resolution ($\Delta f \propto 1 / T_{\text{obs}}$), and always maintain inter-block filter state (`Overlap-Add`, `Overlap-Save`, or `sosfilt` state vectors) to prevent circular wrap-around clicks.
2. **From Deterministic Waveforms to Second-Order Statistics**: Thermal noise, multipath clutter, and gyroscope drift cannot be written as closed-form deterministic time functions $x(t)$, yet their autocorrelation $R_{xx}[\tau]$ and power spectral density $S_{xx}(e^{j\Omega})$ obey strict LTI propagation laws. [MIT 6.011](mit-6011-stat-dsp.md) shifts your design criterion from "stopband attenuation" to **Linear Minimum Mean-Square Error (LMMSE)** estimation across both stationary frequency-domain Wiener filters and dynamic state-space Kalman predictors.
3. **From Uniform Nyquist Grids to Spatial Apertures and Sparse Inverse Problems**: When sampling moves from a single ADC pin to an antenna array ([FMCW Radar & Array DSP](fmcw-radar-array-dsp.md)) or magnetic field gradient trajectories ([Medical Imaging & Compressed Sensing](medical-imaging-mri-dsp.md)), Nyquist spacing translates directly into grating-lobe-free angular range or wrap-free image Field of View (FOV). Exploiting signal sparsity in angular subspaces (MUSIC) or wavelet transforms (FISTA Compressed Sensing) lets modern instruments resolve targets and accelerate clinical scans far beyond classical linear Fourier limits.

---

## Recommended Tracks by Engineering Goal

- **Embedded DSP, Audio & FPGA Baseband Track**: `MIT RES.6-007 & UCB EE 120` → `MIT RES.6-008 & UCB EE 123` (master polyphase decimation, cascaded SOS biquads, and fixed-point quantization effects) → continue directly to [UMD PySDR Software-Defined Radio](../communications-wireless/pysdr-lichtman.md).
- **Radar Perception, Autonomous Systems & Wireless PHY Track**: `MIT RES.6-007` → `Stanford EE 261` → `MIT 6.011` (Welch PSD estimation, Wiener-Hopf normal equations, and Kalman tracking) → `TI mmWave Array & FMCW Radar DSP` → connect to [Björnson Multi-Antenna & Massive MIMO](../communications-wireless/bjornson-massive-mimo.md).
- **Computational Imaging, Medical Devices & Inverse Problems Track**: `MIT RES.6-007` → `Stanford EE 261` (generalized functions & 2D projection-slice theorem) → `UCB EE 123` → `Stanford EE 369B Medical Imaging & Compressed Sensing` (ideally paired with [Stanford EE 364A Convex Optimization](../math-physics/stanford-ee364a.md)).

!!! tip "Zero-License Open-Source Python DSP Workbench"
    Every simulation, spectrum analyzer, radar processor, and MRI reconstructor in this chapter runs cleanly on a standard open-source Python stack without proprietary MATLAB toolboxes:
    ```bash
    pip install numpy scipy matplotlib pywavelets jupyterlab
    # Optional packages for live RTL-SDR captures and advanced non-Cartesian MRI:
    pip install pyrtlsdr scikit-image sigpy
    ```
    Treat every reference script in the pages ahead as an interactive testbench: sweep SNR, window tapers, array spacing $d/\lambda$, or $k$-space undersampling factors until you can predict exactly where each estimator breaks down.
