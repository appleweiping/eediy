# Cornell ECE 5760: Advanced Microcontroller & FPGA System-on-Chip Design

> - **Institution & Instructors**: Cornell University / Bruce Land & V. Hunter Adams
> - **Prerequisites**: Strong Verilog/SystemVerilog RTL skills, embedded C programming, and differential equations / DSP fundamentals
> - **Lab & Simulation Stack**: Verilog / SystemVerilog, ModelSim / `Verilator`, Intel Quartus Prime, Terasic DE1-SoC / DE10-Nano (Cyclone V dual-core ARM Cortex-A9 HPS + FPGA fabric)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 120–150 hours (hardware-software SoC acceleration labs + open-ended real-time physics/DSP hardware synthesis projects)

## Why This Course Is Legendary

If MIT 6.205 teaches disciplined SystemVerilog interface engineering, **Cornell ECE 5760**—created by legendary Cornell hardware mentor **Bruce Land** and carried forward with **Hunter Adams**—unleashes the full creative power of **massively parallel spatial computing and hardware-software System-on-Chip (SoC) co-design**.

Instead of treating an FPGA as glue logic, ECE 5760 asks: **What becomes possible when you wire 80+ dedicated hardware DSP multipliers and hundreds of dual-port M10K SRAM blocks to fire simultaneously on every single 10 ns clock tick, tightly coupled over an AXI bus to an ARM Linux processor?** Suddenly, partial differential equations (PDEs) that bring a desktop CPU core to its knees run in deterministic real time at 48 kHz audio rates or 60 fps video refresh.

## Core Hardware-Software Co-Design Mastery

1. **Custom Fixed-Point Arithmetic (`s2.15`, `s7.20`, `s1.25`)**: Instantiating IEEE 754 floating-point cores across dozens of parallel solver nodes wastes massive LUT area and adds multi-cycle pipeline latency. Bruce Land teaches you how to bound physical state variables, align custom two's-complement fixed-point formats directly to native 18×18 or 27×27 FPGA DSP blocks, and prevent numerical overflow or limit-cycle instability.
2. **Direct Digital Synthesis (DDS) & Hardware ODE/PDE Solvers**: Mapping Euler and Runge-Kutta differential-equation integrators, 2D finite-difference time-domain (FDTD) wave grids, coupled nonlinear oscillators, and Lorenz attractors directly into synchronous datapaths.
3. **Spatial Parallelism vs. Time-Multiplexed Pipelining**: Balancing full spatial unrolling against multi-node striped BRAM state machines so every hardware multiplier achieves near-100% cycle utilization across tens of thousands of simulation grid cells.
4. **ARM HPS ↔ FPGA Bus Architecture**: Partitioning real systems cleanly across the hardware-software boundary—running Linux, user interfaces, networking, and supervisory C code on the hard ARM Cortex-A9 cores while reading/writing custom memory-mapped FPGA accelerators over Lightweight and High-Performance AXI bridges.

## Hall-of-Fame Student Hardware Projects

ECE 5760's public archive of over a decade of student final projects (complete with full schematics, mathematical derivations, and Verilog/C source code) is one of the richest goldmines on the engineering internet:

- **20+ Core Custom Fixed-Point Mandelbrot Fractal Supercomputer**: Dynamic work-stealing hardware iterator arrays rendering deep-zoom fractals orders of magnitude faster than embedded CPUs;
- **Real-Time 2D Nonlinear Drumhead Acoustic PDE Synthesizer**: Solving thousands of coupled 2D wave-equation mesh nodes at 48 kHz audio sample rates for physical-modeling sound synthesis;
- **Hardware Ray Tracers, Real-Time Boids Flocking Engines, and FPGA Vision/Kalman Tracking Controllers**.

## Boardless Reproduction & Fixed-Point Debugging Rules

!!! tip "Reproducing ECE 5760 Locally Without a DE1-SoC Board"
    If you own a **Terasic DE10-Nano** (the exact same Intel Cyclone V SoC board used by the open-source MiSTer FPGA project), almost every ECE 5760 lab ports directly with minor pin adjustments.
    
    Even with **zero hardware**, the heart of ECE 5760—parallel fixed-point PDE/ODE solvers, DDS audio engines, and Mandelbrot renderers—is pure vendor-agnostic Verilog! Wrap your accelerator RTL in a `Verilator` C++ harness that pipes audio samples to a `.wav` file or renders the VGA pixel stream live into an `SDL2` window on your laptop.

- **The Golden Rule of Fixed-Point Hardware**: Never debug numerical instability directly in Verilog waveforms. **Write a bit-exact fixed-point Python reference script first** (using integer bit-shifts and explicit bitmask truncation matching your exact Verilog bit widths). Only translate the equation into RTL once you have verified in Python that your fractional precision prevents integration blow-up!

## Public Resources & Verified Links

- **Cornell ECE 5760 Main Archive (fixed-point tutorials, SoC AXI bus guides & 100+ open-source student projects)**: <https://people.ece.cornell.edu/land/courses/ece5760/>
- **Hunter Adams Modern Course Materials & Lab Guides**: <https://vanhunteradams.com/>
- **Bruce Land Official Cornell Lecture & Project Demo Channel**: <https://www.youtube.com/@BruceLandCornell>
