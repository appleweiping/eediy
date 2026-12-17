# Custom AI Accelerators & ML Compilation: Systolic Arrays, Roofline & Apache TVM (`Gemmini` & `MLC`)

> - **Open Silicon & Curriculum Stack**: UC Berkeley BAR **`Gemmini` Open RISC-V Systolic-Array Generator** + CMU Prof. Tianqi Chen's **`MLC` (Machine Learning Compilation / `Apache TVM`) Open Course**
> - **Prerequisites**: Pipelined digital architecture fundamentals, C++ & Python tensor computing (complete [Stanford CS 149](stanford-cs149-parallel.md) and [MIT 6.5940](mit-65940-tinyml.md) first)
> - **Lab & Simulation Stack**: `Apache TVM` (`TensorIR`), `UCB Gemmini` inside `Chipyard` (`Spike` functional RoCC simulator + cycle-accurate `Verilator` RTL) (complete compiler exercise reference repository [`appleweiping/mlc-exercises`](https://github.com/appleweiping/mlc-exercises))
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 85–115 hours (`mlc.ai` `TensorIR` transformations & hardware intrinsics ~45 hours + `Gemmini` systolic dataflows, Roofline sizing & DMA double-buffering ~50 hours)

## Why Custom NPU Silicon Without a Compiler Stack Is Just an Expensive Brick

Across university tapeouts and first-time AI silicon startups, the same cautionary tale repeats constantly: a hardware team spends eight months designing a 16-TOPS $16 \times 16$ MAC array in Verilog or Chisel, tapes it out, and suddenly realizes **no compiler on earth knows how to tile and schedule a PyTorch `Transformer` or `Conv2d` graph onto their custom scratchpad SRAM**. Firmware engineers end up hand-coding thousands of lines of brittle assembly intrinsics and manual DMA ping-pong loops per layer, achieving barely 12% of peak hardware utilization.

Modern AI silicon—from Google's **TPU** and NVIDIA Tensor Cores to custom RISC-V edge NPUs—is inherently a **hardware/compiler co-design problem**. This capstone module pairs **UC Berkeley's open-source `Gemmini` full-stack systolic-array generator** on the silicon side with **Tianqi Chen's `Machine Learning Compilation (MLC / Apache TVM)`** curriculum on the compiler side—taking you all the way from **systolic dataflows, Roofline operational intensity, and double-buffered DMA scratchpads up to `TensorIR` loop tiling and automated `tensorize` hardware intrinsic lowering**.

---

## Four Pillars of AI Accelerator & Compiler Co-Design

### 1. Systolic Array Microarchitecture: Weight-Stationary vs. Output-Stationary Dataflows

Why don't matrix accelerators fetch operands from a central multi-ported register file on every cycle like scalar CPUs? Because register-file area and wiring energy explode quadratically with port count! A **Systolic Array** connects an $N \times N$ grid (e.g., $16 \times 16 = 256$) of minimalist Processing Elements (PEs) strictly via short nearest-neighbor wires: operands and partial sums rhythmically pulse across rows and columns, reusing every SRAM read $N$ times across the array without touching global memory.

`Gemmini`'s parameterized Chisel RTL generates both major industrial dataflows so you can benchmark them head-to-head on cycle-accurate `Verilator`:

- **Weight-Stationary (WS, as in Google TPU v1)**: Preloads a $16 \times 16$ weight tile into internal PE registers and holds it stationary while activations stream horizontally and `INT32` partial sums accumulate vertically into a dedicated **Accumulator SRAM** bank—minimizing high-reuse weight movement energy;
- **Output-Stationary (OS)**: Holds `INT32` accumulators stationary inside each PE while weights and activations stream orthogonally across the grid, draining requantized `INT8` outputs only after completing the entire $K$-channel dot product—eliminating wide `INT32` partial-sum traffic on deep reduction dimensions.

### 2. Operational Intensity & the Roofline Performance Model

For an accelerator with peak compute throughput $\pi_{\text{peak}}$ ($\text{GOPS}$) and external memory bandwidth $\beta_{\text{DRAM}}$ ($\text{GB/s}$), attainable throughput $P$ is bounded by the **Roofline Model**:
$$P \le \min\Big(\pi_{\text{peak}}, \;\; \beta_{\text{DRAM}} \times I\Big), \quad \text{where Operational Intensity } I = \frac{\text{Total Arithmetic OPs}}{\text{Off-Chip DRAM Bytes}}$$

The intersection $I_{\text{ridge}} = \pi_{\text{peak}} / \beta_{\text{DRAM}}$ defines the **Ridge Point**:

- An `INT8` $M \times M \times M$ tiled matrix multiply executes $2 M^3$ operations across roughly $3 M^2$ off-chip bytes ($A$, $B$, and output $C$), yielding operational intensity $I \approx \frac{2}{3}M\text{ OPs/Byte}$.
- On a $512\text{ GOPS}$ edge NPU fed by a $16\text{ GB/s}$ AXI DRAM bus ($I_{\text{ridge}} = 32\text{ OPs/Byte}$), **reaching peak MAC utilization mathematically requires $\frac{2}{3}M \ge 32 \implies M \ge 48$**! That single equation dictates the minimum physical kilobytes your on-chip Scratchpad SRAM *must* provide before adding another PE makes any architectural sense.

### 3. Explicit Scratchpad SRAMs & Asynchronous DMA Double-Buffering

Unlike general-purpose CPUs relying on hardware cache tags, AI accelerators use **software-managed multi-banked Scratchpad SRAMs** fed by asynchronous **DMA engines**. `Gemmini` attaches to a `Rocket` or `BOOM` RISC-V core via custom **RoCC instructions**:

- `mvin` / `mvout` (queued onto the Load/Store DMA controller to burst tiles between system DRAM/L2 and local Scratchpad/Accumulator banks);
- `preload` / `compute_preloaded` (queued onto the Execute controller driving the systolic mesh).
- **Hardware Reorder Buffer & Ping-Pong Double-Buffering**: Partitioning Scratchpad SRAM into `Bank A` and `Bank B` lets the DMA engine prefetch Tile $t+1$ into `Bank B` concurrently while the systolic mesh crunches Tile $t$ out of `Bank A`—hiding 100% of DRAM latency behind dense matrix compute while hardware dependency queues prevent RAW/WAR hazards!

### 4. Machine Learning Compilation (`MLC` & `Apache TVM` TensorIR)

Hand-coding tiled double-buffered assembly for every operator shape is unscalable. Tianqi Chen's **`MLC` course** teaches **`TensorIR`** inside `Apache TVM`, cleanly separating mathematical operator specification from hardware-specific scheduling:

1. Express the operator cleanly as nested multi-dimensional loops with explicit spatial/reduction block axes (`@T.prim_func`);
2. Apply composable schedule transformations (`sch.split`, `sch.reorder`, `sch.cache_read` / `sch.cache_write` into local scratchpad scopes, `sch.vectorize`, `sch.unroll`);
3. Invoke **`sch.tensorize(inner_loop, hw_intrinsic)`**—replacing the innermost $16 \times 16 \times 16$ micro-kernel loop AST directly with a target hardware matrix intrinsic (`AVX-512 AMX`, GPU `wmma`, or custom `Gemmini` RoCC instructions)!

---

## Hands-On Mini-Lab: Tiling & Vectorizing GEMM for $16 \times 16$ Hardware Tiles in `Apache TVM`

Install `pip install apache-tvm` and execute this self-contained Python script to watch `TensorIR` transform a 3-loop naive matrix multiplication into a register-cached, $16 \times 16 \times 16$ hardware-tiled, SIMD-vectorized kernel—JIT-compiled to native machine code and verified bit-accurately against `NumPy`:

```python
#!/usr/bin/env python3
"""Apache TVM TensorIR Schedule: Tiling & Vectorizing GEMM for 16x16 Hardware Tiles."""
import numpy as np
import tvm
from tvm.script import tir as T

@T.prim_func
def matmul_naive(
    A: T.Buffer((256, 256), "float32"),
    B: T.Buffer((256, 256), "float32"),
    C: T.Buffer((256, 256), "float32"),
) -> None:
    for i, j, k in T.grid(256, 256, 256):
        with T.block("C"):
            vi, vj, vk = T.axis.remap("SSR", [i, j, k])
            with T.init():
                C[vi, vj] = T.float32(0)
            C[vi, vj] = C[vi, vj] + A[vi, vk] * B[vk, vj]

def build_hardware_tiled_schedule() -> tvm.tir.Schedule:
    sch = tvm.tir.Schedule(matmul_naive)
    block_c = sch.get_block("C")
    # Stage partial sums in fast local register/accumulator tile storage
    c_local = sch.cache_write(block_c, 0, "local")

    i, j, k = sch.get_loops(block_c)
    # Tile M, N, K dimensions into 16x16x16 hardware systolic/vector blocks
    io, ii = sch.split(i, factors=[None, 16])
    jo, ji = sch.split(j, factors=[None, 16])
    ko, ki = sch.split(k, factors=[None, 16])

    # Reorder: outer tile coordinates -> K reduction -> inner 16x16 micro-kernel!
    sch.reorder(io, jo, ko, ki, ii, ji)
    # Hoist final write-back outside the K reduction loop
    sch.reverse_compute_at(c_local, jo)

    # Vectorize inner spatial lane ji (16-wide SIMD) & unroll ii
    sch.vectorize(ji)
    sch.unroll(ii)
    return sch

if __name__ == "__main__":
    sch = build_hardware_tiled_schedule()
    print("=== Transformed Hardware-Tiled TensorIR ===")
    print(sch.mod.script())

    # JIT-compile via LLVM & verify numerical equivalence against NumPy
    rt_mod = tvm.build(sch.mod, target="llvm")
    a_np = np.random.randn(256, 256).astype("float32")
    b_np = np.random.randn(256, 256).astype("float32")
    c_tvm = tvm.nd.empty((256, 256), "float32")
    rt_mod(tvm.nd.array(a_np), tvm.nd.array(b_np), c_tvm)

    np.testing.assert_allclose(c_tvm.numpy(), a_np @ b_np, rtol=1e-5)
    print("TVM JIT Compiled & Verified against NumPy (max relative err < 1e-5)!")
```

---

## Custom Accelerator & Compiler Co-Design Pitfalls

!!! warning "Two Real-World Traps When Co-Designing NPU Silicon & Compilers"
    - **Oversized Systolic Arrays Starving on Unaligned Edge Shapes**: Building a monolithic $64 \times 64$ systolic array looks impressive on peak-TOPS marketing slides, yet wastes **93.75% of its PEs** crunching zero-padded dummy columns whenever `batch = 4` or depthwise/pointwise shapes fail to divide by 64! Edge accelerators almost always achieve far higher *effective* TOPS/W using modular $8 \times 8$ or $16 \times 16$ sub-arrays paired with compiler `Im2Col` folding passes.
    - **Missing Dependency Barriers Between Asynchronous DMA & Execute Streams**: When double-buffering `Bank A` and `Bank B`, firing `mvin` for Tile $t+2$ into `Bank A` one cycle before `mvout` finishes draining Tile $t$'s accumulator silently corrupts output tensors. Always verify decoupled Load/Execute/Store ROB hazard trackers using formal verification ([ZipCPU Formal](../eda-verification/zipcpu-formal-verification.md)).

---

## Public Resources & Reference Repositories

- **Machine Learning Compilation (`mlc.ai`) Free Open Course by Prof. Tianqi Chen (full videos, Jupyter notebooks & `TensorIR` tutorials)**: <https://mlc.ai/>
- **UC Berkeley `Gemmini` Open-Source RISC-V Systolic-Array Generator (`Chipyard` Chisel RTL, `Spike` ISS & C/ONNX stack)**: <https://github.com/ucb-bar/gemmini>
- **`Apache TVM` Open-Source Deep Learning Compiler Stack**: <https://tvm.apache.org/>
- **Complete `MLC` Exercise Solutions & `TensorIR` Scheduling Reference (`appleweiping/mlc-exercises`)**: <https://github.com/appleweiping/mlc-exercises>
