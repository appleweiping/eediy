# Navigating EE Flagship Venues (`ISSCC/JSSC/DAC/IEDM/TPEL`) & Publication-Grade Figures (`LaTeX`, `CircuiTikZ` & `WaveDrom`)

As you transition from foundational undergraduate coursework into advanced design electives, capstone tapeouts, or graduate research, your primary source of knowledge shifts from textbooks to **peer-reviewed archival papers**—and your technical deliverables must graduate from Word documents pasted with blurry black-background simulator screenshots to **reproducible, publication-grade vector manuscripts**.

Unlike pure Computer Science—where nearly every breakthrough debuts openly on `arXiv` and conference proceedings are the final archival record—**Electrical and Computer Engineering (EE / ECE) operates on a distinct dual-tier ecosystem of flagship hardware-demonstration conferences paired with rigorous `IEEE Transactions` journals**. Most fabricated IC, power-converter, and microwave breakthroughs never appear on `arXiv` at all; they live inside **IEEE Xplore**. This guide maps the flagship venues across every major ECE discipline, outlines a 3-pass hardware paper auditing method, and provides runnable **`LaTeX` + `CircuiTikZ` + `pgfplots` + `WaveDrom`** templates for razor-sharp vector figures.

---

## 1. Map of Flagship Conferences & Archival Journals Across Six ECE Pillars

When surveying a hardware topic, avoid wasting weeks on low-tier venues—**filtering strictly for the flagship conferences and top `IEEE Transactions` journals over the past five years reveals the true state of the art immediately**:

| ECE Subfield | Flagship Conferences | Premier Archival Journals | What Reviewers & Readers Expect |
| --- | --- | --- | --- |
| **1. Analog, RF, Mixed-Signal & Digital ICs** | **`ISSCC`** (Feb in San Francisco, "The Chip Olympics")<br>**`VLSI Symposium`**, **`CICC`**, **`ESSERC`** | **`IEEE JSSC`** (*Journal of Solid-State Circuits*)<br>`IEEE TCAS-I` / `TCAS-II`, `SSC-L` | `ISSCC` papers virtually require **fabricated silicon die micrographs and bench measurements**; top papers are invited as expanded archival `JSSC` articles with full circuit derivations |
| **2. Semiconductor Devices, Process & Photonics** | **`IEDM`** (International Electron Devices Meeting — where TSMC/Intel unveil 2 nm/GAA nodes)<br>**`OFC`** / **`CLEO`**, **`IEEE MEMS`** | **`IEEE EDL`** (*Electron Device Letters*)<br>**`IEEE TED`**, `JLT`, `Nature Electronics` | Novel device physics (GaN/SiC, 2D materials, ferroelectric memories, silicon photonics) backed by cleanroom wafer characterization |
| **3. Computer Architecture & VLSI CAD / EDA** | **Top-4 Arch**: **`ISCA`**, **`MICRO`**, **`HPCA`**, **`ASPLOS`**<br>**EDA**: **`DAC`**, **`ICCAD`**, **`DATE`** | **`IEEE TCAD`** (*CAD of Integrated Circuits and Systems*), `IEEE TOC` | Closest to CS culture; open-source C++/RTL simulators, synthesis/PnR algorithms, and `arXiv (cs.AR)` preprints are standard |
| **4. Power Electronics, Drives & Energy Systems** | **`APEC`** (Applied Power Electronics Conf.), **`ECCE`** | **`IEEE TPEL`** (*Trans. on Power Electronics*)<br>**`IEEE TIE`**, `IEEE JESTPE`, `IEEE TPWRS` | Multi-hundred-watt to multi-kilowatt hardware prototypes with thermal imaging, efficiency curves, EMI scans, and step-load transient captures |
| **5. Electromagnetics, RF, Microwaves & Antennas** | **`IEEE IMS`** (Int'l Microwave Symposium), **`AP-S`** | **`IEEE TMTT`** (*Microwave Theory & Tech.*)<br>**`IEEE TAP`** (*Antennas & Propagation*) | Tight agreement between 3D full-wave EM solvers (FDTD/FEM) and anechoic chamber / calibrated VNA S-parameter measurements |
| **6. Signal Processing, Comms, Control & Robotics** | **`ICASSP`**, **`ISIT`**, **`ICC / GLOBECOM`**<br>**Control/Robotics**: **`CDC`**, **`ICRA`**, **`RSS`**, **`IROS`** | **`IEEE TSP`**, **`IEEE TIT`**, **`IEEE TWC`**<br>**`IEEE TAC`**, **`Automatica`**, **`IEEE TRO`** | Mathematical convergence/capacity/Lyapunov stability proofs paired with reproducible open benchmarks or physical robot deployments |

---

## 2. The Three-Pass Hardware Paper Audit: Separating Silicon Reality from Simulation Claims

Manage references cleanly using **Zotero + Better BibTeX** and dissect every hardware paper (for example, a `JSSC` SAR ADC or a `TPEL` GaN converter) in three surgical passes:

1. **Pass 1 (5-Minute Reality Check) — Flip Straight to the Last Two Pages for the Die Micrograph / Hardware Prototype & Measurement Setup!**
   - An enormous chasm separates pre-layout SPICE simulations from physical silicon and PCBs (`2 nH` bondwire inductance, substrate digital coupling, MLCC DC-bias collapse, thermal drift). If a circuit paper reports *only* `"Simulated Results"` with zero die photo or bench oscilloscope captures, treat its headline numbers as unverified upper bounds.
2. **Pass 2 (15-Minute Benchmarking) — Audit the `Comparison with Prior Art` Table & Figure of Merit (`FoM`)**:
   - Any single metric (bandwidth, gain, SNR) can be inflated simply by burning $10\times$ more power or die area. Every hardware community therefore normalizes progress via physical **Figures of Merit (FoMs)**—for instance, in [Stanford EE 315 Data Converters](../courses/mixed-signal-ic/stanford-ee315-adc.md), energy efficiency for medium-resolution ADCs is benchmarked via the **Walden FoM**:
     $$\text{FoM}_W = \frac{\text{Power}}{2^{\text{ENOB}} \cdot f_{s,\text{Nyquist}}} \quad (\text{in fJ/conversion-step; lower is better})$$
     whereas thermal-noise-limited high-resolution converters use the **Schreier FoM**:
     $$\text{FoM}_S = \text{SNDR}_{\text{dB}} + 10\log_{10}\!\left(\frac{\text{BW}}{\text{Power}}\right) \quad (\text{in dB; higher is better})$$
   - Reading the prior-art comparison table first tells you immediately *which specific physical trade-off* the authors broke through.
3. **Pass 3 (60-Minute Architectural Reconstruction) — Re-Derive the Bottleneck & Prototype a Minimal Toy Deck**:
   Cover the equations and ask: *"Which specific parasitic capacitor or headroom limit crippled the textbook topology? What hidden cost (startup calibration, clock-skew sensitivity, area) does the authors' new cancellation loop introduce?"* Rebuilding a 15-transistor behavioral replica in [`ngspice` + `SKY130`](analog-spice-sky130.md) cements the insight permanently.

---

## 3. The Zero-Bitmap Rule: Code-Driven Publication Vector Graphics

!!! warning "Cardinal Rule of Technical Manuscripts: Never Paste Raster Screenshots!"
    Never crop `.png` or `.jpg` screenshots out of an `LTspice` black waveform pane, an `xschem` schematic grid, or a `GTKWave` window into an `IEEEtran` two-column LaTeX paper! The moment a reviewer zooms to `200%`, pixelated fonts and mismatched line weights scream amateur work. **100% of schematics, measured plots, and bus timing diagrams should be compiled as resolution-independent vector graphics (`.pdf` / native TikZ).**

### 1. `JSSC`-Grade Vector Circuit Schematics with `CircuiTikZ`

No Visio or Illustrator license is required. Loading **`\usepackage{circuitikz}`** inside TeX Live or Overleaf compiles publication-grade CMOS, op-amp, and power-converter schematics whose node labels match your body equation typography exactly:

```latex
\documentclass[border=4pt]{standalone}
\usepackage[siunitx, RPvoltages]{circuitikz}

\begin{document}
\begin{circuitikz}[american, scale=1.0, transform shape]
  % Source-degenerated CMOS common-source stage with capacitive load
  \draw (0,0) node[nmos] (M1) {$M_1$};
  \draw (M1.G) to[short, -o] ++(-0.8,0) node[left] {$V_{\mathrm{IN}}$};
  \draw (M1.S) to[R, l=$R_S$] (0,-2.0) node[ground] {};
  \draw (M1.D) to[R, l=$R_D$] (0, 2.2) node[vcc] {$V_{\mathrm{DD}}$};
  \draw (M1.D) to[short, *-o] ++(1.5,0) coordinate (vout) node[right] {$V_{\mathrm{OUT}}$};
  \draw (vout) ++(-0.4,0) to[C, l=$C_L$, *-] ++(0,-1.8) node[ground] {};
\end{circuitikz}
\end{document}
```

### 2. Plotting Exported Simulation & Oscilloscope CSVs Directly with `pgfplots`

Feed raw `.csv` columns exported from [`ngspice` `wrdata`](spice-simulation.md), `scikit-rf`, or your bench oscilloscope straight into LaTeX **`pgfplots`** for vector Bode, transient, and FoM scatter plots:

```latex
\documentclass[border=4pt]{standalone}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}

\begin{document}
\begin{tikzpicture}
  \begin{semilogxaxis}[
      width=8.2cm, height=5.2cm,
      xlabel={Frequency $f$ (Hz)},
      ylabel={Gain $|A_v(j\omega)|$ (dB)},
      xmin=1e2, xmax=1e9, ymin=-20, ymax=70,
      grid=both, major grid style={gray!35}, minor grid style={gray!15},
      legend pos=south west, font=\small
  ]
    % In real builds, load CSV directly: \addplot table[col sep=comma, x=freq, y=gain_pex] {ota_bode.csv};
    \addplot[thick, blue] coordinates {(1e2,60) (1e5,60) (1e6,40) (1e7,20) (1e8,0) (1e9,-22)};
    \addlegendentry{Pre-Layout (TT)}
    \addplot[thick, red, dashed] coordinates {(1e2,59.8) (1e5,59.5) (1e6,39) (1e7,18) (5e7,0) (1e9,-28)};
    \addlegendentry{Post-Layout PEX}
  \end{semilogxaxis}
\end{tikzpicture}
\end{document}
```

### 3. Datasheet-Clean Digital Bus Timing Diagrams with `WaveDrom`

When documenting pipeline hazards, SPI peripherals, or [valid/ready formal properties](formal-symbiyosys.md), write a declarative **[WaveDrom](https://wavedrom.com/)** JSON block instead of drawing square waves by hand:

```json
{ "signal": [
  { "name": "clk",     "wave": "p......." },
  { "name": "s_valid", "wave": "01...0.." },
  { "name": "s_ready", "wave": "1.0.1..." },
  { "name": "s_data",  "wave": "x==..=x.", "data": ["D0", "D1 (Stalled)", "D2"] }
],
  "head": { "text": "AXI-Stream Backpressure Handshake Timing", "tick": 0 }
}
```

Convert JSON to vector PDF inside your `Makefile` via `npx wavedrom-cli -i handshake.json > handshake.svg` followed by headless **Inkscape** (`inkscape handshake.svg --export-type=pdf -o handshake.pdf`)—keeping every figure in your thesis or paper 100% reproducible under Git version control!

---

## Official Documentation & Primary References

- **IEEE Xplore Digital Library**: [ieeexplore.ieee.org](https://ieeexplore.ieee.org/)
- **Official IEEE Author Center (`IEEEtran` LaTeX Templates)**: [template-selector.ieee.org](https://template-selector.ieee.org/)
- **CircuiTikZ Package Manual (Complete Transistor, Op-Amp, Logic & RF Symbol Reference)**: [ctan.org/pkg/circuitikz](https://ctan.org/pkg/circuitikz)
- **PGFPlots Scientific Vector Plotting Manual**: [ctan.org/pkg/pgfplots](https://ctan.org/pkg/pgfplots)
- **WaveDrom Digital Timing Diagram Editor & CLI**: [wavedrom.com](https://wavedrom.com/)
- **Zotero + Better BibTeX Automated Citation Workflow**: [retorque.re/zotero-better-bibtex](https://retorque.re/zotero-better-bibtex/)
