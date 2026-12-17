# Stanford EE 369B & UCB EE 123: Medical Imaging, k-Space & Compressed Sensing Reconstruction

> - **Institution & Instructors**: Stanford University (John M. Pauly, EE 369A/B; Dwight G. Nishimura) & UC Berkeley (Miki Lustig, EE 123 / EE 225E)
> - **Prerequisites**: 2D Fourier Transforms & Radon Slice Theorem ([Stanford EE 261](stanford-ee261.md)), Multirate DSP & Wavelets ([UCB EE 123](mit-res6008-ee123.md)), Convex Optimization ([Stanford EE 364A](../math-physics/stanford-ee364a.md))
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy`, `PyWavelets`, `scikit-image`), Berkeley `SigPy` / `BART` MRI reconstruction suites
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 70–95 hours (Stanford medical imaging notes + UCB Lustig sparse MRI notebooks + 4 CT back-projection & FISTA CS-MRI projects)

## Course Positioning: Where Magnetic Field Gradients Compute 2D Fourier Transforms in Hardware

It is easy to think of 2D Fourier transforms and wavelet sparsity as purely software post-processing operations applied to `.png` files already captured by a CMOS camera sensor. Walking into a hospital radiology suite—standing beside a **helical X-ray CT gantry** or a **3.0 Tesla superconducting Magnetic Resonance Imaging (MRI) scanner**—reveals a far deeper marriage of electromagnetics and signal processing:

- In **X-ray Computed Tomography (CT)**, detector arrays measure only 1D line-integral attenuation projections (the Radon transform) around the patient; reconstructing millimeter-accurate internal anatomy relies directly on the **Projection-Slice Theorem** introduced in [Stanford EE 261](stanford-ee261.md) paired with ramp-apodized Filtered Back-Projection (FBP).
- In **MRI**, hydrogen proton spins precessing at the Larmor frequency $\omega_0 = \gamma B_0$ experience linearly varying magnetic field gradients $\mathbf{G}(t) = (G_x, G_y)$. By Faraday induction, **the demodulated complex baseband voltage measured across the RF receiver coil is physically the 2D spatial Fourier transform of the transverse magnetization image $m(x, y)$, evaluated along the spatial-frequency trajectory $\mathbf{k}(t) = \frac{\gamma}{2\pi}\int_0^t \mathbf{G}(\tau)\,d\tau$ ($k$-Space)**!
- Because MRI acquires $k$-space sequentially line by line, scanning a pediatric patient or beating heart at full Nyquist density takes painfully long. Simply skipping 70% of phase-encode lines produces severe fold-over ghosts under linear inverse FFT. In 2007, **Miki Lustig**, **David Donoho**, and **John Pauly** at Stanford pioneered **Compressed Sensing MRI (Sparse MRI)**—combining transform sparsity (wavelets / Total Variation), incoherent variable-density random undersampling, and nonlinear $\ell_1$ convex optimization to accelerate clinical MRI scans by $3\times\text{–}8\times$, a breakthrough now deployed across commercial scanners worldwide.

## From Classical Tomography to Compressed Sensing MRI

| Modality & Paradigm | Forward Measurement Operator $\mathbf{y} = \mathcal{A}(\mathbf{m}) + \mathbf{n}$ | Sampling Geometry & Reconstruction Engine |
| :--- | :--- | :--- |
| **X-Ray CT Tomography** | Radon line integrals $p_\theta(r) = \iint m(x,y)\delta(x\cos\theta + y\sin\theta - r)\,dx\,dy$ | **Projection-Slice Theorem** $\mathcal{F}_1\{p_\theta\}(\rho) = M(\rho\cos\theta, \rho\sin\theta)$; requires $|\rho|$ ramp filtering (Ram-Lak / Shepp-Logan) to cancel $1/\rho$ radial blur (**FBP**) |
| **Full Cartesian MRI** | Gradient integral $\mathbf{k}(t) = \frac{\gamma}{2\pi}\int_0^t \mathbf{G}(\tau)\,d\tau$, $s(t) = \iint m(x,y)e^{-j2\pi(k_x x + k_y y)}\,dx\,dy$ | Nyquist grid spacing sets Field of View $\text{FOV} = \frac{1}{\Delta k}$ (wrap-around limit), while max radius sets spatial resolution $\Delta x = \frac{1}{2 k_{\max}}$; direct 2D IFFT |
| **Compressed Sensing MRI** | Variable-density random phase-encode mask $\mathbf{y} = \mathbf{F}_u \mathbf{m} + \mathbf{n}$ ($M \ll N$, ill-posed underdetermined system) | Three pillars: **Transform sparsity** ($\mathbf{\Psi}\mathbf{m}$ wavelets / TV) + **Incoherent aliasing** (noise-like PSF sidelobes) + **Iterative $\ell_1$ proximal solvers (ISTA / FISTA / ADMM)** |
| **Parallel Multi-Coil MRI** | Phased-array coil sensitivity spatial encoding $\mathbf{y}_c = \mathbf{F}_u(\mathbf{S}_c \odot \mathbf{m})$ | Joint coil-sensitivity estimation & compressed sensing (**SENSE**, **GRAPPA**, and Lustig's **ESPIRiT** eigenvalue calibration) |

## Three Practical Pitfalls in $k$-Space & Compressed Sensing Reconstruction

!!! warning "Three Classic Mistakes That Ruin MRI & Tomographic Reconstructions"
    1. **Confusing $k$-space step size $\Delta k$ with maximum extent $k_{\max}$**: Because image space $(x, y)$ and $k$-space $(k_x, k_y)$ are Fourier duals, widening the phase-encode step $\Delta k_y$ (e.g., acquiring every 2nd line uniformly) shrinks the alias-free Field of View $\text{FOV}_y = 1 / \Delta k_y$—folding the patient's nose directly onto the back of the skull (**coherent wrap-around ghosting**)! Conversely, cropping outer high-frequency $k_{\max}$ lines preserves FOV without folding, but blurs sharp anatomical edges and introduces Gibbs ringing.
    2. **Running $\ell_1$ Compressed Sensing on uniform periodic undersampling**: Beginners frequently test CS-MRI by keeping every $R$-th phase-encode row and wonder why $\ell_1$ optimization fails completely. Uniform subsampling produces a Point Spread Function (PSF) with full-amplitude periodic Dirac replicas—meaning folded ghosts look *just as sparse* in the wavelet domain as true anatomy! **CS-MRI strictly requires variable-density random (or Poisson-disk) undersampling**—densely sampling the high-energy center of $k$-space for contrast while randomly thinning outer high frequencies so aliasing degrades into incoherent background noise that soft-thresholding can strip away.
    3. **Over-tuning regularization weight $\lambda$ and erasing subtle clinical lesions**: Cranking up Total Variation (TV) or wavelet $\ell_1$ penalties produces smooth, impressive global PSNR numbers on synthetic phantoms while introducing blocky "staircasing" artifacts and wiping out low-contrast $2\text{ mm}$ pathology! Always calibrate $\lambda$ against the measurement noise floor via Morozov's discrepancy principle ($\|\mathbf{F}_u \hat{\mathbf{m}} - \mathbf{y}\|_2 \approx \sqrt{M}\sigma_{\text{noise}}$) and inspect local structural fidelity.

## Python Simulation: 3.3x Variable-Density Undersampled $k$-Space & FISTA Wavelet Recovery

This self-contained `NumPy` testbench constructs a $96 \times 96$ anatomical brain-like phantom containing two subtle millimeter-scale hyperintense lesions, acquires only **30.2% of phase-encode $k$-space lines ($3.31\times$ scan acceleration)** via a variable-density random mask, and implements Nesterov-accelerated **Fast Iterative Shrinkage-Thresholding (FISTA)** with cycle-spun 2-level orthogonal 2D Haar wavelets—contrasting aliased Zero-Filled IFFT reconstruction against sparse recovery:

```python
import numpy as np

rng = np.random.default_rng(369)
N = 96
yy, xx = np.mgrid[-1.0 : 1.0 : complex(0, N), -1.0 : 1.0 : complex(0, N)]

# 1. Construct a 2D anatomical phantom in [0, 1] with outer rim, parenchyma, ventricle, and two small lesions
m_true = np.zeros((N, N), dtype=np.float64)
m_true[(xx / 0.82) ** 2 + (yy / 0.92) ** 2 <= 1.0] = 0.35
m_true[(xx / 0.74) ** 2 + (yy / 0.84) ** 2 <= 1.0] = 0.60
m_true[((xx + 0.25) / 0.18) ** 2 + ((yy - 0.10) / 0.28) ** 2 <= 1.0] = 0.20
m_true[(xx - 0.28) ** 2 + (yy + 0.18) ** 2 <= 0.045**2] = 1.00  # Subtle high-contrast lesion 1
m_true[(xx - 0.12) ** 2 + (yy - 0.35) ** 2 <= 0.035**2] = 0.95  # Subtle high-contrast lesion 2

def fft2c(img: np.ndarray) -> np.ndarray:
    return np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(img), norm="ortho"))

def ifft2c(ksp: np.ndarray) -> np.ndarray:
    return np.fft.fftshift(np.fft.ifft2(np.fft.ifftshift(ksp), norm="ortho"))

# 2. Variable-density 1D phase-encode mask (fully sample central 12% low frequencies; polynomial random outer lines)
ky_dist = np.abs(np.linspace(-1.0, 1.0, N))
prob = np.clip((1.0 - ky_dist) ** 2.2, 0.04, 1.0)
prob[ky_dist <= 0.12] = 1.0
rows_keep = rng.uniform(0.0, 1.0, size=N) < prob
mask = np.broadcast_to(rows_keep[:, None], (N, N)).astype(np.float64)

y_kspace = mask * (fft2c(m_true) + 0.003 * (rng.standard_normal((N, N)) + 1j * rng.standard_normal((N, N))))
m_zf = np.abs(ifft2c(y_kspace))  # Baseline: Zero-Filled IFFT (corrupted by incoherent vertical aliasing streaks)

# 3. Orthogonal 2-level 2D Haar wavelet transform + complex soft-thresholding proximal operator
def haar_2d(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    a, b, c, d = x[0::2, 0::2], x[0::2, 1::2], x[1::2, 0::2], x[1::2, 1::2]
    return 0.5 * (a + b + c + d), 0.5 * (a - b + c - d), 0.5 * (a + b - c - d), 0.5 * (a - b - c + d)

def ihaar_2d(ll: np.ndarray, lh: np.ndarray, hl: np.ndarray, hh: np.ndarray) -> np.ndarray:
    out = np.zeros((ll.shape[0] * 2, ll.shape[1] * 2), dtype=ll.dtype)
    out[0::2, 0::2] = 0.5 * (ll + lh + hl + hh)
    out[0::2, 1::2] = 0.5 * (ll - lh + hl - hh)
    out[1::2, 0::2] = 0.5 * (ll + lh - hl - hh)
    out[1::2, 1::2] = 0.5 * (ll - lh - hl + hh)
    return out

def soft_thresh(z: np.ndarray, tau: float) -> np.ndarray:
    mag = np.abs(z)
    return np.where(mag > tau, z * (1.0 - tau / np.maximum(mag, 1e-15)), 0.0)

def prox_wavelet_l1(x: np.ndarray, tau: float) -> np.ndarray:
    ll1, lh1, hl1, hh1 = haar_2d(x)
    ll2, lh2, hl2, hh2 = haar_2d(ll1)
    ll1_rec = ihaar_2d(ll2, soft_thresh(lh2, tau), soft_thresh(hl2, tau), soft_thresh(hh2, tau))
    return ihaar_2d(ll1_rec, soft_thresh(lh1, tau), soft_thresh(hl1, tau), soft_thresh(hh1, tau))

lam = 0.0085
m_cur = ifft2c(y_kspace)
z_mom = m_cur.copy()
t_step = 1.0

for _ in range(90):
    # Random cycle-spinning eliminates Haar block artifacts along Nesterov FISTA updates (Lipschitz L = 1)
    sy, sx = int(rng.integers(0, 4)), int(rng.integers(0, 4))
    grad = ifft2c(mask * fft2c(z_mom) - y_kspace)
    cand = np.roll(z_mom - grad, (sy, sx), axis=(0, 1))
    m_next = np.roll(prox_wavelet_l1(cand, lam), (-sy, -sx), axis=(0, 1))
    t_next = 0.5 * (1.0 + np.sqrt(1.0 + 4.0 * t_step**2))
    z_mom = m_next + ((t_step - 1.0) / t_next) * (m_next - m_cur)
    m_cur, t_step = m_next, t_next

m_cs = np.clip(np.real(m_cur), 0.0, 1.0)
psnr = lambda est: 10.0 * np.log10(1.0 / np.mean((m_true - est) ** 2))
print(f"Acquired k-space lines: {100.0 * np.mean(mask):.1f}% ({1.0 / np.mean(mask):.2f}x acceleration)")
print(f"Zero-Filled IFFT PSNR: {psnr(m_zf):.2f} dB -> FISTA Compressed Sensing PSNR: {psnr(m_cs):.2f} dB")
```

## Eight-Week Self-Study & Research Roadmap

1. **Weeks 1–2 (CT Radon Tomography & Filtered Back-Projection)**: Revisit Lectures 28–30 of [Stanford EE 261](stanford-ee261.md) alongside Stanford EE 369A tomography notes. Implement a complete parallel-beam Filtered Back-Projection solver in Python (`|k|` ramp filter + bilinear spatial interpolation) on the Shepp-Logan head phantom, verifying why unfiltered back-projection produces severe $1/\rho$ hazy blurring.
2. **Weeks 3–5 (MRI Signal Equation, Spin/Gradient Echoes & $k$-Space Trajectories)**: Read Dwight Nishimura's *Principles of Magnetic Resonance Imaging* (Stanford's classic EE 369B text). Trace how slice-select, phase-encode, and readout gradient waveforms steer $\mathbf{k}(t)$ across Cartesian grids, radial spokes, and spiral trajectories, and how $T_1 / T_2$ relaxation shapes tissue contrast.
3. **Weeks 6–8 (Sparse MRI & Multi-Coil Parallel Reconstruction with `SigPy`)**: Work through Miki Lustig's [UCB EE 123](mit-res6008-ee123.md) Lab 5 Compressed Sensing MRI notebooks and read the seminal 2007 *Sparse MRI* paper cover to cover. Then install Berkeley's open-source **`SigPy`** toolkit (`pip install sigpy`) to run non-Cartesian NUFFT and multi-coil $\ell_1$-ESPIRiT reconstructions on clinical knee/brain datasets from NYU's open `fastMRI` archive.

## Seminal Papers, Textbooks & Open Reconstruction Stack

- **UC Berkeley Compressed Sensing MRI Lab & Group Portal**: [UCB EE 123 — Lab 5 Compressed Sensing MRI (Miki Lustig)](https://inst.eecs.berkeley.edu/~ee123/) and [Berkeley Computational Imaging Lab (`mikgroup`)](https://people.eecs.berkeley.edu/~mlustig/) (lecture slides, interactive demos, and Sparse MRI code archives)
- **Production-Grade Open-Source MRI Reconstruction Ecosystem**:
    - Python/CuPy modular computational imaging library: [mikgroup/sigpy](https://github.com/mikgroup/sigpy) (native NUFFT, wavelet/TV proximal operators, SENSE, and ESPIRiT)
    - Clinical reference C toolbox: [BART: Berkeley Advanced Reconstruction Toolbox](https://mrirecon.github.io/bart/)
    - Raw clinical multi-coil $k$-space benchmark archive: [NYU Langone & Meta AI `fastMRI` Dataset](https://fastmri.med.nyu.edu/)
- **Foundational Literature & Textbooks**:
    - Miki Lustig, David Donoho, and John M. Pauly, *"Sparse MRI: The Application of Compressed Sensing for Rapid MR Imaging,"* Magnetic Resonance in Medicine, 58(6):1182–1195, 2007—essential reading for every computational imaging engineer.
    - Dwight G. Nishimura, *Principles of Magnetic Resonance Imaging* (Stanford University)—clear, signal-processing-first introduction to Bloch dynamics and $k$-space pulse sequences.
    - Avinash C. Kak & Malcolm Slaney, [*Principles of Computerized Tomographic Imaging* (SIAM / IEEE Press — Free Full-Text PDF Online)](https://www.slaney.org/pct/)—the classic open-access monograph on Radon transforms, fan-beam FBP, and algebraic reconstruction.
