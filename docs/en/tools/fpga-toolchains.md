# FPGA Board Selection, Non-Project Tcl Vivado Flow, Open `Yosys/nextpnr` & `PYNQ` Co-Design

Once your SystemVerilog passes randomized simulation in [Verilator and Cocotb](digital-verilator-cocotb.md), synthesizing your pipelined RISC-V core, audio DSP filter, HDMI display controller, or FOC motor PWM engine onto a physical **FPGA (Field-Programmable Gate Array)**—watching real hardware respond in deterministic nanoseconds on an oscilloscope—is one of the most rewarding milestones in computer engineering.

Yet beginners routinely stumble into two expensive traps: **buying an overpriced, poorly documented development board that gathers dust, or trapping their RTL inside bloated, GUI-only `.xpr` vendor project directories** whose auto-generated XML files corrupt across Git merges and minor IDE updates. This guide establishes a clean, reproducible workflow covering **rational board selection by track, headless Git-friendly Vivado Tcl scripting, 3-second open-source FPGA compilation (`Yosys + nextpnr`), and `PYNQ` ARM+FPGA DMA hardware-software co-design**.

---

## 1. Pragmatic FPGA Development Board Selection by Learning Track

Ignore marketing brochures bragging about raw "equivalent system gates." What actually dictates your learning velocity is **compile-time turnaround, onboard Block RAM capacity, peripheral pin headers, and alignment with major open university labs**. Pick one board matching your primary goal:

| Learning Track & Anchor Courses | Recommended Boards (Typical Price) | Fabric Resources & Key Strengths | Toolchain Experience |
| --- | --- | --- | --- |
| **1. Pure Open-Source Sub-5-Second Flow**<br>([learn-fpga / FemtoRV](../courses/vlsi-fpga/brunolevy-learn-fpga.md), digital logic, compact RISC-V cores) | **`iCEBreaker` (`Lattice iCE40UP5K`)**<br>**`ULX3S` (`Lattice ECP5`)**<br>**`Sipeed Tang Nano 9K / 20K`** (USD 15–90) | Pocket-sized and affordable; `iCE40UP5K` packs 128 KB SPRAM ideal for 32-bit RISC-V softcores; `ECP5-85F` scales up to Linux-capable multi-core SoCs | **100% open-source, zero license accounts!** `Yosys` + `nextpnr` compiles bitstreams in **2–5 seconds** inside a 500 MB download |
| **2. Mainstream University Pure-FPGA Flow**<br>([ETHZ DDCA](../courses/digital-arch/ethz-ddca.md), [MIT 6.111 / 6.205](../courses/vlsi-fpga/mit-6111.md)) | **`Digilent Basys 3` / `Arty A7-35T/100T`** (AMD Artix-7) or **`Terasic DE10-Lite`** (Intel MAX 10) | Standard hardware targets across flagship university labs; mature DSP48 slices, MMCM PLLs, and Integrated Logic Analyzer (ILA) on-chip debuggers | Free AMD Vivado ML Standard or Intel Quartus Prime Lite (drive strictly via headless batch Tcl scripts!) |
| **3. Heterogeneous ARM + FPGA SoC Co-Design**<br>([Cornell ECE 5760](../courses/vlsi-fpga/cornell-ece5760.md), [Gemmini / AI Accelerators](../courses/hw-sw-codesign/ai-accelerator-gemmini-mlc.md)) | **`TUL PYNQ-Z2` / `Zynq-7020` boards** (USD 90–150) or **`AMD Kria KV260`** | Monolithic SoC pairing a **dual-core ARM Cortex-A9 hard processor (running Ubuntu Linux + Python) tightly coupled to an Artix-7 FPGA fabric** over high-bandwidth AXI ports into shared DDR3 | Drive registers and zero-copy DMA streams straight from Python/C++ on Linux without writing bare-metal SD-card or TCP/IP controllers in Verilog! |

---

## 2. Escaping `.xpr` GUI Lock-In: Vivado Non-Project Batch Tcl Flow

When targeting AMD/Xilinx Artix-7 or Zynq devices, **abandon point-and-click `.xpr` GUI projects in favor of Vivado's industrial `Non-Project Batch Tcl Mode`**.

In Non-Project Mode, Vivado operates purely in memory without polluting your repository with `.runs/`, `.cache/`, or brittle absolute-path XML files. Your Git repository tracks only `rtl/*.sv`, `constraints/board.xdc`, and a 30-line **`build.tcl`**.

### 1. Physical Pin & Clock Constraint File (`constraints/arty_a7.xdc`)

```tcl
# 100 MHz onboard crystal oscillator (10.00 ns period)
set_property -dict { PACKAGE_PIN E3 IOSTANDARD LVCMOS33 } [get_ports { clk_100m }]
create_clock -add -name sys_clk_pin -period 10.00 -waveform {0 5} [get_ports { clk_100m }]

# Reset button and status LEDs
set_property -dict { PACKAGE_PIN C2 IOSTANDARD LVCMOS33 } [get_ports { rst_n }]
set_property -dict { PACKAGE_PIN H5 IOSTANDARD LVCMOS33 } [get_ports { led[0] }]
set_property -dict { PACKAGE_PIN J5 IOSTANDARD LVCMOS33 } [get_ports { led[1] }]
```

### 2. Reproducible Synthesis, Place-and-Route & Bitstream Script (`build.tcl`)

Save this script as `build.tcl` and execute `vivado -mode batch -nojournal -nolog -source build.tcl` from your terminal or `Makefile`:

```tcl
# Vivado Non-Project In-Memory Build Script (targeting Artix-7 xc7a35ticsg324-1L)
set part_num "xc7a35ticsg324-1L"
set top_mod  "fpga_top"
file mkdir build_out

# 1. Load synthesizable SystemVerilog sources and physical/timing constraints
read_verilog -sv [glob ./rtl/*.sv]
read_xdc ./constraints/arty_a7.xdc

# 2. Synthesize RTL and emit preliminary LUT/FF/BRAM utilization
synth_design -top $top_mod -part $part_num -flatten_hierarchy rebuilt
report_utilization -file build_out/post_synth_util.rpt

# 3. Logic optimization, placement, physical timing repair, and detailed routing
opt_design
place_design
phys_opt_design
route_design

# 4. Generate final resource utilization and Static Timing Analysis signoff reports
report_utilization    -file build_out/post_route_util.rpt
report_timing_summary -file build_out/post_route_timing.rpt -max_paths 10

# 5. Save design checkpoint (open anytime in GUI via `vivado build_out/routed.dcp`) and emit bitstream
write_checkpoint -force build_out/routed.dcp
write_bitstream  -force build_out/${top_mod}.bit
puts "=== FPGA Bitstream Build Complete! Inspect build_out/post_route_timing.rpt ==="
```

!!! warning "Never Flash a Bitstream Without Checking Post-Route `WNS >= 0`"
    When an FPGA project exhibits intermittent bit flips on hardware despite passing simulation, 90% of the time the designer either forgot `create_clock` in `.xdc` or flashed a bitstream whose `post_route_timing.rpt` reported negative setup slack (`WNS = -2.3 ns`). Add an automated fail-fast gate right before `write_bitstream` in `build.tcl`:
    `if {[get_property SLACK [get_timing_paths -max_paths 1 -nworst 1 -setup]] < 0} { error "ERROR: Timing Closure Failed (WNS < 0)!" }` so broken timing fails loudly in CI.

---

## 3. Three-Second Bitstreams with the Open-Source `oss-cad-suite` Flow

On an `iCE40UP5K` (iCEBreaker), `Lattice ECP5` (ULX3S), or supported Gowin `Tang Nano` board, unpacking **[OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build)** reduces the entire compile-and-flash cycle to four fast CLI commands completing in **3 to 5 seconds**:

```bash
# 1. Synthesize SystemVerilog into Lattice iCE40 primitives (LUT4 + SB_CARRY + SB_RAM40_4K)
yosys -p "read_verilog -sv rtl/top.sv; synth_ice40 -top top -json build/top.json"

# 2. Timing-driven open-source place-and-route + STA check targeting 24 MHz
nextpnr-ice40 --up5k --package sg48 --freq 24 \
    --json build/top.json --pcf constraints/icebreaker.pcf --asc build/top.asc

# 3. Pack binary bitstream
icepack build/top.asc build/top.bin

# 4. Flash over USB using universal openFPGALoader (supports iCE40, ECP5, Gowin, and Artix-7 without vendor drivers!)
openFPGALoader -b ice40_generic build/top.bin
```

---

## 4. Hardware-Software Co-Design on `PYNQ` (ARM + FPGA AXI DMA Architecture)

Real-world DSP, SDR demodulation, computer vision, and neural-network inference projects (such as [MIT 6.5940 TinyML](../courses/hw-sw-codesign/mit-65940-tinyml.md)) need both software flexibility (file I/O, networking, dynamic UI) and massive deterministic hardware parallelism.

On a **`PYNQ-Z2` (`Zynq-7020`)** heterogeneous SoC, cleanly partition control from bulk data movement:

1. **Control Plane (`AXI4-Lite` Memory-Mapped Registers)**: Expose scalar configuration registers (filter tap coefficients, matrix dimensions, `START`/`DONE` status flags) on an `S_AXI_LITE` slave port wired to the ARM processor's `M_AXI_GP0` master bus. From Linux Python or C, `mmio.write(0x00, 1)` configures FPGA registers in nanoseconds.
2. **High-Throughput Data Plane (`AXI4-Stream` + `AXI DMA` into Shared DDR)**: Never push bulk image pixels or IQ radio samples word-by-word over `mmio` loops from Python—CPU bus latency will bottleneck throughput to a trickle! Instead, allocate a physically contiguous buffer in shared DDR (`allocate(shape=(16384,), dtype=np.int16)`) and let an **AXI DMA engine burst-stream data directly across the Zynq `HP0` high-performance memory port** into your streaming `tvalid/tready/tdata/tlast` RTL pipeline at hundreds of megabytes per second:

```python
# Driving a custom FPGA streaming accelerator via zero-copy AXI DMA on PYNQ-Z2 Linux
import numpy as np
from pynq import Overlay, allocate

ol = Overlay("fir_accel.bit")
dma = ol.axi_dma_0

in_buf  = allocate(shape=(16384,), dtype=np.int16)
out_buf = allocate(shape=(16384,), dtype=np.int16)
in_buf[:] = np.random.randint(-1000, 1000, size=16384, dtype=np.int16)

# Trigger full-rate hardware burst DMA transfer (cache flush/invalidate handled automatically)
dma.sendchannel.transfer(in_buf)
dma.recvchannel.transfer(out_buf)
dma.sendchannel.wait()
dma.recvchannel.wait()
```

---

## Official Documentation & Primary References

- **YosysHQ OSS CAD Suite (`Yosys` + `nextpnr` + `openFPGALoader`)**: [github.com/YosysHQ/oss-cad-suite-build](https://github.com/YosysHQ/oss-cad-suite-build)
- **nextpnr Vendor-Neutral Timing-Driven FPGA Place-and-Route**: [github.com/YosysHQ/nextpnr](https://github.com/YosysHQ/nextpnr)
- **openFPGALoader Universal FPGA Programmer**: [trabucayre.github.io/openFPGALoader](https://trabucayre.github.io/openFPGALoader/)
- **AMD Vivado Design Flows Overview & Tcl Scripting (UG892 / UG835)**: [docs.amd.com](https://docs.amd.com/)
- **PYNQ (Python Productivity for Zynq) Documentation**: [pynq.readthedocs.io](https://pynq.readthedocs.io/)
- **Project F — Practical FPGA Graphics & Build Automation Guides**: [projectf.io](https://projectf.io/)
