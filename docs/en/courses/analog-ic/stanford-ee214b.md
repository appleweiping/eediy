# Stanford EE 214B: Advanced Analog Integrated Circuits (`gm/Id` Sizing & Open SKY130 Silicon Flow)

> - **Institution & Instructors**: Stanford University / Boris Murmann
> - **Prerequisites**: Microelectronic Device Physics (MIT 6.012) and Transistor-Level Analog Circuits & Noise (UCLA Razavi Electronics I & II + Caltech Hajimiri)
> - **Lab & Simulation Stack**: `xschem` + `ngspice` + `SkyWater SKY130` open 130nm PDK + Python (`NumPy`/`SciPy` pre-computed `gm/Id` lookup tables; turnkey setup via `IIC-OSIC-TOOLS`)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 75–100 hours (mastering `gm/Id` theory + sweeping SKY130 BSIM4 lookup tables + sizing and verifying a low-noise wideband OTA across PVT corners)

## The Dirty Secret of Textbook Analog Design: Square-Law Equations Fail Below 180nm

Every junior IC designer hits the same wall when moving from university homework to a real sub-micron PDK: textbook hand calculations based on `I_D = ½ μ_n C_ox (W/L) (V_GS - V_th)²` miss BSIM4 SPICE reality by **200% to 400%**.

In modern `1.8 V` down to `0.8 V` CMOS nodes, tight headroom and aggressive power budgets push analog input pairs straight into **moderate inversion (`V_GS ≈ V_th`)** or **weak inversion**, while high-speed current sources suffer **velocity saturation**, vertical-field mobility degradation, and DIBL. Faced with broken hand formulas, undisciplined designers devolve into "SPICE monkeys"—blindly tweaking `W` and `L` sliders until waveforms stumble across spec.

**Boris Murmann's Stanford EE 214B** cures this permanently by replacing broken analytical device equations with **systematic `g_m / I_D` lookup-table sizing**: you keep 100% rigorous circuit-level analytical equations (ZVT bandwidth, thermal `kT/C` noise budgets, feedback loop gain) while querying pre-characterized SPICE BSIM4 device tables in Python to translate circuit specs directly into physical `(W, L)` dimensions that hit SPICE targets within **< 5% on the very first simulation run**.

## Core Technical Pillars: Width-Invariant Normalized Figures of Merit

Once channel length `L` and drain-source voltage `V_DS` are selected, a MOSFET's inversion level is uniquely parameterized by its **transconductance efficiency `g_m / I_D`** (ranging from `~5 V⁻¹` in deep strong inversion up to `~25–28 V⁻¹` in weak inversion). Four width-independent normalized charts govern every trade-off in analog IC design:

1. **Transconductance Efficiency (`g_m / I_D`)**: How much small-signal transconductance you buy per milliamp of supply current.
2. **Intrinsic Transit Frequency (`f_T ≈ g_m / (2π C_gg)`)**: Plotting `f_T` (or the product `(g_m/I_D) · f_T`) against `g_m/I_D` exposes the fundamental **power-efficiency vs. speed Pareto frontier**—pushing deep into weak inversion maximizes `g_m` per microamp, but explodes gate area and self-loading capacitance `C_gg`.
3. **Intrinsic Gain (`g_m / g_ds = g_m r_o`)**: Read directly across candidate channel lengths `L` to guarantee DC gain specifications without guesswork.
4. **Normalized Current Density (`J_D = I_D / W`)**: Once circuit-level noise and Gain-Bandwidth Product (`GBW = g_m / (2π C_L)`) dictate required `g_m`, choosing `g_m / I_D` fixes bias current `I_D = g_m / (g_m/I_D)`, and querying `J_D` yields physical gate width in one division: **`W = I_D / J_D`**.

Furthermore, EE 214B treats **thermal noise efficiency factors (`γ` and excess mirror noise)**, parasitic extrinsic junction/overlap ratios (`C_dd / C_gg`), and **figure-of-merit optimization** across intrinsic stages, 5-transistor OTAs, and folded-cascode/two-stage amplifiers with razor-sharp clarity.

## Hands-On Practice Without `$50,000` EDA Licenses: `xschem` + `ngspice` + `SkyWater SKY130`

Until recently, practicing EE 214B outside university servers was impossible due to proprietary Cadence licenses and NDA-locked foundry PDKs. Today, you can execute the **exact industrial `gm/Id` workflow natively on real manufacturable 130nm silicon** using the open-source **Google / SkyWater `SKY130` PDK**:

1. **Spin Up the Open Analog Workstation**: Launch **IIC-OSIC-TOOLS** (maintained by JKU Linz—runs anywhere via Docker on Linux, macOS, or Windows WSL2 with `SkyWater SKY130`, `GF180MCU`, and `IHP SG13G2` PDKs, `xschem`, `ngspice`, `Magic`, `Netgen`, and `KLayout` pre-configured out of the box).
2. **Generate Your Pre-Computed SKY130 Lookup Tables**: Sweep a unit `W = 10 μm` `sky130_fd_pr__nfet_01v8` and `pfet_01v8` device in `ngspice` across `L ∈ [0.15, 0.25, 0.5, 1.0, 2.0] μm` and fine `V_GS` / `V_DS` / `V_SB` grids, saving raw BSIM4 operating-point vectors (`gm`, `id`, `gds`, `cgg`, `cgs`, `cgd`, `cdd`, `vth`) into a Python `NumPy`/`SciPy` interpolator—adapted directly from Murmann's open `Book-on-gm-ID-design` scripts.
3. **Execute a Complete Spec-to-Silicon Sizing Capstone**: Write a 60-line Python sizing script that takes hard OTA specs (`C_L = 2 pF`, `GBW = 100 MHz`, integrated input-referred thermal noise `< 50 μV_rms`, DC gain `> 65 dB`, phase margin `> 65°` at `1.8 V` supply), computes minimum-power `(W, L, I_D)` for every transistor including self-loading `C_dd`, and then enter those exact dimensions into **`xschem`** to verify `.op`, `.ac`, `.noise`, `.tran` settling, and TT/SS/FF corner sign-off in **`ngspice`**.

## Verified Open Resources, Code & Textbook

- **Official Companion GitHub Repo (`Book-on-gm-ID-design` by Boris Murmann—lookup table generation & sizing scripts)**: <https://github.com/bmurmann/Book-on-gm-ID-design>
- **Boris Murmann's GitHub Profile (open-PDK analog IC starter kits & course templates)**: <https://github.com/bmurmann>
- **Essential Textbook**: Paul G. A. Jespers & Boris Murmann, *Systematic Design of Analog CMOS Circuits: Using Pre-Computed Lookup Tables* (Cambridge University Press, 2017)—arguably the single most practical modern analog IC sizing book in print.
- **Open-Source Analog Silicon Toolchain**:
  - **IIC-OSIC-TOOLS Turnkey Container & Native Build**: <https://github.com/iic-jku/IIC-OSIC-TOOLS>
  - **SkyWater SKY130 Open PDK Documentation**: <https://skywater-pdk.readthedocs.io/>
  - **Xschem Schematic Capture**: <https://xschem.sourceforge.io/stefan/index.html>
  - **Open_PDKs Installer**: <https://opencircuitdesign.com/open_pdks/>
