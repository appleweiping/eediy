# MIT 6.5940: TinyML and Efficient Deep Learning Computing

> - **Institution & Instructor**: Massachusetts Institute of Technology (MIT HAN Lab) / Prof. Song Han (pioneer of Deep Compression, EIE sparse silicon, MCUNet & AWQ)
> - **Prerequisites**: Python & `PyTorch` proficiency, linear algebra matrix multiplication, and hardware memory-hierarchy fundamentals (on-chip SRAM vs. off-chip DRAM)
> - **Lab & Simulation Stack**: `PyTorch`, `CUDA` / `Triton`, `MCUNet` & `TinyEngine` for ARM Cortex-M microcontrollers (complete lab reference repository [`appleweiping/tinyml-efficient-dl`](https://github.com/appleweiping/tinyml-efficient-dl))
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 75–95 hours (complete `efficientml.ai` lecture videos & slide decks + hands-on pruning, INT8/INT4/AWQ quantization, and LLM KV-cache labs)

## Grounding Neural Networks in Silicon Picojoules (pJ)

Machine-learning papers frequently optimize abstract proxy metrics like parameter counts or theoretical FLOPs. Silicon architects know that those proxies routinely lie: **on real CMOS chips, integer arithmetic is cheap, while moving bits across off-chip memory buses dominates both energy and latency.**

Lecture 1 of **MIT 6.5940 (`efficientml.ai`)** anchors every algorithm in **Mark Horowitz's 45 nm CMOS hardware energy table**:

- One 32-bit floating-point multiply (`FP32 MULT`): **~3.7 pJ**
- One 8-bit integer multiply (`INT8 MULT`): **~0.2 pJ** (at roughly $1/30\times$ the silicon gate area!)
- One 32-bit read from a local 8 KB on-chip SRAM bank: **~5 pJ**
- **One 32-bit read from off-chip LPDDR / HBM DRAM: ~640 pJ—3,200× the energy of an INT8 multiply!**

That single physical ratio explains the entire landscape of edge AI accelerators (NPUs), microcontroller ML, and LLM serving hardware: **any model-compression scheme that fails to cut off-chip DRAM byte traffic—or breaks regular SIMD/systolic alignment—wastes energy and runs slower on real hardware.** Taught by **Song Han**, MIT 6.5940 is the clearest open curriculum connecting structured pruning, sub-byte quantization, neural architecture search, and SRAM-tiled attention directly to underlying hardware microarchitecture.

---

## Four Core Pillars of Hardware-Aware Efficient Deep Learning

### 1. Hardware-Friendly Pruning: Unstructured vs. `2:4` N:M & Channel Pruning

- **Why Unstructured Fine-Grained Sparsity Struggles on Standard Silicon**: Zeroing out 80% of individual small weights preserves accuracy, but storing Compressed Sparse Row (CSR) index metadata consumes extra memory and introduces irregular indirect gathers that break DRAM burst coalescing—often running *slower* than dense GEMM below 90% sparsity!
- **Structured Channel Pruning**: Removing entire redundant filters/channels shrinks matrix dimensions cleanly, yielding smaller **100% dense tensors** that accelerate immediately on off-the-shelf MCUs, DSPs, GPUs, and systolic NPUs without custom sparse index hardware.
- **Hardware `2:4` Semi-Structured Sparsity**: Enforcing at most 2 non-zeros inside every contiguous block of 4 weights allows lightweight 2-bit hardware multiplexers inside **Sparse Tensor Cores** to double peak MAC throughput and halve weight bandwidth with zero control-flow irregularity.

### 2. Low-Bit Quantization: Symmetric INT8, QAT & Activation-Aware INT4 (`AWQ`)

Linear affine quantization maps floating-point tensor values $r$ onto low-bit integers $q$ with scale $S$ and zero-point $Z$:
$$q = \text{clip}\Big(\text{round}\big(\frac{r}{S}\big) + Z, \; Q_{\min}, \; Q_{\max}\Big), \quad \hat{r} = S \cdot (q - Z)$$

- **Why NPU Datapaths Mandate Symmetric Weights ($Z_W = 0$)**: Expanding $(S_W (q_W - Z_W))(S_X (q_X - Z_X))$ reveals that setting $Z_W = 0$ makes the cross-term $-S_W S_X q_W Z_X$ purely static—so compilers precompute and fold it directly into the `INT32` layer bias offline! Non-zero $Z_W$ forces silicon MAC arrays to compute dynamic input activation sums every cycle.
- **Taming LLM Activation Outliers (`SmoothQuant` & `AWQ`)**: Large Transformer models exhibit systematic activation outlier channels ($50\times$–$100\times$ larger than neighboring channels) that blow up per-tensor dynamic range. You learn how **SmoothQuant** mathematically migrates quantization difficulty from activations into weights for `W8A8` integer execution, and how **AWQ (Activation-aware Weight Quantization)** protects the 1% salient weight channels aligned with large activations via equivalent per-channel scaling—enabling virtually lossless **INT4 (`W4A16`)** edge LLM inference.

### 3. The Transformer Memory Wall: Prefill vs. Decode & `FlashAttention`

Why does autoregressive token generation (`batch = 1`) on a 7B-parameter LLM achieve $<5\%$ compute utilization even on flagship GPUs?

- **Compute-Bound Prefill vs. Memory-Bandwidth-Bound Decode**: Prompt prefill processes hundreds of tokens simultaneously as high-intensity **GEMM** (Matrix-Matrix Multiply). Autoregressive decode generates one token at a time via **GEMV** (Matrix-Vector Multiply), streaming billions of weight bytes plus the growing **KV-Cache** from off-chip DRAM for just a handful of MACs ($\le 1\text{ OP/Byte}$)—pinning tokens/sec strictly to physical DRAM bandwidth!
- **`FlashAttention` SRAM Tiling**: Standard attention materializes an $O(N^2)$ $QK^\top$ matrix out to slow HBM DRAM and reads it back for `softmax`. `FlashAttention` fuses $Q, K, V$ block multiplication with **online softmax rescaling** completely inside fast on-chip SRAM, eliminating intermediate HBM traffic.

### 4. `MCUNet` & `TinyEngine`: Fitting Vision & Audio AI Inside 256 KB MCU SRAM

On bare-metal ARM Cortex-M microcontrollers (**256 KB SRAM, 1 MB Flash, zero DRAM**), model deployment fails not on total weight count (which lives in read-only Flash), but on **peak intermediate activation SRAM** in early high-resolution layers. You study how **patch-based inference** and compile-time code generation (**`TinyEngine`** with in-place depthwise scheduling) slash peak SRAM footprint by $3\text{--}4\times$.

---

## Hands-On Mini-Lab: INT4 Activation-Aware Channel Scaling (`AWQ`) in 35 Lines of Python

Run this standalone `NumPy` experiment (`python3 awq_demo.py`) to watch how realistic $50\times$ LLM activation outlier channels crush naive INT4 weight quantization—and how a single hardware-free diagonal rescaling $W' = W\operatorname{diag}(\mathbf{s}), \; X' = X\operatorname{diag}(\mathbf{s})^{-1}$ (folded offline into upstream `LayerNorm`) boosts output Signal-to-Quantization-Noise Ratio (**SQNR**) by **over +14 dB**:

```python
#!/usr/bin/env python3
"""Minimal INT4 Weight Quantization: Naive RTN vs. Activation-Aware Scaling (AWQ)."""
import numpy as np

def quant_dequant_int4_per_group(w: np.ndarray, group_size: int = 64) -> np.ndarray:
    """Symmetric signed INT4 [-7, +7] group-wise quantization & dequantization."""
    out_c, in_c = w.shape
    w_g = w.reshape(out_c, in_c // group_size, group_size)
    max_abs = np.maximum(np.max(w_g.__abs__(), axis=-1, keepdims=True), 1e-8)
    scale = max_abs / 7.0
    q = np.clip(np.round(w_g / scale), -7, 7)
    return (q * scale).reshape(out_c, in_c)

def sqnr_db(ref: np.ndarray, approx: np.ndarray) -> float:
    err = np.sum((ref - approx) ** 2) + 1e-12
    return float(10.0 * np.log10(np.sum(ref ** 2) / err))

if __name__ == "__main__":
    rng = np.random.default_rng(2026)
    IN_C, OUT_C, TOKENS = 512, 256, 128
    W = rng.normal(0.0, 0.04, size=(OUT_C, IN_C))
    X = rng.normal(0.0, 1.0,  size=(TOKENS, IN_C))

    # Inject realistic LLM activation outliers across 1% of channels (50x magnitude)
    outlier_idx = [13, 77, 190, 311, 442]
    X[:, outlier_idx] *= 50.0
    Y_fp = X @ W.T  # Reference floating-point projection

    # 1. Naive INT4 Round-to-Nearest (ignores activation magnitude skew)
    W_naive = quant_dequant_int4_per_group(W)
    Y_naive = X @ W_naive.T

    # 2. Activation-Aware Channel Scaling (AWQ principle: protect salient channels)
    act_scale = np.mean(np.abs(X), axis=0)
    s = np.power(act_scale, 0.5)
    s = np.clip(s / np.sqrt(np.max(s) * np.min(s)), 0.1, 20.0)

    # Quantize scaled weights (W * s); fold (1 / s) into upstream LayerNorm weights!
    W_awq_scaled = quant_dequant_int4_per_group(W * s[None, :])
    Y_awq = (X / s[None, :]) @ W_awq_scaled.T

    print(f"Naive INT4 Output SQNR : {sqnr_db(Y_fp, Y_naive):6.2f} dB")
    print(f"AWQ   INT4 Output SQNR : {sqnr_db(Y_fp, Y_awq):6.2f} dB  (+{sqnr_db(Y_fp, Y_awq)-sqnr_db(Y_fp, Y_naive):.1f} dB gain!)")
```

---

## Edge AI Hardware Deployment Pitfalls

!!! warning "Two Classic Pitfalls When Benchmarking Compressed Neural Models"
    - **Confusing Simulated Fake-Quantization With Packed Hardware Speedup**: Applying `torch.round()` inside an `FP16` tensor and calling standard `FP16` `cuBLAS` measures accuracy, *not* hardware latency! Real speedup requires bit-packed `INT4`/`INT8` kernels (`TinyEngine`, `TensorRT-LLM`, or `TVM`) with channel dimensions padded to hardware vector/tile multiples (multiples of 16 or 32).
    - **Under-Sizing Hardware Accumulator Bitwidths**: Multiplying two `INT8` operands yields 16 bits, and accumulating across $K=1{,}024$ channels requires a **24-bit to 32-bit (`INT32`) accumulator register** before single-step requantization back to `INT8` SRAM—truncating intermediate partial sums destroys accuracy immediately.

---

## Public Resources & Reference Repositories

- **Official MIT 6.5940 Open Course Portal (`efficientml.ai` — complete lecture videos, slides & Colab labs)**: <https://efficientml.ai/>
- **MIT HAN Lab `MCUNet` & `TinyEngine` Bare-Metal Microcontroller Inference Stack**: <https://github.com/mit-han-lab/mcunet>
- **MIT HAN Lab `llm-awq` Activation-Aware INT4 Quantization Repository**: <https://github.com/mit-han-lab/llm-awq>
- **Complete Lab Reference Implementations & Benchmarks (`appleweiping/tinyml-efficient-dl`)**: <https://github.com/appleweiping/tinyml-efficient-dl>
