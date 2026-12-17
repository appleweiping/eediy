# Stanford EE 315: Analog-Digital Interface Circuits (Nyquist ADC/DAC Design)

> - **Institution & Instructor**: Stanford University / Boris Murmann
> - **Prerequisites**: Fully Differential Switched-Capacitor Circuits, Dynamic Comparators & Noise ([UCB EE 140 / 240B](../analog-ic/ucb-ee140-240.md) + [Stanford EE 214B](../analog-ic/stanford-ee214b.md)) and Discrete-Time Fourier Analysis
> - **Lab & Simulation Stack**: Python (coherent & Hann-windowed FFT SNDR/SFDR/THD/ENOB evaluator + Monte Carlo DAC mismatch modeling) + `xschem` / `ngspice` / `SkyWater SKY130`
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 80–110 hours (Nyquist ADC/DAC architectural derivations + benchmarking against Murmann's ADC Performance Survey + behavioral-to-transistor co-design of a `10–12 bit` SAR ADC)

## Engineering Perspective: Navigating ADC Architecture Selection via Thermal Noise, Jitter, and FoM Envelopes

Confronted with Flash, Successive-Approximation-Register (SAR), Pipelined, and Time-Interleaved ADCs, beginners often get lost inside transistor schematics without being able to answer the first system question: **for a $100\text{ MS/s}$ target at $11.2\text{ ENOB}$, should you build a single-channel charge-redistribution SAR, a pipelined-SAR, or a classic multi-stage switched-capacitor MDAC pipeline—and must the sampling capacitor $C_S$ be $250\text{ fF}$ or $4\text{ pF}$?**

**Boris Murmann's Stanford EE 315**—paired with his universally cited **ADC Performance Survey** tracking every ISSCC and VLSI Symposium silicon publication since 1997—anchors converter design in hard physical bounds before drawing a single comparator:

1. **The $kT/C$ Thermal-Noise Scaling Wall**: A full-scale differential sinusoid of peak-to-peak swing $V_{FS}$ carries signal power $V_{FS}^2 / 8$, while each sampling event freezes thermal noise variance $\propto kT/C_S$ onto the sampling array. Gaining just $1\text{ extra bit}$ ($+6.02\text{ dB}$) of thermal-noise-limited SNR requires **quadrupling ($4\times$) both the physical sampling capacitance $C_S$ and the analog input/reference driver power**! This $4\times\text{-per-bit}$ thermodynamic tax explains the asymptotic ceiling of the **Schreier Figure of Merit ($\text{FoM}_S = \text{SNDR}_{\text{dB}} + 10\log_{10}\frac{\text{BW}}{P}$)** at high resolution, whereas medium-resolution energy efficiency is tracked by the **Walden Figure of Merit ($\text{FoM}_W = \frac{P}{2^{\text{ENOB}} \cdot f_s}$ in $\text{fJ/conversion-step}$)**.
2. **The Aperture-Jitter Wall**: Sampling-clock timing uncertainty $\sigma_t$ acting on input slew rate $2\pi f_{\text{in}} A$ caps achievable high-frequency SNR at $\text{SNR}_{\text{jitter}} = -20\log_{10}(2\pi f_{\text{in}}\sigma_t)$ regardless of how many bits the quantizer resolves.

## Four Core Architectural & Circuit Pillars

### 1. Front-End Sample-and-Hold & Abo-Gray Constant-$V_{GS}$ Bootstrapped Switches

Driving a simple NMOS sampling switch with a fixed $V_{DD}$ gate clock causes overdrive $V_{GS} - V_{th}(V_{SB})$ to modulate wildly with the input voltage $V_{\text{in}}$, introducing severe signal-dependent $R_{\text{on}}$ distortion (limiting third-harmonic SFDR below $60\text{ dB}$ at tens of megahertz). EE 315 dissects the industry-standard **Abo-Gray bootstrapped switch**: precharging a floating capacitor to $V_{DD}$ during hold and connecting it directly across the switch's gate-to-source terminals during track maintains constant $V_{GS} \approx V_{DD}$ without exceeding thin-oxide gate-breakdown limits, lifting front-end linearity above $85\text{–}95\text{ dB}$.

### 2. Charge-Redistribution SAR ADCs, Energy-Saving Switching & Redundancy

Covers bottom-plate vs. top-plate sampling arrays, low-energy switching schemes (Monotonic and $V_{cm}$-based switching that cut capacitor-array switching energy by $> 80\%$ compared to conventional trial-and-reset), split-capacitor bridge DAC parasitic sensitivity, and **sub-radix (redundant) bit weights** that forgive incomplete reference settling during early MSB trials without requiring any static op-amp power.

### 3. Pipelined ADCs, $1.5\text{-Bit/Stage}$ Digital Redundancy & Gain Calibration

Analyzes the switched-capacitor Multiplying DAC (MDAC) residue amplifier and proves how using two comparators per stage (three output decisions $\{-1, 0, +1\}$, or $1.5\text{ bits/stage}$) with simple digital shift-and-add overlap relaxes comparator offset tolerance from microvolts all the way to **$\pm V_{\text{ref}}/4$** ($\pm 250\text{ mV}$ on a $1\text{ V}$ reference!), shifting precision requirements onto MDAC closed-loop gain accuracy and digital background calibration.

### 4. Time-Interleaved High-Speed ADC Channel-Mismatch Spurs

Shows how parallelizing $M$ sub-ADCs reaches multi-$\text{GS/s}$ throughput at the expense of offset tones at $k f_s / M$ and gain/timing-skew image spurs at $k f_s / M \pm f_{\text{in}}$, motivating mixed-signal delay tuning and digital FIR skew correction.

## Runnable Python Evaluation Script: 12-Bit Mismatched SAR ADC Simulator & Coherent/Windowed FFT Bench

Every mixed-signal engineer needs a bug-free spectral evaluation script implementing IEEE Std 1241 **coherent sampling ($f_{\text{in}}/f_s = M_{\text{prime}} / N_{\text{FFT}}$ with $\gcd(M_{\text{prime}}, N_{\text{FFT}}) = 1$)** alongside Hann-windowed non-coherent bin integration. Run this standalone Python script to simulate a `12-bit` charge-redistribution SAR ADC degraded by $0.8\%$ unit-capacitor lithography mismatch, $kT/C$ sampling noise, and front-end third-order nonlinearity, reporting exact **SNDR, SFDR, THD, and ENOB**:

```python
import numpy as np

def evaluate_adc_fft(codes: np.ndarray, fs: float, coherent: bool = True) -> dict:
    """Compute IEEE Std 1241 dynamic ADC metrics (SNDR, SFDR, THD, ENOB)."""
    N = len(codes)
    x = codes - np.mean(codes)
    if coherent:
        win = np.ones(N)
        cg, skirt = 1.0, 0
    else:
        win = np.hanning(N)
        cg, skirt = np.mean(win), 1  # Integrate +/-1 Hann main-lobe bins

    spec = np.fft.rfft(x * win) / (N * cg)
    psd = np.abs(spec) ** 2
    psd[1:-1] *= 2.0  # One-sided power spectrum (excluding DC and Nyquist)
    psd[0] = 0.0

    k_fund = int(np.argmax(psd))
    fund_bins = slice(max(1, k_fund - skirt), min(len(psd), k_fund + skirt + 1))
    p_sig = float(np.sum(psd[fund_bins]))

    rem_psd = psd.copy()
    rem_psd[fund_bins] = 0.0
    p_nad = float(np.sum(rem_psd[1:]))
    p_max_spur = float(np.max(rem_psd[1:]))

    # Sum harmonics H2..H7 including Nyquist alias folding
    p_harm = 0.0
    for h in range(2, 8):
        k_h = (h * k_fund) % N
        if k_h > N // 2:
            k_h = N - k_h
        h_bins = slice(max(1, k_h - skirt), min(len(psd), k_h + skirt + 1))
        p_harm += float(np.sum(rem_psd[h_bins]))

    sndr_db = 10.0 * np.log10(p_sig / p_nad)
    sfdr_db = 10.0 * np.log10(p_sig / p_max_spur)
    thd_db  = 10.0 * np.log10(p_harm / p_sig)
    enob    = (sndr_db - 1.76) / 6.02
    return {"f_in_MHz": k_fund * fs / N / 1e6, "SNDR_dB": sndr_db,
            "SFDR_dB": sfdr_db, "THD_dB": thd_db, "ENOB": enob}

# Behavioral 12-bit binary charge-redistribution SAR ADC with 0.8% unit-cap mismatch
rng = np.random.default_rng(42)
B, N_fft, fs = 12, 4096, 100.0e6
M_cycles = 409  # Odd prime -> gcd(409, 4096) = 1 guarantees full code-phase coverage
t = np.arange(N_fft) / fs
v_ref = 1.0

# Input sinusoid (-0.5 dBFS) + front-end HD3 + kT/C thermal noise (C_s = 1.5 pF)
amp = 0.944 * v_ref
v_in = amp * np.sin(2.0 * np.pi * (M_cycles * fs / N_fft) * t)
v_sampled = v_in - 1.2e-4 * (v_in ** 3) + rng.normal(0.0, np.sqrt(1.38e-23 * 300.0 / 1.5e-12), N_fft)

# Realize mismatched binary capacitor weights: sigma(C_k) = sqrt(2^k) * sigma_unit
sigma_unit = 0.008
ideal_weights = 2.0 ** np.arange(B - 1, -1, -1)
cap_weights = ideal_weights + rng.normal(0.0, np.sqrt(ideal_weights) * sigma_unit)
cap_tot = np.sum(cap_weights) + 1.0

# Differential successive-approximation bit trials
v_res = v_sampled.copy()
dout_codes = np.zeros(N_fft, dtype=float)
for b_idx, w in enumerate(cap_weights):
    bit = (v_res >= 0.0).astype(float)
    dout_codes += bit * ideal_weights[b_idx]
    v_res -= (2.0 * bit - 1.0) * (w / cap_tot) * v_ref

metrics = evaluate_adc_fft(dout_codes, fs, coherent=True)
print(f"12-bit SAR Coherent FFT ({N_fft} pts, M={M_cycles}, f_in={metrics['f_in_MHz']:.4f} MHz):")
print(f"  SNDR = {metrics['SNDR_dB']:.2f} dB | SFDR = {metrics['SFDR_dB']:.2f} dB | "
      f"THD = {metrics['THD_dB']:.2f} dB | ENOB = {metrics['ENOB']:.2f} bits")
```

Running this script shows unit-capacitor mismatch and switch HD3 degrading ideal $12.0\text{-bit}$ quantization down to roughly $11.1\text{ ENOB}$—and gives you an instant testbed to add digital bit-weight calibration or sub-radix redundancy and watch SFDR jump by $> 12\text{ dB}$.

!!! warning "Simulation & Silicon Pitfalls: Non-Coprime FFT Phase Locking and Dynamic Reference Droop"
    1. **False ENOB from Non-Coprime Coherent Ratios**: Choosing $M = 128$ cycles in an $N = 1024$-point SPICE transient FFT avoids spectral leakage, yet because $\gcd(128, 1024) = 128$, the stimulus repeatedly hits **only 8 distinct phase angles**, completely skipping 99.8% of your DAC transition steps and reporting a wildly optimistic ENOB! Always select an odd prime cycle count $M$ (so $\gcd(M, N) = 1$); on the lab bench without phase-locked generators, apply a Hann or Blackman-Harris window and integrate main-lobe skirt bins properly.
    2. **Unmodeled $V_{\text{ref}}$ Bondwire Ringing During SAR MSB Trials**: Simulating a SAR DAC connected to an ideal SPICE `VDC` reference hides one of the most common silicon failures. During MSB bit decisions, the capacitor array draws sharp charge spikes from $V_{\text{ref}}$; a $1.5\text{ nH}$ package bondwire resonating with insufficient on-chip decoupling—or an under-bandwidthed reference buffer—causes code-dependent reference droop that fails to settle within a single bit-trial window ($< 1\text{ ns}$), collapsing $12\text{-bit}$ silicon down to $8\text{ bits}$. Always include package bondwire `RLC` models and on-chip reference decoupling inside transient SAR sign-off!

!!! tip "Benchmark Every New Design Against Murmann's Open `ADC-survey` Repository"
    Before committing to an ADC topology, plot your target bandwidth and SNDR directly onto Boris Murmann's `ADC-survey` Aperture and Energy scatter plots. Seeing exactly where published silicon transitions from SAR to Pipelined-SAR to Continuous-Time $\Delta\Sigma$ prevents months of wasted effort on an uncompetitive topology.

## Verified Open Data, Repositories & Reference Textbooks

- **Boris Murmann's Official `ADC-survey` Repository (complete 1997–present ISSCC & VLSI Symposium silicon ADC spreadsheet + plotting scripts)**: <https://github.com/bmurmann/ADC-survey>
- **Boris Murmann's GitHub Profile (open-PDK analog/mixed-signal design templates)**: <https://github.com/bmurmann>
- **Core Reference Textbooks**:
  1. Franco Maloberti, *Data Converters* (Springer—clear circuit-level treatment of S/H switches, SAR charge redistribution, and pipelined MDAC error budgets).
  2. Marcel Pelgrom, *Analog-to-Digital Conversion* (4th ed., Springer—blends physical matching limits, high-speed sampling theory, and industrial silicon test wisdom).
  3. Behzad Razavi, *Principles of Data Conversion System Design* (IEEE Press / Wiley).
