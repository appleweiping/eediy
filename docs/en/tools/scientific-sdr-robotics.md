# Scientific Computing, Software-Defined Radio & Robotics Stack

A decade ago, DSP, communications, control theory, and convex optimization labs were almost universally locked inside proprietary MATLAB and Simulink toolboxes. Today, **the open-source Python scientific stack and modern robotics simulators cover every single mathematical and physical workflow cleanly—while bridging directly to C++, PyTorch, and embedded hardware**.

---

## 1. Replacing MATLAB Toolboxes with Four Core Python Packages

Create a clean Python 3.12 virtual environment (`uv` or `conda`) and install the four foundational libraries:

```bash
pip install numpy scipy matplotlib jupyter cvxpy control
```

1. **`NumPy` + `SciPy` (`scipy.signal`, `scipy.fft`, `scipy.linalg`)**:
    - Powers [MIT 18.06](../courses/math-physics/mit-1806.md), [MIT RES.6-007 & UCB EE 120](../courses/signals-comms/mit-res6007.md), and [UCB EE 123 DSP](../courses/signals-comms/mit-res6008-ee123.md).
    - Use `scipy.signal.remez` for Parks-McClellan equiripple FIR synthesis, `sosfilt` (cascaded second-order sections—never use high-order direct-form `ba` polynomials in floating/fixed point!), and `welch` for spectral estimation.
2. **`CVXPY` (maintained by Stephen Boyd's group at Stanford)**:
    - The native modeling language of [Stanford EE 364A Convex Optimization](../courses/math-physics/stanford-ee364a.md). Translate paper objective functions and convex constraints almost verbatim into 10 lines of Python to solve LPs, QPs, SOCPs, and SDPs via Clarabel/OSQP/SCS—ideal for Chebyshev filter design, antenna array beamforming, and model-predictive control.
3. **`python-control` (maintained by Richard Murray's group at Caltech)**:
    - Built for [Control Bootcamp & MIT 6.302](../courses/control-robotics/brunton-control-6302.md). Supports transfer functions (`ct.tf`), state-space models (`ct.ss`), root-locus/Bode/Nyquist stability margins (`ct.margin`), and one-line continuous/discrete Riccati solvers (`ct.lqr`, `ct.lqe`).

---

## 2. Software-Defined Radio (SDR): `PySDR` + `GNU Radio` + `RTL-SDR`

Too many students pass a theoretical communications exam without ever watching a real QPSK constellation spin under carrier frequency offset.

- **Zero-Hardware Baseband Loop**: Generate complex baseband $I/Q$ samples ($s[n] = I[n] + jQ[n]$) in Python, inject multipath fading, AWGN, and local-oscillator offset $\Delta f$, and implement a **root-raised-cosine matched filter + Costas carrier-recovery loop + Gardner timing recovery** from scratch for [MIT 6.02](../courses/signals-comms/mit-602-6450.md) and [Razavi RF & PySDR](../courses/em-rf-power/razavi-rf-pysdr.md).
- **Live Over-the-Air Capture with a $30 `RTL-SDR`**: Install `pyrtlsdr` or **[GNU Radio](https://www.gnuradio.org/)**, plug in an RTL-SDR dongle, and pull live 2.4 MS/s IQ streams straight into Jupyter—demodulating commercial FM stereo multiplex broadcasts (`~100 MHz`), `1090 MHz` ADS-B aircraft transponders, or NOAA weather-satellite passes.

---

## 3. Nonlinear Dynamics, Optimal Control & SLAM: `Drake` + `MuJoCo` + `ROS 2`

For [MIT 6.832 Underactuated Robotics](../courses/control-robotics/mit-6832.md) and [ETHZ Autonomous Mobile Robots](../courses/control-robotics/ethz-amr-ros2.md):

- **[Drake](https://drake.mit.edu/) (MIT Russ Tedrake & Toyota Research Institute)**: Purpose-built for multibody dynamics, sum-of-squares (SOS) Lyapunov region-of-attraction verification, direct-collocation trajectory optimization, and real-time MPC. Installs with `pip install drake` and renders interactive 3D visualizations in browser Meshcat.
- **[MuJoCo](https://mujoco.org/) (DeepMind)**: Fast, contact-accurate physics simulation (`pip install mujoco`) ideal for testing whole-body LQR/MPC and reinforcement-learning controllers.
- **[ROS 2 (Jazzy / Humble)](https://docs.ros.org/)**: The standard robotics middleware for practicing wheel/LiDAR odometry, EKF and particle-filter SLAM, and Nav2 path planning on Ubuntu / WSL2 before deploying onto physical differential-drive or quadruped hardware.

---

## Primary References

- **CVXPY**: [cvxpy.org](https://www.cvxpy.org/)
- **Python Control Systems Library**: [python-control.readthedocs.io](https://python-control.readthedocs.io/)
- **PySDR Interactive SDR & DSP Textbook**: [pysdr.org](https://pysdr.org/)
- **GNU Radio**: [gnuradio.org](https://www.gnuradio.org/)
- **MIT Drake**: [drake.mit.edu](https://drake.mit.edu/)
- **ROS 2 Documentation**: [docs.ros.org](https://docs.ros.org/)
