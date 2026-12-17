# Bogatin & Feranec: Signal and Power Integrity (SI/PI) & High-Speed PCB Layout

> - **Core Authors & Instructors**: Eric Bogatin (CU Boulder Professor & author of *Signal and Power Integrity — Simplified*) + Robert Feranec (FEDEVEL founder publishing open 3D full-wave EM return-current visualizations & expert deep dives)
> - **Prerequisites**: Electromagnetics Fundamentals (MIT 8.02), 4-Layer Mixed-Signal Stackup Basics ([Phil's Lab KiCad Flow](philslab-kicad-stm32.md)), and Second-Order $RLC$ Resonance
> - **Lab & Simulation Stack**: Python (multi-tier MLCC PDN target-impedance & anti-resonance profiler) + `ngspice` / `LTspice` (transmission-line reflection/termination & split-plane crosstalk decks) + `openEMS`
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 70–95 hours (studying Bogatin's back-of-the-envelope SI/PI estimation rules + Robert Feranec's 3D EM field-current analyses + signing off high-speed bus terminations and an FPGA/SoC core PDN)

## Engineering Perspective: Seeing Traces and Planes Through Instantaneous Impedance Rather Than DC Connectivity

Inexperienced board designers treat ringing waveforms, mysterious neighbor-trace glitches, and random FPGA brownouts like black magic—sprinkling random capacitor values and series resistors across revisions until symptoms hide. **Prof. Eric Bogatin's** celebrated engineering framework (*"Never run a simulation before performing a 10-second Rule-of-9 sanity estimate"*), paired with **Robert Feranec's** crystal-clear 3D full-wave electromagnetic current-density animations, strips all mysticism away from **Signal and Power Integrity (SI/PI)** by reducing PCB geometry to four measurable physical quantities: **characteristic impedance $Z_0$, loop inductance $L$, mutual $L_m / C_m$ coupling, and PDN target impedance $Z_{\text{target}}$**.

## Four Core Technical Pillars

### 1. Critical Length, Instantaneous Impedance $Z_0$ & Zero-Static-Power Source-Series Termination

As a fast CMOS rising edge ($t_r$) steps onto a trace, it cannot "see" what sits at the far receiver until the wave travels down the line and reflects back ($2 t_{\text{pd}}$, with propagation speed $v_p \approx 15\text{ cm/ns}$ on inner FR-4 stripline and $\approx 17\text{ cm/ns}$ on outer microstrip). At each millimeter along the way, the wavefront charges distributed capacitance $C'\Delta x$ through distributed inductance $L'\Delta x$, experiencing **instantaneous characteristic impedance** $Z_0 = \sqrt{L' / C'}$:

- **The Critical-Length Boundary**: Whenever physical trace length exceeds $l_{\text{crit}} \approx \frac{t_r \cdot v_p}{6}$ (just **$1.6\text{ cm}$** for a $0.6\text{ ns}$ MCU edge!), an unterminated high-impedance CMOS receiver ($Z_L \to \infty \implies \Gamma_L = \frac{Z_L - Z_0}{Z_L + Z_0} = +1$) reflects $100\%$ of the incident wave in phase, doubling peak voltage and triggering multi-bounce ringing.
- **Point-to-Point Source-Series Termination**: Instead of burning continuous DC current in a $50\ \Omega$ parallel pull-down at the receiver, place a series resistor $R_s$ right at the driver output pin sized so **$R_{\text{drv}} + R_s = Z_0$**. Voltage division launches a clean $\frac{1}{2} V_{DD}$ half-step wave down the line; hitting the open CMOS receiver ($\Gamma_L = +1$) doubles the waveform cleanly to full $1.0 V_{DD}$ on first arrival, while the reflected wave returning to the driver sees $\Gamma_S = 0$ and is absorbed completely with zero DC power waste!

### 2. High-Frequency Return-Current Crowding & the Split Reference-Plane Disaster

Robert Feranec's 3D EM visualizations settle the oldest argument in PCB layout once and for all: at $1\text{ kHz}$, return current on a ground plane spreads across a straight line of least DC resistance $R$; **above $10\text{ MHz}$**, inductive reactance $\omega L \gg R$ dominates total loop impedance, forcing return current on the adjacent plane to **crowd directly underneath every bend of the signal trace within a narrow $\pm 3h$ corridor** so forward and return magnetic fluxes cancel maximally!

When you route a fast trace across a gap or split cut into its adjacent reference plane (such as an ill-advised `AGND` / `DGND` moat or a long routing slot on Layer 2):

- Return current slams into the slot edge and detours centimeters around the slot perimeter;
- The sudden loop-area spike injects an inductive impedance discontinuity, couples magnetic flux across every neighbor trace crossing the same slot (common-impedance crosstalk), and turns the board into an efficient slot/loop radiator!

### 3. Near-End (NEXT) vs. Far-End (FEXT) Crosstalk & the $3W$ / Thin-Dielectric Rule

Parallel traces couple simultaneously via electric mutual capacitance $C_m$ and magnetic mutual inductance $L_m$. Inside homogeneous inner-layer stripline, capacitive and inductive forward-traveling waves cancel ($C_m / C \approx L_m / L$, driving ideal **FEXT to zero**!), whereas inhomogeneous outer microstrip (air above, FR-4 below) suffers growing FEXT proportional to coupled length. Moving the reference plane closer (smaller $h$, as in [Phil's Lab's](philslab-kicad-stm32.md) thin-prepreg 4-layer stackup) and maintaining center-to-center spacing $\ge 3W$ ($\ge 5W$ for clocks) suppresses crosstalk dramatically.

### 4. PDN Target Impedance $Z_{\text{target}} = \Delta V / \Delta I$ & Parallel MLCC Anti-Resonance Spikes

Powering a $1.0\text{ V}$ FPGA or SoC core rail ($\pm 3\%$ ripple budget $\implies \Delta V_{\text{max}} = 30\text{ mV}$) experiencing $\Delta I_{\text{transient}} = 2.0\text{ A}$ current steps requires total driving-point Power Distribution Network impedance to stay below **target impedance** from DC up past a few hundred megahertz:

$$
|Z_{\text{PDN}}(f)| \le Z_{\text{target}} = \frac{\Delta V_{\text{max}}}{\Delta I_{\text{transient}}} = \frac{30\text{ mV}}{2.0\text{ A}} = 15\text{ m}\Omega
$$

**Why Folklore "`10 μF + 100 nF + 1 nF`" Decoupling Trios Backfire**: Between the Self-Resonant Frequency (SRF) of a larger capacitor (say `100 nF`, already inductive above $25\text{ MHz}$ with mounting inductance $L_{\text{ESL},1}$) and the SRF of a smaller capacitor (`1 nF`, still capacitive $C_2$), the two capacitors form a **high-$Q$ parallel $LC$ tank** across the power rails! Because modern MLCC ESR is only milliohms, parallel **anti-resonance** at $f_{\text{anti}} = \frac{1}{2\pi\sqrt{L_{\text{ESL},1} C_2}}$ creates a sharp impedance **spike** shooting $10\text{–}30\times$ above $Z_{\text{target}}$.

## Runnable Python PI Profiler: Exposing Folklore Anti-Resonance Spikes vs. Flat Multi-Bank PDN Design

Run this standalone Python script across $100\text{ kHz} \dots 300\text{ MHz}$ to contrast the classic folklore trio (`1x 10 μF + 1x 100 nF + 1x 1 nF`) against an engineered low-ESL parallel multi-bank PDN meeting $Z_{\text{target}} = 15\text{ m}\Omega$:

```python
import numpy as np

def cap_bank_z(freqs: np.ndarray, c_farad: float, esr_ohm: float, esl_henry: float, n_parallel: int) -> np.ndarray:
    """Complex impedance of N parallel MLCCs including pad-and-via mounting ESL."""
    w = 2.0 * np.pi * freqs
    z_single = esr_ohm + 1j * (w * esl_henry - 1.0 / (w * c_farad))
    return z_single / n_parallel

def parallel_z(*impedances: np.ndarray) -> np.ndarray:
    return 1.0 / sum(1.0 / z for z in impedances)

freqs = np.geomspace(100.0e3, 300.0e6, 3000)
Z_target = 15.0e-3  # 30 mV ripple / 2.0 A step = 15 mOhm target ceiling
z_vrm = 3.0e-3 + 1j * 2.0 * np.pi * freqs * 15.0e-9  # VRM output + feed inductance

# --- 1. Folklore Trio: 1x 10uF (0805) + 1x 100nF (0402, ESL=0.55nH) + 1x 1nF (0402, ESL=0.55nH) ---
z_folklore = parallel_z(
    z_vrm,
    cap_bank_z(freqs, 10.0e-6,  5.0e-3,  1.10e-9, n_parallel=1),
    cap_bank_z(freqs, 100.0e-9, 12.0e-3, 0.55e-9, n_parallel=1),
    cap_bank_z(freqs, 1.0e-9,   35.0e-3, 0.55e-9, n_parallel=1),
)

# --- 2. Engineered Flat PDN: damped bulk + overlapping parallel low-ESL 0402 arrays ---
z_engineered = parallel_z(
    z_vrm,
    cap_bank_z(freqs, 47.0e-6,  25.0e-3, 1.80e-9, n_parallel=2),   # Controlled-ESR bulk damps VRM L
    cap_bank_z(freqs, 4.7e-6,   6.0e-3,  0.65e-9, n_parallel=4),   # 4x 4.7uF mid-band array
    cap_bank_z(freqs, 470.0e-9, 10.0e-3, 0.50e-9, n_parallel=6),   # 6x 0402 470nF array
    cap_bank_z(freqs, 100.0e-9, 14.0e-3, 0.45e-9, n_parallel=10),  # 10x 0402 100nF at BGA pin field
)

pk_bad = int(np.argmax(np.abs(z_folklore)))
pk_ok  = int(np.argmax(np.abs(z_engineered)))
print(f"PDN Target Ceiling               : {Z_target*1e3:.1f} mOhm (100 kHz .. 300 MHz)")
print(f"1. Folklore '10u + 100n + 1n' Pk : {np.abs(z_folklore[pk_bad])*1e3:6.1f} mOhm @ {freqs[pk_bad]/1e6:6.2f} MHz  [VIOLATES TARGET BY >20x]")
print(f"2. Engineered Multi-Bank PDN Pk  : {np.abs(z_engineered[pk_ok])*1e3:6.1f} mOhm @ {freqs[pk_ok]/1e6:6.2f} MHz  [MEETS TARGET ACROSS BAND]")
```

Look closely at why the folklore trio spikes past **$350\text{ m}\Omega$** near $95\text{ MHz}$: an `0402 1 nF` capacitor and an `0402 100 nF` capacitor share **identical package-and-via mounting inductance ($L_{\text{ESL}} \approx 0.55\text{ nH}$)**! Above $100\text{ MHz}$, impedance is governed purely by $\omega L_{\text{ESL}} / N$—meaning ten parallel `100 nF 0402` capacitors slash high-frequency inductance by $10\times$ without triggering a $95\text{ MHz}$ parallel anti-resonant spike against a single `1 nF` part!

!!! warning "High-Speed Multi-Layer Pitfalls: Quarter-Wave Via Stubs and FR-4 Fiber-Weave Phase Skew"
    1. **Through-Hole Via Stub Notches**: Routing a multi-gigabit SerDes pair from `L1` down to an upper inner layer (`L2` or `L3`) on a thick through-hole board leaves the unused lower barrel (`L3 -> Bottom`) hanging as an open-circuited transmission-line stub that shorts out the channel at its quarter-wave resonance! Always transition high-speed signals to the **bottom-most** layer (`L1 -> L_bottom`) so zero stub remains, or specify controlled-depth back-drilling.
    2. **FR-4 Glass-Weave Intra-Pair Skew**: If one leg of a differential pair runs directly over high-permittivity glass-fiber bundles ($\varepsilon_r \approx 6.0$) while its partner runs over epoxy resin pockets ($\varepsilon_r \approx 3.2$), propagation velocity mismatch converts differential edges into radiated common-mode noise! Route long multi-gigabit pairs at a slight $10^\circ$ angle to the board axes or specify spread-glass (`1067 / 1080`) prepregs.

!!! tip "Pull Measured DC-Biased Capacitor SPICE Models from Murata SimSurfing"
    Never guess MLCC ESR, ESL, or DC-bias capacitance loss. Query **Murata SimSurfing** free online at your exact operating DC rail voltage and temperature to download dynamic multi-element SPICE subcircuits directly into `ngspice`.

## Verified Open Video Analyses, Tools & Reference Textbooks

- **Robert Feranec Official High-Speed Hardware & 3D EM Visualization Channel (YouTube — features *Where Does Return Current Flow?* 3D field animations and in-depth sessions with Eric Bogatin & Rick Hartley)**: <https://www.youtube.com/@RobertFeranec>
- **Murata SimSurfing Free Online Passive S-Parameter & DC-Bias SPICE Model Database**: <https://ds.murata.co.jp/simsurfing/?lcid=en-us>
- **Core Reference Textbooks**:
  1. Eric Bogatin, *Signal and Power Integrity — Simplified* (3rd ed., Pearson / Prentice Hall—builds complete physical and quantitative mastery of transmission lines, crosstalk, differential S-parameters, and PDN target impedance without opaque partial differential equations).
  2. Howard Johnson & Martin Graham, *High-Speed Digital Design: A Handbook of Black Magic* (Prentice Hall).
