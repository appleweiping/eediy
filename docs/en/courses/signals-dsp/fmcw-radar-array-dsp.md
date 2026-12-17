# TI mmWave & Array Processing: FMCW Millimeter-Wave Radar & Super-Resolution DSP

> - **Curriculum & Instructors**: Texas Instruments (TI mmWave Radar Training Series / Sandeep Rao) + Mark A. Richards & Harry L. Van Trees open radar/array DSP framework
> - **Prerequisites**: Fourier Windowing & Leakage ([Stanford EE 261](stanford-ee261.md)), Multirate & Streaming DSP ([UCB EE 123](mit-res6008-ee123.md)), Random Processes & Covariance Matrices ([MIT 6.011](mit-6011-stat-dsp.md))
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy`, `Matplotlib`), `OpenRadar` / `RadarSimPy`, optional TI `IWR6843ISK` / `AWR1843BOOST` + `DCA1000EVM` raw ADC capture board
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 65–85 hours (15 TI mmWave physics lectures + Richards/Van Trees core derivations + 4 3D radar data-cube & DoA Python projects)

## Course Positioning: Why 77 GHz FMCW Radar Is the Ultimate Full-Stack DSP Benchmark

Single-chip CMOS and SiGe **77 GHz / 60 GHz Frequency-Modulated Continuous-Wave (FMCW) millimeter-wave radars** now ship by the hundreds of millions across automotive ADAS bumpers, autonomous drone collision-avoidance modules, and contactless indoor vital-sign monitors.

For an engineer who has completed 1D time-series DSP, an FMCW MIMO phased-array radar is a masterclass in **fusing fast-time, slow-time Doppler, spatial antenna aperture, and Neyman-Pearson statistical detection inside a single 3D tensor (`[N_rx, N_chirps, N_samples]` Radar Data Cube)**:

- How does a radar sweep $B = 4\text{ GHz}$ of RF bandwidth to achieve $\Delta R = 3.75\text{ cm}$ range resolution while digitizing its intermediate-frequency (IF) output with a modest $10\text{ MS/s}$ ADC?
- How can two vehicles at the exact same range be separated cleanly in a 2D slow-time Doppler FFT as long as their radial speeds differ by $0.5\text{ m/s}$?
- When package size restricts a bumper radar to 8 or 12 virtual antenna elements—yielding a sluggish $\approx 15^\circ$ classical FFT beamwidth—how do **Capon (MVDR)** adaptive beamforming and **MUSIC** subspace super-resolution split two closely spaced targets?

This guide pairs Texas Instruments' open **mmWave Radar Training Series** (the clearest hardware-grounded FMCW link-budget curriculum available online) with Mark Richards' *Fundamentals of Radar Signal Processing* and Harry Van Trees' *Optimum Array Processing*, walking you through building a complete **Range-Doppler-Azimuth + CA-CFAR + Spatial-Smoothed MUSIC** pipeline in Python.

## FMCW Link Physics & 3D Radar DSP Pipeline

| Dimension | Governing Physical Equations & Trade-Offs | Core DSP Processing Stage |
| :--- | :--- | :--- |
| **Fast-Time → Range $R$** | Chirp slope $S = B / T_c$, dechirp mixer beat frequency $f_b = \frac{2 S R}{c}$; range resolution $\Delta R = \frac{c}{2B}$ (depends *only* on sweep bandwidth $B$!), max range $R_{\max} = \frac{f_s c}{2 S}$ (complex IQ) | DC offset removal + windowed **1D Range-FFT** across $N_{\text{adc}}$ fast-time samples per chirp |
| **Slow-Time → Radial Velocity $v$** | Inter-chirp displacement induces carrier phase progression $\Delta\phi = \frac{4\pi v T_c}{\lambda}$; velocity resolution $\Delta v = \frac{\lambda}{2 N_c T_c}$, unambiguous limit $v_{\max} = \frac{\lambda}{4 T_c}$ | Static clutter suppression (MTI mean subtraction) + **2D Doppler-FFT** across $N_c$ chirps per frame |
| **Adaptive Detection (CFAR)** | Noise plus ground clutter varies dynamically across range; scaling local reference average by $\alpha = N_{\text{train}}(P_{\text{fa}}^{-1/N_{\text{train}}} - 1)$ holds false-alarm probability $P_{\text{fa}}$ constant | **2D CA-CFAR** (Guard Cells + Training Cells) or rank-ordered **OS-CFAR** against multi-target masking |
| **Spatial Array → Angle of Arrival $\theta$** | Uniform Linear Array (ULA) phase progression $\Delta\psi = \frac{2\pi d \sin\theta}{\lambda}$ ($d = \lambda/2$ prevents grating lobes); TDM-MIMO synthesizes $N_{\text{tx}} \times N_{\text{rx}}$ virtual aperture | Conventional Bartlett **3D Angle-FFT** vs. **Capon (MVDR)** null-steering vs. **MUSIC** noise-subspace orthogonality |

## Three Real-World Radar & Array Processing Pitfalls

!!! warning "Three Bugs That Routinely Break Automotive & Indoor Radar Pipelines"
    1. **Coherent multipath reflections collapse raw MUSIC and Capon covariance rank**: When ground bounce or indoor wall reflections create two coherent arrivals from distinct angles, the spatial sample covariance matrix $\mathbf{R}_{xx} = \frac{1}{K}\mathbf{X}\mathbf{X}^H$ suffers signal-subspace rank deficiency, erasing MUSIC peaks completely! Production array processors apply **Forward-Backward Spatial Smoothing (FBSS)** across overlapping sub-arrays to restore full rank, and add **diagonal loading** ($\mathbf{R}_{xx} + \delta\mathbf{I}$) before inverting $\mathbf{R}_{xx}$ in Capon MVDR.
    2. **Omitting CA-CFAR Guard Cells or ignoring strong-target masking**: Windowing the 2D Range-Doppler FFT spreads target main-lobe energy across $\pm 1\text{–}2$ adjacent bins; omitting guard cells leaks the target's own shoulders into the noise reference average, raising the threshold and causing self-masking misses. Furthermore, when a high-RCS truck ($+30\text{ dBsm}$) sits next to a pedestrian ($-5\text{ dBsm}$), cell-averaging CA-CFAR blinds the detector to the pedestrian—use **Ordered-Statistic OS-CFAR** ($k$-th percentile of sorted reference cells) instead.
    3. **Forgetting Doppler phase compensation in TDM-MIMO virtual arrays**: Time-Division Multiplexed MIMO cycles through TX0, TX1, TX2 on consecutive chirps to synthesize $N_{\text{tx}} \times N_{\text{rx}}$ virtual channels. On a fast-moving target, radial motion between TX slots injects an extra Doppler phase shift $\Delta\phi_{\text{dop}} = \frac{4\pi v T_c}{\lambda}$ onto virtual TX1/TX2 elements! Always compensate each TX virtual block using the detected 2D-FFT Doppler bin before running Angle-FFT or MUSIC, or your estimated azimuth angle will skew severely.

## Python Simulation: 77 GHz 3D Radar Cube, 2D Range-Doppler FFT & FBSS-MUSIC Super-Resolution

This self-contained script synthesizes an 8-element virtual ULA $77\text{ GHz}$ FMCW radar cube ($B = 1.5\text{ GHz} \Rightarrow 10\text{ cm}$ range resolution). It deliberately places **two targets at the exact same range ($18.0\text{ m}$) and radial velocity ($+6.0\text{ m/s}$) separated in azimuth by only $6^\circ$ ($-3^\circ$ and $+3^\circ$—less than half the $\approx 14.3^\circ$ Rayleigh beamwidth of an 8-element Angle-FFT)**, contrasting conventional Bartlett beamforming against Forward-Backward Spatial-Smoothed MUSIC:

```python
import numpy as np

rng = np.random.default_rng(77)
c, fc = 3e8, 77e9
lam = c / fc
B, Tc, fs = 1.5e9, 40e-6, 6.4e6          # 1.5 GHz sweep in 40 us, 6.4 MS/s complex baseband ADC
S = B / Tc                                # Chirp slope = 37.5 MHz/us
N_rx, N_c, N_s = 8, 64, 256               # 8-element lambda/2 ULA, 64 chirps, 256 fast-time samples

# Targets: (Range m, Velocity m/s, Azimuth deg, Amplitude) -> first two share range & speed, 6 deg apart!
targets = [(18.0, 6.0, -3.0, 1.0), (18.0, 6.0, +3.0, 0.95), (31.5, -9.5, 22.0, 0.8)]

t_fast = np.arange(N_s)[None, None, :] / fs
m_slow = np.arange(N_c)[None, :, None]
ant_idx = np.arange(N_rx)[:, None, None]  # d = lam / 2 => 2*pi*d*sin(theta)/lam = pi*sin(theta)

cube = 0.25 * (rng.standard_normal((N_rx, N_c, N_s)) + 1j * rng.standard_normal((N_rx, N_c, N_s)))
for R0, v0, deg, amp in targets:
    fb = 2.0 * S * R0 / c
    fd = 2.0 * v0 / lam
    phase = 2 * np.pi * (fb * t_fast + fd * m_slow * Tc) + np.pi * np.sin(np.deg2rad(deg)) * ant_idx
    cube += amp * np.exp(1j * phase)

# 1. Windowed 2D Range-Doppler FFT & non-coherent power integration across the 8 array channels
win_2d = np.hanning(N_c)[None, :, None] * np.hanning(N_s)[None, None, :]
rd_cube = np.fft.fftshift(np.fft.fft(np.fft.fft(cube * win_2d, axis=2), axis=1), axes=1)
rd_power = np.mean(np.abs(rd_cube) ** 2, axis=0)

d_bin, r_bin = np.unravel_index(np.argmax(rd_power), rd_power.shape)
range_axis = np.arange(N_s) * (fs / N_s) * c / (2.0 * S)
vel_axis = np.fft.fftshift(np.fft.fftfreq(N_c, d=Tc)) * (lam / 2.0)
print(f"[2D-FFT Peak Cell] Range: {range_axis[r_bin]:.2f} m (true 18.00 m) | Velocity: {vel_axis[d_bin]:.2f} m/s (true 6.00 m/s)")

# 2. Extract slow-time snapshots at r_bin and run L=6 Forward-Backward Spatial Smoothing (FBSS) + MUSIC
snapshots = np.fft.fft(cube, axis=2)[:, :, r_bin]  # shape: (N_rx, N_c)
L_sub = 6
n_sub = N_rx - L_sub + 1
R_fb = np.zeros((L_sub, L_sub), dtype=np.complex128)
J = np.fliplr(np.eye(L_sub))
for k in range(n_sub):
    Xk = snapshots[k : k + L_sub, :]
    Rk = (Xk @ Xk.conj().T) / N_c
    R_fb += 0.5 * (Rk + J @ Rk.conj() @ J) / n_sub

eigvals, eigvecs = np.linalg.eigh(R_fb)
Un = eigvecs[:, : L_sub - 2]  # Noise subspace orthogonal to K=2 close targets

angles = np.linspace(-30.0, 30.0, 601)
a_sub = np.exp(1j * np.pi * np.arange(L_sub)[:, None] * np.sin(np.deg2rad(angles)[None, :]))
a_full = np.exp(1j * np.pi * np.arange(N_rx)[:, None] * np.sin(np.deg2rad(angles)[None, :]))

bartlett_db = 10 * np.log10(np.abs(a_full.conj().T @ rd_cube[:, d_bin, r_bin]) ** 2 + 1e-12)
music_db = 10 * np.log10(1.0 / np.sum(np.abs(Un.conj().T @ a_sub) ** 2, axis=0))
bartlett_db -= np.max(bartlett_db)
music_db -= np.max(music_db)

peaks = [
    angles[i]
    for i in range(1, len(angles) - 1)
    if music_db[i] > music_db[i - 1] and music_db[i] > music_db[i + 1] and music_db[i] > -6.0
]
print(f"[DoA Resolution] 8-Element FFT merges targets at {angles[np.argmax(bartlett_db)]:.1f} deg | FBSS-MUSIC resolves: {np.round(peaks, 2)} deg (true [-3, +3])")
```

## Six-Week Self-Study & Hardware Bench Progression

1. **Weeks 1–2 (FMCW Link Budgets & Fast/Slow-Time Trade-Offs)**: Watch all five modules of TI's **Intro to mmWave Sensing: FMCW Radars** lecture series. Derive why unambiguous velocity $v_{\max} = \frac{\lambda}{4 T_c}$ competes against maximum range, and explore how dual-PRF Chinese Remainder Theorem staggered frames resolve high-speed highway velocity ambiguity.
2. **Weeks 3–4 (2D CA-CFAR / OS-CFAR Detection & Multi-Target Kalman Tracking)**: Read Chapters 6–7 of Mark Richards (*Fundamentals of Radar Signal Processing*), code a 2D CA-CFAR detector in `NumPy`, and feed your detected polar point cloud $(R, v, \theta)$ into an Extended Kalman Filter built from [MIT 6.011](mit-6011-stat-dsp.md).
3. **Weeks 5–6 (Array Beamforming, Capon MVDR & Subspace DoA)**: Work through Chapters 2, 6, and 9 of Van Trees (*Optimum Array Processing*), comparing Chebyshev array tapering, diagonally loaded Capon interference nulling, and MUSIC / ESPRIT. Every spatial steering-vector and covariance concept here transfers directly into [Björnson Multi-Antenna & Massive MIMO](../communications-wireless/bjornson-massive-mimo.md) and [Balanis Phased-Array EM Simulation](../em-rf-antennas/antenna-openems.md).

## Curated Textbooks & Open-Source Radar Ecosystem

- **Texas Instruments Official Training & Link Estimator**: [TI mmWave Radar Overview & Training Series](https://www.ti.com/sensors/mmwave-radar/overview.html) and interactive [TI mmWave Sensing Estimator](https://dev.ti.com/gallery/view/mmwave/mmWaveSensingEstimator/)
- **Open-Source Python Radar DSP & Simulation Toolkits**:
    - UIUC / PreSense open mmWave DSP package: [PreSenseRadar/OpenRadar](https://github.com/PreSenseRadar/OpenRadar) (clean Python implementations of Range-Doppler FFTs, CA-CFAR, Capon MVDR azimuth-elevation heatmaps, and point-cloud clustering)
    - Physics-based Python radar waveform & target simulator: [RadarSimPy Documentation](https://radarsimx.com/radarsimpy/)
- **Authoritative Textbooks**:
    - **Radar Signal Processing Core Text**: Mark A. Richards, *Fundamentals of Radar Signal Processing* (3rd Edition, McGraw-Hill, 2022)—crystal-clear physical dimensional analysis across pulse-Doppler, stretch/dechirp FMCW, CFAR, and Synthetic Aperture Radar (SAR).
    - **Array Processing Reference**: Harry L. Van Trees, *Optimum Array Processing (Part IV of Detection, Estimation, and Modulation Theory)* (Wiley-Interscience)—definitive mathematical treatment of Capon MVDR, adaptive nulling, and subspace super-resolution.
