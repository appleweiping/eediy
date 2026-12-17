# Tse & Viswanath: Wireless Communications, Multipath Fading & OFDM Systems

> - **Institution & Authors**: UC Berkeley / Stanford (David Tse) & UIUC (Pramod Viswanath)
> - **Prerequisites**: Digital Communications & Signal Space ([MIT 6.02 & 6.450](mit-602-6450.md)), Information Theory ([MacKay ITILA](mackay-itila.md)), Random Processes & Linear Algebra
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy`, `Matplotlib`), Jupyter Notebook
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 75–95 hours (Chapters 1–6 of the free textbook + doubly-selective Rayleigh fading & CP-OFDM waterfilling Python simulations)

## Course Positioning: Understanding Why Wireless Fading Breaks Wireline Intuitions—and How OFDM Tames It

Over a coaxial cable or optical fiber (the pure AWGN model of [MIT 6.450](mit-602-6450.md)), bit-error probability drops **exponentially** with SNR ($\text{BER} \sim e^{-\text{SNR}}$)—boosting transmit power by a few decibels cuts errors by orders of magnitude. Step outdoors into an urban wireless propagation environment, however, and dozens of electromagnetic echoes reflected off buildings, vehicles, and pavement arrive simultaneously at the receiver antenna. Whenever those multipath components add destructively out of phase, received power plunges by $20\text{–}30\text{ dB}$ (**deep fading**), degrading uncoded Rayleigh bit-error decay to a punishingly slow **inverse-linear law** ($\text{BER} \approx \frac{1}{4\,\text{SNR}}$)! Achieving $10^{-5}$ BER without diversity on a single Rayleigh link demands over $30\text{ dB}$ ($1{,}000\times$!) more RF power than an AWGN wireline channel.

Co-authored by **David Tse** and **Pramod Viswanath** and released permanently online as a free open-access PDF, *Fundamentals of Wireless Communication* strips away dated empirical path-loss curve fitting and builds modern wireless PHY architecture from **physical multipath wave geometry, linear algebra, and Shannon theory**, answering the three foundational questions underneath 4G LTE, 5G NR, and Wi-Fi 6/7:

1. How do terminal velocity (**Doppler spread**) and multipath echo dispersion (**delay spread**) carve time and spectrum into finite **coherence blocks** ($T_c \times W_c$)?
2. Why does extracting $L$ statistically independent signal branches across time, frequency, or space (**diversity order $L$**) bend the BER curve sharply back down to $\text{SNR}^{-L}$?
3. How does **Cyclic-Prefix Orthogonal Frequency-Division Multiplexing (CP-OFDM)** convert an ugly broadband Toeplitz multipath convolution matrix into a circulant matrix diagonalized universally by the FFT into thousands of flat 1-tap subcarriers—unlocking **waterfilling power allocation** across frequency-selective spectrum?

## Doubly-Selective Fading Physics & CP-OFDM Architecture

| Pillar | Physical Scales & Governing Equations | 4G LTE / 5G NR / Wi-Fi Numerology Impact |
| :--- | :--- | :--- |
| **Mobility & Time Selectivity** | Max Doppler shift $f_d = \frac{v f_c}{c}$, Doppler spread $D_s = 2 f_d$, **coherence time** $T_c \approx \frac{1}{4 D_s}$ | Dictates time-domain pilot (DMRS) spacing; a $350\text{ km/h}$ train at $3.5\text{ GHz}$ shrinks $T_c$ to $\approx 0.22\text{ ms}$ |
| **Multipath & Frequency Selectivity** | Multipath delay spread $T_d = \tau_{\max} - \tau_{\min}$, **coherence bandwidth** $W_c \approx \frac{1}{2 T_d}$; flat ($W \ll W_c$) vs. frequency-selective ($W \gg W_c$) | Fixes OFDM subcarrier spacing $\Delta f$ and cyclic prefix duration: $T_{\text{cp}} \ge T_d$ while $\Delta f \ll W_c$ |
| **Diversity Order ($L$)** | Rayleigh envelope $|h|$, power $|h|^2 \sim \text{Exp}(1)$; $L$-branch MRC or $2\times 1$ Alamouti space-time coding drives outage/BER to $\text{SNR}^{-L}$ | Bit-Interleaved Coded Modulation (BICM), cross-slot HARQ, dual-polarized antenna diversity |
| **CP-OFDM Diagonalization & Waterfilling** | Prepending CP turns linear Toeplitz matrix $\mathbf{H}_{\text{lin}}$ into **circulant $\mathbf{H}_{\text{circ}} = \mathbf{F}^H \mathbf{\Lambda} \mathbf{F}$**; optimal power $P_k^* = \left(\mu - \frac{N_0}{|\tilde{H}[k]|^2}\right)^+$ | Single-tap frequency-domain equalization (1-Tap FDE) & per-subband Adaptive Modulation and Coding (AMC) |

## Three Real-World Broadband OFDM Pitfalls

!!! warning "Three Classic Engineering Traps in OFDM Simulation and RF Hardware"
    1. **Confusing Cyclic Prefix (CP) copy-prepending with zero-padding, or sizing $T_{\text{cp}} < T_d$**: An OFDM cyclic prefix is *not* a guard band of zeros—you must copy the **last $N_{\text{cp}}$ time-domain samples** of the IFFT block and prepend them to the **front** of the symbol! If outdoor multipath delay spread exceeds $T_{\text{cp}}$, trailing echoes from symbol $m-1$ spill into symbol $m$ (Inter-Symbol Interference, ISI) *and* break the circular periodicity of symbol $m$ itself, shattering subcarrier orthogonality into **Inter-Carrier Interference (ICI)**.
    2. **Ignoring OFDM's $10\text{–}13\text{ dB}$ Peak-to-Average Power Ratio (PAPR)**: When $N$ independent QAM subcarriers add constructively inside an IFFT, time-domain voltage peaks tower far above RMS power. Driving an unbacked-off RF Power Amplifier (PA) clips those peaks, degrading in-band constellation EVM and causing out-of-band spectral regrowth—which is why uplink 4G/5G handsets support **DFT-spread OFDM (SC-FDMA)** and base stations run Digital Pre-Distortion (DPD).
    3. **Taking the receiver FFT before wiping fractional Carrier Frequency Offset (CFO)**: In single-carrier QPSK, a small CFO merely rotates the constellation slowly; in $15\text{ kHz}$-spaced LTE/5G OFDM, even a $1.5\text{ kHz}$ offset ($10\%$ of $\Delta f$) shifts every FFT bin off the zero-crossings of neighboring $\text{sinc}$ subcarriers, flooding all bins with ICI! Always estimate and derotate fractional CFO in the time domain first using the cyclic-prefix autocorrelation $\angle\!\left(\sum_n r^*[n]\,r[n + N]\right)$.

## Python Verification: Circulant CP-OFDM Diagonalization, 1-Tap MMSE Equalization & Waterfilling

This self-contained `NumPy` testbench transmits a 64-subcarrier 16-QAM CP-OFDM symbol across a 6-tap dispersive Rayleigh multipath channel—verifying machine-precision equivalence ($< 10^{-15}$) between **linear time-domain convolution with CP** and **1-tap diagonal frequency multiplication $\tilde{H}[k]\tilde{X}[k]$**, performing 1-tap LMMSE equalization, and solving the exact **bisection waterfilling power allocation**:

```python
import numpy as np

rng = np.random.default_rng(2026)
N_sc, N_cp = 64, 16  # 64-subcarrier OFDM with 16-sample Cyclic Prefix (handles up to 17-tap delay spread)

# 1. Synthesize a 6-tap exponentially decaying broadband frequency-selective Rayleigh channel h[0..5]
L_ch = 6
pdp = np.exp(-0.45 * np.arange(L_ch))
pdp /= np.sum(pdp)
h_mp = np.sqrt(pdp / 2.0) * (rng.standard_normal(L_ch) + 1j * rng.standard_normal(L_ch))

# 2. Transmitter: 64-subcarrier unit-energy 16-QAM -> ortho IFFT -> prepend last N_cp samples as Cyclic Prefix
qam_levels = np.array([-3, -1, 1, 3]) / np.sqrt(10.0)
X_freq = rng.choice(qam_levels, N_sc) + 1j * rng.choice(qam_levels, N_sc)
x_time = np.fft.ifft(X_freq, norm="ortho")
tx_cp = np.concatenate([x_time[-N_cp:], x_time])

# 3. Physical linear multipath convolution -> strip CP -> ortho FFT -> verify diagonalization identity
rx_lin = np.convolve(tx_cp, h_mp, mode="full")
H_sub = np.fft.fft(h_mp, n=N_sc)  # Unscaled DFT eigenvalues of the circulant channel matrix!
Y_clean = np.fft.fft(rx_lin[N_cp : N_cp + N_sc], norm="ortho")
print(f"[CP-OFDM Circulant Identity] Max error |FFT(conv(tx_cp, h)) - H[k]*X[k]|: {np.max(np.abs(Y_clean - H_sub * X_freq)):.2e}")

# Add 22 dB AWGN (typical 16-QAM operating SNR) and run 1-Tap LMMSE frequency-domain equalization
n0 = 10.0 ** (-22.0 / 10.0)
Y_noisy = Y_clean + np.sqrt(n0 / 2.0) * (rng.standard_normal(N_sc) + 1j * rng.standard_normal(N_sc))
X_mmse = (np.conj(H_sub) / (np.abs(H_sub) ** 2 + n0)) * Y_noisy
evm_pct = 100.0 * np.sqrt(np.mean(np.abs(X_mmse - X_freq) ** 2))
print(f"[1-Tap LMMSE Equalizer] Post-equalization 16-QAM Error Vector Magnitude (EVM): {evm_pct:.2f}%")

# 4. Exact bisection Waterfilling across deep-faded subcarriers at 5 dB average SNR
g_over_n0 = (np.abs(H_sub) ** 2) / (10.0 ** (-5.0 / 10.0))
inv_g = 1.0 / np.maximum(g_over_n0, 1e-12)
lo, hi = float(np.min(inv_g)), float(np.max(inv_g) + 5.0)
for _ in range(60):
    mu = 0.5 * (lo + hi)
    if np.mean(np.maximum(mu - inv_g, 0.0)) > 1.0:
        hi = mu
    else:
        lo = mu
p_wf = np.maximum(0.5 * (lo + hi) - inv_g, 0.0)
cap_unif = float(np.mean(np.log2(1.0 + g_over_n0)))
cap_wf = float(np.mean(np.log2(1.0 + p_wf * g_over_n0)))
print(f"[5 dB Selective Capacity] Uniform Power: {cap_unif:.3f} bps/Hz -> Waterfilling (shut off {int(np.sum(p_wf == 0))} deep-null bins): {cap_wf:.3f} bps/Hz")
```

## Eight-Week Self-Study Roadmap

1. **Weeks 1–2 (Physical Multipath & Baseband Tap Modeling)**: Read Chapter 2 (*The Wireless Channel*) of Tse & Viswanath. Derive how continuous physical scatterers map into discrete complex baseband taps $h_\ell[m]$, and plot Clarke's U-shaped Doppler spectrum alongside coherence time $T_c$ and coherence bandwidth $W_c$.
2. **Weeks 3–5 (Diversity Order, Alamouti Space-Time Codes & CP-OFDM)**: Study Chapter 3 (*Point-to-Point Communication: Detection, Diversity and Channel Uncertainty*). Simulate $L = 1, 2, 4$ Maximal-Ratio Combining (MRC) and the $2\times 1$ **Alamouti orthogonal space-time block code**—verifying how two transmit antennas extract order-2 diversity without any transmitter CSI!
3. **Weeks 6–8 (Fading Capacity, Multiuser Opportunistic Scheduling & MIMO Bridge)**: Read Chapters 5, 6, and 7 (ergodic vs. outage capacity, proportional-fair OFDMA multiuser diversity, and MIMO spatial degrees of freedom), preparing directly for [Björnson Multi-Antenna & Massive MIMO](bjornson-massive-mimo.md).

## Curated Textbooks & Open Resources

- **Official Free Full-Text Textbook**: [David Tse & Pramod Viswanath — *Fundamentals of Wireless Communication* (Cambridge University Press — Complete Free PDF)](https://web.stanford.edu/~dntse/wireless_book.html)
- **Complementary Wireless & 5G NR References**:
    - Andrea Goldsmith, *Wireless Communications* (Cambridge University Press)—thorough engineering coverage of log-normal shadowing, adaptive MQAM rate switching, and cellular interference.
    - Erik Dahlman, Stefan Parkvall, & Johan Sköld, *5G NR: The Next Generation Wireless Access Technology* (Academic Press)—the definitive industry guide showing how 3GPP translates coherence-block physics into scalable $15\text{–}240\text{ kHz}$ OFDM numerologies and DMRS pilot grids.
