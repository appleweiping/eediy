# Bruno Levy `learn-fpga`: From Blinker to FemtoRV RISC-V SoC on Open-Toolchain FPGAs

> - **Author & Institution**: Bruno Levy (Research Director, Inria)
> - **Prerequisites**: Introductory digital logic, basic Verilog syntax, and C programming fundamentals (pairs ideally right after HDLBits)
> - **Lab & Simulation Stack**: 100% open-source FPGA flow (`Yosys` + `nextpnr` + `Project IceStorm` / `Project Trellis` / `Project Apicula` + `openFPGALoader` + `Verilator` + `riscv64-unknown-elf-gcc`)
> - **Supported Budget Hardware**: Lattice `iCEstick` (`iCE40HX1K`), Radiona `ULX3S` (`ECP5`), Sipeed `Tang Nano 9K / 20K` (Gowin), or Digilent `Arty A7` (USD 15–150 boards, or USD 0 in `Verilator` simulation)
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 40–65 hours (25+ progressive episodes from a blinking LED to rendering live C 3D raytracing on your own 400-line Verilog RISC-V CPU)

## Why This Open Tutorial Is Pure Hardware Engineering Joy

Countless aspiring FPGA learners buy an entry-level development board only to stall before blinking a single LED: downloading a 65 GB proprietary vendor IDE, clicking through opaque IP wizard dialogs, and waiting four minutes per synthesis run drains all momentum out of hardware experimentation.

Authored by Inria computer graphics researcher Bruno Levy, **`learn-fpga` (home of the `FemtoRV` RISC-V processor family)** strips away every ounce of bloat. It delivers one of the cleanest, most rewarding hands-on CPU-building experiences in open hardware through two uncompromising design choices:

1. **Five-Second End-to-End Open-Source FPGA Compilation**: Using the command-line **`OSS CAD Suite`** (`Yosys` synthesis + `nextpnr` timing-driven place-and-route + `openFPGALoader`), compiling your Verilog SoC all the way to a running FPGA bitstream takes **3 to 8 seconds**—giving hardware design the instant edit-compile-run feedback loop of C programming.
2. **Extreme Minimalist Silicon Craft**: Using **zero proprietary black-box IP blocks**, the 25-episode *From Blinker to RISC-V* tutorial guides you step-by-step from a 10-line clock divider to a crystal-clear, **~400-line synthesizable Verilog 32-bit RISC-V SoC** that fits comfortably inside a tiny **1,280-LUT `iCE40HX1K`** FPGA, drives an SPI OLED or VGA/HDMI framebuffer, and executes real GCC-compiled **C 3D sphere raytracing (`tinyraytracer`)** right before your eyes!

## Two-Stage Architectural Progression

### Stage 1: *From Blinker to RISC-V* (25 Incremental Episodes)

Instead of dropping a monolithic processor schematic on your desk, every episode adds 20–30 lines of readable Verilog that immediately runs both in `Verilator` and on real silicon:

1. **Clocks, PLLs & Serial UART Telemetry (Steps 1 – 6)**: Configure board oscillators, build synchronous clock-enable dividers, and wire a clean UART transmitter so your FPGA prints live diagnostic strings over USB-serial.
2. **Instruction ROM & Exploiting RISC-V Encoding Symmetry (Steps 7 – 13)**: Decode all 10 `RV32I` instruction classes and 5 immediate formats in roughly two dozen lines of combinational logic by exploiting how RISC-V pins the sign bit to `instr[31]` and keeps `rs1`, `rs2`, and `rd` in fixed bit positions.
3. **Register File, Shared 33-Bit Subtractor ALU & Multi-Cycle FSM (Steps 14 – 20)**: Construct a compact one-hot execution state machine (`FETCH -> DECODE -> EXECUTE -> WAIT_MEM`) that reuses a **single 33-bit adder/subtractor** to compute `SUB`, `SLT`, `SLTU`, and all six conditional branch comparisons (`BEQ`, `BNE`, `BLT`, `BGE`, `BLTU`, `BGEU`)—saving hundreds of precious LUTs.
4. **SPI Flash Execute-In-Place (`XIP`), Framebuffers & Bare-Metal C (Steps 21 – 25)**: Write a custom GNU linker script (`ld`) and 15-line startup assembly (`crt0.S`), stream instructions directly out of multi-megabyte on-board SPI NOR Flash when C binaries exceed tiny on-chip BRAM limits, attach an SSD1351 color OLED or VGA controller, and run interactive 3D graphics compiled with `-O3`!

### Stage 2: The `FemtoRV32` Processor Zoo (Microarchitectural PPA Scaling)

Once you complete the guided build, the `FemtoRV/` directory lets you study a progressive family of single-file Verilog RISC-V cores illustrating real area-versus-IPC tradeoffs:

- **`Quark` & `Tachyon`**: Ultra-compact `RV32I` state-machine cores engineered specifically to fit inside 1K-LUT FPGAs alongside SoC peripherals;
- **`Electron`, `Intermissum` & `Gracilis`**: Progressively adding hardware multiply/divide (`RV32IM`), machine-mode timer/external interrupt traps, and an on-the-fly **16-bit Compressed Instruction (`RV32IMC`) pre-decoder**—demonstrating how ~150 LUTs of decompression logic shrinks binary size by 25%–30% and directly accelerates SPI Flash instruction fetch;
- **`PetitPipe`**: Adding pipelined execution and a **single-precision IEEE 754 hardware Floating-Point Unit (`RV32IMAF`)** capable of driving smooth 3D mesh and raytraced scenes on `ECP5` (`ULX3S`) or `Artix-7` boards.

## Minimalist `RV32I` Decode Idiom & 4-Command Open FPGA Build Flow

Bruno Levy's Verilog reads like clean mathematical prose. Notice how this `FemtoRV`-style decode and unified comparison slice extracts maximum hardware economy out of `RV32I` bit symmetry:

```verilog
// FemtoRV minimalist RTL idiom: symmetry-driven RV32I decode & single-subtractor branch ALU
wire isALUreg = (instr[6:0] == 7'b0110011); // rd <- rs1 OP rs2
wire isALUimm = (instr[6:0] == 7'b0010011); // rd <- rs1 OP Iimm
wire isBranch = (instr[6:0] == 7'b1100011); // if (rs1 OP rs2) PC <- PC + Bimm
wire isLoad   = (instr[6:0] == 7'b0000011); // rd <- mem[rs1 + Iimm]
wire isStore  = (instr[6:0] == 7'b0100011); // mem[rs1 + Simm] <- rs2

// Every immediate format shares instr[31] as its sign bit — minimizing mux fan-out!
wire [31:0] Iimm = {{21{instr[31]}}, instr[30:20]};
wire [31:0] Simm = {{21{instr[31]}}, instr[30:25], instr[11:7]};
wire [31:0] Bimm = {{20{instr[31]}}, instr[7], instr[30:25], instr[11:8], 1'b0};
wire [31:0] Uimm = {instr[31], instr[30:12], {12{1'b0}}};

// One 33-bit subtractor simultaneously serves SUB, SLT, SLTU, and all 6 branch predicates!
wire [31:0] aluIn1   = rs1;
wire [31:0] aluIn2   = (isALUreg | isBranch) ? rs2 : Iimm;
wire [32:0] aluMinus = {1'b1, ~aluIn2} + {1'b0, aluIn1} + 33'b1;
wire        LT       = (aluIn1[31] ^ aluIn2[31]) ? aluIn1[31] : aluMinus[32]; // Signed <
wire        LTU      = aluMinus[32];                                          // Unsigned < (borrow)
wire        EQ       = (aluMinus[31:0] == 32'b0);                             // Equality
```

With the pre-built cross-platform `OSS CAD Suite`, going from raw Verilog to running silicon takes four transparent shell commands (shown here for Lattice `iCE40`; `ECP5` and Gowin `Tang Nano` follow the exact same `yosys` + `nextpnr` pattern):

```bash
# 1. Yosys synthesis: map RTL onto native FPGA LUT4s, carry chains, and hard Block RAMs
yosys -p "synth_ice40 -top SOC -json soc.json" soc.v femtorv32_quark.v

# 2. nextpnr timing-driven place-and-route (reports exact post-route Fmax in MHz)
nextpnr-ice40 --hx1k --package tq144 --json soc.json --pcf icestick.pcf --asc soc.asc

# 3. Pack binary bitstream and flash over USB in under 5 seconds total!
icepack soc.asc soc.bin
openFPGALoader -b icestick soc.bin
```

## Real-Hardware Survival Tips on Resource-Constrained Open FPGAs

!!! warning "One Misplaced Reset Loop Will Prevent `Yosys` from Inferring Block RAM!"
    On a compact 1K–9K LUT FPGA, your 32×32 register file and on-chip data SRAM **must** map onto dedicated hard Block RAM primitives (`SB_RAM40_4K`, `DP16KD`, or Gowin `BSRAM`).

    **Fatal Mistake**: Hardware Block RAMs **cannot clear all memory words simultaneously on a single reset cycle**. If you write `if (rst) for (i = 0; i < 1024; i = i + 1) ram[i] <= 0;` inside your memory `always @(posedge clk)` block, `Yosys` cannot legally map that array to BRAM and is forced to synthesize **32,768 individual flip-flops plus massive address muxes**—instantly overflowing the FPGA by 2,500%! Omit array-wide resets on RAM blocks and initialize firmware contents cleanly via `initial $readmemh("firmware.hex", ram);`.

!!! tip "Best Low-Cost Open-Toolchain Board Picks Today (USD 15 – USD 140)"
    Because original `Lattice iCEstick` boards have risen in price despite having only 1,280 LUTs, self-learners get vastly better headroom from two well-supported alternatives included right inside the `learn-fpga` repo:

    - **Budget Sweet Spot (`USD 15 – USD 25`)**: **Sipeed `Tang Nano 9K` or `Tang Nano 20K`** (Gowin FPGA with built-in USB-JTAG programmer, 8,640–20,736 LUTs, PSRAM/SDRAM, and an onboard HDMI connector);
    - **Enthusiast Open-Source Powerhouse (`USD 120 – USD 150`)**: **Radiona `ULX3S`** (Lattice `ECP5` supported by `Yosys` + `nextpnr-ecp5`, featuring SDRAM, HDMI/GPDI, microSD, and ESP32 Wi-Fi, capable of running pipelined `RV32IMAF` cores and Linux-capable SoCs).

## Public Resources & Open Toolchain Links

- **Bruno Levy `learn-fpga` Main Repository (*From Blinker to RISC-V* tutorial, `FemtoRV` cores & bare-metal C graphics demos)**: <https://github.com/BrunoLevy/learn-fpga>
- **YosysHQ `OSS CAD Suite` Pre-Compiled Nightly Releases (all-in-one `Yosys`, `nextpnr`, `Verilator`, `openFPGALoader` & `GTKWave`)**: <https://github.com/YosysHQ/oss-cad-suite-build>
- **openFPGALoader Universal Open-Source FPGA Programmer**: <https://github.com/trabucayre/openFPGALoader>
