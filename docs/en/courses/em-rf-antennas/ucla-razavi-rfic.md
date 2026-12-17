# UCLA Razavi: RF Microelectronics & CMOS Wireless Transceiver IC Design

> - **Institution & Instructor**: UCLA (Behzad Razavi, Communication Circuits Laboratory; UCLA ECE 215C / *RF Microelectronics*, 2nd Edition)
> - **Prerequisites**: Analog CMOS IC Design (small-signal transconductance, poles/zeros & device thermal/flicker noise; [UCLA Razavi Electronics](../analog-ic/ucla-razavi-electronics.md) or [MIT 6.012](../analog-ic/mit-6012.md)), Transmission Lines & Matching ([MIT 6.013](mit-6013.md) / [Pozar](pozar-microwave-skrf.md)), Complex IQ Baseband Concepts (cross-reference [UMD PySDR](../communications-wireless/pysdr-lichtman.md))
> - **Lab & Simulation Stack**: Open-source `xschem` + **`ngspice 42`** + **`SkyWater SKY130` (130 nm CMOS) / `IHP SG13G2` (130 nm SiGe BiCMOS)** open RF PDKs (see [Open Analog IC Toolchain](../../tools/analog-spice-sky130.md)), Python cascaded transceiver budget & two-tone nonlinearity testbenches
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 100–130 hours (Razavi *RF Microelectronics* Chapters 1–10 + Python cascaded NF/IIP3 budget solver + `SKY130 / ngspice` LNA, passive/Gilbert mixer & cross-coupled LC-VCO transistor simulations)

## Course Positioning: Translating Wireless Link Specs Down to On-Chip MOSFETs and Spiral Inductors

Engineers arriving from baseband [Analog IC Design](../analog-ic/index.md)—where 80 dB open-loop op-amp gain and deep negative feedback linearize everything, input impedance is purely capacitive, and bulky planar inductors are taboo—experience an immediate paradigm shift in **Radio-Frequency Integrated Circuits (RFICs)**. At `2.4 GHz` (BLE / Wi-Fi), `5 GHz`, or cellular bands, global negative feedback rings or oscillates, picowatt ($-100\text{ dBm}$) desired signals arrive alongside milliwatt ($0\text{ dBm}$) out-of-band cellular blockers at the same antenna pin, and every stage must exploit on-chip LC tank resonance, noiseless reactive impedance transformation, and periodic switching mixers to translate RF spectrum cleanly down to quadrature IQ baseband (bridging directly into [UMD PySDR Software-Defined Radio](../communications-wireless/pysdr-lichtman.md)).

**Prof. Behzad Razavi's *RF Microelectronics* (2nd Edition)** at UCLA is widely regarded across industry wireless teams for connecting system-level transceiver specifications seamlessly to CMOS circuit topologies. Rather than dumping disconnected transistor schematics on the reader, Chapters 1–4 first construct a rigorous system yardstick—**compression, intermodulation (`IIP3`), cascaded noise figure, and Direct-Conversion (Zero-IF) versus Low-IF architectures**—so that Chapters 5–12 can show *why* modern LNAs, passive/active mixers, cross-coupled LC-VCOs, PLL synthesizers, and RF power amplifiers evolved into their canonical silicon topologies.

## Core Syllabus: Transceiver Architecture to Silicon Building Blocks

| Syllabus Pillar | Governing Physics, Equations & CMOS Topologies | `SKY130` / `ngspice` & Python Lab Deliverable |
| :--- | :--- | :--- |
| **Nonlinearity & Blocker Desensitization (Ch. 2.1)** | Gain compression **$1\text{ dB}$ point ($P_{\text{1dB}}$)**, two-tone third-order intercept **`IIP3`** ($\approx P_{\text{1dB}} + 9.6\text{ dB}$ for weak cubic nonlinearity), cross-modulation & cascaded linearity $\frac{1}{A_{\text{IIP3,tot}}^2} \approx \frac{1}{A_{\text{IIP3,1}}^2} + \frac{G_{v1}^2}{A_{\text{IIP3,2}}^2} + \cdots$ | Two-tone (`2.450 + 2.455 GHz`) transient SPICE simulation + windowed FFT extracting transistor-level `IIP3` |
| **Noise Figure & Transceiver Architectures (Ch. 2.2 & Ch. 4)** | Thermal floor $-174\text{ dBm/Hz}$, **Friis power cascade vs. on-chip unmatched voltage-noise referral**; Superheterodyne image problem vs. **Direct-Conversion (Zero-IF) pitfalls** (LO self-mixing DC offset, I/Q gain/phase mismatch, $1/f$ flicker noise, `IIP2`) & Low-IF polyphase rejection | End-to-end Python BLE / Wi-Fi Zero-IF receiver cascade budget tracking gain, `NF`, `IIP3`, sensitivity & SFDR |
| **Low-Noise Amplifiers — LNAs (Ch. 5)** | Why resistive $50\ \Omega$ termination enforces a $3+\text{ dB}$ NF floor; **Inductively Degenerated Common-Source LNA** synthesizing **noiseless real input impedance $R_{\text{in}} = \frac{g_m L_s}{C_{gs}} = \omega_T L_s = 50\ \Omega$** while gate inductor $L_g$ resonates out $\text{Im}(Z_{\text{in}})$; wideband noise-canceling CG LNAs | Designing a `2.45 GHz` `SKY130` cascode LNA in `ngspice` achieving simultaneous $S_{11} < -15\text{ dB}$ and sub-$2.5\text{ dB}$ `.noise` NF |
| **Passive & Active Gilbert Mixers (Ch. 6)** | Linear Periodically Time-Varying (LPTV) analysis; **double-balanced active Gilbert cell** linearity headroom & flicker-noise up/down-conversion vs. modern **current-driven passive switching quad mixers + baseband TIA** | Simulating conversion gain, LO-to-RF feedthrough cancellation, and $25\%$ vs. $50\%$ LO duty-cycle noise figure |
| **Cross-Coupled LC-VCOs & Power Amplifiers (Ch. 8 & Ch. 12)** | On-chip spiral inductor quality factor $Q_L$, negative-resistance startup $g_m R_p \ge 2$, **Leeson's phase-noise model & reciprocal mixing**, varactor AM-to-PM; Class A/AB/E/F PA efficiency & Cripps Load-Line matching | `ngspice` complementary CMOS `-Gm` LC-VCO startup, tuning range ($K_{\text{VCO}}$) & supply pushing (closed-loop PLLs continue in [Razavi / UCB PLLs](../mixed-signal-ic/razavi-alon-pll.md)) |

## Four Hard-Earned RFIC Engineering Truths

!!! warning "Four Classic RFIC Traps That Trip Up Baseband Analog Designers"
    1. **Cranking LNA gain too high destroys blocker tolerance (`IIP3`)**: Friis's noise equation ($F_{\text{tot}} = F_1 + \frac{F_2 - 1}{G_1} + \cdots$) tempts beginners to maximize first-stage LNA gain $G_1$. Yet the **cascaded linearity equation penalizes front-end gain quadratically**: every $+6\text{ dB}$ of LNA voltage gain doubles the blocker swing hammering the downstream mixer, dropping system `IIP3` by $6\text{ dB}$! Production receivers always include switchable LNA high/low-gain bypass modes controlled by an AGC loop.
    2. **Applying matched `50 Ohm` Friis power formulas across internal on-chip nodes**: Off-chip discrete modules match every port to $50\ \Omega$. Inside an integrated CMOS receiver, the LNA drain sits $40\ \mu\text{m}$ away from the mixer gate ($L \ll \lambda$)—internal stages are **voltage/current coupled, never conjugate-matched to $50\ \Omega$**! Applying textbook $50\ \Omega$ power-gain Friis equations internally yields nonsensical Noise Figures; always refer internal voltage noise spectral densities back to the $50\ \Omega$ antenna source resistance as derived in Razavi Section 2.3.
    3. **Underestimating LO Phase Noise because you forgot Reciprocal Mixing**: Even if your desired modulation tolerates modest constellation phase jitter, a strong $-25\text{ dBm}$ interferer sitting $5\text{ MHz}$ away mixes with your local oscillator's **phase-noise skirt at $\Delta f = 5\text{ MHz}$ offset**, folding wideband noise energy right on top of your $-95\text{ dBm}$ desired intermediate-frequency channel! In cellular and Wi-Fi chips, reciprocal mixing—not self-EVM—almost always sets the LC-VCO phase-noise specification (`dBc/Hz`).
    4. **Confusing small-signal conjugate matching with PA large-signal Load-Line (Load-Pull) design**: Matching a Power Amplifier's output to its high small-signal transistor $r_o$ clips drain voltage swing against the CMOS oxide breakdown ceiling (`1.8 V–3.3 V`) long before delivering rated power. Instead, PA matching transforms the $50\ \Omega$ antenna down to the Cripps optimal load resistance $R_{\text{opt}} \approx \frac{V_{DD}^2}{2 P_{\text{out}}}$ so voltage and current reach their safe limits simultaneously.

Run this self-contained Python design script executing two core RFIC workflows: **Part 1 synthesizes noiseless $50\ \Omega$ simultaneous input matching ($L_s, L_g$) for a `2.45 GHz` 130 nm CMOS inductively degenerated LNA**; **Part 2 computes a 3-stage Direct-Conversion receiver's cascaded Gain, Noise Figure, `IIP3`, Sensitivity, Spurious-Free Dynamic Range (SFDR), and maximum tolerable VCO phase noise under reciprocal mixing**:

```python
import numpy as np

# === Workflow 1: 2.45 GHz 130 nm CMOS Inductively Degenerated CS LNA Input Match Synthesis ===
f0 = 2.45e9
w0 = 2.0 * np.pi * f0
Rs = 50.0

# Bias 130 nm RF-NMOS near optimal noise-figure current density: gm = 32 mS, fT = 42 GHz
gm, fT = 32e-3, 42e9
wT = 2.0 * np.pi * fT
Cgs = gm / wT

# Razavi Ch. 5 input impedance: Zin(jw0) = j*w0*(Lg + Ls) + 1/(j*w0*Cgs) + (gm/Cgs)*Ls
# 1) Synthesize noiseless 50 Ohm real part via source degeneration inductance Ls:
Ls = Rs / wT
# 2) Cancel capacitive reactance at w0 via series gate inductance Lg:
Lg = 1.0 / (w0**2 * Cgs) - Ls
Q_in = 1.0 / (2.0 * w0 * Cgs * Rs)
print(f"[2.45 GHz LNA Match] Cgs = {Cgs*1e15:.0f} fF | Source Ls = {Ls*1e9:.2f} nH (bondwire scale!) | "
      f"Gate Lg = {Lg*1e9:.2f} nH | Passive gate-voltage resonant boost Q_in = {Q_in:.2f}")

# === Workflow 2: 3-Stage Zero-IF Receiver Link Budget (Sensitivity, IIP3, SFDR & VCO Phase Noise) ===
# Stages referred to equivalent 50 Ohm power interfaces: (Name, Gain_dB, NF_dB, IIP3_dBm)
stages = [
    ("SAW Filter + Cascode LNA", 16.0,  2.2,  -4.0),
    ("Passive Mixer + BB TIA",   12.0,  7.5, +11.0),
    ("LPF Biquad + PGA + ADC",   24.0, 14.0, +18.0),
]

G_lin  = [10.0**(s[1] / 10.0) for s in stages]
F_lin  = [10.0**(s[2] / 10.0) for s in stages]
P_iip3 = [10.0**(s[3] / 10.0) for s in stages]  # mW

F_tot = F_lin[0]
inv_iip3_tot = 1.0 / P_iip3[0]
G_acc = 1.0
for k in range(1, len(stages)):
    G_acc *= G_lin[k - 1]
    F_tot += (F_lin[k] - 1.0) / G_acc
    inv_iip3_tot += G_acc / P_iip3[k]

NF_tot_db = 10.0 * np.log10(F_tot)
IIP3_tot_dbm = 10.0 * np.log10(1.0 / inv_iip3_tot)

BW, SNR_min_db = 2.0e6, 10.0
noise_floor_dbm = -174.0 + 10.0 * np.log10(BW) + NF_tot_db
sens_dbm = noise_floor_dbm + SNR_min_db
sfdr_db = (2.0 / 3.0) * (IIP3_tot_dbm - noise_floor_dbm)

# Reciprocal mixing limit: -25 dBm blocker at 5 MHz offset must not raise in-band noise floor
P_blocker_dbm = -25.0
vco_pn_limit_dbc_hz = noise_floor_dbm - P_blocker_dbm - 10.0 * np.log10(BW)
print(f"[Cascade Budget] Total Gain = {sum(s[1] for s in stages):.0f} dB | Total NF = {NF_tot_db:.2f} dB | System IIP3 = {IIP3_tot_dbm:.2f} dBm")
print(f"[Dynamic Range] Sensitivity = {sens_dbm:.1f} dBm | SFDR = {sfdr_db:.1f} dB | Max LO Phase Noise <= {vco_pn_limit_dbc_hz:.1f} dBc/Hz @ 5 MHz")
```

## Three-Stage Open-PDK (`SKY130` / `IHP SG13G2`) Execution Plan

1. **Weeks 1–3 (RF System Metrics & Transceiver Architectures)**: Read Chapters 2 and 4 of Razavi's *RF Microelectronics* (2nd Edition). If complex IQ downconversion, image-rejection ratios (IRR), or OFDM PAPR feel unfamiliar, spend three days cross-studying **[UMD PySDR Software-Defined Radio](../communications-wireless/pysdr-lichtman.md)**—simulating how a $2^\circ$ LO quadrature phase error caps Zero-IF image rejection near $35\text{ dB}$.
2. **Weeks 4–7 (Transistor-Level LNA & Mixer Design in Open Silicon PDKs)**: Launch the **[Open Analog IC Environment (`IIC-OSIC-TOOLS`)](../../tools/analog-spice-sky130.md)**, which ships with both **`SkyWater SKY130`** RF MOSFET models and Germany's open **`IHP SG13G2` 130 nm SiGe BiCMOS PDK** (featuring top-metal RF inductors, MIM capacitors, and $f_T > 300\text{ GHz}$ SiGe HBTs):
    - Build the `2.45 GHz` inductively degenerated cascode LNA synthesized above in `xschem` + `ngspice`, verifying simultaneous $S_{11} < -15\text{ dB}$, forward gain $S_{21}$, `.noise` NF, and two-tone transient `IIP3`;
    - Simulate a 4-FET current-driven passive ring mixer feeding an op-amp transimpedance baseband stage, comparing conversion gain and noise between $50\%$ overlapping and $25\%$ non-overlapping quadrature LO clocks.
3. **Weeks 8–10 (Cross-Coupled LC-VCOs, Synthesizers & Millimeter-Wave Next Steps)**: Study Chapters 8–10 on LC oscillators and integer/fractional-N PLL synthesizers (paired with **[Razavi / UCB PLLs & Frequency Synthesizers](../mixed-signal-ic/razavi-alon-pll.md)**). Model finite inductor $Q_L$ ($R_p = Q_L \omega_0 L$) and MOS accumulation varactors in `ngspice` to verify startup margin and tuning linearity. To push higher into `28/60/77 GHz` silicon mmWave PAs and optical transimpedance front-ends, continue into **[High-Speed Optical & Millimeter-Wave Front-Ends](optical-mmwave-frontends.md)**.

## Curated Textbooks & Open RF Silicon Links

- **Prof. Behzad Razavi's Official UCLA Portal**: [UCLA Communication Circuits Laboratory — Behzad Razavi](https://www.seas.ucla.edu/brweb/)
- **Complementary Core RFIC Textbooks**:
    - Behzad Razavi, *RF Microelectronics* (2nd Edition, Prentice Hall, 2011)—systematic bridge from wireless standards and transceiver architectures to nanometer CMOS circuit design.
    - Thomas H. Lee, *The Design of CMOS Radio-Frequency Integrated Circuits* (2nd Edition, Cambridge University Press)—an insightful companion prized for power-constrained narrowband LNA noise optimization and Hajimiri-Lee Impulse Sensitivity Function (ISF) phase-noise theory.
- **Fabrication-Ready Open RF/mmWave PDKs**:
    - IHP Open 130 nm SiGe BiCMOS RF PDK: [IHP-GmbH/IHP-Open-PDK (`SG13G2`)](https://github.com/IHP-GmbH/IHP-Open-PDK)
    - Pre-packaged `SKY130` + `IHP SG13G2` + `xschem` + `ngspice` Docker container: [iic-jku/IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS)
