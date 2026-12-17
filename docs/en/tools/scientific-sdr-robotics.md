# Scientific Python, SDR & Robotics Simulation Stack (`NumPy/SciPy`, `GNU Radio`, `ROS 2` & `Drake`/`MuJoCo`)

A decade ago, university coursework across signals and systems, digital filter synthesis, wireless communications, convex optimization, and feedback control was almost universally locked inside proprietary MATLAB and Simulink toolboxes. The day your campus license expired, your `.m` and `.slx` projects stopped running—and deploying prototype algorithms onto an embedded Linux board or mobile robot meant rewriting everything from scratch.

Today, **an open-source computational and physical simulation stack—anchored by Scientific Python for mathematical optimization, `PySDR` + `GNU Radio` for live over-the-air radio physics, and `Drake` + `MuJoCo` + `ROS 2` for multibody dynamics and autonomous navigation**—covers every single mathematical workflow cleanly while bridging straight into C++20, PyTorch, and embedded hardware.

---

## 1. Replacing MATLAB Toolboxes with Five Core Python Libraries

Inside your [Ubuntu / WSL2 environment](env-git-makefile.md), bootstrap an isolated Python 3.12 environment in ten seconds using `uv`:

```bash
uv venv ee-sci --python 3.12
source ee-sci/bin/activate
uv pip install numpy scipy matplotlib sympy cvxpy control jupyterlab
```

### 1. Core Roles & Numerical Stability Habits

- **`NumPy` + `SciPy` (`scipy.signal`, `scipy.fft`, `scipy.linalg`)**:
  Powers [MIT 18.06 Linear Algebra](../courses/math-physics/mit-1806.md), [MIT RES.6-007 Signals & Systems](../courses/signals-dsp/mit-res6007.md), and [UCB EE 123 Digital Signal Processing](../courses/signals-dsp/mit-res6008-ee123.md).
  - **The #1 IIR Filter Numerical Rule**: Whenever synthesizing an IIR Butterworth, Chebyshev, or Elliptic filter above 4th order, **never expand polynomial transfer-function coefficients (`output='ba'` with `lfilter`)!** High-degree polynomial roots suffer catastrophic floating-point sensitivity that pushes poles outside the unit circle. **Always request cascaded Second-Order Sections via `sos = scipy.signal.butter(8, 0.1, output='sos')` and filter with `scipy.signal.sosfilt(sos, x)`**—matching the exact biquad structure used on fixed-point ARM CMSIS-DSP and FPGA pipelines.
- **`CVXPY` (maintained by Stephen Boyd's group at Stanford)**:
  The native modeling language of [Stanford EE 364A Convex Optimization](../courses/math-physics/stanford-ee364a.md) and [CMU 16-745 Optimal Control](../courses/control-systems/cmu-16745-optimal-control.md). Translates convex objectives and constraints directly into high-speed conic solvers (`Clarabel`, `OSQP`, `SCS`) for LPs, QPs, SOCPs, and SDPs.
- **`python-control` (maintained by Richard Murray's group at Caltech)**:
  Purpose-built for [Steve Brunton's Control Bootcamp](../courses/control-systems/brunton-control-bootcamp.md). Supports transfer functions (`ct.tf`), state-space realizations (`ct.ss`), Bode/Nyquist stability margins (`ct.margin`), zero-order-hold discretization (`ct.sample_system`), and one-line continuous/discrete Riccati solvers (`ct.lqr`, `ct.lqe`).
- **`SymPy` (Symbolic Algebra Sanity Checking)**: Eliminates sign errors when deriving multi-loop small-signal op-amp transfer functions $H(s)$ or manipulator manipulator Jacobians before numerical simulation.

### 2. Runnable 20-Line `CVXPY` Optimal Minimax FIR Filter Synthesis

Instead of guessing Kaiser window beta parameters, express Chebyshev minimax filter design directly as a convex optimization problem over arbitrary frequency masks:

```python
import cvxpy as cp
import numpy as np

# Synthesize a 31-tap (symmetric half-length M=15) linear-phase lowpass FIR: pass [0, 0.2*pi], stop [0.3*pi, pi]
M = 15
w_grid = np.linspace(0, np.pi, 600)
pass_idx = w_grid <= 0.20 * np.pi
stop_idx = w_grid >= 0.30 * np.pi

# Zero-phase frequency response matrix H(w) = h0 + 2 * sum_{k=1}^M h_k cos(k*w)
A_cos = np.column_stack([np.ones_like(w_grid)] + [2 * np.cos(k * w_grid) for k in range(1, M + 1)])
h_half = cp.Variable(M + 1)
H_resp = A_cos @ h_half

# Bound passband ripple within +-0.02 (~0.17 dB) while minimizing peak stopband attenuation globally!
prob = cp.Problem(
    cp.Minimize(cp.max(cp.abs(H_resp[stop_idx]))),
    [cp.abs(H_resp[pass_idx] - 1.0) <= 0.02],
)
prob.solve()
stop_atten_db = 20 * np.log10(prob.value)
print(f"Optimal Minimax Stopband Attenuation = {stop_atten_db:.2f} dB (Status: {prob.status})")
```

---

## 2. Software-Defined Radio (SDR): `PySDR` + `GNU Radio` + `RTL-SDR`

Far too many students pass written digital communications exams without ever watching a live QPSK constellation spin wildly under local-oscillator carrier frequency offset $\Delta f$—and watching their own carrier-recovery loop snap those spinning clouds into four crisp constellation points.

Pair [MIT 6.02 Digital Communications](../courses/communications-wireless/mit-602-6450.md) and Marc Lichtman's interactive open textbook **[UMD PySDR](../courses/communications-wireless/pysdr-lichtman.md)** with a two-step progression:

1. **Zero-Hardware Baseband Synchronization in Pure Python**:
   Generate complex baseband $I/Q$ samples $x[n] = I[n] + jQ[n]$, inject multipath channels, AWGN, and clock drift, and write **Root-Raised-Cosine (RRC) pulse shaping, a Costas carrier-phase PLL, and polyphase timing recovery** from scratch in 40 lines of NumPy.
2. **Live Over-the-Air RF Capture (`RTL-SDR` / `ADALM-Pluto`)**:
   Plug in a USD 30 **`RTL-SDR Blog V3/V4`** receiver (or full-duplex **`ADALM-Pluto`** transceiver), explore live waterfall spectra in **[GNU Radio Companion](https://www.gnuradio.org/)**, or pull `2.4 MS/s` IQ buffers straight into Python via `pyrtlsdr` or ZeroMQ sockets:

```python
# Core 5-line FM Polar Discriminator demodulating live complex baseband IQ samples into audio
import numpy as np
from scipy import signal

def fm_polar_demodulate(iq_samples: np.ndarray, fs_iq: float = 240e3, fs_audio: int = 48000) -> np.ndarray:
    # Phase difference between consecutive complex samples equals instantaneous frequency deviation d(phi)/dt!
    inst_freq_rad = np.angle(iq_samples[1:] * np.conj(iq_samples[:-1]))
    # Polyphase decimate down to 48 kHz soundcard sample rate
    audio = signal.resample_poly(inst_freq_rad, up=1, down=int(fs_iq // fs_audio))
    return (audio / (np.max(np.abs(audio)) + 1e-9)).astype(np.float32)
```

---

## 3. Multibody Dynamics, Trajectory Optimization & SLAM: `Drake` + `MuJoCo` + `ROS 2`

Modern robotics and optimal control groups converge on three complementary open-source engines:

| Engine / Middleware | Core Algorithmic & Physics Strengths | Anchor Courses & Flagship Projects |
| --- | --- | --- |
| **[MIT Drake](https://drake.mit.edu/)**<br>(MIT Russ Tedrake & Toyota Research Institute) | **Gold standard for model-based optimal control**: automatic differentiation yielding exact analytical $(A, B)$ linearizations, Direct Collocation nonlinear trajectory optimization, Sum-of-Squares (SOS) Lyapunov region-of-attraction proofs, and browser `Meshcat` 3D visualization via `pip install drake` | [MIT 6.832 Underactuated Robotics](../courses/control-systems/mit-6832-underactuated.md) (cart-pole swing-up, Acrobot, bipedal limit cycles, quadrotor MPC) |
| **[MuJoCo](https://mujoco.org/)**<br>(Google DeepMind open-source physics) | **Blazing-fast contact & friction dynamics**: compact C solver (plus GPU-batched `MJX`), `pip install mujoco`, ideal for contact-rich legged locomotion, dexterous manipulation, whole-body MPC, and Sim-to-Real reinforcement learning | [CMU 16-745 Optimal Control](../courses/control-systems/cmu-16745-optimal-control.md), legged impedance & MPC benchmarks |
| **[ROS 2 (Jazzy / Humble)](https://docs.ros.org/)**<br>(Standard robotics middleware) | Real-time DDS publish/subscribe node graphs, strict 3D coordinate transform trees (**`tf2`**), `rviz2` LiDAR/point-cloud visualization, EKF sensor fusion, graph SLAM, and `Nav2` obstacle-avoidance planning | [ETHZ Autonomous Mobile Robots](../courses/robotics-perception/ethz-amr-ros2.md): validate SLAM & path planning in simulation and deploy unchanged onto physical hardware |

!!! tip "Match Ubuntu LTS Releases Cleanly to ROS 2 Distributions"
    Native Debian binary packages for `ROS 2` track specific Ubuntu LTS releases: run **`ROS 2 Jazzy Jalisco` on Ubuntu 24.04 LTS** or **`ROS 2 Humble Hawksbill` on Ubuntu 22.04 LTS**. Whenever your host OS differs, launch the official `osrf/ros:jazzy-desktop-full` container or use `Pixi` / `RoboStack` conda packages so system libraries stay untouched.

---

## Official Documentation & Primary References

- **SciPy Signal Processing Reference**: [docs.scipy.org/doc/scipy/reference/signal.html](https://docs.scipy.org/doc/scipy/reference/signal.html)
- **CVXPY Convex Optimization Documentation**: [cvxpy.org](https://www.cvxpy.org/)
- **Python Control Systems Library**: [python-control.readthedocs.io](https://python-control.readthedocs.io/)
- **PySDR: A Guide to SDR and DSP using Python**: [pysdr.org](https://pysdr.org/)
- **GNU Radio Tutorials & Wiki**: [wiki.gnuradio.org](https://wiki.gnuradio.org/)
- **MIT Drake Multibody Dynamics & Control**: [drake.mit.edu](https://drake.mit.edu/)
- **DeepMind MuJoCo Physics Documentation**: [mujoco.readthedocs.io](https://mujoco.readthedocs.io/)
- **ROS 2 Official Documentation (Jazzy / Humble)**: [docs.ros.org](https://docs.ros.org/)
