# SPICE & SKY130 Open-Source Analog IC Flow

In circuits and analog IC design, **SPICE must become your second chalkboard from week one**. Hand derivations of DC bias points, small-signal gain, dominant poles, and phase margin only become real engineering insight when you confront full nonlinear device models in a simulator.

Use a **two-stage simulation progression**: start with **`LTspice`** for introductory circuits, discrete op-amps, and power converters; the moment you start CMOS microelectronics and IC design, move directly to **`xschem` + `ngspice 42` + `SkyWater SKY130`**.

---

## Stage 1: Fast Circuit Sketching with `LTspice`

While working through [MIT 6.002](../courses/circuits/mit-6002.md), [MIT 6.101](../courses/circuits/mit-6101.md), and [CU Boulder Power Electronics](../courses/em-rf-power/cuboulder-power-electronics.md), Analog Devices' free **[LTspice](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html)** is the fastest interactive schematic scratchpad:

- **Four Essential Analysis Directives**:
    - `.op`: DC operating-point check—always verify every MOSFET sits comfortably in saturation ($V_{DS} > V_{GS} - V_{TH}$) rather than accidentally trioding.
    - `.ac dec 100 1 10G`: Small-signal Bode magnitude and phase sweeps to extract DC gain $A_0$, unity-gain bandwidth (GBW), and phase margin (PM).
    - `.tran 0 5m 0 100n`: Large-signal nonlinear time-domain simulation for slew rate, clipping distortion, startup transients, and converter inductor ripple.
    - `.noise V(out) Vin dec 100 1 100M`: Integrated input- and output-referred thermal plus $1/f$ flicker noise spectral density.
- **Loop-Gain Break Tip**: Never break a high-gain op-amp feedback loop open at DC (bias point will rail!). Insert a **huge inductor (e.g., `1 TH`)** in the feedback loop to pass DC while blocking AC, and couple your AC test source through a **huge capacitor (`1 TF`)**, or use Middlebrook voltage/current double injection.

---

## Stage 2: Foundry-Grade CMOS Design with `xschem` + `ngspice` + `SkyWater SKY130`

Undergraduate homework problems routinely assume textbook square-law constants ($\mu_n C_{ox} = 200\,\mu\text{A/V}^2$, $\lambda = 0.1\,\text{V}^{-1}$). Below **180 nm**, velocity saturation, mobility degradation, DIBL, and moderate/weak-inversion operation cause naive square-law sizing equations to miss simulated silicon by more than $2\times$.

**SkyWater SKY130** is an open-source, manufacturable 130 nm CMOS foundry PDK featuring 1.8 V core MOSFETs (`sky130_fd_pr__nfet_01v8` / `pfet_01v8`), 5 V thick-oxide I/O devices, MiM capacitors, high-sheet-rho poly resistors, and complete 45-corner BSIM4 + mismatch models.

### 1. One-Command Setup on Ubuntu / WSL2

```bash
# Install open-source analog EDA suite on Ubuntu 24.04 / WSL2
sudo apt update && sudo apt install -y ngspice xschem klayout magic
# Fetch pre-built SkyWater SKY130 PDK via volare
pip install volare
volare enable --pdk sky130 0fe599b2afb6708d281543108caf8310912f54af
```

### 2. Minimal Runnable SKY130 BSIM4 `gm/Id` Sweep Deck

Save the following netlist as `sky130_gmid.sp` and run `ngspice -b sky130_gmid.sp` to sweep transconductance efficiency $g_m/I_D$ and intrinsic gain $g_m r_o$ across weak, moderate, and strong inversion on a real 130 nm NMOS:

```spice
* SKY130 1.8V NMOS gm/Id Characterization Sweep
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" tt

Vgs G 0 DC 0.6
Vds D 0 DC 0.9
Vsb S 0 DC 0

Xmn D G S S sky130_fd_pr__nfet_01v8 W=10 L=0.5

.control
save all @m.xmn.msky130_fd_pr__nfet_01v8[id] @m.xmn.msky130_fd_pr__nfet_01v8[gm] @m.xmn.msky130_fd_pr__nfet_01v8[gds]
dc Vgs 0.2 1.4 0.02
let id  = @m.xmn.msky130_fd_pr__nfet_01v8[id]
let gm  = @m.xmn.msky130_fd_pr__nfet_01v8[gm]
let gds = @m.xmn.msky130_fd_pr__nfet_01v8[gds]
let gmid = gm / id
let a0   = gm / gds
wrdata gmid_sky130_L0p5.txt gmid a0 id
quit
.endc
.end
```

### 3. Three-Step Silicon Signoff Checklist for Self-Study IC Projects

When sizing folded-cascode OTAs, dynamic comparators, or bandgaps in [Stanford EE 214B](../courses/analog-ic/stanford-ee214b.md) and [UCB EE 140](../courses/analog-ic/ucb-ee140-240.md), never stop at nominal `TT, 27°C, 1.80 V`:

1. **Multi-Corner PVT Verification**: Script Python sweeps across `{tt, ff, ss, sf, fs}` $\times$ `{-40°C, 27°C, 125°C}` $\times$ `{1.62V, 1.80V, 1.98V}` and verify that worst-case slow-hot-low-voltage (`SS, 125°C, 1.62V`) still meets GBW, phase margin ($\ge 60^\circ$), and $V_{DS} - V_{DS,\text{sat}}$ headroom.
2. **Pelgrom Mismatch Monte Carlo**: Switch the library corner to `tt_mm` and run 100 Monte Carlo trials to verify input-referred offset $\sigma(V_{\text{OS}}) \propto 1/\sqrt{WL}$ and current-mirror matching.
3. **Physical Layout, DRC/LVS & Post-Layout PEX**: Draw common-centroid (`ABBA`) differential pairs with dummy guard rings in `Magic` or `KLayout`, pass DRC and `netgen` LVS against the `xschem` schematic, and re-simulate extracted RC parasitics.

---

## Primary References

- **LTspice Download**: [analog.com — LTspice Simulator](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html)
- **SkyWater SKY130 PDK Docs**: [skywater-pdk.readthedocs.io](https://skywater-pdk.readthedocs.io/)
- **xschem Manual**: [xschem.sourceforge.io](https://xschem.sourceforge.io/)
- **ngspice Documentation**: [ngspice.sourceforge.io](https://ngspice.sourceforge.io/docs.html)
- **Boris Murmann $g_m/I_D$ Starter Repo**: [github.com/bmurmann/Book-on-gm-ID-design](https://github.com/bmurmann/Book-on-gm-ID-design)
