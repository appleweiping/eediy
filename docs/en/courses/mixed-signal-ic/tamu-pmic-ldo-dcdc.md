# TAMU ECEN 610 & Rincón-Mora: Power Management Integrated Circuits (Bandgaps, LDOs & Integrated DC-DC)

> - **Core Lineage & Instructors**: Aydin Karsilayan / Jose Silva-Martinez (Texas A&M analog & PMIC curriculum) + Gabriel A. Rincón-Mora (Georgia Tech LDO & voltage-reference IC monograph tradition)
> - **Prerequisites**: Two-Stage Amplifier Pole Splitting ([UCLA EC ENGR 115A/B](../analog-ic/ucla-razavi-electronics.md)), Return-Ratio & Closed-Loop Port Impedance ([Caltech EE 114 / 115](../analog-ic/caltech-hajimiri-analog.md)), and First-Order Bandgaps ([UCB EE 140 / 240B](../analog-ic/ucb-ee140-240.md))
> - **Lab & Simulation Stack**: `xschem` + `ngspice` + `SkyWater SKY130` open PDK (LDO full-load transient droop & PSRR testbench) + Python (switched-capacitor charge-pump SSL/FSL efficiency modeling)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 75–100 hours (studying Rincón-Mora's LDO monograph & TAMU PMIC lectures + signing off a curvature-compensated bandgap and `100 mA` low-dropout regulator across load/PVT corners in `SKY130`)

## Engineering Perspective: Stabilizing Feedback Loops Whose Load Pole Moves Across Four Orders of Magnitude

Students new to IC design frequently underestimate **Power Management Integrated Circuits (PMICs)**, assuming a Low-Dropout Regulator (LDO) is nothing more than an op-amp driving a big PMOS pass transistor and two feedback resistors. That illusion evaporates during your very first corner sign-off for two structural reasons:

1. **A $10,000\times$ Moving Output Pole**: Unlike signal-path op-amps driving fixed picofarad loads, an LDO powering a wireless MCU or RF transceiver swings from **$10\ \mu\text{A}$ sleep current** to **$100\text{ mA}$ active transmit burst** within nanoseconds. Because the PMOS pass device's output conductance scales roughly linearly with load current ($g_{ds,\text{pass}} \propto I_{\text{load}}$), the output load pole $\omega_{p,\text{out}} \approx \frac{g_{ds,\text{pass}}}{C_{\text{out}}}$ slides across **four decades of frequency**! Loops compensated carelessly at full load slide their output pole right inside unity-gain crossover at light load, turning the regulator into a rail-to-rail oscillator during sleep mode.
2. **Massive Pass-Gate Capacitance ($30\text{–}100\text{ pF}$)**: Achieving a $150\text{ mV}$ dropout voltage at $100\text{ mA}$ requires millimeter-scale total PMOS gate width ($W = 20\text{–}60\text{ mm}$), hanging tens of picofarads of gate capacitance directly off the error amplifier and threatening a low-frequency internal second pole.

Combining Texas A&M University's Analog & Mixed-Signal Center (AMSC) PMIC curriculum with **Prof. Gabriel Rincón-Mora's** definitive monograph *Analog IC Design with Low-Dropout Regulators*, this module covers sub-$1\text{ V}$ curvature-compensated bandgaps, external-capacitor vs. output-cap-less LDO compensation, high-frequency Power-Supply Rejection Ratio (PSRR), and integrated switched-capacitor/buck DC-DC converters.

## Four Core Technical Pillars

### 1. Sub-$1\text{ V}$ Bandgaps & High-Order Curvature Compensation (Brokaw, Kuijk & Banba)

Goes beyond first-order PTAT + CTAT cancellation to confront the intrinsic nonlinear $T \ln(T/T_0)$ curvature of bipolar base-emitter voltage $V_{BE}(T)$, which limits first-order bandgaps to a parabolic "bow" of roughly $15\text{–}25\text{ ppm/}^\circ\text{C}$ across $-40^\circ\text{C}$ to $125^\circ\text{C}$. Covers self-biased **Brokaw** and **Kuijk** cells, resistive current-subtractor **Banba sub-$1\text{ V}$ bandgaps** (capable of generating $0.5\text{–}0.8\text{ V}$ references under $1.0\text{ V}$ supplies), piecewise/exponential curvature correction, and chopper offset cancellation down below $5\text{–}8\text{ ppm/}^\circ\text{C}$.

### 2. External-Capacitor vs. Output-Cap-Less CMOS LDO Pole-Splitting Strategies

Contrasts the two industrial LDO frequency-compensation paradigms:

- **Off-Chip Ceramic-Capacitor LDOs ($C_{\text{out}} = 1\text{–}4.7\ \mu\text{F}$)**: Pins the dominant pole permanently at the external output node ($\omega_{p1} = \frac{1}{R_{\text{out}} C_{\text{out}}}$), using a low-output-impedance intermediate voltage buffer (source follower or local feedback buffer) to push the pass-device gate pole $\frac{1}{R_{\text{buf}} C_{gg,\text{pass}}}$ well past unity-gain bandwidth, optionally assisted by controlled ESR or internal feedforward zeros;
- **Fully Integrated Output-Cap-Less LDOs** (powering localized on-die VCOs or digital islands with only $C_L = 50\text{–}200\text{ pF}$ of on-chip decoupling): Keeps the dominant pole internal via Miller or Ahuja current-buffer pole splitting, where **zero/light-load operation ($I_{\text{load}} \to 0$)** represents the worst-case stability corner requiring minimum bleeder currents, dynamic $Q$-damping, or adaptive zero tracking.

### 3. High-Frequency PSRR Roll-Off Paths & Load-Transient Droop Physics

- **Why $65\text{ dB}$ DC PSRR Collapses at $5\text{ MHz}$**: Above the error amplifier's bandwidth, loop gain rolls off at $-20\text{ dB/decade}$ and upstream switching-regulator ripple leaks to $V_{\text{out}}$ through pass-device $g_{ds}$, $C_{gd}$ capacitive division, and error-amplifier supply-mirror asymmetry. Crucially, for a common-source **PMOS pass device**, achieving high-frequency supply rejection requires the **pass gate AC voltage to track the noisy input supply $V_{\text{in}}$ $1:1$ in amplitude and phase** so $v_{sg,\text{pass}} = 0$!
- **Load-Step Voltage Droop ($\Delta V_{\text{droop}}$)**: When load current jumps by $\Delta I_{\text{load}}$ faster than loop response time $\Delta t_1 \approx \frac{1}{\omega_{\text{BW}}} + \frac{C_{gg,\text{pass}}\Delta V_G}{I_{\text{slew,buf}}}$, initial voltage undershoot is bounded solely by passive charge reservoir delivery: $\Delta V_{\text{droop}} \approx \frac{\Delta I_{\text{load}} \cdot \Delta t_1}{C_{\text{out}}} + \Delta I_{\text{load}} R_{\text{ESR}}$.

### 4. Switched-Capacitor Charge Pumps (SSL vs. FSL) & Integrated Buck Fundamentals

Derives the two asymptotic output-resistance regimes of switched-capacitor DC-DC converters (e.g., 2:1 series-parallel step-down and Dickson step-up pumps): the **Slow-Switching Limit ($R_{\text{SSL}} \propto \frac{1}{C_{\text{fly}} f_{sw}}$)** governed by charge-transfer capacity vs. the **Fast-Switching Limit ($R_{\text{FSL}} \propto \sum R_{\text{on}}$)** governed by switch conduction resistance, alongside bottom-plate parasitic switching losses.

## Runnable `ngspice` Testbench: CMOS LDO $100\ \mu\text{A} \to 50\text{ mA}$ Load-Transient Droop & Recovery

Save the deck below as `ldo_load_transient.cir` and run `ngspice -b ldo_load_transient.cir` to simulate a complete $1.8\text{ V} \to 1.2\text{ V}$ CMOS LDO (comprising an error OTA, low-impedance gate driver pushing a $36\text{ mm}$-wide PMOS pass array, feedback feedforward zero $C_{ff}$, and a $1\ \mu\text{F}$ output MLCC with $25\text{ m}\Omega$ ESR) slammed by a $50\text{ ns}$ load step from $100\ \mu\text{A}$ to $50\text{ mA}$:

```spice
* CMOS LDO Regulator Load-Transient & Recovery Testbench (1.8V -> 1.2V, 100uA to 50mA step)
* Execute via: ngspice -b ldo_load_transient.cir

VDD  vin   0  DC 1.8 AC 1
VREF vref  0  DC 0.6

* --- Error Amplifier (Gm_ea = 0.8 mS, Ro_ea = 250 kOhm -> DC gain = 46 dB) ---
G_ea  0    n_ea  fb  vref  0.8m
R_ea  n_ea 0     250k
C_ea  n_ea 0     0.4p
* Low-impedance intermediate gate buffer clamped within [0V, 1.8V] rails
B_buf n_buf 0 V = min(1.8, max(0.0, 0.9 + v(n_ea)))
R_buf n_buf vgate 120

* --- Large PMOS Pass Device Array (W = 36 mm, L = 0.5 um; C_gs ~ 35 pF) ---
.model PMOS_PASS PMOS (LEVEL=1 KP=140u VTO=-0.42 LAMBDA=0.06)
M_pass vout vgate vin vin PMOS_PASS W=36000u L=0.5u
C_gs_ext vgate vin  32p
C_gd_ext vgate vout 6p

* --- Resistive Divider (1.2V -> 0.6V) + Phase-Lead Feedforward Capacitor C_ff ---
R_fb1 vout fb   60k
R_fb2 fb   0    60k
C_ff  vout fb   4p

* --- Off-Chip 1 uF MLCC Capacitor (25 mOhm ESR) & 100 uA <-> 50 mA Pulsed Load ---
R_esr  vout n_cap 25m
C_out  n_cap 0    1.0u
I_load vout  0    PULSE(100u 50m 10u 50n 50n 30u 80u)

.control
tran 20n 60u
meas tran v_nom FIND v(vout) AT=9u
meas tran v_min MIN  v(vout) FROM=10u TO=25u
meas tran v_max MAX  v(vout) FROM=40u TO=55u
let droop_mv     = (v_nom - v_min) * 1e3
let overshoot_mv = (v_max - v_nom) * 1e3
echo "=== LDO 100uA -> 50mA Load-Step Sign-Off ==="
print v_nom v_min droop_mv overshoot_mv
quit
.endc
.end
```

Try two illuminating perturbations in this deck: (1) reduce `C_ff` from `4p` to `0.01p` to observe underdamped recovery ringing when phase lead disappears; (2) raise `R_buf` from `120` to `5k` to watch gate-slew starvation deepen transient droop by $> 5\times$! Swap `M_pass` directly for parallel `sky130_fd_pr__pfet_g5v0d10v5` (for $3.3\text{–}5.0\text{ V}$ inputs) or `sky130_fd_pr__pfet_01v8` arrays in `xschem` to complete a tapeout-ready `SKY130` LDO macro.

!!! warning "Silicon Layout & BOM Pitfalls: Missing Kelvin Feedback Sense Traces and MLCC DC-Bias Derating"
    1. **Metal IR Drop & Non-Kelvin Feedback Tapping**: At $200\text{ mA}$ load current, even $0.4\ \Omega$ of top-metal routing and bondwire resistance drops $80\text{ mV}$. If you connect the top of feedback resistor `R_fb1` near the pass-transistor drain fingers rather than routing a dedicated zero-current **Kelvin sense trace** directly to the output bondpad (or remote load pin), that entire $80\text{ mV}$ $IR$ drop falls **outside** the feedback loop, ruining load regulation!
    2. **Ceramic Capacitor DC-Bias Capacitance Collapse**: A miniature `1 μF 0402` MLCC biased at $1.8\text{–}3.3\text{ V}$ often retains only $0.35\text{–}0.5\ \mu\text{F}$ of effective small-signal capacitance (detailed in [Signal and Power Integrity (SI/PI)](../pcb-highspeed-hw/bogatin-feranec-sipi.md)), doubling the output pole frequency! Always sign off external-cap LDO stability across a 2D corner grid spanning $C_{\text{out,eff}} \in [0.3\ \mu\text{F}, 2.0\ \mu\text{F}]$ and $R_{\text{ESR}} \in [5\text{ m}\Omega, 200\text{ m}\Omega]$.

!!! tip "Use Thick-Oxide $5.0\text{ V}$ I/O Devices in `SKY130` When Regulating Off-Chip $3.3\text{ V}$ / $5\text{ V}$ Rails"
    Never connect thin-oxide $1.8\text{ V}$ core transistors (`nfet_01v8` / `pfet_01v8`) directly to a $3.3\text{ V}$ or $5.0\text{ V}$ battery/USB input! Instantiate `SKY130`'s thick-oxide `5.0V` devices (`sky130_fd_pr__pfet_g5v0d10v5` and `nfet_g5v0d10v5`) for the pass element and high-side error amplifier to prevent permanent gate-oxide breakdown.

## Verified Open Resources, Faculty Portals & Reference Books

- **Texas A&M Analog & Mixed-Signal Center (AMSC — Prof. Aydin Karsilayan `ECEN 610 / 607` mixed-signal & power-management portal)**:
  - Prof. Aydin Karsilayan Academic & Course Page: <https://people.engr.tamu.edu/karsilay/>
  - TAMU AMSC Group Portal: <https://analog.ece.tamu.edu/>
- **Georgia Tech Integrated Power-Management Lab (Prof. Gabriel A. Rincón-Mora — open tutorials, papers & design slides on LDOs, bandgaps, and micro-power converters)**: <https://rincon-mora.gatech.edu/>
- **Core Reference Textbooks**:
  1. Gabriel A. Rincón-Mora, *Analog IC Design with Low-Dropout Regulators* (2nd ed., McGraw-Hill—the standard engineering reference on LDO pole tracking, buffer impedance, cap-less stability, PSRR, and power-array layout).
  2. Bernhard Wicht, *Design of Power Management Integrated Circuits* (Wiley, 2024—comprehensive modern treatment of on-chip LDOs, gate drivers, level shifters, buck/boost converters, and switched-capacitor DC-DC ICs).
  3. Gabriel A. Rincón-Mora, *Voltage References: From Diodes to Precision High-Order Bandgap Circuits* (IEEE Press / Wiley).
