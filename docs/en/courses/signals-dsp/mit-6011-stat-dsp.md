# MIT 6.011: Signals, Systems and Inference (Statistical DSP, Wiener & Kalman)

> - **Institution & Instructors**: MIT (Alan V. Oppenheim & George C. Verghese)
> - **Prerequisites**: Signals & Systems ([MIT RES.6-007](mit-res6007.md)), Probability & Random Variables ([MIT 6.041](../math-physics/mit-6041.md)), Linear Algebra ([MIT 18.06](../math-physics/mit-1806.md))
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy.signal`, `SciPy.linalg`, `Matplotlib`), Jupyter Notebook
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 75–95 hours (24 MIT OCW lecture notes + textbook chapters + 5 PSD estimation, Wiener, & Kalman simulation projects)

## Course Positioning: From Deterministic Waveforms to Optimal Inference Under Noise

In introductory courses like [MIT RES.6-007](mit-res6007.md) and [MIT RES.6-008](mit-res6008-ee123.md), unwanted interference is usually modeled as an out-of-band sinusoid that a steep low-pass filter can slice away cleanly. Real hardware systems rarely offer such luxury: thermal Johnson-Nyquist noise in op-amps, multipath scatter in wireless receivers, muscle artifacts in ECG electrodes, and MEMS gyroscope bias drift **overlap directly in frequency with your desired signal**—and none of them can be written down as deterministic functions of time. They are **stochastic processes**.

Co-developed over decades at MIT by **Alan V. Oppenheim** and **George C. Verghese**, **MIT 6.011 (Signals, Systems and Inference)** is the senior-level bridge uniting deterministic LTI transforms, state-space dynamics, and probabilistic estimation. Working through 6.011 resolves three foundational engineering questions:

- Since stationary noise has infinite total energy over $(-\infty, +\infty)$ and therefore possesses no classical Fourier transform, how is **Power Spectral Density (PSD)** rigorously defined, propagated through LTI filters, and estimated from finite sample records?
- When signal and noise share the same passband, how does the **Orthogonality Principle** yield causal and non-causal **Wiener filters** that minimize mean-square estimation error?
- When dynamics are non-stationary or multi-state, how does stationary frequency-domain Wiener filtering generalize naturally into the recursive discrete-time **Kalman predictor-corrector loop**?

## Core Syllabus & Inference Architecture

| Module | Core Mathematical Equations & Intuition | Real-World Engineering Applications |
| :--- | :--- | :--- |
| **WSS Processes & Power Spectral Density** | Wide-Sense Stationary autocorrelation $R_{xx}[m] = \mathbb{E}[x[n+m]x^*[n]]$, **Wiener-Khinchin Theorem** $S_{xx}(e^{j\Omega}) = \mathcal{F}\{R_{xx}[m]\} \ge 0$, LTI propagation $S_{yy} = |H|^2 S_{xx}$ | Oscillator phase-noise integration, ADC quantization noise floors, op-amp total RMS noise budgets |
| **Non-Parametric PSD Estimation** | Raw periodogram variance inconsistency ($\text{Var}\{\hat{S}\} \approx S^2$ fails to shrink as $N \to \infty$!), **Welch overlapped windowed averaging** resolution-vs-variance trade-off | Vibration fault diagnostics, weak narrowband carrier detection, biomedical EEG/ECG spectral analysis |
| **LMMSE & Wiener Filtering** | Orthogonality principle $\mathbb{E}[e \cdot \mathbf{x}^H] = \mathbf{0}$, Toeplitz FIR Wiener-Hopf normal equations $\mathbf{R}_{xx}\mathbf{h} = \mathbf{r}_{dx}$, non-causal $S_{dx}/S_{xx}$ vs. **causal spectral factorization** | Acoustic echo cancellation (AEC), linear channel equalization, image motion-blur deconvolution |
| **State-Space & Kalman Filtering** | State evolution $\mathbf{x}_{k+1} = \mathbf{A}\mathbf{x}_k + \mathbf{B}\mathbf{u}_k + \mathbf{w}_k$, white innovations sequence, recursive **Predictor-Corrector** covariance updates | GNSS/IMU navigation fusion, radar target tracking, [LQG state-space control](../control-systems/brunton-control-bootcamp.md) |

## Three Statistical Signal Processing Pitfalls in Practice

!!! warning "Three Classic Mistakes in Spectral Estimation and Optimal Filtering"
    1. **Estimating noise PSD via a single unaveraged FFT (`abs(fft(x))**2 / N`)**: A raw single-record periodogram is an **inconsistent estimator**—for Gaussian white noise, the standard deviation at every frequency bin equals $100\%$ of the true PSD value regardless of whether $N = 1{,}024$ or $N = 10{,}000{,}000$! Increasing $N$ packs noisy spikes closer together without ever smoothing them out. Always use **Welch's method (`scipy.signal.welch`)** to slice the record into $K$ 50%-overlapped Hann-windowed segments, trading a $K$-fold wider main lobe for a $K$-fold drop in spectral variance.
    2. **Deploying the non-causal Wiener formula $H_{\text{nc}}(e^{j\Omega}) = \frac{S_{dx}(e^{j\Omega})}{S_{xx}(e^{j\Omega})}$ in a real-time loop**: Inverting $H_{\text{nc}}(e^{j\Omega})$ generally produces a two-sided impulse response requiring future samples ($n < 0$), restricting it to offline batch post-processing. Real-time streaming firmware must either solve the finite-tap causal **FIR Wiener-Hopf Toeplitz system** or perform **minimum-phase spectral factorization** $S_{xx}(z) = \sigma_v^2 M(z)M(z^{-1})$—whitening observations first via $1/M(z)$ and projecting $[S_{dx}(z) / (\sigma_v^2 M(z^{-1}))]_+$ onto causal poles.
    3. **Updating Kalman error covariance with the naive subtraction $(I - K_k C)P_{k|k-1}$**: Over thousands of single-precision embedded steps, floating-point cancellation can destroy symmetry or positive-definiteness of $P_{k|k}$, destabilizing the filter gain. Production navigation and flight controllers use the symmetric positive-definite **Joseph stabilized form**: $P_{k|k} = (I - K_k C)P_{k|k-1}(I - K_k C)^T + K_k R K_k^T$ (or square-root Cholesky/QR factorizations).

## Python Verification: Causal FIR Wiener-Hopf Filter & Discrete Kalman Tracker

This standalone Python benchmark demonstrates both pillars of MIT 6.011 Chapters 10–12: (A) solving the $O(M^2)$ Toeplitz Wiener-Hopf equations via Levinson recursion (`scipy.linalg.solve_toeplitz`) to extract a resonant stochastic process buried inside overlapping colored noise; and (B) running a Joseph-stabilized discrete-time constant-velocity Kalman predictor-corrector that recovers both noisy position and unmeasured latent velocity:

```python
import numpy as np
from scipy import linalg, signal

rng = np.random.default_rng(2026)

# === Part A: 16-Tap Causal FIR Wiener-Hopf Filter in Overlapping Colored Noise ===
N = 6000
d = signal.lfilter([0.15], [1.0, -1.6, 0.85], rng.standard_normal(N))   # Desired narrowband AR(2) process
v = signal.lfilter([0.8, -0.6], [1.0], rng.standard_normal(N))          # High-pass colored interference
x = d + v                                                               # Noisy observation x[n]

M = 16
lags = np.arange(M)
r_xx = np.array([np.mean(x[k:] * x[: N - k]) for k in lags])
r_dx = np.array([np.mean(d[k:] * x[: N - k]) for k in lags])
h_wiener = linalg.solve_toeplitz(r_xx, r_dx)
d_hat = signal.lfilter(h_wiener, [1.0], x)
in_snr = 10 * np.log10(np.var(d) / np.var(v))
out_snr = 10 * np.log10(np.var(d[100:]) / np.var(d[100:] - d_hat[100:]))
print(f"[Causal FIR Wiener] Input SNR: {in_snr:.2f} dB -> Filtered Output SNR: {out_snr:.2f} dB")

# === Part B: Discrete-Time Constant-Velocity Kalman Predictor-Corrector ===
dt, steps = 0.05, 400
A = np.array([[1.0, dt], [0.0, 1.0]])          # State vector: [position; velocity]
C = np.array([[1.0, 0.0]])                     # Position-only noisy sensor
Q = np.array([[1e-4, 0.0], [0.0, 4e-2]])       # Process acceleration covariance
R = np.array([[0.64]])                         # Measurement variance (sigma = 0.80 m)

x_true, x_est = np.zeros((steps, 2)), np.zeros((steps, 2))
state = np.array([0.0, 2.5])                   # True initial state: 0 m, 2.5 m/s
x_hat = np.array([0.0, 0.0])                   # Blind initial guess (zero velocity)
P = np.diag([2.0, 5.0])

for k in range(steps):
    state = A @ state + rng.multivariate_normal([0.0, 0.0], Q)
    y_meas = float((C @ state)[0] + rng.normal(0.0, np.sqrt(R[0, 0])))
    # 1. Time Update (Predict)
    x_pred = A @ x_hat
    P_pred = A @ P @ A.T + Q
    # 2. Measurement Update (Correct with Joseph stabilized covariance)
    S_inn = C @ P_pred @ C.T + R
    K_gain = (P_pred @ C.T) @ np.linalg.inv(S_inn)
    x_hat = x_pred + K_gain[:, 0] * (y_meas - float((C @ x_pred)[0]))
    I_KC = np.eye(2) - K_gain @ C
    P = I_KC @ P_pred @ I_KC.T + K_gain @ R @ K_gain.T
    x_true[k], x_est[k] = state, x_hat

pos_rmse = np.sqrt(np.mean((x_true[50:, 0] - x_est[50:, 0]) ** 2))
vel_rmse = np.sqrt(np.mean((x_true[50:, 1] - x_est[50:, 1]) ** 2))
print(f"[Kalman Tracker] Raw Sensor σ=0.800 m -> Position RMSE: {pos_rmse:.3f} m | Latent Velocity RMSE: {vel_rmse:.3f} m/s")
```

## Eight-Week Self-Study Roadmap

1. **Weeks 1–2 (State-Space Modes & Deterministic Autocorrelation)**: Read Chapters 1–6 of Oppenheim & Verghese (*Signals, Systems and Inference*) alongside the MIT OCW 6.011 lecture notes, reviewing modal reachability/observability and energy/power autocorrelation properties.
2. **Weeks 3–5 (WSS Random Processes, Welch PSD & LMMSE / Wiener Filtering)**: Study Chapters 7–11. Derive the Hilbert-space orthogonality principle $\mathbb{E}[(d - \hat{d})\mathbf{x}^T] = \mathbf{0}$ from scratch, and sweep `nperseg` in `scipy.signal.welch` to watch main-lobe spectral resolution trade off directly against estimator variance.
3. **Weeks 6–8 (Spectral Factorization, Kalman Filtering & Hypothesis Detection)**: Master causal whitening Wiener synthesis, the discrete-time Kalman recursion, and Neyman-Pearson likelihood-ratio hypothesis testing (Receiver Operating Characteristic ROC curves)—forming the direct statistical foundation for [FMCW Radar CFAR Target Detection](fmcw-radar-array-dsp.md) and [MIT 6.450 Matched-Filter Receivers](../communications-wireless/mit-602-6450.md).

## Curated Textbooks & Open Courseware Links

- **MIT OpenCourseWare Portal**: [MIT 6.011 Introduction to Communication, Control, and Signal Processing (Spring 2010)](https://ocw.mit.edu/courses/6-011-introduction-to-communication-control-and-signal-processing-spring-2010/) (complete set of 24 detailed lecture-note chapters, problem sets, quizzes, and lab specifications)
- **Official Companion Textbook**: Alan V. Oppenheim & George C. Verghese, *Signals, Systems and Inference* (Pearson, 2015)—refined directly from MIT 6.011's course notes with exceptional geometric clarity.
- **Graduate Statistical DSP References**:
    - Steven M. Kay, *Fundamentals of Statistical Signal Processing, Vol. I: Estimation Theory & Vol. II: Detection Theory* (Prentice Hall)—the industry reference for Cramér-Rao Lower Bounds (CRLB), Maximum Likelihood estimation, and Generalized Likelihood Ratio Tests (GLRT).
    - Monson H. Hayes, *Statistical Digital Signal Processing and Modeling* (Wiley)—excellent self-study coverage of Levinson-Durbin recursion, AR/ARMA parametric spectral modeling, and adaptive LMS/RLS filtering.
- **Computational Reference**: [SciPy Spectral Analysis (`scipy.signal.welch` / `csd`)](https://docs.scipy.org/doc/scipy/reference/signal.html#spectral-analysis)
