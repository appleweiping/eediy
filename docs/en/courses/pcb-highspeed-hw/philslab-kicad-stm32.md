# Phil's Lab: Mixed-Signal STM32 & DSP 4-Layer KiCad PCB Design to SMT Assembly

> - **Instructor & Open Curriculum**: Philip Salmony (Phil's Lab — Cambridge-trained mixed-signal & DSP hardware engineer publishing uncut design-to-assembly walkthroughs and open KiCad projects)
> - **Prerequisites**: Introductory Analog & Digital Circuits (MIT 6.002 / [TI Precision Labs Op-Amps](../circuits/ti-precision-labs-opamps.md)) and Basic Microcontroller Peripherals
> - **EDA & Manufacturing Stack**: `KiCad 8 / 9` (hierarchical schematics, custom `.kicad_dru` DRC constraints, 3D step verification) + Python (microstrip impedance & crystal startup script) + JLCPCB / PCBWay 4-layer controlled-impedance & SMT assembly workflow
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 45–65 hours (2–3 full two-hour end-to-end mixed-signal board walkthroughs + designing, checking, and releasing your own 4-layer STM32 + USB + ADC hardware revision)

## Engineering Perspective: Retiring 2-Layer Jumper Habits in Favor of Low-Inductance 4-Layer Workflows

Many university lab courses still trap students on 2-layer PCBs—or teach an outdated 4-layer textbook stackup (`SIG - GND - PWR - SIG`) that struggles badly once fast `STM32H7` digital edges, switching buck regulators, USB differential pairs, and `16/24-bit` audio or sensor ADCs share a compact board.

**Philip Salmony (Phil's Lab)** has built one of the clearest, most practical open hardware curricula online by recording **complete, unedited schematic-to-SMT mixed-signal KiCad builds**. Rather than merely demonstrating where menu buttons live, every video explains the **electromagnetic return-loop physics, decoupling inductance minimization, and Design-for-Manufacturing (DFM) constraints** behind each component placement and via drop.

## Five Core Board-Level Engineering Practices

### 1. Why `SIG - GND - GND - SIG/PWR` Beats the Legacy Dedicated Power-Plane Stackup on 4-Layer Boards

With 4-layer prototype fabrication now costing roughly USD 5–15 for five controlled-impedance boards, Phil's Lab standardizes on an asymmetric thin-prepreg 4-layer stackup (outer prepreg dielectric $h \approx 0.10\text{–}0.21\text{ mm}$ over a thick $\sim 1.1\text{ mm}$ center core) configured as **`L1 (Signals + Local Power) - L2 (Solid GND) - L3 (Solid GND) - L4 (Signals + Routed/Poured Power)`**:

- **Tight Electromagnetic Field Confinement**: Placing outer copper traces just $0.1\text{–}0.2\text{ mm}$ above an unbroken solid GND plane traps fields tightly underneath the trace, slashing trace-to-trace crosstalk and radiated emissions by an order of magnitude compared to $1.6\text{ mm}$ 2-layer boards.
- **Seamless Via Return-Current Transitions**: Whenever a high-speed signal jumps from `L1` to `L4` through a signal via, its high-frequency return current must simultaneously jump from `L2` to `L3`. Because **both** inner planes are `GND`, placing a single adjacent **GND stitching via** provides a sub-nanohenry return bridge! Under the legacy `SIG - GND - PWR - SIG` stackup, changing outer layers switches reference potentials from `GND` to `PWR`, forcing high-frequency displacement current through distant inter-plane decoupling capacitors.
- **Negligible Inter-Plane Capacitance Loss**: Across a $1.1\text{ mm}$ center FR-4 core, parallel-plate capacitance between `L2` and `L3` is tiny ($\sim 3\text{ pF/cm}^2$); pouring local power polygons on `L1/L4` decoupled right at IC pins into `L2/L3` ground delivers far lower high-frequency loop impedance.

### 2. Minimizing Decoupling Capacitor Mounting Loop Inductance ($L_{\text{loop}}$)

A `100 nF` capacitor parked $15\text{ mm}$ away from an MCU power pin does almost nothing above $30\text{ MHz}$. High-frequency decoupling performance is dictated almost entirely by **pad-and-via mounting loop inductance**: choose compact `0402` packages over `0805`, place the capacitor immediately outside the IC pin, drop **paired power and GND vias right adjacent to the capacitor pads** (routing power *through* the capacitor pad into the pin), and never daisy-chain multiple capacitors onto a shared long trace stub.

### 3. Pierce Crystal Oscillator Layout & Exact External Load-Capacitance / Startup Margin Math

A classic beginner mistake is reading a crystal datasheet's rated load capacitance ($C_{\text{load,spec}} = 8\text{ pF}$) and soldering two $8\text{ pF}$ capacitors to ground—halving effective load capacitance and pulling clock frequency out of spec! Because external capacitors $C_1$ and $C_2$ sit **in series** as seen across the quartz crystal terminals alongside MCU pin + trace stray capacitance $C_{\text{stray}} \approx 3\text{–}5\text{ pF}$:

$$
C_1 = C_2 = 2 \cdot \left(C_{\text{load,spec}} - C_{\text{stray}}\right)
$$

Keep the region directly beneath the crystal free of switching signals, anchor local guard copper tightly to `L2` GND with stitching vias (never leave floating copper islands!), and verify startup transconductance margin ($g_{m,\text{MCU}} / g_{m,\text{crit}} > 5$).

### 4. USB $90\ \Omega$ Differential Routing, Inline Low-Capacitance ESD Placement & Phase Matching

Size edge-coupled microstrip width and gap directly from your fabricator's prepreg thickness to hit $Z_{\text{diff}} = 90\ \Omega \pm 10\%$; route USB `D+/D-` traces **straight through** ultra-low-capacitance ($< 0.5\text{ pF}$) TVS array pads immediately behind the USB Type-C receptacle with zero T-stubs, and correct intrapair phase skew right where the asymmetry originates.

### 5. Turnkey DFM & SMT Assembly Sign-Off (Gerbers, BOM & Centroid CPL Rotation Check)

Walks through hierarchical schematic reuse, custom `.kicad_dru` clearance/width constraints, solder-mask web checks, and verifying **Component Placement List (CPL) Pin-1 orientation angles** inside the assembly house's 3D viewer before authorizing reflow.

## Runnable Python Calculator: 4-Layer `7628` Microstrip ($50\ \Omega$ / $90\ \Omega$ USB) & Crystal Startup Margin Audit

Run this standalone Python script before configuring KiCad's `Board Setup -> Constraints` to solve exact $50\ \Omega$ single-ended and $90\ \Omega$ differential trace widths on a standard 4-layer `7628` prepreg stackup ($h = 0.2104\text{ mm}, \varepsilon_r = 4.6, 1\text{ oz}$ outer copper) alongside a $25\text{ MHz}$ HSE crystal load-capacitor and cold-startup transconductance margin check:

```python
import numpy as np

def microstrip_z0(w_mm: float, h_mm: float = 0.2104, t_mm: float = 0.035, er: float = 4.6) -> float:
    """IPC/Hammerstad outer-layer microstrip characteristic impedance Z0 (Ohm)."""
    tanh_term = np.tanh(np.sqrt(6.517 * w_mm / h_mm))
    w_eff = w_mm + (t_mm / np.pi) * np.log(1.0 + (4.0 * np.e * h_mm) / (t_mm * (1.0 / tanh_term) ** 2))
    u = w_eff / h_mm
    er_eff = 0.5 * (er + 1.0) + 0.5 * (er - 1.0) * ((1.0 + 12.0 / u) ** (-0.5))
    if u <= 1.0:
        return float((60.0 / np.sqrt(er_eff)) * np.log(8.0 / u + 0.25 * u))
    return float((120.0 * np.pi / np.sqrt(er_eff)) / (u + 1.393 + 0.667 * np.log(u + 1.444)))

def diff_microstrip_zdiff(w_mm: float, s_mm: float, h_mm: float = 0.2104, t_mm: float = 0.035, er: float = 4.6) -> float:
    """Edge-coupled differential microstrip impedance Z_diff (Ohm)."""
    z0_single = microstrip_z0(w_mm, h_mm, t_mm, er)
    k_couple = 1.0 - 0.48 * np.exp(-0.96 * (s_mm / h_mm))
    return float(2.0 * z0_single * k_couple)

# 1. Solve 50-Ohm single-ended & 90-Ohm USB differential trace geometry on 7628 stackup
w_grid = np.linspace(0.12, 0.55, 1000)
w_50 = w_grid[np.argmin([abs(microstrip_z0(w) - 50.0) for w in w_grid])]
s_usb = 0.15  # 0.15 mm (~6 mil) DFM-friendly differential spacing
w_usb90 = w_grid[np.argmin([abs(diff_microstrip_zdiff(w, s_usb) - 90.0) for w in w_grid])]

# 2. 25 MHz Pierce Crystal Load Capacitor & Startup Gain-Margin Verification
f_xtal, C_load_spec, C_stray, C0_shunt, R_esr = 25.0e6, 8.0e-12, 3.2e-12, 2.5e-12, 50.0
gm_mcu = 15.0e-3  # MCU Pierce inverter transconductance: 15 mS
C_ext = 2.0 * (C_load_spec - C_stray)
gm_crit = 4.0 * R_esr * ((2.0 * np.pi * f_xtal) ** 2) * ((C0_shunt + C_load_spec) ** 2)
gain_margin = gm_mcu / gm_crit

print("=== 4-Layer 7628 Stackup (h = 0.2104 mm, er = 4.6, 1 oz Cu) Routing Rules ===")
print(f"  50-Ohm Single-Ended Trace : W = {w_50:.3f} mm -> Z0 = {microstrip_z0(w_50):.2f} Ohm")
print(f"  90-Ohm USB Diff Pair      : W = {w_usb90:.3f} mm, Gap S = {s_usb:.3f} mm -> Z_diff = {diff_microstrip_zdiff(w_usb90, s_usb):.2f} Ohm")
print("=== 25 MHz HSE Crystal Load & Cold-Startup Audit ===")
print(f"  External C1 = C2          : {C_ext*1e12:.1f} pF (select Class-I C0G/NP0 10 pF 0402)")
print(f"  Critical gm_crit          : {gm_crit*1e3:.2f} mS | Startup Gain Margin (gm/gm_crit) = {gain_margin:.1f}x [Target > 5.0x]")
```

Notice the quadratic dependence $g_{m,\text{crit}} \propto (C_0 + C_{\text{load,spec}})^2 R_{\text{ESR}}$: accidentally picking a cheap crystal with $C_{\text{load,spec}} = 20\text{ pF}$ and $R_{\text{ESR}} = 100\ \Omega$ blows up $g_{m,\text{crit}}$ nearly $10\times$, pushing gain margin below $2\times$ and causing dead-on-arrival startup failures at cold temperature!

!!! warning "SMT Assembly Pitfalls: 100% QFN Paste Apertures, X7R Crystal Capacitors, and Unchecked CPL Rotations"
    1. **100% Solder-Paste Coverage on QFN Thermal Pads Floating the IC**: Leaving a solid 100% `F.Paste` opening on a QFN's center exposed ground pad deposits too much molten solder during reflow, floating the package upward so perimeter signal pins fail to wet! Always segment QFN center-pad paste apertures into a **$50\%\text{–}65\%$ windowed grid** in KiCad footprint properties and tent/plug thermal vias against solder wicking.
    2. **Never Use X7R/X5R Dielectrics for Crystal Load Capacitors**: Class-II X7R capacitors drift $\pm 15\%$ across temperature and exhibit piezoelectric microphonics; always specify **Class-I `C0G / NP0` ($\pm 30\text{ ppm/}^\circ\text{C}$)** capacitors for $C_1$ and $C_2$.
    3. **Always Audit 3D CPL Pin-1 Rotations Before Ordering SMT**: Tape-and-reel zero-degree pocket orientations vary wildly across vendors for diodes, LDOs, and QFNs. Spend 5 minutes checking every polarized cathode bar and Pin-1 dot inside the assembler's 3D placement preview before paying for assembly.

!!! tip "Inspect Phil's Open `.kicad_pcb` Layouts Layer by Layer"
    Clone one of Philip Salmony's mixed-signal STM32 + audio codec repositories on GitHub and toggle `F.Cu`, `In1.Cu`, `In2.Cu`, and `B.Cu` visibility in KiCad. Studying how tightly he minimizes switching-regulator `SW` hot-loop copper area while routing sensitive feedback sense traces away from inductors teaches clean layout discipline immediately.

## Verified Open Walkthroughs, Repositories & Engineering App Notes

- **Phil's Lab Official YouTube Channel (full-length *KiCad STM32 PCB Design Walkthroughs*, *4-Layer Mixed-Signal Layout Rules*, and *DFM/JLCPCB Assembly Guides*)**: <https://www.youtube.com/@PhilsLab>
- **Philip Salmony's Open Hardware & Embedded DSP Repositories (`pms67` on GitHub)**: <https://github.com/pms67>
- **Official KiCad EDA Documentation & Custom Design Rules (`.kicad_dru`) Guide**: <https://docs.kicad.org/>
- **STMicroelectronics Application Note AN2867 (*Oscillator Design Guide for STM32 MCUs and MPUs*)**: <https://www.st.com/resource/en/application_note/cd00221665-oscillator-design-guide-for-stm8afals-stm32-mcus-and-mpus-stmicroelectronics.pdf>
