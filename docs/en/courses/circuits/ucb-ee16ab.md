# UCB EECS 16A & 16B: Designing Information Devices and Systems I & II

> - **Institution & Instructors**: UC Berkeley / Vladimir Stojanovic, Ali Niknejad, Miki Lustig, Anant Sahai, Claire Tomlin, Sayeef Salahuddin, et al.
> - **Prerequisites**: Single-Variable Calculus (MIT 18.01) and introductory Python programming (linear algebra and differential equations are built systematically in-course; pairs brilliantly with MIT 18.06 / 18.03)
> - **Lab & Simulation Stack**: Python (`Jupyter` / `NumPy` / `SciPy`) + `LTspice`/`ngspice` (optional MCU LaunchPad/ESP32 + breadboard sensor & motor kit)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 120–160 hours across the full two-semester sequence (lecture notes, discussion worksheets, and end-to-end Jupyter/SPICE system labs)

## Berkeley's Systems Manifesto: Unifying Linear Algebra, Circuits, Signal Processing, and Control

Traditional curricula keep math, circuits, DSP, and control locked in separate rooms for two years—students invert matrices in freshman fall, bias op-amps in sophomore spring, and wait until junior or senior year to see how an analog front-end, an ADC, and a linear-algebraic reconstruction or state-space controller work together. UC Berkeley's **EECS 16A & 16B** demolished those silos: **every single mathematical theorem and circuit block is motivated by—and immediately deployed inside—a working cyber-physical information device.**

## EECS 16A: Linear Algebra × Analog Sensing Front-Ends × Inverse Problems

16A revolves around three end-to-end hardware-algorithm design modules:

1. **Computational Single-Pixel Imaging**
   Models optical mask projection `y = Hx` to motivate Gaussian elimination, span, rank, matrix conditioning, and why structured Hadamard masks dramatically outperform naive pixel-by-pixel raster scans under sensor readout noise.
2. **Resistive & Capacitive Touchscreen Readout Circuits**
   Applies nodal analysis, Thevenin equivalents, switched-capacitor **charge sharing**, and op-amp transimpedance/integrator topologies to turn femtofarad (`fF`) finger-touch capacitance shifts into clean rail-to-rail analog voltages.
3. **Acoustic / GPS Positioning via Cross-Correlation & Least Squares**
   Uses inner products, pseudo-random Gold-code matched filtering, orthogonal projections, and overdetermined least squares (`x̂ = (AᵀA)⁻¹Aᵀb`) to triangulate 3D receiver coordinates from noisy multi-beacon time-difference-of-arrival (TDOA) waveforms.

## EECS 16B: Differential Equations × CMOS Dynamics × SVD/PCA × State-Space Control

16B introduces continuous/discrete dynamics and feedback, culminating in **SIXTRAC**, a voice-commanded autonomous wheeled robot:

1. **CMOS Transistor Transients, Phasors, and Active Filters**
   Derives digital gate `RC` switching delay and energy dissipation from first-order ODEs, then transitions to sinusoidal phasors, complex transfer functions, Bode plots, and analog front-end filter synthesis.
2. **System Identification, State-Space Linearization, Controllability, and LQR**
   Open-loop wheeled robots veer wildly due to motor mismatch and friction. 16B teaches you to collect wheel-encoder data, identify discrete state-space dynamics `x[k+1] = A x[k] + B u[k]` via least squares, test the controllability matrix rank `[B, AB, ..., Aⁿ⁻¹B]`, linearize nonlinear dynamics around operating trajectories via Jacobians, and stabilize closed-loop tracking via eigenvalue pole placement and Linear Quadratic Regulators (LQR).
3. **Singular Value Decomposition (SVD), PCA, and Real-Time Voice Classification**
   Captures microphone waveforms through an analog preamplifier/filter chain, computes spectral DFT features, and projects high-dimensional audio frames onto a low-dimensional **SVD / Principal Component Analysis (PCA)** subspace to classify spoken navigation commands cleanly.

## Verified Open Resources & Reference Repo

- **UC Berkeley EECS 16A Official Course Portal (textbook-quality PDF lecture notes, discussion worksheets, past exams & Jupyter lab archives)**: <https://eecs16a.org/>
- **UC Berkeley EECS 16B Official Course Portal**: <https://eecs16b.org/>
- **Structured Two-Semester Study Notes, Solutions & Python Labs Reference Repository**: <https://github.com/appleweiping/ucb-ee16ab>
- **Scientific Python Stack (`NumPy` / `SciPy` / `Jupyter`)**: <https://scipy.org/>

## Self-Study Execution Plan (With or Without Custom Bench Hardware)

Berkeley's self-contained PDF **Course Notes** (over 40 polished chapters across 16A and 16B) read better than most commercial textbooks:

- **How to Pair with MIT 18.06 + 6.002**: If you have already completed **MIT 18.06** and **MIT 6.002**, skip basic row-reduction and resistor-divider chapters and jump straight into **16A/16B's system integration modules and Jupyter notebooks** (capacitive charge-sharing front-ends, GPS Gold-code correlation, least-squares System ID, state-space pole placement, and SVD audio classification). It is the fastest way to fuse isolated math and circuit theory into systems engineering fluency.
- **Replicating the Labs Without Campus Kits**: Imaging tomography, GPS trilateration, and SVD voice recognition run 100% natively in Python Jupyter using your laptop microphone. Touchscreen charge-redistribution and active audio filters replicate cleanly in `LTspice`, while the 16B wheeled-car state-space controller includes full discrete-time Python dynamics simulators (and ports effortlessly to any inexpensive ESP32/STM32 dual-encoder robot chassis).
