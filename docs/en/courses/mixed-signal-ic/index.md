# Mixed-Signal ICs: ADC, PLL, High-Speed SerDes & Power Management (PMIC)

Where [Core Analog Integrated Circuits](../analog-ic/index.md) focused on building individual differential OTAs, bandgap references, and regenerative comparators, **mixed-signal integrated circuit design** embodies the central architectural shift of modern nanoscale CMOS: **leveraging dense, fast digital calibration and discrete-time charge or phase processing to overcome the low intrinsic gain, tight voltage headroom, and severe device mismatch of scaled sub-micron transistors**.

Inside any contemporary wireless SoC, automotive radar transceiver, precision microcontroller, or datacenter switch ASIC, five mixed-signal subsystems guard the boundary between continuous physical signals and digital computation—and their non-idealities couple tightly across the die:

- **Data Converters (Nyquist & Oversampling $\Delta\Sigma$ ADCs)** set the achievable dynamic range (SNDR and SFDR) of receivers and sensor interfaces, yet their resolution ceiling is simultaneously bounded by $kT/C$ sampling noise, **aperture clock jitter ($\sigma_t$) delivered by the on-chip PLL**, and **high-frequency voltage-reference ripple leaking through the PMIC**;
- **Phase-Locked Loops (PLLs) & Frequency Synthesizers** multiply clean crystal references into multi-gigahertz clocks for digital cores, RF local oscillators, ADCs, and wireline links, with voltage-controlled oscillators (VCOs) demanding dedicated low-noise LDO regulation to prevent supply-induced phase modulation;
- **High-Speed Wireline Transceivers (SerDes)** fuse continuous-time analog equalizers, multi-gigahertz mixed-signal samplers, digital FIR/DFE loops, and clock-and-data recovery (CDR) PLLs to push $10\text{–}112+\text{ Gb/s}$ across lossy copper channels.

## Comparative Guide to the Five Mixed-Signal Courses

| Course / Module | Core Mixed-Signal Architectures | Dominant Physical Limits & Metrics | Simulation & Open Modeling Stack | Target Application Domains |
| :--- | :--- | :--- | :--- | :--- |
| [Stanford EE 315](stanford-ee315-adc.md) (Boris Murmann) | **Nyquist-Rate ADCs**: Bootstrapped sampling switches, charge-redistribution SAR ADCs, $1.5\text{-bit/stage}$ pipelined ADCs | $kT/C$ thermal noise, aperture jitter, DAC capacitor mismatch (DNL/INL), Walden & Schreier FoMs | Python coherent/windowed FFT SNDR/SFDR/ENOB evaluator + `SKY130` SAR/MDAC circuits | Medium-to-high-speed DAQ, wireless baseband, radar receivers |
| [Schreier & Temes / Pavan](delsig-oversampling-adc.md) | **Oversampling $\Delta\Sigma$ Converters**: DT & CT noise-shaping loop filters, multi-bit DEM/DWA DACs, CIC/halfband decimation | Oversampling ratio (OSR), NTF loop stability (Lee's rule), in-band quantization & $1/f$ noise suppression | `python-deltasigma` NTF synthesis + time-domain multi-bit DWA mismatch-shaping simulator | $16\text{–}24\text{-bit}$ audio, precision instrumentation, wideband cellular CT-$\Delta\Sigma$ |
| [Razavi & UCB EE 290C](razavi-alon-pll.md) | **PLLs & Frequency Synthesizers**: Tri-state PFD, charge pump, Type-II 3rd-order loop filter, LC/ring VCOs & $\Delta\Sigma$ fractional-$N$ | Zero-stabilized phase margin, PFD/CP mismatch reference spurs, VCO Leeson phase noise & integrated RMS jitter | Python closed-loop phase-noise spectrum & RMS jitter integrator + `ngspice` lock transient | RF local oscillators, low-jitter ADC clocks, CPU/SoC clock synthesis |
| [TAMU ECEN 720](tamu-palermo-serdes.md) (Samuel Palermo) | **High-Speed Wireline Links (SerDes)**: TX FIR FFE, RX continuous-time linear equalizer (CTLE), speculative DFE & Alexander CDR | Skin-effect & dielectric insertion loss, inter-symbol interference (ISI), high-frequency noise boosting, jitter tolerance | Python pulse-response channel equalizer & statistical eye-diagram analyzer | PCIe, Ethernet, USB4, chip-to-chip & DDR/HBM memory links |
| [TAMU ECEN 610 & Rincón-Mora](tamu-pmic-ldo-dcdc.md) | **Power Management ICs (PMIC)**: Curvature-compensated bandgaps, external-cap vs. cap-less LDOs, switched-cap & buck DC-DC | Load-step voltage droop, load-dependent pole tracking, high-frequency PSRR roll-off, conversion efficiency | `SkyWater SKY130` + `ngspice` LDO load-transient & loop-stability testbench | Multi-domain SoC power delivery, ultra-clean RF/analog rails, battery IoT |

## Cross-Subsystem Coupling Math Every Mixed-Signal Architect Must Know

Silicon respins rarely happen because an isolated block failed under ideal `VDC` sources and zero-jitter SPICE `PULSE` clocks; they happen at the interfaces between subsystems. Keep two cross-domain equations front and center throughout this chapter:

1. **The PLL-to-ADC Aperture Jitter Ceiling**: Even with noiseless circuitry and perfect capacitor matching, sampling a full-scale $f_{\text{in}} = 200\text{ MHz}$ sinusoid at a target $\text{SNR} > 74\text{ dB}$ restricts total integrated RMS sampling-clock jitter $\sigma_t$ from the PLL to:

$$
\sigma_t < \frac{10^{-\text{SNR}_{\text{dB}}/20}}{2\pi f_{\text{in}}} \approx \frac{10^{-3.7}}{2\pi \times 2\times 10^8} \approx 159\text{ fs}_{\text{rms}}
$$

That single system inequality immediately rules out ring oscillators in [Phase-Locked Loops & Frequency Synthesizers](razavi-alon-pll.md), forcing an LC-VCO topology and dictating optimal loop-bandwidth placement to minimize integrated phase noise.

2. **PMIC High-Frequency PSRR Roll-Off into VCO & ADC Spurs**: An on-chip LDO boasting $65\text{ dB}$ of DC Power-Supply Rejection Ratio (PSRR) often drops below $15\text{ dB}$ of rejection at $2\text{–}10\text{ MHz}$—right where the upstream switching buck DC-DC converter injects ripple—because the LDO error amplifier's open-loop gain rolls off at $-20\text{ dB/decade}$. Unattenuated megahertz ripple modulates VCO varactor bias or SAR reference rails directly into sideband spurs, explaining why [Power Management Integrated Circuits](tamu-pmic-ldo-dcdc.md) analyzes high-frequency PSRR zero-pole interplay in detail.

## Recommended Study Progression

!!! tip "Anchor on Nyquist ADCs and Charge-Pump PLLs First, Then Specialize"
    Every course in this chapter assumes fluency with fully differential OTAs, switched-capacitor charge conservation, bandgaps, and StrongARM latches from [UCB EE 140 / 240B](../analog-ic/ucb-ee140-240.md). Start with **[Stanford EE 315](stanford-ee315-adc.md)** and **[Razavi / UCB PLLs](razavi-alon-pll.md)** to master discrete-time amplitude quantization and continuous/sampled phase-domain feedback, then branch according to your target domain:

    - **Precision Sensing, Audio, Biomedical & Industrial Silicon**: Pair [Oversampling Delta-Sigma Converters](delsig-oversampling-adc.md) with [PMIC Bandgaps, LDOs & DC-DC](tamu-pmic-ldo-dcdc.md), and bridge off-chip to [Precision Analog Front-End & DAQ Design](../pcb-highspeed-hw/precision-afe-daq.md).
    - **Wireline Connectivity, High-Speed SoCs & RF Transceivers**: Pair [Texas A&M ECEN 720 High-Speed SerDes](tamu-palermo-serdes.md) with [Phase-Locked Loops](razavi-alon-pll.md), and connect package/PCB channel physics directly to [Signal and Power Integrity (SI/PI)](../pcb-highspeed-hw/bogatin-feranec-sipi.md).
