# Open-Source Analog IC Flow: `SkyWater SKY130` / `IHP SG13G2`, `xschem`, `Magic`/`KLayout` DRC/LVS & PEX

Undergraduate microelectronics homework problems routinely assume textbook square-law constants ($\mu_n C_{ox} = 200\,\mu\text{A/V}^2$, $\lambda = 0.1\,\text{V}^{-1}$). Below **180 nm in real foundry silicon**, carrier velocity saturation, vertical-field mobility degradation, drain-induced barrier lowering (DIBL), and moderate/weak-inversion biasing cause textbook square-law equations to miss real transconductance $g_m$ and output resistance $r_o$ by more than a factor of two.

Historically, independent learners were locked out of real IC design by strict foundry NDAs and six-figure commercial layout licenses. Today, manufacturable open-source foundry PDKs—**`SkyWater SKY130`**, **`GF180MCU`**, and **`IHP SG13G2`**—paired with **`xschem` + `ngspice` + `Magic` / `KLayout` + `netgen`** let you execute the complete industrial analog IC signoff pipeline on a personal laptop: **$g_m/I_D$ schematic sizing, multi-corner PVT and Pelgrom mismatch Monte Carlo, common-centroid physical layout, DRC/LVS verification, and RC post-layout parasitic extraction (PEX)**.

---

## 1. Comparing the Three Manufacturable Open-Source Foundry PDKs

Inside the [IIC-OSIC-TOOLS container](env-git-makefile.md) or via `volare`, you have immediate access to three foundry-backed open PDKs with full compact models, DRC decks, and parasitic extraction tables:

| Open PDK | Process Node & Metal Stack | Key Active & Passive Devices | Ideal Target Courses & Tapeout Projects |
| --- | --- | --- | --- |
| **[SkyWater SKY130](https://skywater-pdk.readthedocs.io/)** | 130 nm CMOS (local interconnect `li1` + 5 metal layers) | `1.8 V` core FETs (`nfet_01v8` / `pfet_01v8`), `5.0 V` thick-oxide I/O FETs, native/low-$V_T$ devices, high-rho poly resistors, MiM capacitors; 45-corner BSIM4 + mismatch models | [Stanford EE 214B](../courses/analog-ic/stanford-ee214b.md), [UCB EE 140](../courses/analog-ic/ucb-ee140-240.md), [Stanford EE 315 SAR ADCs](../courses/mixed-signal-ic/stanford-ee315-adc.md), and TinyTapeout analog/mixed-signal shuttles |
| **[IHP SG13G2](https://github.com/IHP-GmbH/IHP-Open-PDK)** | 130 nm **SiGe BiCMOS** (5 thin metals + 2 ultra-thick RF `TopMetal1/2` layers) | `1.2 V` core & `3.3 V` I/O CMOS **plus $f_T \approx 300\,\text{GHz}$ / $f_{\max} \approx 350\,\text{GHz}$ SiGe Heterojunction Bipolar Transistors (HBTs)** (PSP + HICUM/L2 models) and high-$Q$ RF inductors | [UCLA Razavi RFIC](../courses/em-rf-antennas/ucla-razavi-rfic.md) LNAs, LC-VCOs, mixers, mmWave front-ends, and high-speed SerDes |
| **[GF180MCU](https://gf180mcu-pdk.readthedocs.io/)** | 180 nm CMOS (up to 6 metal layers) | Native `3.3 V` / `5.0 V` / `6.0 V` generous headroom MOSFETs, MiM caps, and poly/well resistors | [TAMU Power Management ICs (LDO/DC-DC)](../courses/mixed-signal-ic/tamu-pmic-ldo-dcdc.md), bandgaps, and precision sensor AFEs |

If running natively on Ubuntu / WSL2 without Docker, install the analog tool suite and fetch `SKY130` in three commands:

```bash
sudo apt update && sudo apt install -y xschem ngspice magic klayout netgen-lvs
pip install volare
export PDK_ROOT="$HOME/.volare"
volare enable --pdk sky130 0fe599b2afb6708d281543108caf8310912f54af
```

---

## 2. Schematic Sizing: `xschem` & $g_m/I_D$ Lookup-Table Characterization

### 1. Generating a Foundry 130 nm $g_m/I_D$ Characterization Deck

Modern CMOS sizing (popularized by Boris Murmann and Paul Jespers) replaces square-law guesswork with **transconductance efficiency $g_m/I_D$ (in $\text{S/A}$ or $\text{V}^{-1}$)** as the primary design knob: choosing high $g_m/I_D \in [16, 22]\,\text{V}^{-1}$ (moderate/weak inversion) maximizes power efficiency and voltage headroom at the expense of lower transit frequency $f_T = \frac{g_m}{2\pi C_{gg}}$; choosing low $g_m/I_D \in [6, 10]\,\text{V}^{-1}$ (strong inversion) maximizes speed and current-mirror $V_T$-mismatch immunity.

Save the deck below as `sky130_gmid_lut.sp` and execute `ngspice -b sky130_gmid_lut.sp` to tabulate $g_m/I_D$, intrinsic gain $g_m r_o$, $f_T$, and drain current density $I_D/W$ directly from BSIM4 silicon models (see [Advanced SPICE Simulation](spice-simulation.md) for solver and scripting details):

```spice
* SKY130 1.8V NMOS gm/Id, Intrinsic Gain (gm/gds), and fT Characterization
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" tt

Vgs G 0 DC 0.65
Vds D 0 DC 0.90
Vsb S 0 DC 0.00

* SKY130 internal library scaling accepts W and L directly in microns (um)
Xmn D G S S sky130_fd_pr__nfet_01v8 W=10 L=0.5 nf=2

.control
save all @m.xmn.msky130_fd_pr__nfet_01v8[id]
+        @m.xmn.msky130_fd_pr__nfet_01v8[gm]
+        @m.xmn.msky130_fd_pr__nfet_01v8[gds]
+        @m.xmn.msky130_fd_pr__nfet_01v8[cgg]
dc Vgs 0.20 1.50 0.01

let id   = @m.xmn.msky130_fd_pr__nfet_01v8[id]
let gm   = @m.xmn.msky130_fd_pr__nfet_01v8[gm]
let gds  = @m.xmn.msky130_fd_pr__nfet_01v8[gds]
let cgg  = abs(@m.xmn.msky130_fd_pr__nfet_01v8[cgg])
let gmid = gm / id
let gain = gm / gds
let ft   = gm / (2 * pi * cgg)
let jdw  = id / 10.0

wrdata sky130_nmos_L0p5.txt gmid gain ft jdw
quit
.endc
.end
```

### 2. Clean Hierarchy Discipline in `xschem` (DUT vs. Testbench)

Launch `xschem` from a workspace containing the PDK `xschemrc` file and enforce a **strict boundary between your manufacturable Device Under Test (DUT) cell and your simulation testbench**:

- **Manufacturable DUT Schematic (`ota_5t.sch`)**: Must contain **zero ideal SPICE voltage/current sources (`vsource`/`isource`)**—only real foundry PDK primitives (`nfet_01v8`, `pfet_01v8`, `mim_cap`, poly resistors) and explicit I/O pins (`VDD`, `VSS`, `VINP`, `VINN`, `IBIAS`, `VOUT`). Ideal SPICE sources cannot be fabricated in silicon and will immediately break LVS netlist matching!
- **Simulation Testbench (`tb_ota_5t.sch`)**: Instantiates the `ota_5t.sym` symbol, attaches external `1.8 V` supplies, bias sources, feedback passive networks, load capacitance, and a `code.sym` block holding `.lib ... tt` and `.control` directives.

---

## 3. Physical Layout, DRC/LVS Signoff & Post-Layout Parasitic Extraction (PEX)

Here lies the sharpest divide between digital and analog VLSI: **a digital block that passes LVS and static timing usually works on first silicon; an analog block with 100% correct LVS connectivity can still fail catastrophically from 30 mV of asymmetric offset or oscillate uncontrollably due to 40 fF of unmodeled routing capacitance.**

### 1. Four Non-Negotiable Analog Layout Rules (`Magic` & `KLayout`)

1. **Multi-Finger Transistor Folding**: Never draw a single $W = 40\,\mu\text{m}$ stripe (excessive poly gate resistance degrades high-frequency thermal noise and speed). Fold devices into multiple parallel unit fingers (e.g., `nf=8` fingers of $W_f = 5\,\mu\text{m}$) sharing source/drain diffusion regions to cut junction capacitance $C_{db}$ nearly in half.
2. **Common-Centroid Interdigitation (`ABBA`) & Identical Current Orientation**: Split differential pairs and precision current mirrors into even finger counts arranged symmetrically (`A-B-B-A` or 2D cross-quads) with identical left-to-right current flow so linear process and thermal gradients cancel to first order.
3. **Edge Dummy Devices**: Polysilicon etching and shallow-trench isolation stress (LOD / WPE) alter the outermost fingers of an array. Flank every matched array on both ends with tied-off dummy fingers (`G=S=D=VSS` for NMOS, `VDD` for PMOS) so every active finger sees identical optical and mechanical surroundings.
4. **Low-Impedance Guard Rings**: Surround NMOS blocks with continuous `P+` substrate tap rings tied to quiet `VSS` and surround PMOS N-wells with `N+` tap rings tied to `VDD`. Guard rings sink injected substrate noise currents from nearby digital clocks and prevent destructive CMOS thyristor latch-up.

### 2. Batch `Magic` Parasitic Extraction & `netgen` LVS Commands

Once your layout `ota_5t.mag` reports **zero live DRC violations** in `Magic`, run headless batch extraction and `netgen` LVS verification from your terminal or `Makefile`:

```bash
# Step 1: Run Magic headlessly to export both a clean LVS netlist and a full RC PEX netlist
magic -dnull -noconsole -rcfile "$PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc" << 'EOF'
load ota_5t.mag
select top cell
extract all

# 1. Export clean connectivity netlist for LVS comparison
ext2spice lvs
ext2spice -o ota_5t_lvs.spice

# 2. Extract parasitic wiring capacitances (>= 0.01 fF) and resistances (>= 10 Ohm) for PEX simulation
ext2spice lvs
ext2spice cthresh 0.01
ext2spice rthresh 10
ext2spice subcircuit top on
ext2spice -o ota_5t_pex.spice
quit -noprompt
EOF

# Step 2: Verify exact topological and W/L parameter equivalence via netgen (must report "Circuits match uniquely"!)
netgen -batch lvs \
    "ota_5t_lvs.spice ota_5t" \
    "ota_5t_xschem.spice ota_5t" \
    "$PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl" \
    lvs_report.log
```

!!! danger "Final Silicon Gate: Re-Verify Phase Margin & PVT Corners on the PEX Netlist"
    Seeing `Circuits match uniquely` in `lvs_report.log` is only half the battle. Swap `ota_5t_xschem.spice` for **`ota_5t_pex.spice`** inside your testbench and re-run your full `{tt, ff, ss, sf, fs}` $\times$ `{-40°C, 27°C, 125°C}` corner matrix plus 100-run Pelgrom mismatch (`tt_mm`) Monte Carlo:
    - Inspect non-dominant high-impedance cascode and mirror nodes carefully—extracted metal-to-substrate and metal-to-metal coupling capacitances routinely shave $10^\circ\text{–}20^\circ$ off pre-layout phase margin, requiring Miller capacitor tuning or shorter higher-metal routing before tapeout.

---

## Official Documentation & Primary References

- **SkyWater SKY130 PDK Documentation**: [skywater-pdk.readthedocs.io](https://skywater-pdk.readthedocs.io/)
- **IHP SG13G2 130 nm BiCMOS Open PDK**: [github.com/IHP-GmbH/IHP-Open-PDK](https://github.com/IHP-GmbH/IHP-Open-PDK)
- **xschem Schematic Capture Manual**: [xschem.sourceforge.io](https://xschem.sourceforge.io/)
- **Magic VLSI Layout & Extraction Tutorials**: [opencircuitdesign.com/magic](http://opencircuitdesign.com/magic/)
- **netgen LVS Reference Manual**: [opencircuitdesign.com/netgen](http://opencircuitdesign.com/netgen/)
- **Boris Murmann Open $g_m/I_D$ Design Repository**: [github.com/bmurmann/Book-on-gm-ID-design](https://github.com/bmurmann/Book-on-gm-ID-design)
