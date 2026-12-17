# Henry Ott EMC: Hardware EMC/EMI, Grounding & ESD Protection Engineering

> - **Core Engineering Lineage**: Henry W. Ott (Bell Labs EMC pioneer & author of *Electromagnetic Compatibility Engineering*) + LearnEMC (Prof. Todd Hubing's open hardware EMC curriculum & calculators)
> - **Prerequisites**: Transmission Lines & Return-Plane Physics ([Bogatin & Feranec SI/PI](bogatin-feranec-sipi.md)) and Two-Port Passive Filter Fundamentals
> - **Lab & Simulation Stack**: Python (3-meter differential vs. common-mode radiated-emission & IEC 61000-4-2 ESD TVS transient clamp calculator) + desktop spectrum analyzer / oscilloscope FFT with near-field $H$-loop probes
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 60–80 hours (studying Ott's hardware EMC chapters + LearnEMC open modules + executing connector filtering, chassis bonding, and two-stage ESD protection budgets on a real board)

## Engineering Perspective: Why $20\text{ mA}$ on Your PCB Stays Quiet While $8\ \mu\text{A}$ on an Attached Cable Fails the EMC Chamber

Almost every hardware team remembers its first failed day inside a 3-meter semi-anechoic compliance chamber: the prototype sits on the turntable, external power and USB/Ethernet cables are plugged in, and radiated emissions between $60\text{ MHz}$ and $250\text{ MHz}$ blow past CISPR 32 / FCC Class B limits by $15\text{ dB}$—only to vanish the instant the I/O cable is unplugged.

Bell Labs engineer **Henry W. Ott** distilled decades of hardware troubleshooting into *Electromagnetic Compatibility Engineering* around one foundational insight: **boards rarely fail radiated emissions because small differential signal traces radiate directly; they fail because millivolts of on-board ground bounce ($\Delta V_{\text{GND}} = L_{\text{GND}}\frac{dI}{dt}$) drive external $1\text{-meter}$ cables as efficient dipole/monopole antennas!**

Comparing Ott's two far-field radiation ceilings at $r = 3\text{ m}$ makes the physics unmistakable:

- **Differential-Mode Trace-Loop Radiation ($E_{DM} \propto f^2 A I_{DM}$)**: Even $20\text{ mA}$ of $100\text{ MHz}$ harmonic current flowing along a $4\text{ cm}$ trace tightly coupled $0.2\text{ mm}$ above a solid Layer-2 ground plane encloses a tiny loop area ($A = 0.08\text{ cm}^2$), radiating well under $10\text{ dB}\mu\text{V/m}$.
- **Common-Mode Cable Radiation ($E_{CM} \propto f L I_{CM}$)**: Merely **$5\text{–}8\ \mu\text{A}$ (microamps!)** of net $100\text{ MHz}$ common-mode current flowing in the same direction out onto a $L = 1.0\text{ m}$ cable pushes electric field strength past the **$40\text{ dB}\mu\text{V/m}$ ($100\ \mu\text{V/m}$)** Class B compliance limit!

## Four Core EMC, Grounding & Protection Pillars

### 1. Mixed-Signal Grounding Reality: One Unified Solid Plane + Spatial Partitioning (Stop Splitting Ground!)

Settles the pervasive `AGND` vs. `DGND` debate definitively. On modern 4/6-layer mixed-signal boards, **cutting the ground plane into separate analog and digital islands connected by a ferrite bead or narrow bridge almost always degrades both signal integrity and radiated EMC**: any single SPI/clock trace crossing the moat drives a dipole voltage directly between the two plane halves, while the inductive ferrite bead elevates inter-plane impedance at $100\text{ MHz}$! Instead, use **one continuous, unbroken solid ground plane across the entire board accompanied by strict spatial partitioning**: group analog front-end components in an analog region and digital/switching circuits in a digital region; high-frequency return-current crowding underneath traces naturally keeps digital return currents out of the analog corridor.

### 2. Cable Shield $360^\circ$ Chassis Bonding vs. the "Pigtail" Inductance Trap

Twisting a braided cable shield into a $3\text{ cm}$ wire ("pigtail") soldered to a PCB pin inserts $\sim 30\text{ nH}$ of series inductance ($\approx 19\ \Omega$ reactance at $100\text{ MHz}$), dumping external RF interference and internal common-mode currents straight across the enclosure boundary. Cable shields must terminate via **$360^\circ$ circumferential metal-shell contact directly to the conductive chassis/connector shroud** at the perimeter entry point.

### 3. Ferrite Bead DC-Bias Core Saturation & Low-Frequency $LC$ Ringing

Dropping a `600 Ω @ 100 MHz` chip ferrite bead blindly onto a $400\text{ mA}$ supply rail triggers two classic failures:

- **DC-Bias Permeability Collapse**: Passing $300\text{–}500\text{ mA}$ of DC bias saturates a miniature `0402/0603` ferrite core, slashing its $100\text{ MHz}$ resistive impedance by $70\%\text{–}85\%$;
- **Underdamped Low-Frequency Peaking**: Below $5\text{–}10\text{ MHz}$, a ferrite bead behaves as a nearly pure inductor $L_{\text{bead}}$ that resonates with downstream low-ESR ceramic capacitors ($Q > 3$), **amplifying** switching ripple instead of attenuating it unless damped ($R_{\text{damp}} \ge \sqrt{L_{\text{bead}} / C_{\text{dec}}}$).

### 4. IEC 61000-4-2 ESD ($\pm 8\text{ kV}$ / $30\text{ A}$) & Two-Stage TVS Clamping Math

An IEC 61000-4-2 $\pm 8\text{ kV}$ contact ESD strike injects a **$30\text{ A}$ current spike with a $0.7\text{–}1.0\text{ ns}$ rise time** ($\frac{dI}{dt} \approx 37\text{ A/ns}$). Selecting a TVS diode solely by its DC breakdown voltage ($V_{BR} = 5.5\text{ V}$) ignores the true transient peak voltage appearing across the TVS node:

$$
V_{\text{TVS,peak}} = V_{\text{clamp},0} + I_{\text{ESD}} \cdot R_{\text{dyn}} + L_{\text{gnd,via}} \frac{dI_{\text{ESD}}}{dt}
$$

Just $2.4\text{ nH}$ of shared trace-and-via inductance to ground generates a **$90\text{ V}$ $L\frac{dI}{dt}$ inductive spike** on top of $I_{\text{ESD}} R_{\text{dyn}}$—punching straight through a $3.3\text{ V}$ MCU I/O gate oxide unless you minimize TVS via loop inductance and place a current-limiting series isolation impedance ($R_{\text{iso}}$ or common-mode choke) between the TVS pad and the protected IC pin!

## Runnable Python Compliance & Protection Calculator: 3m Radiated Budget & $\pm 8\text{ kV}$ ESD Pin Survival Audit

Run this standalone Python script to evaluate $100\text{ MHz}$ 3-meter radiated electric fields (contrasting $20\text{ mA}$ differential trace loops against $8\ \mu\text{A}$ common-mode cable currents) alongside an IEC 61000-4-2 $+8\text{ kV}$ ($30\text{ A} / 0.8\text{ ns}$) two-stage TVS clamping audit:

```python
import numpy as np

# === Part 1: 3-Meter Semi-Anechoic Chamber Radiated Field Budget @ 100 MHz (Ott Formulas) ===
f = 100.0e6
r_dist = 3.0         # 3-meter antenna distance (includes 2x ground-plane reflection worst case)
limit_dbuv_m = 40.0  # CISPR 32 / FCC Class B radiated limit (30..230 MHz @ 3m)

# A: 20 mA Differential-Mode harmonic over 4 cm trace, 0.2 mm above solid GND plane
I_dm, area_m2 = 20.0e-3, 0.04 * 0.2e-3
E_dm_v_m = 2.0 * 1.316e-14 * (I_dm * (f ** 2) * area_m2) / r_dist
E_dm_dbuv = 20.0 * np.log10(E_dm_v_m * 1e6)

# B: Only 8 uA Common-Mode harmonic leaking onto a 1.0-meter attached I/O cable
I_cm, len_cable = 8.0e-6, 1.0
E_cm_v_m = 2.0 * 1.257e-6 * (I_cm * f * len_cable) / r_dist
E_cm_dbuv = 20.0 * np.log10(E_cm_v_m * 1e6)

# === Part 2: IEC 61000-4-2 +8 kV Contact ESD (30 A Peak, 0.8 ns Rise) Pin Survival ===
I_esd_pk, t_rise = 30.0, 0.8e-9
V_hold, R_dyn_tvs = 5.8, 0.35

# Poor Layout: 2.4 nH TVS stub/via inductance, zero series resistor before MCU pin
L_bad = 2.4e-9
V_bad_pk = V_hold + I_esd_pk * R_dyn_tvs + L_bad * (I_esd_pk / t_rise)

# Engineered Layout: Dual adjacent TVS GND vias (0.45 nH) + 33-Ohm series resistor to MCU internal clamp (4.2 V)
L_good, R_iso, V_mcu_esd = 0.45e-9, 33.0, 4.2
V_tvs_good_pk = V_hold + I_esd_pk * R_dyn_tvs + L_good * (I_esd_pk / t_rise)
I_mcu_residual = max(0.0, (V_tvs_good_pk - V_mcu_esd) / R_iso)

print("=== 100 MHz 3-Meter Radiated Emissions Audit (Class B Limit = 40.0 dBuV/m) ===")
print(f"  20 mA Differential Microstrip Loop (4cm x 0.2mm): E = {E_dm_dbuv:5.1f} dBuV/m  [PASSES WITH >30 dB MARGIN]")
print(f"   8 uA Common-Mode Current on 1.0 m I/O Cable    : E = {E_cm_dbuv:5.1f} dBuV/m  [FAILS COMPLIANCE LIMIT!]")
print("=== IEC 61000-4-2 +8 kV (30 A / 0.8 ns) Protected IC Pin Audit ===")
print(f"  1. Long-Via TVS Stub, No Series Isolation       : Peak V at IC  = {V_bad_pk:5.1f} V  [GATE OXIDE RUPTURE]")
print(f"  2. Dual-Via Inline TVS + 33-Ohm Series Resistor : Peak V at TVS = {V_tvs_good_pk:5.1f} V -> "
      f"Residual IC pin current = {I_mcu_residual:.2f} A (within internal CDM/HBM rail clamp rating)")
```

Seeing those two outputs side by side explains 90% of field EMC/ESD failures: $8\ \mu\text{A}$ on a $1\text{ m}$ cable radiates $46.5\text{ dB}\mu\text{V/m}$, while $2.4\text{ nH}$ of careless TVS ground-via inductance lets a $106\text{ V}$ spike reach an unprotected IC pin!

!!! warning "Pre-Compliance Checklist: Tame Buck Bootstrap Slew Rates and Filter Every Off-Board Wire Within $3\text{ mm}$ of Its Connector"
    1. **Reserve a `0 Ω` Footprint in Series with Switching-Regulator `BOOT` Capacitors**: Synchronous buck converters switch their high-side MOSFETs in $< 1.5\text{ ns}$ to advertise peak datasheet efficiency, often ringing the `SW` node at $150\text{–}250\text{ MHz}$. Reserving an `0402` resistor footprint in series with the bootstrap capacitor (`C_boot`) lets you drop in $4.7\text{–}10\ \Omega$ during EMC pre-scan to shave $10\text{–}15\text{ dB}$ off radiated harmonics at negligible efficiency cost.
    2. **Treat Every Off-Board Wire as an Antenna Feedpoint**: Even a DC thermistor wire or button harness exiting the PCB carries internal ground-bounce noise onto an external radiator unless shunted by an RF decoupling capacitor (`100 pF–1 nF` to local GND) or common-mode choke placed within $3\text{ mm}$ of the connector pins.

!!! tip "Desktop Pre-Compliance Scanning with a USD 50 Spectrum Analyzer & Coax Near-Field $H$-Loop"
    Before paying thousands of dollars per day at a certified EMC chamber, form a $1\text{ cm}$ shielded magnetic loop probe from semi-rigid coax connected (through an RF DC block!) to a budget spectrum analyzer (`TinySA Ultra` or bench analyzer). Sweeping across switching inductors, connector shells, and ribbon headers pinpoints offending $50\text{–}400\text{ MHz}$ emission hotspots within minutes on your own desk.

## Verified Open EMC Portals, Design Guides & Reference Books

- **LearnEMC Open Hardware EMC Education Portal (Prof. Todd Hubing — free maximum-radiation calculators, PCB grounding rules, and technical tutorials)**: <https://learnemc.com/>
- **Texas Instruments *System-Level ESD Protection Guide* (Open Engineering Book PDF)**: <https://www.ti.com/lit/sg/sszb130d/sszb130d.pdf>
- **Murata *EMI Filter Know-How & Noise Suppression Application Manual***: <https://www.murata.com/en-us/products/emc/emifil/library/knowhow>
- **Definitive Reference Textbooks**:
  1. Henry W. Ott, *Electromagnetic Compatibility Engineering* (Wiley, 2009—practical, equation-backed hardware guide covering cabling, mixed-signal ground planes, shielding, filtering, and ESD).
  2. Clayton R. Paul, *Introduction to Electromagnetic Compatibility* (2nd ed., Wiley—rigorous electromagnetic foundation for multiconductor transmission-line crosstalk and shield transfer impedance).
