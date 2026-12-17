# OSCPU YSYX & NJU NVBoard: Full-Stack RISC-V SoC & Differential Verification

> - **Institutions & Leads**: Institute of Computing Technology (Chinese Academy of Sciences) & Nanjing University / Yungang Bao & Zihao Yu
> - **Prerequisites**: Strong C systems programming (pointers, structs, ELF binaries), Linux CLI fluency, and foundational Verilog or Chisel RTL skills (complete HDLBits and ETHZ DDCA or UCB CS 61C first)
> - **Lab & Simulation Stack**: C/C++, SystemVerilog or Chisel, `Verilator`, `NVBoard` (SDL2 virtual FPGA board), `DPI-C` `DiffTest` (against `NEMU` or `riscv-isa-sim` Spike), `ysyxSoC` (full AXI4 peripheral SoC)
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 200–350 hours (ISA golden simulator & bare-metal HAL → pipelined RISC-V RTL core → DPI-C `DiffTest` → AXI4 crossbar, I/D-Cache, and booting RTOS/Linux on `ysyxSoC`)

## Why Global Learners Should Study This Open GitHub Architecture

In almost every university computer architecture lab, teaching assistants hand you a pre-built, bug-free harness: idealized single-cycle instruction/data memories, pre-written testbenches, and skeleton CPU files where you merely fill in forwarding multiplexers. Strip away that scaffolding and ask an engineer to boot an operating system or render an interactive 640×480 graphical game on a blank-sheet RISC-V core talking over burst AXI4 to SPI Flash (Execute-In-Place) and external SDRAM, and 99% of learners hit a wall when their CPU silently jumps to `0x00000000` on clock cycle 65,000,000.

The open-source **OSCPU YSYX** initiative (known in China as *一生一芯*, "One Student One Chip")—architected by Yungang Bao's team at ICT CAS (creators of the open-source out-of-order XiangShan processor) and Zihao Yu at Nanjing University—is the most rigorous full-stack RISC-V SoC engineering curriculum on GitHub. While its lecture videos and prose handouts are written in Chinese, **its entire GitHub codebase (`OSCPU/ysyx-workbench`, `OSCPU/ysyxSoC`, and `NJU-ProjectN/nvboard`) is clean, modular C++, Verilog, and Makefile infrastructure that non-Chinese speakers can adopt directly**—and combine seamlessly with English-language resources as detailed below.

## Technical Architecture of the Open `OSCPU` & `NVBoard` Repositories

### 1. `NJU-ProjectN/nvboard`: Megahertz-Speed Virtual FPGA Peripherals Over `Verilator`

Waiting five minutes for vendor FPGA place-and-route just to test a VGA timing controller or PS/2 keyboard state machine kills iteration velocity. **`NVBoard` (NJU Virtual Board)** is a lightweight, standalone C++ / `SDL2` library that binds virtual toggle switches, LEDs, 7-segment displays, a UART terminal, a PS/2 keyboard, and a **live 640×480 VGA monitor** directly to the top-level pins of any `Verilator`-compiled RTL module. Running natively on Linux or WSL2 at megahertz simulation speeds, it gives you instant interactive GUI peripherals with zero FPGA board cost (`USD 0`) and on-demand `.fst` waveform dumping.

### 2. The Crown Verification Technique: `DPI-C` + `DiffTest` Co-Simulation

How do production microprocessor teams find a subtle load-use-under-cache-miss bug buried 80 million cycles into a Linux boot? Never by scrolling blindly through a 50 GB VCD waveform. YSYX requires every learner to build a **Differential Testing (`DiffTest`) harness** before scaling up microarchitecture:

1. Inside your SystemVerilog RTL core (`NPC`), a minimal **`DPI-C`** hook notifies the C++ `Verilator` wrapper whenever an instruction commits (retires) at the writeback stage, exposing the architectural state (`PC`, all 16/32 GPRs, and privileged CSRs `mstatus`, `mtvec`, `mepc`, `mcause`);
2. The C++ wrapper dynamically loads (`dlopen`) a golden C/C++ RISC-V ISA simulator compiled as a shared library (`.so`)—either Nanjing University's **`NEMU`** or the standard English RISC-V International golden reference **`Spike` (`libriscv.so`)**;
3. Every time the RTL commits one instruction, the C++ harness steps the golden reference by exactly one instruction and compares every architectural register bit-for-bit. **The exact microsecond a hardware bug corrupts a register or branch target, `DiffTest` halts at the offending PC**, dumps an instruction ring buffer (`iringbuf`) plus an ELF function-call backtrace (`ftrace`), and flushes a tight 500-cycle `.fst` waveform window!

Here is the complete, self-contained SystemVerilog `DPI-C` + C++ `DiffTest` pattern that any English-speaking RTL builder can drop straight into a `Verilator` RISC-V project:

```systemverilog
// 1. Inside your RISC-V RTL Writeback stage (npc_wb.sv): expose architectural commit via DPI-C
import "DPI-C" function void dpi_notify_commit(
    input int unsigned committed_pc,
    input int unsigned next_pc,
    input bit          is_mmio
);

always_ff @(posedge clk) begin
    if (!rst && wb_valid && !wb_stall) begin
        dpi_notify_commit(wb_pc, wb_next_pc, wb_is_mmio_device);
    end
end
```

```cpp
// 2. Inside your Verilator C++ harness (difftest.cpp): lockstep comparison against Spike / NEMU .so
void difftest_check_on_commit(const RiscvArchState &dut, uint32_t committed_pc, bool is_mmio) {
    // Reading non-deterministic MMIO peripherals (e.g., CLINT mtime timer or UART status)
    // cannot match an isolated ISA simulator: copy DUT state -> REF to stay synchronized.
    if (is_mmio) {
        ref_difftest_regcpy(&dut, DIFFTEST_TO_REF);
        return;
    }

    RiscvArchState ref{};
    ref_difftest_exec(1);                        // Step golden ISA reference (Spike/NEMU) by 1 inst
    ref_difftest_regcpy(&ref, DIFFTEST_TO_DUT);  // Read back golden GPRs, PC, and CSRs

    if (ref.pc != dut.next_pc || memcmp(ref.gpr, dut.gpr, sizeof(dut.gpr)) != 0) {
        print_instruction_ring_buffer();         // Show last 16 retired instructions + ELF symbols
        fprintf(stderr, "[DiffTest MISMATCH] PC=0x%08x | REF next_pc=0x%08x != DUT 0x%08x\n",
                committed_pc, ref.pc, dut.next_pc);
        flush_fst_waveform_and_abort();          // Pinpoint failure on the exact cycle!
    }
}
```

### 3. `OSCPU/ysyxSoC`: Graduating from Magic RAM to Realistic Silicon Buses

Once your pipelined core passes bare-metal benchmarks (`AbstractMachine` / `riscv-tests`), `OSCPU/ysyxSoC` strips away idealized 1-cycle memories and drops your processor into a realistic tapeout-style System-on-Chip routed over **AMBA AXI4 & APB crossbars**:

- **Real Peripheral Datasheets**: You interface directly with behavioral silicon models of an **SPI NOR Flash** (requiring multi-ten-cycle serial Execute-In-Place `XIP` fetches), a **16550-compatible UART**, **PSRAM / SDRAM** memory chips (with row activation/precharge latency), GPIO, PS/2, and a VGA framebuffer;
- **Microarchitectural Necessity**: Because fetching a single 32-bit instruction serially over SPI XIP takes dozens of clock cycles, you *viscerally feel* why your core runs at `IPC = 0.02`—and watch performance leap by 10×–20× the moment you engineer a burst-capable **AXI4 I-Cache** (supporting `fence.i` coherence flushes) and **write-back D-Cache**!

## Actionable Parallel Workflow for English-Speaking Self-Learners

!!! tip "How Non-Chinese Speakers Can Run This Exact Full-Stack Flow 100% in English"
    You do **not** need to read Chinese prose handouts to reap the full engineering power of the OSCPU/NVBoard stack. Combine these three open-source repositories into a seamless English-first RISC-V SoC curriculum:

    1. **Step 1 — Core RTL Microarchitecture (English Tutorial)**: Follow **[Bruno Levy's `learn-fpga` (*From Blinker to RISC-V*)](brunolevy-learn-fpga.md)** and **Cornell ECE 4750** to build your own clean `RV32IM` / `RV32IMAC` core with `M`-mode trap CSRs (`mtvec`, `mepc`, `mcause`, `mstatus`) in Verilog or SystemVerilog.
    2. **Step 2 — Virtual FPGA GUI & Lockstep `DiffTest` Harness**: Clone **`NJU-ProjectN/nvboard`** (its `README`, C++ API `nvboard_bind_pin(...)`, and `example/` Verilator Makefile are self-explanatory C++) to attach live SDL2 VGA/UART/keyboard peripherals. Compile **`riscv-isa-sim` (`Spike`)** as a shared library and wire the 25-line `DPI-C` `DiffTest` check above against `riscv-tests`.
    3. **Step 3 — Full AXI4 SoC & Linux Bring-Up (English Ecosystem)**: Inspect **`OSCPU/ysyxSoC/perip/`** (pure standard Verilog peripheral wrappers for AXI4 crossbars, SPI XIP, SDRAM, and UART16550), or transition directly into **[UC Berkeley `Chipyard`](ucb-chisel-chipyard.md)** to attach your Verilog core as a TileLink/AXI4 blackbox and boot bare-metal C benchmarks, `xv6-riscv`, or Buildroot Linux!

## Critical Engineering Pitfall: Infrastructure Before Microarchitecture

!!! warning "Never Scale Pipeline Complexity Before Your Tracing Infrastructure Works"
    The universal lesson from thousands of YSYX participants is simple: **every hour invested in debug infrastructure saves twenty hours of blind waveform misery**. Before adding burst AXI4 arbitration, branch prediction, or write-back caches, verify that your `Verilator` C++ harness implements four lightweight tracers:

    - **`iringbuf`**: A 32-entry circular buffer printing the disassembled mnemonics of the last 32 retired instructions upon any crash;
    - **`mtrace` & `dtrace`**: Optional logging of every load/store address, byte mask, and MMIO peripheral register read/write;
    - **`ftrace`**: Parsing the ELF `.symtab` / `.strtab` tables in C++ so every `jal` / `jalr` prints an indented function call/return trace—turning mysterious bare-metal stack corruption into a 2-minute fix.

## Public Resources & Open GitHub Repositories

- **NJU `NVBoard` Virtual FPGA Board over Verilator + SDL2 (clean C++/Verilog examples included)**: <https://github.com/NJU-ProjectN/nvboard>
- **`OSCPU/ysyxSoC` Full AXI4/APB Peripheral SoC Integration Environment (pure Verilog RTL)**: <https://github.com/OSCPU/ysyxSoC>
- **`OSCPU/ysyx-workbench` Unified Simulator & RTL Starter Repository**: <https://github.com/OSCPU/ysyx-workbench>
- **Official YSYX Documentation Portal (Chinese documentation, easily readable with browser translation)**: <https://ysyx.oscpu.org/>
- **English Parallel Golden Reference & ISA Test Suites**: RISC-V `Spike` Golden Simulator (<https://github.com/riscv-software-src/riscv-isa-sim>) · Official `riscv-tests` (<https://github.com/riscv-software-src/riscv-tests>)
