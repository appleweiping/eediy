# `KiCad` 4-Layer PCB Stackup, Return Paths, DRC & JLCPCB/PCBWay SMT Assembly Workflow

First-time PCB designers frequently assume that once every schematic ratsnest line is connected and DRC reports zero shorts, the fabricated board is guaranteed to work. Days later, the assembled prototype arrives: the MCU's 12-bit ADC flickers across 40 LSBs of noise, USB High-Speed enumeration drops randomly, or a synchronous Buck converter self-destructs under load step transients.

Above a few megahertz—or anywhere fast logic edges ($t_r \le 2\,\text{ns}$) and switching currents exist—**PCB copper traces are not ideal schematic wires; they are distributed transmission lines with roughly `1 nH/mm` of loop inductance and coupled electromagnetic fields**. Built around CERN- and Linux-Foundation-backed **[KiCad 8 / 9](https://www.kicad.org/)** and quick-turn SMT assembly services (JLCPCB, PCBWay, OSH Park), this guide walks through **4-layer controlled-impedance stackups, high-frequency return-current physics, pre-routing DFM constraints, automated `kicad-cli` fabrication scripts, and zero-surprise SMT assembly signoff** (pairing directly with [Phil's Lab KiCad Mixed-Signal Design](../courses/pcb-highspeed-hw/philslab-kicad-stm32.md) and [Bogatin SI/PI](../courses/pcb-highspeed-hw/bogatin-feranec-sipi.md)).

---

## 1. Why Start Directly on 4 Layers? Stackups & Return-Current Physics

A decade ago, students squeezed everything onto 2-layer boards to save money. Today, quick-turn fabs manufacture `100 mm × 100 mm` **4-layer prototypes for nearly the exact same USD 2 to USD 7 promo tier as 2-layer boards**, while eliminating 80% of crosstalk, ground-bounce, and radiated-EMI failures from first principles.

### 1. Recommended 4-Layer Stackups & Return-Path Inductance

For mixed-signal boards carrying MCUs/FPGAs, SPI/USB/RF traces, and DC-DC converters, choose one of two proven 4-layer stackups:

- **Stackup A (Preferred Signal-Integrity Default)**: `L1: Signal + Components` / `L2: Unbroken Solid GND` / `L3: Unbroken Solid GND (or local routed power)` / `L4: Signal`
- **Stackup B (Dense Multi-Rail Boards)**: `L1: Signal` / `L2: Unbroken Solid GND` / `L3: Power Plane` / `L4: Signal`

Why is an **unbroken Layer-2 ground plane** right underneath top-side components so transformative?
- **DC current follows the path of least resistance; high-frequency current follows the path of least loop inductance!** Even a `1 MHz` SPI clock driven by a modern `3.3 V` CMOS buffer with a `1 ns` rise time packs spectral energy up to $f_{\text{knee}} \approx \frac{0.5}{t_r} = 500\,\text{MHz}$. Its return current does not wander casually back to the battery—it **crowds tightly into the L2 reference plane directly beneath the L1 signal trace** to minimize enclosed magnetic flux area.
- **Never Route Across a Split Reference Plane**: Cutting a slot or routing a long power track across L2 directly underneath fast L1 signals forces the return current to detour around the slot, multiplying loop inductance tenfold, causing severe edge ringing, crosstalk, and common-mode dipole radiation.

### 2. Matching Fab Prepreg Stackups for Controlled $50\,\Omega$ & $90\,\Omega$ Impedance

Before routing RF microstrips ($50\,\Omega$ single-ended) or USB 2.0 differential pairs ($90\,\Omega$ differential), **select a specific manufacturer prepreg stackup code first** (for example, JLCPCB's thin-dielectric **`JLC04161H-3313`**, where L1-to-L2 prepreg thickness is `0.10 mm` with $\varepsilon_r \approx 4.05$; choosing thick `7628` prepreg instead balloons a $50\,\Omega$ trace to `~0.35 mm`, way too fat to enter fine-pitch QFN pads!):

1. Open **`KiCad -> PCB Calculator -> TransLine`** (and cross-check against your fab's online impedance calculator).
2. On a `3313` 4-layer stackup, a $50\,\Omega$ outer microstrip is roughly `0.16–0.18 mm` wide, while a $90\,\Omega$ USB differential pair uses roughly `0.15 mm` width / `0.15 mm` gap. Enter those exact rules into `Board Setup -> Design Rules -> Net Classes` before routing.

---

## 2. Four Layout Habits That Prevent First-Spin Failures

1. **Decoupling Capacitors ("Cap Before Pin" + Immediate Via Pairs)**:
   Place a `100 nF` 0402/0603 X7R MLCC flush against every IC `VDD` pin. Route supply copper into the capacitor pad *before* entering the IC pin, and drop a ground via **immediately adjacent to the capacitor's `GND` pad** straight into L2 (sharing a ground via 8 mm away adds ~8 nH of trace inductance, rendering the capacitor inductive and useless above `40 MHz`!).
2. **Crush the High-$di/dt$ Switching Hot Loop on DC-DC Converters**:
   When laying out [CU Boulder Power Electronics](../courses/power-energy/cuboulder-ecen5797.md) Buck/Boost converters, remember that inductor current is triangular and continuous—the discontinuous, ultra-high-$di/dt$ **Hot Loop** is **`C_IN` $\to$ High-Side MOSFET $\to$ Low-Side MOSFET / Diode $\to$ back to `C_IN` GND**. Keep those components packed tightly on the same outer layer connected by short, wide copper polygons!
3. **Add Companion Return-Current Stitching Vias on Layer Transitions**:
   Whenever a fast signal transitions from `L1` down to `L4` through a signal via, its image return current must simultaneously jump from `L2` to `L3`. Place a `GND` stitching via within `1–2 mm` of every high-speed signal transition via!
4. **Do Not Split `AGND` and `DGND` into Isolated Islands**:
   As emphasized in [Ott EMC & Grounding](../courses/pcb-highspeed-hw/emc-grounding-esd.md), slicing a PCB ground plane into separate `AGND` and `DGND` islands joined by a narrow neck almost always backfires once a single SPI/ADC control line crosses the gap. Instead, **pour one continuous solid `GND` plane across the entire board, and enforce strict spatial partitioning** (quiet analog front-end on one side, noisy MCU and switching regulators on the other). Because high-frequency digital return currents hug their own traces tightly over L2, they never wander into your analog region!

---

## 3. Pre-Routing Fab DFM Constraints & Headless `kicad-cli` Automation

Before drawing a single copper track, populate `File -> Board Setup -> Constraints` with conservative, zero-surcharge manufacturing limits:

- **Min Track Width / Min Clearance**: `0.127 mm` (`5 mil`; use `0.15–0.25 mm` for general logic signals and `>= 0.50 mm` or polygons for power rails)
- **Min Via Diameter / Min Via Drill**: **`0.60 mm` pad / `0.30 mm` drill** (zero-surcharge standard on virtually all 4-layer fabs; tighten to `0.45 mm / 0.20 mm` only under dense BGAs)
- **Copper-to-Board-Edge Clearance**: `>= 0.30 mm`

### Scripted DRC Gate & Gerber/Drill/CPL Export via `kicad-cli`

Alongside community GUI helpers like **`Fabrication Toolkit`**, `KiCad 8/9` includes **`kicad-cli`** for deterministic headless builds inside your [Makefile or CI workflow](env-git-makefile.md):

```bash
# 1. Fail-fast DRC check: exits non-zero if any unconnected ratsnest or clearance error exists!
kicad-cli pcb drc --severity-error --exit-code-violations \
    --output build/drc_report.rpt hardware/stm32_daq.kicad_pcb

# 2. Export 4-layer copper, solder mask, paste, silkscreen, and outline Gerbers
mkdir -p build/gerbers
kicad-cli pcb export gerbers \
    --layers "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts" \
    --no-x2 --subtract-soldermask \
    --output build/gerbers/ hardware/stm32_daq.kicad_pcb

# 3. Export PTH and NPTH Excellon drill files + drill map
kicad-cli pcb export drill --format excellon --excellon-units mm \
    --generate-map --map-format gerberx2 \
    --output build/gerbers/ hardware/stm32_daq.kicad_pcb

# 4. Export SMT Pick-and-Place Centroid (CPL / POS) CSV for automated assembly
kicad-cli pcb export pos --format csv --units mm --side both \
    --output build/cpl_positions.csv hardware/stm32_daq.kicad_pcb
```

---

## 4. Turnkey SMT Assembly Signoff Checklist (JLCPCB / PCBWay)

Ordering 2 to 5 PCBs with single-sided automated SMT assembly for passives and fine-pitch QFNs typically adds only USD 8 to USD 25 in setup labor—saving hours of tedious `0402` hand-tweezing. Never hit Pay before completing four final checks:

!!! warning "Four Pre-Payment SMT Signoff Checks"
    1. **Standardize on "Basic Parts" for Passives & Common Regulators**: On JLCPCB/LCSC (see [Datasheet & BOM Selection](datasheet-bom.md)), pick `0402`/`0603` resistors, MLCCs, LDOs, and crystals tagged as **Basic Parts**—they remain pre-loaded on factory feeders with zero feeder-loading surcharge, whereas every unique **Extended Part** adds a reel-loading fee.
    2. **Visually Verify Every Single IC Pin-1 Dot & Diode Cathode in the Web 3D Placement Preview!** Footprint zero-degree rotation conventions in CAD libraries frequently differ by `90°` or `180°` from tape-and-reel pocket orientation. **Never submit a CPL file blind**—zoom into every QFN, SOIC, diode bar, and polarized capacitor inside the fab's online DFM viewer and rotate misaligned parts before checkout!
    3. **Include Fiducials & Labeled Bring-Up Test Points**: Place three `1 mm` bare-copper `Fiducial` targets near board corners for optical pick-and-place alignment, and break out labeled `GND`, `3V3`, `SWDIO/SWCLK`, and `UART` probe pads for [Bench Bring-Up & Debugging](bench-debugging.md).
    4. **Inspect Your Final `gerbers.zip` in Standalone `KiCad Gerber Viewer`**: Open the exact zip archive you are uploading to verify solder-mask tenting, internal plane thermal reliefs, clear silkscreen polarity legends, and a closed `Edge.Cuts` perimeter.

---

## Official Documentation & Primary References

- **KiCad 8/9 Official Documentation & `kicad-cli` Reference**: [docs.kicad.org](https://docs.kicad.org/)
- **KiCad Fabrication Toolkit (One-Click JLCPCB Gerber/BOM/CPL Exporter)**: [github.com/bennymeg/JLC-Plugin-for-KiCad](https://github.com/bennymeg/JLC-Plugin-for-KiCad)
- **JLCPCB Manufacturing Capabilities & Controlled-Impedance Stackup Specs**: [jlcpcb.com/capabilities/pcb-capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)
- **Rick Hartley — *How to Achieve Proper Grounding* (Return Paths & 4-Layer Partitioning)**: Study alongside [Ott EMC & Grounding](../courses/pcb-highspeed-hw/emc-grounding-esd.md)
