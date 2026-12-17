# Cornell ECE 5760: Advanced Microcontroller & FPGA System-on-Chip Design

> - **Institution & Instructors**: Cornell University / Bruce Land & V. Hunter Adams
> - **Prerequisites**: Strong synthesizable Verilog/SystemVerilog RTL skills, embedded Linux C programming, and differential equations / DSP fundamentals
> - **Lab & Simulation Stack**: Verilog / SystemVerilog, ModelSim / `Verilator` + `SDL2`, Intel Quartus Prime, Terasic DE1-SoC / DE10-Nano (Intel Cyclone V dual-core ARM Cortex-A9 HPS + FPGA fabric)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 120–150 hours (hardware-software SoC acceleration labs + open-ended real-time physics/PDE/DSP hardware synthesis projects)

## Why This Course Unlocks Spatial Computing Intuition

If [MIT 6.111 / 6.205](mit-6111.md) teaches disciplined SystemVerilog interface and CDC engineering, **Cornell ECE 5760**—created by veteran Cornell hardware mentor **Bruce Land** and co-developed with **V. Hunter Adams**—reveals the full creative power of **massively parallel spatial computing and heterogeneous ARM + FPGA System-on-Chip (SoC) co-design**.

Instead of treating an FPGA as peripheral glue logic, ECE 5760 reframes scientific computing from silicon resources upward: **What becomes computable in real time when 87 dedicated hardware 27×27 DSP multipliers and hundreds of dual-port M10K SRAM blocks fire concurrently on every single 10 ns clock edge, tightly coupled over an AXI bus to a dual-core ARM Linux processor?** Nonlinear 2D partial differential equations (PDEs) that choke a desktop CPU thread execute deterministically at 48 kHz audio sample rates or 60 fps VGA/HDMI refresh.

## Four Hardware-Software Co-Design Pillars

1. **Custom Fixed-Point Arithmetic (`s2.15`, `s7.20`, `s1.25`)**: Instantiating dozens of IEEE 754 single-precision floating-point adders and multipliers consumes tens of thousands of LUTs and introduces multi-cycle normalization latency inside tight feedback loops. Bruce Land shows how to bound physical state variables analytically, tailor two's-complement fixed-point formats directly to native 18×18 or 27×27 FPGA hard DSP blocks, and achieve **1-cycle, zero-extra-LUT multiply-accumulates** without limit-cycle oscillation or overflow.
2. **Direct Digital Synthesis (DDS) & Hardware ODE/PDE Integrators**: Mapping phase-accumulator waveform tables, Euler and Runge-Kutta differential-equation integrators, 2D finite-difference time-domain (FDTD) acoustic wave meshes, and chaotic Lorenz/Rossler attractors directly into synchronous datapaths.
3. **Full Spatial Unrolling vs. Striped Time-Multiplexing**: When a $256 \times 256$ simulation mesh exceeds your on-chip DSP multiplier count, you partition dual-port M10K BRAMs into parallel **memory stripes** driven by tight pipelined FSMs so every hardware DSP multiplier sustains near-100% utilization on every clock tick.
4. **ARM HPS ↔ FPGA AXI Bus Partitioning**: Drawing razor-sharp hardware/software boundaries—running Linux, interactive GUIs, networking, and parameter setup in C on the hard ARM Cortex-A9 cores (`mmap`-ing `/dev/mem` registers) while offloading nanosecond inner loops and DMA pixel/audio generation into custom FPGA fabric accelerators over Lightweight and High-Performance AXI bridges.

## Concrete Silicon Idiom: 27-Bit `s7.20` Fixed-Point DSP Multiplier & Python Golden Model

Most fixed-point RTL bugs stem from misaligned binary points or unverified overflow wraparound. Below is ECE 5760's classic **27-bit signed `s7.20` hardware multiplier** (1 sign bit + 7 integer bits + 20 fractional bits; range $[-128, +128)$, resolution $2^{-20} \approx 9.5 \times 10^{-7}$, mapping onto a single Cyclone V 27×27 DSP slice) paired with the **bit-exact Python golden check** you must run before writing RTL:

```verilog
// Cornell ECE 5760 canonical 27-bit signed s7.20 multiplier (maps to 1 native 27x27 FPGA DSP block)
module signed_mult_s7_20 (
    input  wire signed [26:0] a,
    input  wire signed [26:0] b,
    output wire signed [26:0] out
);
    // Full signed product of two 27-bit s7.20 operands is 54 bits (2 sign + 14 int + 40 frac)
    wire signed [53:0] mult_full;
    assign mult_full = a * b;

    // Extract sign bit [53], low 7 integer bits, and top 20 fractional bits [46:20].
    // Caller guarantees via Python golden bounds checking that |a * b| < 128.0!
    assign out = {mult_full[53], mult_full[46:20]};
endmodule

// Bonus ECE 5760 trick: choose integration timestep dt = 2^(-9) so Euler integration
// x(n+1) = x(n) + dt * v(n) becomes x <= x + (v >>> 9) — consuming ZERO DSP multipliers!
```

```python
# Golden Rule of Fixed-Point RTL: prove numerical stability in bit-exact integer Python FIRST!
FRAC_BITS = 20

def float_to_s7_20(val: float) -> int:
    fixed = int(round(val * (1 << FRAC_BITS)))
    assert -(1 << 26) <= fixed < (1 << 26), f"s7.20 dynamic-range overflow: {val}"
    return fixed

def mult_s7_20_exact(a: int, b: int) -> int:
    prod = (a * b) >> FRAC_BITS  # Matches Verilog bit slice {mult_full[53], mult_full[46:20]}
    assert -(1 << 26) <= prod < (1 << 26), "s7.20 product overflow!"
    return prod
```

## Over a Decade of Open-Source Student Hardware Accelerators

ECE 5760's public project archive—preserving complete mathematical derivations, block diagrams, and downloadable Verilog/C source code across 100+ projects—is an extraordinary resource for hardware builders:

- **20+ Core Custom Fixed-Point Mandelbrot Fractal Engine**: Dynamic work-distributing hardware iterator arrays rendering deep-zoom fractals orders of magnitude faster than embedded ARM software;
- **Real-Time 2D Nonlinear Drumhead Acoustic PDE Synthesizer**: Updating thousands of coupled 2D wave-equation FDTD grid nodes at 48 kHz audio rates (choosing power-of-two Courant damping factors to replace multipliers with arithmetic shifts);
- **Hardware Ray Tracers, Parallel Boids Flocking Accelerators, and Real-Time FPGA Vision / Kalman Controllers**.

## Boardless Local Reproduction with `Verilator + SDL2`

!!! tip "Reproducing ECE 5760 Locally for USD 0 (or on a Terasic DE10-Nano)"
    If you own a **Terasic DE10-Nano** (around USD 130–220, the exact Intel Cyclone V SoC board used by the open-source MiSTer FPGA community), almost every ECE 5760 lab ports directly with minor top-level pin edits.

    Even with **zero physical hardware**, the core intellectual engine of ECE 5760—parallel fixed-point PDE/ODE solvers, DDS acoustic synthesizers, and multi-core Mandelbrot renderers—is 100% vendor-independent Verilog! Compile your accelerator RTL into C++ via `Verilator` and add a 50-line C++ harness that blits VGA output frames live into an `SDL2` desktop window or streams 48 kHz PCM samples directly into a `.wav` file.

## Public Resources & Verified Links

- **Cornell ECE 5760 Main Portal (fixed-point tutorials, ARM-FPGA AXI bus guides & 100+ open-source student final projects)**: <https://people.ece.cornell.edu/land/courses/ece5760/>
- **Hunter Adams Modern Course Lectures & Lab Documentation**: <https://vanhunteradams.com/>
- **Bruce Land Official Cornell Lecture Recordings & Live Project Demonstrations**: <https://www.youtube.com/@BruceLandCornell>
