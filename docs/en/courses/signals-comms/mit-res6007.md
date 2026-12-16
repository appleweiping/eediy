# MIT RES.6-007 & UCB EE 120: Signals and Systems

> - **Institution & Instructors**: MIT (Alan V. Oppenheim) & UC Berkeley (Babak Ayazifar / Miki Lustig)
> - **Prerequisites**: Single/Multivariable Calculus, Ordinary Differential Equations, Complex Numbers, Introductory Linear Algebra
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy.signal`, `Matplotlib`), Jupyter Notebook
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 70–90 hours (26 video lectures + 10 problem sets + 5 Python computational labs)

## Why Pair MIT RES.6-007 with UC Berkeley EE 120?

Across electrical and computer engineering, **Signals and Systems** is the shared mathematical operating system underneath RF transceivers, digital signal processing, feedback control, acoustics, and medical imaging. Once a physical subsystem can be approximated as **Linear and Time-Invariant (LTI)**—whether it is a passive RLC filter, an op-amp feedback stage, a room impulse response, or a multipath wireless channel—complex exponentials `e^(st)` and `e^(jωn)` act as its eigenfunctions. That single structural property unlocks convolution, Fourier analysis, sampling theory, and Laplace/Z-plane pole-zero design.

Taken alone, MIT **RES.6-007** offers Alan V. Oppenheim's legendary 26 chalkboard lectures recorded at MIT: unmatched physical intuition and crystal-clear graphical derivations, yet pre-dating modern interactive computing labs. UC Berkeley **EE 120** (led by Babak Ayazifar and Miki Lustig) complements Oppenheim perfectly with mathematically rigorous problem sets—especially on Region of Convergence (ROC) edge cases—and modern Jupyter/Python labs working directly on real audio, image, and modulation waveforms. Combining **Oppenheim's chalkboard lectures** with **Berkeley's Python notebooks** gives self-learners both deep theoretical intuition and hands-on computational fluency.

## Core Technical Pillars

| Module | Mathematical Machinery & Physical Meaning | Downstream Engineering Payoff |
| :--- | :--- | :--- |
| **Time-Domain LTI Models** | Impulse response `h(t)` / `h[n]`, CT/DT convolution, causality, BIBO stability (`L1` / `l1` integrability) | Channel equalization, FIR filter tapped-delay hardware |
| **The Four Fourier Transforms** | CTFS, CTFT, DTFS, DTFT; time-frequency duality; Parseval's theorem; group delay `τ_g(ω)` | Spectrum analyzer measurements, dispersion & phase distortion |
| **Sampling & Reconstruction** | Dirac impulse-train modulation, spectral replication, Nyquist criterion, aliasing, zero-order hold (ZOH) | ADC anti-aliasing front-ends, DAC sinc-droop compensation |
| **Laplace & Z-Transforms** | Pole-zero geometry, Region of Convergence (ROC), causal stability criteria, closed-loop root migration | Op-amp frequency compensation, digital IIR control loops |

## Engineering Pitfalls & Self-Study Strategy

### 1. Train Geometric Pole-Zero Intuition Instead of Brute-Force Integrals
Beginners routinely burn dozens of hours evaluating piecewise convolution integrals by hand while missing the structural point. Follow Oppenheim's graphical approach in Lectures 8–15 and 20–25: treat the frequency contour (`s = jω` in continuous time, or the unit circle `z = e^(jω)` in discrete time) as a rubber-sheet trajectory walking past poles and zeros. When the contour passes near a pole, magnitude peaks and phase swings sharply; near a zero, magnitude notches out. By the end of the course, you should be able to sketch the Bode magnitude and phase trends of a second-order notch or resonant stage directly from its pole-zero diagram in seconds.

!!! warning "Classic Hardware Trap: Discrete-Time Frequency Periodicity & Aliasing"
    Continuous radian frequency `ω` (`rad/s`) runs from `-∞` to `+∞`, whereas discrete-time radian frequency `Ω` (`rad/sample`) wraps every `2π`, hitting the Nyquist limit at `Ω = π` (`f_s / 2`). Once an out-of-band switching spur or interference tone above `f_s / 2` enters an ADC without an **analog anti-aliasing filter** ahead of the sampler, its energy folds irreversibly into your digital baseband. No digital filter—no matter how sharp—can separate aliased interference from true in-band signal after sampling.

### 2. Verify Analog-to-Discrete Discretization in Python
After studying Laplace, sampling, and Z-transforms, bridge continuous physics and discrete sequences in `SciPy`—for instance, inspecting how Zero-Order Hold (ZOH) discretization maps `s`-plane poles into the unit disk `|z| < 1` while introducing high-frequency phase lag:

```python
import numpy as np
from scipy import signal

# 2nd-order analog Butterworth anti-aliasing filter (fc = 1 kHz) discretized at fs = 10 kHz
b_analog, a_analog = signal.butter(2, 2 * np.pi * 1000, btype="low", analog=True)
sys_c = signal.lti(b_analog, a_analog)
sys_d = sys_c.to_discrete(dt=1e-4, method="zoh")

w, h_d = signal.freqz(sys_d.num, sys_d.den, worN=2048, fs=10000)
idx_1k = np.argmin(np.abs(w - 1000))
print(f"Gain at 1 kHz: {20 * np.log10(np.abs(h_d[idx_1k])):.2f} dB, Poles: {np.roots(sys_d.den)}")
```

### 3. Recommended Study Sequence
1. **Weeks 1–3 (Time Domain & Fourier Framework)**: Watch MIT RES.6-007 Lectures 1–13 alongside Chapters 1–5 of Oppenheim & Willsky. Build a single unified comparison sheet comparing CTFS, CTFT, DTFS, and DTFT—focusing on how periodicity in one domain forces discretization in the dual domain.
2. **Weeks 4–5 (Sampling, Aliasing & Modulation)**: Watch Lectures 14–19 and complete UCB EE 120 labs on audio decimation/aliasing and quadrature amplitude modulation (QAM) carrier recovery.
3. **Weeks 6–7 (Laplace, Z-Plane & Linear Feedback)**: Watch Lectures 20–26. Pay meticulous attention to why an algebraic rational function `X(z)` is meaningless without its **ROC** (right-sided causal vs. left-sided anti-causal vs. two-sided non-causal stable), setting up a rock-solid foundation for DSP and feedback control.

## Curated Resources & Reference Repositories

- **MIT OpenCourseWare Portal**: [MIT RES.6-007 Signals and Systems (Spring 2011)](https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/) (full 26-lecture video series, lecture notes, problem sets, and worked solutions)
- **UC Berkeley Course Portal**: [UCB EE 120 Signals and Systems](https://ee120.eecs.berkeley.edu/) and [UCB EECS EE 120 Course Archive](https://www2.eecs.berkeley.edu/Courses/EE120/)
- **Companion Open-Source Study & Lab Repositories**:
    - MIT 6.007 structured notes & Python verification scripts: [appleweiping/mit-6007-signals](https://github.com/appleweiping/mit-6007-signals)
    - UCB EE 120 problem set companions & Jupyter labs: [appleweiping/ucb-ee120-signals](https://github.com/appleweiping/ucb-ee120-signals)
- **Primary Textbook**: Alan V. Oppenheim and Alan S. Willsky with S. Hamid Nawab, *Signals and Systems* (2nd Edition, Prentice Hall). Use the end-of-chapter *Basic Problems with Answers* for fast concept calibration before tackling 3–4 *Advanced Problems* per chapter.
