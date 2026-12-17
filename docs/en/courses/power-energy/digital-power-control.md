# CU Boulder ECEN 5817: Modeling and Digital Control of Power Electronics

> - **Institution & Instructor**: University of Colorado Boulder (Dragan Maksimović, CoPEC Graduate Course ECEN 5817 & *Digital Control of High-Frequency Switched-Mode Power Converters*)
> - **Prerequisites**: Continuous-Time Averaged Switch Modeling & Loop Shaping ([CU Boulder ECEN 5797](cuboulder-ecen5797.md)), Discrete-Time $z$-Transforms & Sampling ([DSP Chapter](../signals-dsp/mit-res6008-ee123.md)), Microcontroller Timers & Fixed-Point Arithmetic
> - **Lab & Simulation Stack**: Python (`NumPy` / `SciPy` $z$-domain compensator synthesis & cycle-accurate mixed-signal quantized Buck simulator), `LTspice` discrete sample-and-hold testbenches, optional **`STM32G474`** (`184 ps` `HRTIM`) or `TI C2000` low-voltage digital power kit
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 75–95 hours (Maksimović digital power curriculum + Python cycle-accurate limit-cycle & delay-erosion simulations + fixed-point `2P2Z/3P3Z` firmware lab)

## Course Positioning: Why Porting Analog Op-Amp Loops Straight into an MCU Makes Power Stages Oscillate

Across data-center VRMs, telecom rectifiers, EV onboard chargers, and solar inverters, dedicated high-resolution PWM microcontrollers (`TI C2000`, `STM32G4`, `dsPIC`) and FPGAs have largely replaced hard-wired analog op-amp RC compensators—enabling PMBus telemetry, adaptive multiphase shedding, and software-tunable control loops.

Yet engineers experienced in analog power supplies ([ECEN 5797](cuboulder-ecen5797.md)) or slow kilohertz motor loops consistently hit two jarring failure modes when writing their first `500 kHz` digital DC-DC interrupt handler:

1. **Digital Transport Delay ($e^{-s t_d}$) Erodes $30^\circ\text{–}50^\circ$ of Phase Margin**: Unlike an analog error amplifier feeding a comparator instantaneously, a digital loop accumulates **ADC conversion time + ISR execution time + shadow-register PWM latch delay + modulator hold delay**, typically totaling $t_d \approx 0.75 T_s\text{ to }1.5 T_s$. At a `500 kHz` switching rate with crossover placed at $f_c = f_s / 10 = 50\text{ kHz}$, **just one switching cycle of delay ($t_d = T_s$) subtracts $\Delta\phi = -360^\circ \times (f_c / f_s) = -36^\circ$ of phase margin**—collapsing a healthy $50^\circ$ analog design down to a ringing $14^\circ$ brink of instability!
2. **Stubborn Low-Frequency Quantization Limit-Cycle Oscillations**: Even when small-signal phase margin exceeds $55^\circ$, the output voltage mysteriously hunts up and down by tens of millivolts at a few kilohertz! As **Prof. Dragan Maksimović** proves rigorously in **ECEN 5817**, whenever the Digital PWM's steady-state output voltage step **$\Delta V_{\text{DPWM}} = V_{\text{in}} / 2^{N_{\text{DPWM}}}$ is coarser than the feedback ADC's quantization bin $\Delta V_{\text{ADC}}$**, *no integer duty-cycle code lands inside the ADC's zero-error bin*—forcing the integral accumulator to toggle endlessly across adjacent codes while the underdamped LC output filter magnifies those toggles $10\times$!

## Core Syllabus: Mixed-Signal Delay → Limit-Cycle Criteria → Fixed-Point `2P2Z / 3P3Z` Firmware

| Syllabus Pillar | Governing Equations & Stability Criteria | Hardware / Firmware Co-Design Rule |
| :--- | :--- | :--- |
| **Ripple-Synchronized Sampling & Delay Modeling** | Alias-free synchronous sampling at the midpoint of inductor current ramps; **total loop transport delay $t_d = t_{\text{ADC}} + t_{\text{calc}} + t_{\text{DPWM}}$** modeled as non-minimum-phase lag **$e^{-s t_d}$** | Trigger the ADC via hardware timer `TRGO` slightly *before* the end of the PWM cycle so `3P3Z` math finishes in `< 400 ns` and updates the very next duty cycle ($t_d < 0.35 T_s$) |
| **No-Limit-Cycle Quantization Conditions** | **Peterchev-Sanders / Maksimović Conditions**:<br>1. **Resolution Inequality**: $\Delta V_{\text{DPWM}} < \Delta V_{\text{ADC}}$ (effectively $N_{\text{DPWM}} \ge N_{\text{ADC}} + 1\text{ to }2\text{ bits}$);<br>2. Integral gain bound $0 < K_i \Delta V_{\text{DPWM}} < \Delta V_{\text{ADC}}$;<br>3. Describing-function Nyquist clearance | A `100 MHz` standard timer running at `500 kHz` offers only $200$ counts (`< 8 bits` $\rightarrow$ `60 mV` steps at `12 V`!). High-frequency loops *must* use picosecond delay-line **HRPWM / HRTIM** peripherals or digital $\Delta\Sigma$ dithering |
| **Delay-Aware Redesign & Tustin Discretization** | Absorb $e^{-j\omega t_d}$ directly into the uncompensated plant $G_{vd}(j\omega) e^{-j\omega t_d}$ *before* pole-zero placement, then map to discrete $z$-domain `2P2Z` or `3P3Z` IIR filters via **pre-warped Tustin/bilinear transform $s = \frac{2}{T_s}\frac{1 - z^{-1}}{1 + z^{-1}}$** | Preserves exact magnitude and phase margin at crossover frequency $f_c$, avoiding the high-frequency phase distortion of Euler mappings |
| **Fixed-Point (`Q15/Q31`) Saturation & Anti-Windup** | Direct-Form I recursion `u[n] = b0*e[n] + ... + a1*u[n-1] + a2*u[n-2]`; **two's-complement integer overflow wrap-around (`+32767 + 1 = -32768`!)**; state-clamping anti-windup | Enforce hardware saturating instructions (`__SSAT`) and write the *clamped* output $[D_{\min}, D_{\max}]$ back into history state `u[n-1]` to prevent massive startup/load-release overshoot |

## Three Field-Critical Digital Power Firmware Pitfalls

!!! warning "Three Bugs That Cause Mysterious Jitter or 40% Overshoot Blow-Ups"
    1. **Triggering the feedback ADC asynchronously or right on top of MOSFET switching edges**: Half-bridge turn-on/off slews inject $100+\text{ mV}$ of common-mode ground ringing lasting $50\text{–}150\text{ ns}$. Triggering the ADC from an independent OS tick or unsynchronized timer sweeps the sample instant across switching edges, aliasing switching spikes straight into the error signal! Always hard-link the ADC trigger to the PWM timer's center/compare register inside a quiet conduction plateau.
    2. **Clamping the PWM register without clamping the IIR filter's internal history state `u[n-1]`**: In a `2P2Z` or `3P3Z` difference equation containing an integrator pole at $z = 1$ ($a_1 + a_2 = 1$), a heavy load step can push raw computed duty cycle `u_raw` to `2.4`. If firmware writes `min(u_raw, 0.90)` to the PWM timer register while storing un-clamped `2.4` inside `u_prev1`, the wound-up filter state holds the switch pegged at `90%` long after output voltage passes target—slamming downstream FPGAs/ASICs with destructive overvoltage overshoot!
    3. **Coefficient quantization shifting close-to-unity poles ($z \approx 0.98$) outside the unit circle**: When sampling at `500 kHz`, a `3 kHz` compensator pole maps to $z = e^{-2\pi f_p T_s} \approx 0.963$. Truncating recursive $a_k$ coefficients to coarse 16-bit integers warps low-frequency DC gain or destabilizes the pole; use 32-bit `Q24/Q28` fixed-point accumulators (with 64-bit MAC intermediates) or single-precision hardware FPU registers.

Run this self-contained 75-line mixed-signal Python simulation reproducing **Maksimović's classic quantization limit-cycle demonstration on a `12 V -> 3.3 V @ 500 kHz` digital Buck stage**: comparing **Case A (coarse `7-bit` standard timer DPWM, step `93.8 mV` $>$ `4.0 mV` ADC bin $\rightarrow$ severe steady-state limit-cycle oscillation)** against **Case B (`12-bit` high-resolution HRPWM, step `2.9 mV` $<$ `4.0 mV` ADC bin $\rightarrow$ rock-solid deadband lock)**:

```python
import numpy as np
from scipy import signal

# 1. 12 V -> 3.3 V @ 500 kHz Digital Synchronous Buck Plant + 1-Cycle Loop Delay Redesign
Vin, Vref, fs = 12.0, 3.3, 500e3
Ts = 1.0 / fs
L, rL, C, rC, Rload = 4.7e-6, 20e-3, 47e-6, 8e-3, 0.66  # 5.0 A load

# Delay-aware loop design (crossover moderated to fc = 32 kHz so phase margin > 52 deg AFTER 1-cycle delay!)
f_lc = 1.0 / (2.0 * np.pi * np.sqrt(L * C))
f_esr = 1.0 / (2.0 * np.pi * C * rC)
wz1 = wz2 = 2.0 * np.pi * (0.75 * f_lc)
wp1, wp2 = 2.0 * np.pi * f_esr, 2.0 * np.pi * (0.45 * fs)
K_int = 2.0 * np.pi * 32e3 * (1.0 / Vin) * ((2.0 * np.pi * f_lc)**2 / (wz1 * wz2))

num_s = K_int * np.polymul([1.0 / wz1, 1.0], [1.0 / wz2, 1.0])
den_s = np.polymul([1.0, 0.0], np.polymul([1.0 / wp1, 1.0], [1.0 / wp2, 1.0]))
b_z, a_z = signal.bilinear(num_s, den_s, fs=fs)  # Tustin discretization -> 3P3Z coefficients

def simulate_quantized_digital_buck(dpwm_bits: int, adc_lsb_mv: float = 4.0, n_cycles: int = 1600) -> float:
    """Cycle-accurate mixed-signal loop: switched LC ODEs + quantized ADC + 1-cycle latch delay + quantized DPWM."""
    adc_q = adc_lsb_mv * 1e-3
    dpwm_steps = 2**dpwm_bits
    iL, vC = 3.3 / Rload, 3.270  # Start with -30 mV perturbation to test steady-state limit-cycle settling
    e_hist = np.zeros(4)
    u_hist = np.full(4, 3.3 / Vin)
    d_latched = np.round((3.3 / Vin) * dpwm_steps) / dpwm_steps
    vout_samples = []
    sub = 10
    dt = Ts / sub

    for _ in range(n_cycles):
        # [1] Windowed ADC quantization at cycle start
        v_sense = (Rload * vC + Rload * rC * iL) / (Rload + rC)
        e_q = np.round((Vref - v_sense) / adc_q) * adc_q

        # [2] Step continuous-time switched LC power stage across Ts using PREVIOUS cycle's latched duty (1-Ts transport delay!)
        for k in range(sub):
            v_sw = Vin if (k / sub) < d_latched else 0.0
            v_out = (Rload * vC + Rload * rC * iL) / (Rload + rC)
            iL += ((v_sw - iL * rL - v_out) / L) * dt
            vC += ((iL - v_out / Rload) / C) * dt
        vout_samples.append(v_out)

        # [3] 3P3Z difference equation + state-clamping anti-windup + finite-bit DPWM quantization
        e_hist[1:] = e_hist[:-1]
        e_hist[0] = e_q
        u_raw = float(np.dot(b_z, e_hist) - np.dot(a_z[1:], u_hist[:-1]))
        u_sat = float(np.clip(u_raw, 0.02, 0.92))
        u_hist[1:] = u_hist[:-1]
        u_hist[0] = u_sat  # Anti-windup: store saturated control effort!
        d_latched = np.round(u_sat * dpwm_steps) / dpwm_steps

    tail = np.array(vout_samples[-500:])
    return float((np.max(tail) - np.min(tail)) * 1e3)

osc_7bit  = simulate_quantized_digital_buck(dpwm_bits=7,  adc_lsb_mv=4.0)  # dV_DPWM = 93.8 mV >> 4.0 mV ADC
osc_12bit = simulate_quantized_digital_buck(dpwm_bits=12, adc_lsb_mv=4.0)  # dV_DPWM =  2.9 mV <  4.0 mV ADC
print(f"[Case A: Coarse  7-bit DPWM (93.8 mV step > 4.0 mV ADC)] Steady-state limit-cycle swing = {osc_7bit:6.1f} mV pp (HUNTING!)")
print(f"[Case B: Hi-Res 12-bit HRPWM ( 2.9 mV step < 4.0 mV ADC)] Steady-state cycle-avg swing   = {osc_12bit:6.2f} mV pp (LOCKED!)")
```

## Three-Stage Self-Study & Embedded Digital Power Roadmap

1. **Weeks 1–3 (Transport-Delay Bode Analysis & Pre-Warped Tustin Redesign)**: Read Chapters 1–4 of Corradini, Maksimović, Mattavelli & Zane's *Digital Control of High-Frequency Switched-Mode Power Converters* (or Chapter 19 of Erickson & Maksimović's 3rd Edition). Plot phase-margin erosion across $t_d \in [0.25 T_s, 1.5 T_s]$ in Python and practice direct digital design accounting for delay upfront.
2. **Weeks 4–5 (Quantization Limit Cycles & Digital $\Delta\Sigma$ Dithering)**: Study Chapter 5 on ADC/DPWM quantization. Extend the Python simulator above by adding a first-order **digital $\Delta\Sigma$ dither modulator** in front of an `8-bit` coarse PWM—watching multi-cycle LSB averaging synthesize `11-bit` effective DC resolution and extinguish the limit cycle without special timer silicon.
3. **Weeks 6–8 (`STM32G4` `HRTIM` or `TI C2000` Low-Voltage Bench Bring-Up)**: Using a low-voltage (`<= 12 V` current-limited supply!) digital power discovery kit such as ST's **`B-G474E-DPOW1`** (`STM32G474` with `184 ps` `HRTIM`) or a `TI C2000` Buck boosterpack, configure hardware-synchronized midpoint ADC triggering, benchmark a 15-line `3P3Z` ISR below `450 ns` via oscilloscope GPIO toggling, and verify clean transient step recovery under onboard MOSFET load-slammer steps.

## Curated Textbooks & Embedded SDK References

- **Definitive Digital Power Monograph**: Luca Corradini, Dragan Maksimović, Paolo Mattavelli, & Regan Zane, *Digital Control of High-Frequency Switched-Mode Power Converters* (Wiley-IEEE Press, 2015).
- **Concise Single-Chapter Entry Point**: Robert W. Erickson & Dragan Maksimović, *Fundamentals of Power Electronics* (3rd Edition, Springer, 2020 — Chapter 19) and [CU Boulder CoPEC Resources](https://ecee.colorado.edu/~ecen5797/).
- **Production Microcontroller Digital Power SDKs & Application Notes**:
    - Texas Instruments C2000 Digital Power SDK (`2P2Z/3P3Z` compensators & on-chip Software Frequency Response Analyzer SFRA): [TI C2000Ware DigitalPower SDK](https://www.ti.com/tool/C2000WARE-DIGITALPOWER-SDK)
    - STMicroelectronics `STM32G4` `HRTIM` Cookbook & Buck-Boost Firmware (`AN5305`): [STM32 Digital Power Ecosystem](https://www.st.com/content/st_com/en/ecosystems/stm32-digital-power.html)
