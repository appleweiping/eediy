# KiCad PCB Design & Budget Home Bench

A common misconception among software engineers is that real hardware work requires a $20,000 benchtop instrument rack. Thanks to modern quick-turn PCB fabrication and open-source USB test gear, **a sub-$150 home desk kit covers over 90% of undergraduate analog, embedded, FPGA, and RF receiver experiments**.

---

## 1. Production PCB Design with `KiCad 8 / 9`

Backed heavily by CERN and the Linux Foundation, **[KiCad](https://www.kicad.org/)** handles hierarchical schematics, length-matched differential pairs, interactive push-and-shove routing, ray-traced 3D mechanical checks, integrated `ngspice` co-simulation, and one-click Gerber/BOM/CPL fabrication exports.

### Four Habits That Save Your First Four-Layer Spin

1. **Default to a 4-Layer Stackup (`Signal - GND - Power/GND - Signal`)**: Quick-turn fabs (JLCPCB, OSH Park, PCBWay) fabricate small 4-layer prototypes for nearly the price of 2-layer boards. An unbroken Layer-2 ground plane eliminates 80% of return-current crosstalk, op-amp oscillation, and switching-converter EMI headaches automatically.
2. **Load Fab DFM Constraints Before Routing**: Enter your fab's standard capabilities (e.g., `0.127 mm / 5 mil` trace/space, `0.3 mm / 0.6 mm` min via drill/annular ring) into `Board Setup -> Constraints` before placing your first track.
3. **Decouple Tightly & Shrink Switching Hot Loops**: Place a `100 nF` MLCC right against every IC supply pin (route power through the capacitor pad before dropping to a ground via). On [CU Boulder Power Electronics](../courses/em-rf-power/cuboulder-power-electronics.md) Buck/Boost boards, minimize the high-$di/dt$ switching loop area formed by the input capacitor and power switches.
4. **Expose Grounded Probe Loops & Clear Silkscreen**: Add labeled `GND`, `VCC`, `TX/RX`, and feedback test points on the top silkscreen so oscilloscope probes never slip and short adjacent pins during bring-up.

---

## 2. High-Leverage Sub-$150 Home Bench Kit

Acquire gear incrementally as your coursework demands it:

| Measurement Role | Recommended Budget Setup | Courses & Workflows Unlocked |
| --- | --- | --- |
| **Digital Protocol Decoding** | **$12 FX2 24 MHz 8-ch USB Logic Analyzer** + open-source **[PulseView (sigrok)](https://sigrok.org/)** | Decode live UART, SPI, I2C, and PWM transactions in [Stanford CS 107E](../courses/embedded/stanford-cs107e.md) and [UT Austin EE 319K](../courses/embedded/utaustin-ee319k.md) ten times faster than blind `printf` debugging |
| **Analog Waveforms & Power** | **ADI ADALM2000 (M2K)** or entry 2-ch benchtop/USB oscilloscope + **Current-Limited Bench DC Supply** | Measure Bode plots, step overshoot, and op-amp clipping in [MIT 6.101](../courses/circuits/mit-6101.md); **adjustable current limiting saves new boards from magic smoke** |
| **RF & Antennas** | **$30 RTL-SDR Blog V3/V4 Dongle** + **$60 NanoVNA-H Vector Network Analyzer** | Measure live $S_{11}$ impedance trajectories on a Smith chart and capture over-the-air IQ radio streams for [UCB EE 123](../courses/signals-comms/mit-res6008-ee123.md) and [Razavi RF & PySDR](../courses/em-rf-power/razavi-rf-pysdr.md) |
| **MCU & FPGA Targets** | **Raspberry Pi / STM32 Nucleo** (bare-metal embedded), **Basys 3 / Tang Primer / PYNQ-Z2** (FPGA & SoC) | Bare-metal peripherals up to real-time FPGA DSP and hardware accelerators in [MIT 6.111](../courses/vlsi-fpga/mit-6111.md) and [Cornell ECE 5760](../courses/vlsi-fpga/cornell-ece5760.md) |

---

## 3. Home Bench Safety Rules

!!! danger "Strict Low-Voltage Isolation Boundary"
    1. **Never probe AC mains (110 V / 220 V), non-isolated off-line converters, high-energy capacitor banks, or unprotected high-discharge LiPo packs on a home desk.** High-voltage power-electronics topologies (PFC, grid inverters, isolated flybacks) should be verified **strictly in `LTspice` simulation**, keeping physical breadboards and PCBs below isolated, current-limited $\le 12\text{–}24\,\text{V}$ DC.
    2. Before powering any freshly soldered PCB, check continuity for rail-to-ground shorts with a multimeter, then set your bench supply's **current limit to `30–50 mA`** for initial power-on.
    3. Solder with active fume extraction and wear safety glasses when clipping component leads.

---

## Primary References

- **KiCad Official Site & Docs**: [kicad.org](https://www.kicad.org/)
- **sigrok & PulseView Protocol Decoder**: [sigrok.org/wiki/PulseView](https://sigrok.org/wiki/PulseView)
- **ADI ADALM2000 Lab Wiki**: [wiki.analog.com — ADALM2000](https://wiki.analog.com/university/tools/m2k)
