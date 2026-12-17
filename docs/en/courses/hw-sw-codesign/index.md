# HW/SW Co-Design, Parallel Computing & AI Silicon Guide

Traditional university curricula draw an artificial wall between Electrical Engineering and Computer Science: RTL architects spend months optimizing out-of-order pipelines, set-associative SRAM caches, and systolic matrix arrays without ever tracing how a compiler lays out stack frames or how an OS kernel programs `satp` page tables and PCIe DMA descriptor rings. Conversely, ML engineers invoke PyTorch operators without realizing why a weight-pruned sparse neural network with 50% fewer FLOPs actually runs *slower* and burns more energy on real GPU or edge NPU silicon.

In the post-Dennard era of **Domain-Specific Architectures (DSAs) and heterogeneous SoCs**, hardware designed in isolation from its compiler and systems stack becomes stranded dark silicon. Whether you are taping out an application-class RISC-V processor (`Chipyard` / OSCPU) or architecting a sub-milliwatt edge AI accelerator, real engineering leverage lives directly across the **hardware/software boundary**: ISA & ABI contracts, virtual-memory MMUs, cache-coherence interconnects, SIMT/SIMD vector execution, and tensor-compiler code generation.

!!! note "Clean Scope Boundary with `csdiy.wiki`"
    EEDIY intentionally avoids duplicating pure software curricula. For web backends, distributed databases, pure software engineering, graphics application engines, or programming-language theory, refer directly to PKU's excellent open curriculum guide **[csdiy.wiki](https://csdiy.wiki/)**. Every course selected in this chapter operates directly against hardware registers, cache lines, privilege traps, or custom silicon accelerators.

---

## Chapter Course Comparison Matrix

| Course / Module | Hardware/Software Boundary Focus | Open Toolchain & Reference Repos | Difficulty & Workload | Best Suited For |
| --- | --- | --- | --- | --- |
| **[CMU 15-213: Intro to Computer Systems (CS:APP)](cmu-15213-csapp.md)** | How C lowers to two's-complement/IEEE-754 FPU hardware, x86-64/RISC-V ABI stack frames, set-associative cache tags/sets, ELF linking, and virtual memory | `Linux / WSL2`, `gcc`, `gdb`, `objdump`, `Valgrind` (Data, Bomb, Attack, Cache & Malloc Labs) | 🌟🌟🌟🌟<br>90–120 hours | Every CPU/SoC architect, embedded firmware engineer, and systems programmer |
| **[MIT 6.1810: Operating System Engineering (`xv6-riscv`)](mit-61810-xv6.md)** | The exact supervisor OS kernel running atop a RISC-V core: **Sv39 hardware page tables, `ecall`/`sret` trapframes, Copy-on-Write `fork`, interrupt-safe spinlocks & PCIe `e1000` NIC DMA rings** | `QEMU` (`riscv64-virt`), `riscv64-unknown-elf-gdb`, `xv6-riscv` (reference labs [`xv6-labs`](https://github.com/appleweiping/xv6-labs)) | 🌟🌟🌟🌟<br>95–125 hours | RISC-V CPU/SoC architects, OS kernel & BSP engineers, hardware verification leads |
| **[Stanford CS 149: Parallel Computing](stanford-cs149-parallel.md)** | Multicore & GPU microarchitecture bottlenecks: **superscalar ILP vs SIMD vector lanes (`ISPC`), MESI cache coherence, false sharing, GPU warp divergence & shared-memory bank conflicts** | `C++`, `ISPC`, `OpenMP`, `CUDA` (reference labs [`cs149-parallel`](https://github.com/appleweiping/cs149-parallel)) | 🌟🌟🌟🌟<br>85–110 hours | Multicore CPU/GPU architects, high-performance DSP/radar & parallel systems engineers |
| **[MIT 6.5940: TinyML & Efficient Deep Learning](mit-65940-tinyml.md)** | Beating the DRAM energy wall: **structured channel & N:M pruning, INT8/INT4/FP4/AWQ quantization, FlashAttention KV-cache bandwidth bounds & 256 KB MCU SRAM budgeting** | `PyTorch`, `CUDA`, `MCUNet / TinyEngine` (reference labs [`tinyml-efficient-dl`](https://github.com/appleweiping/tinyml-efficient-dl)) | 🌟🌟🌟🌟<br>75–95 hours | Edge AI chip architects, embedded ML firmware engineers, LLM inference hardware designers |
| **[Gemmini & MLC: Systolic AI Accelerators & Apache TVM](ai-accelerator-gemmini-mlc.md)** | Co-designing NPU silicon and compilers: **Weight/Output-Stationary systolic arrays, Roofline operational intensity, DMA ping-pong scratchpads & `Apache TVM` TensorIR `tensorize`** | `UCB Gemmini` (Chipyard RoCC), `Apache TVM` (`TensorIR`), `Python` (reference labs [`mlc-exercises`](https://github.com/appleweiping/mlc-exercises)) | 🌟🌟🌟🌟🌟<br>85–115 hours | NPU/AI silicon architects, ML compiler (`TVM` / `MLIR`) engineers, HW/SW co-design researchers |

---

## How These Five Courses Form One Cohesive Silicon-to-Compiler Stack

Studied together, these five courses reveal how physical silicon constraints ripple upward into systems software—and how workload behavior dictates microarchitectural hardware design:

1. **Seeing Hardware Contracts Through the Programmer's Lens**: In [CMU 15-213 (CS:APP)](cmu-15213-csapp.md)'s Cache Lab, watching a naive stride-$2^k$ matrix transpose thrash the exact same 4-way set-associative cache index—and cutting misses 4× via $8 \times 8$ register/SRAM tiling—gives you visceral intuition for SRAM banking, tag comparators, and hardware stride prefetchers.
2. **Validating Privileged CPU Architecture with an 8,000-Line UNIX Kernel**: Designing an integer datapath is easy; making silicon boot a preemptive multi-process OS is where real architecture begins. [MIT 6.1810 (`xv6-riscv`)](mit-61810-xv6.md) exposes every hardware hook an OS demands from your RTL: `M/S/U` privilege rings, Sv39 3-level hardware page-table walks, `sfence.vma` TLB flushes, precise page-fault `scause`/`stval` reporting for Copy-on-Write `fork`, and coherent memory-mapped DMA descriptor rings.
3. **Conquering the Memory Wall Across Multicore, GPUs, and Custom Systolic NPUs**: [Stanford CS 149](stanford-cs149-parallel.md) quantifies SIMD lane utilization, MESI coherence invalidation storms (false sharing), and 32-bank GPU shared-memory conflicts. [MIT 6.5940](mit-65940-tinyml.md) grounds neural-network compression in Mark Horowitz's silicon energy physics—where an off-chip DRAM fetch burns ~640 pJ versus ~0.2 pJ for an INT8 MAC—explaining why structured quantization and SRAM-tiled `FlashAttention` dominate modern AI hardware. Finally, [Gemmini & MLC](ai-accelerator-gemmini-mlc.md) closes the full HW/SW loop: pairing UC Berkeley's open RISC-V `Gemmini` systolic-array generator and double-buffered DMA scratchpads on the hardware side with Tianqi Chen's `Apache TVM` `TensorIR` loop tiling and hardware `tensorize` intrinsics on the compiler side.

---

## Recommended Study Progression

- **Universal Foundation**: Complete **`UCB CS 61C`** in *Digital Logic & Computer Architecture* first, then tackle **[CMU 15-213 (CS:APP)](cmu-15213-csapp.md)** (especially Data, Bomb, Cache, and Malloc Labs) on a Linux or WSL2 terminal.
- **CPU / SoC Architecture & Systems Track**: Progress from CS:APP directly into **[MIT 6.1810 (`xv6-riscv`)](mit-61810-xv6.md)**. From there, you are fully equipped either to boot `xv6` on your own custom RISC-V RTL SoC or to dive into production Linux device drivers in Chapter 10's **`Bootlin Embedded Linux`** module.
- **AI Silicon, GPU & Accelerator Track**: Move from CS:APP into **[Stanford CS 149](stanford-cs149-parallel.md)** to master SIMD/SIMT hardware execution and memory bandwidth ceilings, followed sequentially by **[MIT 6.5940 (TinyML)](mit-65940-tinyml.md)** and **[Gemmini & MLC Systolic Accelerators & TVM](ai-accelerator-gemmini-mlc.md)**.
