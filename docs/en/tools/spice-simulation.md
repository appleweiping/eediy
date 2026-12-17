# Advanced SPICE Simulation & Convergence Debugging (`ngspice` / `LTspice` / `Xyce`)

While taking introductory circuits and microelectronics courses such as [MIT 6.002](../courses/circuits/mit-6002.md), [MIT 6.101](../courses/circuits/mit-6101.md), or [UCLA Razavi Electronics](../courses/analog-ic/ucla-razavi-electronics.md), most beginners treat SPICE as a magic black box: draw a schematic, hit Run, and eyeball a trace. That mental model shatters the first time you simulate a high-gain folded-cascode OTA, a dead-time half-bridge converter, or a ring oscillator and hit **`Timestep too small`** or **`Singular matrix / No convergence in DC operating point`**.

Mastering SPICE means understanding what the numerical solver is actually computing underneath (Newton-Raphson nonlinear root-finding coupled with Trapezoidal or Gear implicit integration), **systematically diagnosing non-convergence from circuit physics first, and scripting multi-corner PVT and Monte Carlo regressions from Python**.

---

## 1. Choosing the Right Free / Open-Source SPICE Engine

Avoid tribal debates over simulators—experienced hardware engineers match the solver to the task:

| Simulator | Core Strengths & Sweet Spot | Trade-offs |
| --- | --- | --- |
| **[LTspice](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html)** (Freeware by Analog Devices) | Discrete analog design, op-amp signal chains, and **exceptionally fast switching power converter (`Buck`/`Boost`/`LLC`) transient solvers**; ships with thousands of validated ADI/Linear macromodels | Closed-source (runs via Wine on Linux); clunky for multi-corner foundry CMOS PDK directory trees and custom Verilog-A models |
| **[ngspice](https://ngspice.sourceforge.io/)** (Open-Source Standard, v42+) | **De-facto open-source IC simulator**; native compatibility with `SkyWater SKY130`, `GF180MCU`, and `IHP SG13G2` BSIM4/PSP models (including compiled Verilog-A via OpenVAF/OSDI); rich `.control` scripting and C shared-library API | Modest single-node multithreaded scaling on massive post-layout extracted RC netlists (>50k nodes) |
| **[Xyce](https://xyce.sandia.gov/)** (Sandia National Labs Open-Source) | Purpose-built **MPI-parallel SPICE solver** engineered for massive post-layout parasitic networks and full-chip mixed-signal verification | Heavier setup for quick 10-transistor interactive sketching compared to `ngspice` or `LTspice` |

---

## 2. Five Essential Analysis Directives & Subtle Traps

### 1. Operating Point & DC Sweeps (`.op` & `.dc`)
Every small-signal analysis (`.ac`, `.noise`) begins by solving the nonlinear KCL equation system $f(\mathbf{v}) = \mathbf{0}$ for a static DC operating point.
- **Mandatory Sanity Check**: Always inspect `.op` device parameters before celebrating an `.ac` Bode plot! Verify every transconductance and current-mirror MOSFET has $V_{DS} > V_{DS,\text{sat}}$ with at least `80–150 mV` headroom. Ideal current sources in early testbenches can force unphysical rail voltages while still producing deceptive small-signal gain numbers.

### 2. Small-Signal Frequency Response & Loop Stability (`.ac`)
Running `.ac dec 100 1 10G` linearizes every nonlinear transistor around its `.op` bias point into constant $g_m$, $g_{ds}$, $C_{gs}$, and $C_{gd}$ elements. Consequently, **`.ac` is completely blind to large-signal slew-rate limiting, output stage clipping, and switch charge injection**!
- **Never Break a Feedback Loop Open at DC**: Cutting a high-gain op-amp feedback loop directly causes microvolts of input offset times open-loop gain to slam the output into a supply rail, ruining the DC bias point. Break the loop for AC only by inserting a giant inductor (`L_break 1 TH`, short at DC, open at AC) and coupling your `AC 1` probe source through a giant capacitor (`C_inj 1 TF`), or implement **Middlebrook / Tian double-injection loop-gain measurement** to preserve exact bilateral impedance loading.

### 3. Nonlinear Transient & Harmonic Distortion (`.tran` & `.four`)
- **The Adaptive Maximum-Timestep Trap**: In `.tran 1n 100u`, the first parameter is merely a printing step hint; during slow waveform regions the solver stretches internal integration steps aggressively, which can suppress oscillator startup or corrupt FFT spectral purity. When simulating high-$Q$ oscillators or measuring Total Harmonic Distortion (THD) via `.four 100k V(out)`, **always enforce an explicit fourth argument `Tmax`** (e.g., `.tran 1n 100u 0 5n`, at least 50–100 points per fundamental period) and disable waveform compression in LTspice (`.options plotwinsize=0`).
- **Avoid Blind `UIC` (`Use Initial Conditions`)**: Appending `uic` skips `.op` completely and slams voltage sources on at $t=0$, frequently generating hundreds of amperes of unphysical capacitor current spikes. To test oscillator or bandgap startup realistically, ramp your supply rail using a piecewise-linear source `Vdd vdd 0 PWL(0 0 200n 1.8)`.

### 4. Integrated Spectral Noise (`.noise`)
`.noise V(out) Vin dec 50 1 100M` computes the uncorrelated $4kTR$ resistor thermal noise plus MOSFET channel thermal and $1/f$ flicker noise contributions propagated to `V(out)` (`onoise_spectrum`) and divides by the small-signal transfer gain to yield input-referred noise (`inoise_spectrum`). Always integrate `onoise_spectrum` across the full noise bandwidth to verify against fundamental $kT/C$ limits.

---

## 3. Convergence Debugging Playbook: Crushing `Timestep too small`

When Newton-Raphson iterations fail to bring KCL current residuals below `Abstol + Reltol * |I|` at a timepoint, SPICE repeatedly halves $\Delta t$ until hitting the femtosecond floor and aborting with **`Timestep too small`**. Failure at $t = 0$ throws **`No convergence in DC operating point`** or **`Singular matrix`**.

!!! warning "90% of Convergence Failures Come from Unphysical Ideal Schematics"
    Before loosening numerical solver tolerances, audit your netlist against four classic topological mistakes:
    1. **Floating High-Impedance DC Nodes**: The midpoint between two series capacitors, or two ideal current sources fighting each other without a DC bleed path (common in switched-capacitor CMFB blocks before switches toggle), makes the nodal admittance matrix non-invertible (**Singular Matrix**). *Fix*: Add a `10 GOhm` bleed resistor to ground or provide a `.nodeset`.
    2. **Parallel Voltage-Source / Zero-ESR Loops**: Connecting ideal voltage sources in parallel or switching ideal zero-resistance switches across ideal capacitors generates infinite current derivatives. *Fix*: Include realistic milliohm series resistance (`10 mOhm` to `50 mOhm`) on supply rails and decoupling capacitors.
    3. **Discontinuous Behavioral `if()` Expressions**: Writing a hard switching behavioral source like `B1 out 0 V = V(in) > 0 ? 1.8 : 0` creates an infinite derivative at zero, causing Newton tangent lines to ping-pong endlessly across the threshold! *Fix*: Use infinitely differentiable hyperbolic tangents such as `0.9 * (1 + tanh(20 * V(in)))` followed by a `1 kOhm + 10 fF` RC pole.
    4. **Zero-Capacitance Nonlinear Models**: Bare `.model` diodes or switches with `Cjo=0` allow instantaneous zero-time voltage jumps that defeat adaptive timestep control.

### Practical `ngspice` Convergence Rescue Directives

Once your circuit topology is physically sound—for example, when simulating high-gain regenerative comparators, latches, or stiff power stages—apply these surgical directives:

```spice
* 1. Guide initial DC Newton iterations without forcing false bias (.nodeset releases once converged, unlike .ic!)
.nodeset V(out)=0.9 V(cascode_bias)=1.1

* 2. Add tiny 1 fF shunt capacitance from every node to GND (cshunt) and switch to Gear damping for stiff switching transients
.options gmin=1e-12 abstol=1e-12 vntol=1e-6 reltol=0.001
.options cshunt=1e-15 method=gear itl1=500 itl4=100
```

- **`method=gear`** (2nd-order Gear integration) introduces slight high-frequency numerical damping that eliminates fake point-to-point sawtooth oscillations (*trapezoidal ringing*) in switching converters. (Caveat: stick to default `trapezoidal` for high-$Q$ LC oscillators so numerical damping does not artificially kill real oscillation!)

---

## 4. Runnable Python + `ngspice` Multi-Corner PVT Automation Script

Professional analog engineers never verify 27 process-voltage-temperature corners by clicking GUI dialogs manually. Below is a complete self-contained workflow pairing a **parameterized SPICE testbench `rc_stage.sp`** with a **Python batch runner `sweep_pvt.py`**.

Save the parameterized `ngspice` deck as `rc_stage.sp`:

```spice
* Parameterized Active Stage Regression Testbench
.param VDD_VAL=1.80 R_SCALE=1.0
.temp 27

Vdd vdd 0 DC {VDD_VAL}
Vin in  0 DC 0.9 AC 1.0

* Replace with .include "ota_netlist.spice" and .lib PDK corner in full IC designs
R1 in  mid {10k * R_SCALE}
C1 mid 0   1.59p
Eamp out 0 mid 0 10.0
Rout out 0 1k
Cload out 0 5p

.control
op
ac dec 50 1k 1G
meas ac dc_gain_db FIND vdb(out) AT=10k
meas ac f_3db WHEN vdb(out)='dc_gain_db - 3.0'
echo "RESULT_CSV,$&dc_gain_db,$&f_3db" > sim_metric.csv
quit
.endc
.end
```

Drive all corners headlessly via `ngspice -b` and tabulate results with `sweep_pvt.py`:

```python
import itertools
import pathlib
import re
import subprocess

TEMPLATE = pathlib.Path("rc_stage.sp").read_text(encoding="utf-8")

vdd_corners = [1.62, 1.80, 1.98]
temps_c = [-40, 27, 125]
r_process_scales = [("FAST_RC", 0.80), ("TYP_RC", 1.00), ("SLOW_RC", 1.20)]

print(f"{'Corner':<10} | {'VDD (V)':<7} | {'Temp (C)':<8} | {'Gain (dB)':<10} | {'f_-3dB (MHz)':<12}")
print("-" * 58)

for (proc_name, r_scale), vdd, temp in itertools.product(r_process_scales, vdd_corners, temps_c):
    deck = re.sub(r"\.param VDD_VAL=.*", f".param VDD_VAL={vdd} R_SCALE={r_scale}", TEMPLATE)
    deck = re.sub(r"\.temp .*", f".temp {temp}", deck)
    run_sp = pathlib.Path("run_tmp.sp")
    run_sp.write_text(deck, encoding="utf-8")

    subprocess.run(["ngspice", "-b", str(run_sp)], check=True, capture_output=True)
    _, gain_str, bw_str = pathlib.Path("sim_metric.csv").read_text().strip().split(",")
    print(f"{proc_name:<10} | {vdd:<7.2f} | {temp:<8d} | {float(gain_str):<10.2f} | {float(bw_str)/1e6:<12.2f}")
```

!!! tip "Turn `.meas` Directives into Analog Unit Tests"
    Combine SPICE `.meas` statements (`GBW`, phase margin `PM`, settling time, quiescent current `I(Vdd)`) with Python assertions (`assert pm_deg >= 55.0`). Whenever you resize a cascode mirror or Miller compensation capacitor, one 20-second script execution tells you immediately whether worst-case `SS, 125°C, 1.62 V` still closes spec.

---

## Official Documentation & Primary References

- **ngspice Official Manual (`.control` scripting & convergence options)**: [ngspice.sourceforge.io/docs.html](https://ngspice.sourceforge.io/docs.html)
- **LTspice Official Download & Documentation**: [analog.com — LTspice Simulator](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html)
- **Sandia Xyce Parallel Electronic Simulator**: [xyce.sandia.gov](https://xyce.sandia.gov/)
- **Ken Kundert's Designer's Guide Community (SPICE & Spectre accuracy papers)**: [designers-guide.org](https://designers-guide.org/)
