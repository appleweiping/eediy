# MIT RES.6-007 & UCB EE 120: Signals and Systems

> - **Institution & Instructors**: MIT (Alan V. Oppenheim) & UC Berkeley (Babak Ayazifar / Miki Lustig)
> - **Prerequisites**: Single & Multivariable Calculus, Differential Equations ([MIT 18.03](../math-physics/mit-1803.md)), Complex Algebra, Introductory Linear Algebra ([MIT 18.06](../math-physics/mit-1806.md))
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy.signal`, `Matplotlib`), Jupyter Notebook
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 70–90 hours (26 chalkboard video lectures + 10 problem sets + 5 Python computational labs)

## Course Positioning: Why Pair MIT RES.6-007 with UC Berkeley EE 120?

Across electrical and computer engineering, **Signals and Systems** provides the common mathematical language linking circuit differential equations to [Digital Signal Processing](mit-res6008-ee123.md), [Digital Communications](../communications-wireless/mit-602-6450.md), and [Classical Feedback Control](../control-systems/douglas-mit-6302.md). Whenever a physical subsystem behaves approximately as a **Linear Time-Invariant (LTI)** operator—whether an RLC filter, an op-amp feedback stage, an acoustic enclosure, or a line-of-sight multipath link—complex exponentials $e^{st}$ and $e^{j\Omega n}$ act as its eigenfunctions. Exciting an LTI system with a complex exponential simply scales it by a complex eigenvalue $H(s)$ or $H(z)$, unlocking convolution, Fourier spectral decomposition, Nyquist sampling theory, and pole-zero transfer-function synthesis.

Studying these two open university offerings side by side closes the gap between chalkboard intuition and computational practice:

1. **MIT RES.6-007 (Alan V. Oppenheim)**: Preserves 26 full chalkboard lectures recorded at MIT by the lead author of the standard textbook. Oppenheim builds strong graphical intuition for flip-and-slide convolution, modulation sidebands, and pole-zero rubber-sheet geometry, though the archival course predates modern Python lab notebooks.
2. **UC Berkeley EE 120 (Babak Ayazifar & Miki Lustig)**: Renowned for mathematically tight problem sets—particularly around bilateral Laplace/Z-transform Region of Convergence (ROC) edge cases, causality, and BIBO stability proofs—paired with modern Jupyter/Python labs covering audio decimation, image spatial filtering, ECG denoising, and quadrature amplitude modulation (QAM).

Combining **Oppenheim's graphical derivations** with **Berkeley's Python verification labs** equips self-learners with both analytical clarity and hands-on simulation fluency.

## Core Technical Pillars & Downstream Payoffs

| Module | Mathematical Machinery & Physical Meaning | Downstream Engineering Payoff |
| :--- | :--- | :--- |
| **Time-Domain LTI Analysis** | Impulse response $h(t)$ / $h[n]$, continuous & discrete convolution, causality, BIBO stability ($\|h\|_1 < \infty$) | Channel impulse identification, FIR tapped-delay hardware architectures |
| **The Four Fourier Transforms** | CTFS, CTFT, DTFS, DTFT time-frequency duality; Parseval energy theorem; group delay $\tau_g(\omega) = -\frac{d\angle H(j\omega)}{d\omega}$ | Spectrum analyzer interpretation, wideband pulse dispersion & phase distortion |
| **Sampling & Reconstruction** | Impulse-train modulation, spectral replication, Nyquist-Shannon theorem, aliasing, Zero-Order Hold (ZOH) $\text{sinc}$ droop | ADC analog anti-aliasing front-end budgets, DAC inverse-$\text{sinc}$ equalization |
| **Laplace & Z-Transforms** | $s$-plane & $z$-plane pole-zero geometry, Region of Convergence (ROC) topology, ZOH vs. Tustin bilinear discretization | Op-amp frequency compensation, digital IIR filters & discrete control loops |

## Engineering Pitfalls & Self-Study Strategy

### 1. Build Geometric Pole-Zero Intuition Instead of Brute-Force Integrals

Self-learners routinely burn dozens of hours evaluating tedious piecewise convolution integrals or fourth-order partial-fraction expansions while missing the structural point. Follow Oppenheim's graphical vector method in Lectures 8–15 and 20–25: treat the frequency evaluation contour (the imaginary axis $s = j\omega$ in continuous time, or the unit circle $z = e^{j\Omega}$ in discrete time) as a probe walking past poles and zeros. Passing close to a pole creates a resonant magnitude peak and rapid phase swing; passing near a zero carves out an attenuation notch.

By the end of the course, you should be able to sketch the Bode magnitude and phase trends of a second-order notch filter, resonator, or all-pass phase equalizer directly from its pole-zero plot in seconds—and explain why **an algebraic rational expression like $X(z) = \frac{1}{1 - a z^{-1}}$ is incomplete without its ROC** ($|z| > |a|$ yielding a right-sided causal sequence versus $|z| < |a|$ yielding a left-sided anti-causal sequence).

!!! warning "Classic Hardware Trap: Discrete Frequency $2\pi$-Periodicity & Irreversible Aliasing"
    Continuous radian frequency $\omega$ ($\text{rad/s}$) extends across $(-\infty, +\infty)$, whereas discrete-time radian frequency $\Omega = \omega T_s$ ($\text{rad/sample}$) wraps periodically every $2\pi$, reaching the Nyquist folding limit at $\Omega = \pi$ ($f_s / 2$). If switching-regulator ripple or out-of-band RF interference above $f_s / 2$ reaches an ADC pin without sufficient attenuation from a hardware **analog anti-aliasing filter**, its energy folds irreversibly into the digital baseband $[0, f_s / 2]$. Once aliased during sampling, no downstream digital FIR or IIR filter can separate the folded spur from genuine in-band signal.

### 2. Compare Continuous-to-Discrete Discretization Methods in Python

When translating an analog prototype into digital firmware, Zero-Order Hold (ZOH) and Bilinear (Tustin) discretization introduce distinctly different high-frequency magnitude and phase distortions. Test every major transform theorem immediately in `SciPy`:

```python
import numpy as np
from scipy import signal

# Compare ZOH vs. un-prewarped Tustin discretization of a 1.5 kHz 2nd-order analog Butterworth LPF at fs = 10 kHz
fc, fs = 1500.0, 10000.0
b_a, a_a = signal.butter(2, 2 * np.pi * fc, btype="low", analog=True)
sys_c = signal.TransferFunction(b_a, a_a)

sys_zoh = sys_c.to_discrete(dt=1.0 / fs, method="zoh")
sys_tustin = sys_c.to_discrete(dt=1.0 / fs, method="bilinear")

freqs = np.linspace(10.0, fs / 2 - 50.0, 1024)
_, h_a = signal.freqs(b_a, a_a, worN=2 * np.pi * freqs)
_, h_zoh = signal.freqz(sys_zoh.num, sys_zoh.den, worN=freqs, fs=fs)
_, h_tus = signal.freqz(sys_tustin.num, sys_tustin.den, worN=freqs, fs=fs)

idx = np.argmin(np.abs(freqs - fc))
print(f"Analog Prototype @1.5kHz -> Mag: {20*np.log10(np.abs(h_a[idx])):.2f} dB | Phase: {np.angle(h_a[idx], deg=True):.1f} deg")
print(f"ZOH Discrete     @1.5kHz -> Mag: {20*np.log10(np.abs(h_zoh[idx])):.2f} dB | Phase: {np.angle(h_zoh[idx], deg=True):.1f} deg (adds half-sample lag)")
print(f"Bilinear/Tustin  @1.5kHz -> Mag: {20*np.log10(np.abs(h_tus[idx])):.2f} dB | Phase: {np.angle(h_tus[idx], deg=True):.1f} deg (frequency warping)")
```

!!! tip "Two Practical Takeaways Directly Visible in Those Three Output Lines"
    Running this 18-line script reveals two effects that recur throughout downstream courses: (1) **ZOH discretization** injects an extra $-\omega T_s / 2 = -27^\circ$ phase lag at $1.5\text{ kHz}$, which is why slow microcontroller sampling erodes phase margin in [Classical Feedback Control](../control-systems/douglas-mit-6302.md); (2) **un-prewarped Tustin bilinear mapping** compresses the infinite $j\omega$ axis onto $[-\pi, \pi]$, shifting the $-3\text{ dB}$ corner downward—motivating frequency pre-warping $\omega_a = \frac{2}{T_s}\tan(\Omega_d / 2)$ in [MIT RES.6-008 Digital Signal Processing](mit-res6008-ee123.md).

### 3. Seven-Week Structured Study Plan

1. **Weeks 1–3 (Time-Domain LTI & Unified Fourier Table)**: Watch MIT RES.6-007 Lectures 1–13 alongside Chapters 1–5 of Oppenheim & Willsky. Construct a single one-page reference sheet contrasting CTFS, CTFT, DTFS, and DTFT—verifying how periodicity in one domain always forces discrete sampling in the dual domain.
2. **Weeks 4–5 (Sampling, Aliasing & Quadrature Modulation)**: Watch Lectures 14–19 and complete the UCB EE 120 Jupyter notebooks on anti-aliased image downsampling, audio rate conversion, and synchronous I/Q demodulation (observing what happens when local oscillator phase drifts by $90^\circ$).
3. **Weeks 6–7 (Laplace, Z-Plane ROC & Linear Feedback)**: Watch Lectures 20–26 and work through UCB EE 120 midterm/final problems on bilateral Z-transform inversion and closed-loop root migration $\frac{H(s)}{1 + G(s)H(s)}$. From here, step directly into [Stanford EE 261](stanford-ee261.md) for deeper multidimensional Fourier analysis, [MIT RES.6-008 & UCB EE 123](mit-res6008-ee123.md) for practical DSP/SDR, or [MIT 6.011](mit-6011-stat-dsp.md) for random processes and Wiener/Kalman inference.

## Curated Resources & Reference Repositories

- **MIT OpenCourseWare Portal**: [MIT RES.6-007 Signals and Systems (Spring 2011)](https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/) (all 26 restored video lectures, lecture notes, assignments, and worked solutions)
- **UC Berkeley Course Portal & Archive**: [UCB EE 120 Signals and Systems](https://ee120.eecs.berkeley.edu/) and [UCB EECS EE 120 Catalog Archive](https://www2.eecs.berkeley.edu/Courses/EE120/)
- **Companion Open-Source Study & Lab Repositories**:
    - MIT 6.007 structured notes & Python verification scripts: [appleweiping/mit-6007-signals](https://github.com/appleweiping/mit-6007-signals)
    - UCB EE 120 problem-set derivations & Jupyter lab companions: [appleweiping/ucb-ee120-signals](https://github.com/appleweiping/ucb-ee120-signals)
- **Standard Textbook**: Alan V. Oppenheim and Alan S. Willsky with S. Hamid Nawab, *Signals and Systems* (2nd Edition, Prentice Hall). Calibrate core definitions on 8–10 end-of-chapter *Basic Problems with Answers* before tackling 3–4 *Advanced Problems* per chapter.
