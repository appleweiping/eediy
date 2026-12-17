# TI Precision Labs: Op Amps & Precision Signal Conditioning

> - **Institution & Instructors**: Texas Instruments Precision Analog Applications Engineering Team (Art Kay, Tim Green, et al.)
> - **Prerequisites**: Linear Circuits & Op-Amp Feedback Basics (MIT 6.002 / Georgia Tech ECE 2040) and Bode Pole-Zero Phase-Margin Intuition (MIT 18.03)
> - **Lab & Simulation Stack**: `ngspice` / `LTspice` / `TINA-TI` (vendor macromodel noise & stability verification) + Python (worst-case error budgets & instrumentation-amplifier diamond-plot boundary calculators)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 45–60 hours (20+ modular video topics + official *TIPL Workbooks* hand-calculation and SPICE verification labs)

## Closing the Gap Between Textbook Virtual-Short Triangles and Production Analog Front-Ends

University electronics courses spend 90% of their op-amp lectures deriving idealized inverting and non-inverting gain ratios under infinite open-loop gain ($v_+ = v_-$, $i_+ = i_- = 0$). Even when a final exam mentions offset voltage or gain-bandwidth product in passing, students rarely learn how to read a real datasheet across Bipolar, JFET, CMOS, and Zero-Drift Chopper process families, assemble a **worst-case production temperature error budget**, or stop a buffer driving a `10 nF` shielded cable from erupting into oscillation.

Created by veteran Texas Instruments applications engineers (including Art Kay and stability specialist Tim Green), **TI Precision Labs — Op Amps** is one of the highest-yield practical curricula available to hardware engineers. Every 10–15 minute video skips academic fluff to dissect real datasheet curves, real failure modes, and worked SPICE workbook exercises—directly preparing you to design thermocouple/strain-gauge instrumentation front-ends, photodiode transimpedance amplifiers (TIAs), current-sense stages, and precision SAR ADC drivers.

## Core Technical Pillars Across Six Production Engineering Modules

1. **Worst-Case DC Error Budgeting: Input Offset Voltage $V_{\text{OS}}$, Drift $\frac{dV_{\text{OS}}}{dT}$, and Bias Current $I_B / I_{\text{OS}}$**
   Refer every static error source cleanly to the input: initial room-temperature $V_{\text{OS,max}}$, worst-case temperature drift across $-40\,^\circ\text{C}$ to $+125\,^\circ\text{C}$, finite PSRR and CMRR shifts, and input bias current $I_B$ flowing through source impedances. Understand how **zero-drift / chopper-stabilized op-amps** crush $V_{\text{OS}}$ down to single-digit microvolts ($\mu\text{V}$) and flicker noise down to DC—and how to filter high-frequency switching charge-injection spikes.
2. **Input & Output Headroom Realities: Rail-to-Rail Crossover Distortion and "Claw Curves"**
   - **Rail-to-Rail Input Crossover Distortion**: CMOS rail-to-rail-input op-amps wire a PMOS differential pair (active near $V_{EE}$) in parallel with an NMOS differential pair (active near $V_{CC}$). Whenever a non-inverting input signal sweeps across the transition region (~`1.0–1.3 V` below $V_{CC}$), active bias hands off from PMOS to NMOS—causing **$V_{\text{OS}}$ to jump abruptly by hundreds of microvolts to millivolts** and injecting hard THD spikes into precision ADC drives (solved in zero-crossover op-amps via internal charge pumps).
   - **Output Swing "Claw Curves" & Linear $A_{\text{OL}}$ Windows**: Even "rail-to-rail output" CMOS stages drop `50–300 mV` across output-FET $R_{\text{DS(on)}}$ under `10 mA` loads, and lose open-loop linearity well before hitting physical saturation. Always size headroom from the datasheet's $A_{\text{OL}}$ test conditions rather than unloaded saturation specs!
3. **Broadband Thermal Noise and $1/f$ Flicker Noise Integration**
   Extract voltage noise spectral density $e_n$ ($\text{nV}/\sqrt{\text{Hz}}$), $1/f$ corner frequency $f_c$, current noise density $i_n$ ($\text{pA}/\sqrt{\text{Hz}}$), and $4kTR$ resistor network thermal noise; shape them by the closed-loop noise gain and brick-wall equivalent noise bandwidth factor ($1.57\times f_{-3\text{dB}}$ for a first-order roll-off) to predict RMS and $6.6\sigma$ peak-to-peak output noise accurately.
4. **Capacitive-Load Instability and $R_{\text{iso}}$ / Dual-Feedback Compensation**
   Hanging a large load capacitance $C_L$ (coaxial cables, SAR ADC sampling networks, or MOSFET gates) directly on an op-amp output interacts with the op-amp's **open-loop output impedance $Z_o$** to create a second open-loop lag pole $f_{p2} = \frac{1}{2\pi R_o C_L}$. When $A_{\text{OL}}$ and noise gain $1/\beta$ intersect at a `40 dB/dec` rate of closure, phase margin collapses and the stage oscillates. Master extracting $Z_o$ in SPICE, sizing series **isolation resistors ($R_{\text{iso}}$)** to place a stabilizing left-half-plane zero, and deploying **dual-feedback ($R_{\text{iso}} + C_F + R_F$)** topologies when zero DC load-drop error is mandatory.
5. **Three-Op-Amp Instrumentation Amplifiers and the $V_{\text{CM}}$-vs-$V_{\text{OUT}}$ Diamond Plot**
   In a classic 3-op-amp instrumentation amplifier, the input stage amplifies differential signals by $G_1$ while passing input common-mode voltage $V_{\text{CM}}$ straight through at unity gain ($V_{A1, A2} = V_{\text{CM}} \pm \frac{G_1}{2} V_{\text{diff}}$). Consequently, **internal input-stage outputs $V_{A1}$ or $V_{A2}$ can slam into the supply rails even while external inputs and final $V_{\text{OUT}}$ appear well inside nominal rail limits!** Plotting all internal node bounds simultaneously yields the hexagonal/rhomboid **Diamond Plot** boundary.

## Four Counter-Intuitive Board-Design Pitfalls

!!! warning "Watch Out for Obsolete $R_+ = R_1 \parallel R_2$ Bias-Cancel Resistors and Single-Supply In-Amp Dead Zones"
    1. **Adding a "bias-current cancellation resistor" $R_+ = R_1 \parallel R_2$ on modern CMOS/JFET op-amps makes errors WORSE**: Old textbooks recommend placing $R_1 \parallel R_2$ in series with the `+` pin to cancel equal BJT base currents. On picoamp/femtoamp **CMOS or JFET op-amps**, $I_B$ comes from mismatched ESD-diode leakage where offset current $I_{\text{OS}} = |I_{B+} - I_{B-}|$ equals $I_B$ in magnitude—so adding $R_+$ yields zero DC cancellation while injecting unnecessary $4kTR_+$ thermal noise and stray input-pole lag!
    2. **Grounding `V_REF = 0 V` on a single-supply (`0–5 V`) instrumentation amplifier with near-ground sensors**: When a grounded bridge or thermocouple ($V_{\text{CM}} \approx 0.1\text{ V}$) applies a differential voltage, one of the two first-stage op-amp outputs tries to swing *below `0 V`* ($V_{A2} = V_{\text{CM}} - \frac{G_1}{2}V_{\text{diff}} < 0$), clipping internally against ground and corrupting gain completely! Bias both $V_{\text{CM}}$ and `REF` near mid-supply.
    3. **Leaving ground-plane copper directly underneath the inverting `IN-` pad**: Just `3–5 pF` of stray capacitance at `IN-` interacting with a `100 kOhm` feedback resistor creates a feedback lag pole (peaking high-frequency noise gain); void ground-plane copper beneath `IN-` and place a small `2–5 pF` phase-lead capacitor across $R_F$.

!!! tip "Essential Free Companion References"
    Download TI's free ***Analog Engineer's Pocket Reference*** PDF alongside the TIPL workbooks—its small-signal percent-overshoot-to-phase-margin chart lets you diagnose loop phase margin directly from a `50 mV` step test on any bench oscilloscope or `ngspice` run.

## Dual Verification Lab: Python In-Amp Diamond-Plot Calculator + `ngspice` $R_{\text{iso}}$ Capacitive-Load Stabilization

### Lab A: 30-Line Python Single-Supply Instrumentation-Amplifier Diamond-Plot Verifier

Run this Python script before committing a single-supply (`0 V` to `5.0 V`) 3-op-amp instrumentation amplifier ($G_1 = 10, G_2 = 1$) to PCB layout—exposing why $V_{\text{CM}} = 0.20\text{ V}$ with $V_{\text{REF}} = 0\text{ V}$ chokes off almost the entire positive output swing via internal node clipping:

```python
import numpy as np

# Single-supply (0 V .. 5.0 V) 3-op-amp Instrumentation Amplifier (G1 = 10, G2 = 1) Diamond-Plot Verifier
Vcc, Vee = 5.0, 0.0
headroom_stage1 = 0.15     # Stage-1 internal op-amp output rail headroom (150 mV)
headroom_stage2 = 0.10     # Stage-2 difference amplifier output rail headroom (100 mV)
G1, G2 = 10.0, 1.0

def valid_vout_window(v_cm, v_ref):
    v_outs = np.linspace(Vee + headroom_stage2, Vcc - headroom_stage2, 5001)
    v_diff = (v_outs - v_ref) / (G1 * G2)
    # Internal stage-1 node voltages V_A1 and V_A2 must stay strictly inside [Vee + headroom, Vcc - headroom]
    v_a1 = v_cm + 0.5 * G1 * v_diff
    v_a2 = v_cm - 0.5 * G1 * v_diff
    ok = (
        (v_a1 >= Vee + headroom_stage1) & (v_a1 <= Vcc - headroom_stage1) &
        (v_a2 >= Vee + headroom_stage1) & (v_a2 <= Vcc - headroom_stage1)
    )
    if not np.any(ok):
        return None
    return float(np.min(v_outs[ok])), float(np.max(v_outs[ok]))

for vcm, vref in [(0.20, 0.00), (0.20, 2.50), (2.50, 2.50), (4.60, 2.50)]:
    win = valid_vout_window(vcm, vref)
    label = np.round(win, 3) if win else "DEAD ZONE (internal stage clipped!)"
    print(f"V_CM = {vcm:4.2f} V, V_REF = {vref:4.2f} V -> Legal linear V_OUT window (V): {label}")
```

### Lab B: `ngspice` Capacitive-Load Ringing vs. $R_{\text{iso}}$ Phase-Margin Recovery on a `10 nF` Load

Save this netlist as `tipl_cap_load.cir` and run `ngspice tipl_cap_load.cir` to compare a `10 MHz` unity-gain buffer driving a `10 nF` cable load directly (where $R_o = 75\,\Omega$ forms a `212 kHz` loop pole causing `> 60%` small-signal step overshoot) against an $R_{\text{iso}} = 22\,\Omega$ compensated buffer:

```spice
* TI Precision Labs Stability Lab: Op-Amp Driving 10 nF Capacitive Load With vs Without R_iso
* Two-pole macromodel (Aol = 100 dB, GBW = 10 MHz) with realistic open-loop output resistance Ro = 75 Ohm
.subckt opamp_real inp inn out
  Rin inp inn 10Meg
  Gm1 0 n1 inp inn 1m
  R1  n1 0 100Meg
  C1  n1 0 15.915n
  Ebuf n2 0 n1 0 1.0
  Ro  n2 out 75.0
.ends

* 50 mV small-signal step probe (small-signal overshoot maps directly to closed-loop phase margin)
Vstep in 0 PULSE(0 50m 1u 10n 10n 25u 50u)

* Channel 1: Direct 10 nF load (Ro = 75 Ohm + 10 nF creates a 212 kHz lag pole -> severe ringing!)
X1 in out_uncomp opamp_real
CL1 out_uncomp 0 10n

* Channel 2: Series R_iso = 22 Ohm introduces an LHP zero at 723 kHz to restore phase margin
X2 in op2_pin opamp_real
Riso op2_pin out_comp 22.0
CL2 out_comp 0 10n

.control
  tran 20n 20u
  meas tran peak_uncomp_mv MAX v(out_uncomp)
  meas tran peak_comp_mv   MAX v(out_comp)
  let overshoot_uncomp_pct = (peak_uncomp_mv / 50m - 1.0) * 100.0
  let overshoot_comp_pct   = (peak_comp_mv / 50m - 1.0) * 100.0
  print overshoot_uncomp_pct overshoot_comp_pct
  quit
.endc
.end
```

## Verified Open Resources & Engineering Handbooks

- **TI Precision Labs Official Curriculum Hub & Downloadable Workbooks**: <https://www.ti.com/tool/TI-PRECISION-LABS>
- **TI Precision Labs — Op Amps Full Video Series ($V_{\text{OS}}$, $I_B$, Noise, Slew Rate, Bandwidth, Stability/$R_{\text{iso}}$, CMRR & ESD)**: <https://www.ti.com/video/series/precision-labs/ti-precision-labs-op-amps.html>
- **TI *Analog Engineer's Pocket Reference* & *Analog Engineer's Circuit Cookbooks***: <https://www.ti.com/design-resources/design-tools-simulation/analog-circuits/overview.html>
- **Analog Devices Open Technical Book — *Op Amp Applications Handbook* (edited by Walt Jung, complete free PDF chapters offering an ideal companion perspective)**: <https://www.analog.com/en/resources/technical-books/op-amp-applications-handbook.html>
- **Free SPICE Simulators**: `ngspice` (<https://ngspice.sourceforge.io/>) and Analog Devices `LTspice` (<https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html>).
