# EE Learning Roadmap

Prerequisite chains in Electrical & Computer Engineering run deeper than in pure software: vector calculus and linear algebra govern Maxwell's equations and state-space control; semiconductor electrostatics and lumped circuits govern transistor parasitics; and transistor switching delay plus RC interconnect physics dictate static timing closure and processor clock frequency.

The dependency graph below organizes all **17 core chapters** into a shared mathematical/tooling foundation, three core ECE pillars, and four deep specialization spines:

```mermaid
flowchart TD
    subgraph S0["Layer 1: Math, Physics & Toolchain Foundation"]
        TOOLS["Essential Tools & Open Silicon<br/>WSL2 / SPICE / Verilator / KiCad"]
        MATH["Engineering Mathematics<br/>MIT 18.06 LinAlg · 18.02 Vector Calc · 18.03 ODEs"]
        PROB["Probability & Optimization<br/>MIT 6.041 Prob · Stanford EE 364A Convex Opt"]
        PHYS["Electromagnetism Foundation<br/>MIT 8.02 Electricity & Magnetism"]
    end

    subgraph S1["Layer 2: Three Core ECE Pillars"]
        CIR["Circuits & Intro Electronics<br/>MIT 6.002 · UCB EECS 16A/B · MIT 6.101"]
        DIG["Digital Logic & Computer Architecture<br/>ETHZ DDCA · HDLBits · UCB CS 61C"]
        SIG["Signals, Systems & Fourier Analysis<br/>MIT RES.6-007 / UCB EE 120 · Stanford EE 261"]
    end

    subgraph T1["Track 1: Devices, Analog/RF Silicon & High-Speed Hardware"]
        SEMI["Semiconductors, Photonics & MEMS<br/>Purdue ECE 606 · UCB EE 130 · UBC Photonics"]
        ANA["Core Analog Integrated Circuits<br/>Razavi · Hajimiri · Stanford EE 214B gm/Id"]
        MSIC["Mixed-Signal ICs<br/>EE 315 ADC · Delta-Sigma · PLL · SerDes · PMIC"]
        EMRF["Electromagnetics, RFIC & Antennas<br/>MIT 6.013 · Pozar · Razavi RFIC · openEMS"]
        PCB["High-Speed PCB, SI/PI & EMC<br/>Phil's Lab · Bogatin SI/PI · Ott EMC · Precision AFE"]
    end

    subgraph T2["Track 2: Agile Silicon, FPGA, EDA & HW/SW Co-Design"]
        VLSI["Agile Silicon, FPGA & Open Tapeout<br/>OSCPU YSYX · Chisel/Chipyard · TinyTapeout"]
        EDA["EDA Algorithms, Formal Verification & Security<br/>Rutenbar CAD · UCSD STA · ZipCPU Formal · Analog EDA"]
        HWSW["HW/SW Co-Design, Parallel & AI Silicon<br/>CS:APP · MIT 6.1810 xv6 · CS 149 · TinyML · Gemmini"]
    end

    subgraph T3["Track 3: Statistical DSP, Wireless MIMO & Networking"]
        DSP["DSP, Statistical Inference & Radar/Imaging<br/>EE 123 DSP · MIT 6.011 Wiener/Kalman · FMCW Radar"]
        COMM["Digital Comms, SDR & Massive MIMO<br/>MIT 6.02 · MacKay Coding · PySDR · Tse OFDM · MIMO"]
    end

    subgraph T4["Track 4: Embedded RTOS, Control, Robotics & Power Energy"]
        EMB["Embedded Systems, RTOS & Linux Drivers<br/>CS 107E · FreeRTOS/Zephyr · EECS 149 · Bootlin"]
        CTRL["Control Theory, Optimal Control & MPC<br/>MIT 6.302 · Brunton LQR · CMU 16-745 MPC · Drake"]
        ROBO["Robotics, SLAM & Motor FOC<br/>Modern Robotics · ROS 2 · Stachniss SLAM · Motor FOC"]
        PWR["Power Electronics, WBG & Power Systems<br/>CU Boulder 5797/5807/5817 · Machines · Grid & OPF"]
    end

    TOOLS --> CIR & DIG & SIG
    MATH --> CIR & SIG & CTRL
    PHYS --> CIR & SEMI & EMRF
    PROB --> DSP & COMM & EDA

    CIR --> SEMI & ANA & PCB & PWR & EMB
    SEMI --> ANA & EMRF
    ANA --> MSIC & EMRF
    CIR & EMRF --> PCB

    DIG --> VLSI & EDA & HWSW & EMB
    VLSI --> EDA & HWSW
    ANA & PROB --> EDA

    SIG --> DSP & COMM & CTRL
    DSP --> COMM & ROBO
    EMB & CTRL --> ROBO & PWR
```

---

## Deep Dive into the Four Specialization Tracks

### Track 1: Devices, Analog / Mixed-Signal / RF Silicon & High-Speed Hardware

This track wrestles directly with thermal noise, nonlinearity, layout mismatch, and electromagnetic parasitics — building deep physical intuition that remains exceptionally hard to automate away.

1. **Physical & Discrete Foundation**: After [MIT 6.002](courses/circuits/mit-6002.md) and [MIT 8.02](courses/math-physics/mit-802.md), build practical op-amp stability and measurement habits with [MIT 6.101](courses/circuits/mit-6101.md) and [TI Precision Labs](courses/circuits/ti-precision-labs-opamps.md), while grounding short-channel MOS device physics through [UCB EE 130](courses/semiconductor-photonics/ucb-ee130-devices.md).
2. **Core CMOS Analog IC Design**: Build topological fluency with [UCLA Razavi Electronics I/II](courses/analog-ic/ucla-razavi-electronics.md), sharpen multi-pole frequency-response estimation via Zero-Value Time Constants in [Caltech Hajimiri](courses/analog-ic/caltech-hajimiri-analog.md), and transition to modern nanoscale design in [Stanford EE 214B](courses/analog-ic/stanford-ee214b.md) using lookup-table **$g_m/I_D$ sizing** on the [Open SKY130 Analog Flow](tools/analog-spice-sky130.md).
3. **Specialization Branches**:
   - **Data Converters, Wireline & Power ICs**: [Stanford EE 315 (ADC/DAC)](courses/mixed-signal-ic/stanford-ee315-adc.md) $\to$ [Delta-Sigma Converters](courses/mixed-signal-ic/delsig-oversampling-adc.md) / [Phase-Locked Loops](courses/mixed-signal-ic/razavi-alon-pll.md) $\to$ [TAMU ECEN 720 High-Speed SerDes](courses/mixed-signal-ic/tamu-palermo-serdes.md) or [Integrated PMIC LDO/DC-DC](courses/mixed-signal-ic/tamu-pmic-ldo-dcdc.md).
   - **RFIC, Microwaves & Antennas**: [MIT 6.013 Electromagnetics](courses/em-rf-antennas/mit-6013.md) $\to$ [Pozar Microwaves & `scikit-rf`](courses/em-rf-antennas/pozar-microwave-skrf.md) $\to$ [UCLA Razavi RFIC](courses/em-rf-antennas/ucla-razavi-rfic.md) and [`openEMS` 3D Antenna & Phased-Array FDTD](courses/em-rf-antennas/antenna-openems.md).
   - **High-Speed Board Design**: [Phil's Lab 4-Layer KiCad](courses/pcb-highspeed-hw/philslab-kicad-stm32.md) $\to$ [Bogatin Signal/Power Integrity (SI/PI)](courses/pcb-highspeed-hw/bogatin-feranec-sipi.md) $\to$ [Ott Hardware EMC & ESD](courses/pcb-highspeed-hw/emc-grounding-esd.md) $\to$ [ADI Precision AFE & High-Res DAQ](courses/pcb-highspeed-hw/precision-afe-daq.md).

---

### Track 2: Computer Architecture, Agile Silicon, EDA Verification & AI Accelerators

Lying at the intersection of Computer Engineering and VLSI, this track enjoys the richest open-source RTL, verification, and silicon tapeout ecosystem in the world.

1. **RTL & Microarchitecture Core**: Start with [Nand2Tetris](courses/digital-arch/nand2tetris.md) or [ETHZ DDCA](courses/digital-arch/ethz-ddca.md) alongside daily practice on [HDLBits](courses/digital-arch/hdlbits.md) to unlearn sequential software habits; then master pipelined hazard forwarding, caches, and multicore interconnects in [UCB CS 61C](courses/digital-arch/ucb-cs61c.md) and [Cornell ECE 4750](courses/digital-arch/cornell-ece4750.md).
2. **Full-Stack SoCs, FPGAs & Open GDSII Tapeout**:
   - Boot real operating systems on your own RISC-V SoC via [OSCPU YSYX & NVBoard](courses/vlsi-fpga/ysyx-oscpu.md) or generator-based agile design in [UCB Chisel & Chipyard](courses/vlsi-fpga/ucb-chisel-chipyard.md).
   - Master real-time FPGA peripheral timing and hardware acceleration through [learn-fpga (FemtoRV)](courses/vlsi-fpga/brunolevy-learn-fpga.md), [MIT 6.111 / 6.205](courses/vlsi-fpga/mit-6111.md), and [Cornell ECE 5760](courses/vlsi-fpga/cornell-ece5760.md).
   - Complete physical synthesis, floorplanning, CTS, routing, and MPW silicon fabrication with [TinyTapeout & LibreLane](courses/vlsi-fpga/tinytapeout-openlane.md).
3. **EDA Algorithms, Formal Verification & AI Hardware Co-Design**:
   - **CAD & Signoff Verification**: [Rutenbar VLSI CAD](courses/eda-verification/rutenbar-vlsi-cad.md) + [UCSD CSE 241A Static Timing & Physical Design](courses/eda-verification/ucsd-sta-physical-design.md) + [ZipCPU SystemVerilog Formal Verification](courses/eda-verification/zipcpu-formal-verification.md) + [Analog Sizing Automation](courses/eda-verification/analog-eda-sizing-automation.md).
   - **OS Kernel, Parallel GPUs & Custom NPU Silicon**: [MIT 6.1810 (`xv6-riscv`)](courses/hw-sw-codesign/mit-61810-xv6.md) + [ETHZ Mutlu Graduate Architecture & DRAM](courses/digital-arch/ethz-ca-mutlu.md) + [Stanford CS 149 Parallel Computing](courses/hw-sw-codesign/stanford-cs149-parallel.md) + [MIT 6.5940 TinyML](courses/hw-sw-codesign/mit-65940-tinyml.md) + [Gemmini Systolic Accelerators & Apache TVM](courses/hw-sw-codesign/ai-accelerator-gemmini-mlc.md).

---

### Track 3: Statistical DSP, Software-Defined Radio, Radar Imaging & Wireless MIMO

Signals and communications come alive the moment equations meet real IQ baseband samples, radar range-Doppler cubes, and k-space MRI reconstructions.

1. **Spectral & Discrete-Time Core**: [MIT RES.6-007 & UCB EE 120](courses/signals-dsp/mit-res6007.md) $\to$ [Stanford EE 261 Fourier Transform](courses/signals-dsp/stanford-ee261.md) $\to$ [MIT RES.6-008 & UCB EE 123 Digital Signal Processing](courses/signals-dsp/mit-res6008-ee123.md).
2. **Stochastic Estimation, Radar & Medical Imaging**: Combine [MIT 6.041 Probability](courses/math-physics/mit-6041.md) and [MIT 6.011 Statistical DSP](courses/signals-dsp/mit-6011-stat-dsp.md) (Wiener & Kalman filtering) to tackle [FMCW mmWave Radar & Array Processing](courses/signals-dsp/fmcw-radar-array-dsp.md) and [Medical Imaging & Compressed Sensing](courses/signals-dsp/medical-imaging-mri-dsp.md).
3. **Modern Wireless Physical Layer & Packet Networks**: Ground Shannon capacity and LDPC belief propagation in [MIT 6.02 & 6.450](courses/communications-wireless/mit-602-6450.md) and [MacKay Information Theory](courses/communications-wireless/mackay-itila.md); implement real carrier/timing synchronization loops in [`PySDR`](courses/communications-wireless/pysdr-lichtman.md); then scale to [Tse Multipath Fading & OFDM](courses/communications-wireless/tse-wireless-ofdm.md), [Björnson Massive MIMO](courses/communications-wireless/bjornson-massive-mimo.md), and [Stanford CS 144 C++ TCP/IP Networking](courses/communications-wireless/stanford-cs144-networking.md).

---

### Track 4: Embedded RTOS/Linux, Optimal Control, Robotics & Power Energy Systems

This track closes the loop between software algorithms and physical torque, flight dynamics, and high-efficiency electrical energy conversion.

1. **Bare-Metal, RTOS & Embedded Linux Foundation**: [Stanford CS 107E](courses/embedded/stanford-cs107e.md) or [UT Austin ECE 319K](courses/embedded/utaustin-ee319k.md) $\to$ [Miro Samek Event-Driven Firmware](courses/embedded/quantumleaps-modern-embedded.md) $\to$ [FreeRTOS & Zephyr Internals](courses/embedded/freertos-zephyr-rtos.md) $\to$ [UCB EECS 149 Cyber-Physical Systems](courses/embedded/ucb-eecs149.md) and [Bootlin Embedded Linux & Kernel Drivers](courses/embedded/bootlin-embedded-linux.md).
2. **Classical Feedback to Trajectory-Optimization MPC & Embodied Robotics**:
   - **Control Progression**: [Brian Douglas & MIT 6.302 Classical Control](courses/control-systems/douglas-mit-6302.md) $\to$ [Steve Brunton State-Space LQR/LQG](courses/control-systems/brunton-control-bootcamp.md) / [Stanford EE 263](courses/control-systems/stanford-ee263-lds.md) $\to$ [CMU 16-745 Optimal Control & MPC](courses/control-systems/cmu-16745-optimal-control.md) + [MIT 6.832 Underactuated Robotics (`Drake`)](courses/control-systems/mit-6832-underactuated.md) + [MIT 2.152 Nonlinear & Sliding-Mode Control](courses/control-systems/mit-2152-nonlinear-control.md).
   - **Full-Stack Robotics**: [Modern Robotics Screw Theory](courses/robotics-perception/lynch-modern-robotics.md) + [ETHZ Mobile Robots & ROS 2](courses/robotics-perception/ethz-amr-ros2.md) + [Stachniss Graph SLAM](courses/robotics-perception/stachniss-slam.md) + [UPenn Quadrotor $SO(3)$ Flight Control](courses/robotics-perception/upenn-quadrotor-autonomy.md) + [PMSM/BLDC Field-Oriented Motor Control (FOC)](courses/robotics-perception/foc-motor-control.md).
3. **Switch-Mode Power Electronics, SiC/GaN & Modern Smart Grids**:
   - Start with [CU Boulder ECEN 5797 Power Electronics](courses/power-energy/cuboulder-ecen5797.md), advance into [ECEN 5807 Resonant LLC & Wide-Bandgap SiC/GaN](courses/power-energy/cuboulder-resonant-wbg.md) and [ECEN 5817 Digital Power Control](courses/power-energy/digital-power-control.md), and scale outward to [MIT 6.685 Electric Machines](courses/power-energy/mit-6685-electric-machines.md), [Grid-Tied Inverters & SOGI-PLL](courses/power-energy/grid-inverter-pll.md), and [`pandapower` Power System Load Flow & Optimal Power Flow](courses/power-energy/power-systems-pandapower.md).
