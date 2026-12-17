# MIT 6.5940：TinyML 与高效深度学习计算（TinyML and Efficient Deep Learning Computing）

> - **开课院校 / 授课教师**：麻省理工学院（MIT HAN Lab） / Song Han（韩松教授，深度压缩 Deep Compression、EIE 稀疏加速器、MCUNet 与 AWQ 提出者）
> - **先修要求**：Python 与 `PyTorch` 基础、线性代数矩阵乘法，以及计算机存储层次结构常识（L1 SRAM vs 片外 DRAM）
> - **实验与仿真工具栈**：`PyTorch`、`CUDA` / `Triton`、`MCUNet` & `TinyEngine`（面向 ARM Cortex-M 微控制器部署）（含完整实验参考仓库 [`appleweiping/tinyml-efficient-dl`](https://github.com/appleweiping/tinyml-efficient-dl)）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：75–95 小时（精听 `efficientml.ai` 全套高清视频与课件 + 剪枝、INT8/INT4/AWQ 量化与大模型 KV-Cache 推理优化 Colab/本地实验）

## 课程定位：把神经网络拽回硅片每皮焦耳（pJ）的能量账本上

纯算法论文喜欢比拼抽象的“浮点乘加次数（FLOPs）”或“模型参数量”；然而任何真正流过片的数字 IC 设计师看到这种指标都会摇头——**在硅片物理世界里，算术计算便宜得像自来水，真正昂贵且卡死吞吐率的是跨存储层级的电荷搬运！**

韩松教授在 **MIT 6.5940（公开课门户 `efficientml.ai`）** 第一堂课就亮出了芯片界著名的 **Mark Horowitz 45 nm CMOS 工艺单次操作能耗表**：

- 做一次 32 位浮点乘法（FP32 MULT）：约 **3.7 pJ**；
- 做一次 8 位整数乘法（INT8 MULT）：仅需 **0.2 pJ**（面积更是骤降近 30 倍！）；
- 从 8 KB 片上本地 SRAM 读取 32 位数据：约 **5 pJ**；
- **从片外 LPDDR / HBM DRAM 读取 32 位数据：高达 640 pJ——整整是一次 INT8 乘法能耗的 3,200 倍！**

看懂了这张物理能量账本，整个端侧 AI 芯片（Edge NPU）、车载智能 SoC 以及大语言模型（LLM）推理系统的核心设计逻辑瞬间豁然开朗：**一切不能真实减少片外 DRAM 字节流量、或者破坏硬件 SIMD/脉动阵列规整对齐的“纸面模型压缩”，在真实硬件上都是无效优化！** 这门课是目前全球范围内将现代高效 AI 算法（剪枝、INT4/FP4 量化、神经架构搜索、FlashAttention 与投机解码）与底层硬件微架构约束结合得最紧密的实战课程。

---

## 四大软硬协同高效 AI 支柱

### 1. 硬件友好的剪枝与稀疏架构（Unstructured vs. `2:4` N:M & Channel Pruning）

- **非结构化细粒度剪枝的硬件困境**：虽然把权重矩阵里绝对值小于阈值的 80% 元素置零几乎不掉精度，但在通用 CPU/GPU 上引入的稀疏索引（CSR/CSC 格式）不仅吃掉双倍元数据存储，还会导致随机间接寻址彻底摧毁缓存行合并访问（Coalescing），跑起来比稠密矩阵还慢！
- **结构化通道剪枝（Structured Channel Pruning）**：直接整条裁掉卷积核或线性层的冗余输入/输出通道，输出依然是 100% 紧凑规整的稠密小矩阵，在任何现有 MCU、DSP 或 NPU 上无需专用稀疏硬件即可直接兑现真实加速。
- **半结构化 `2:4` 硬件稀疏张量核（NVIDIA `2:4` Sparse Tensor Cores）**：每连续 4 个权重中严格保留最多 2 个非零值，仅需极简的 2-bit 多路选择器（MUX）硬件索引即可在不损失张量阵列规整流水的前提下，在硅片上获得 **2 倍峰值算力吞吐与 50% 权重存储带宽减免**！

### 2. 低比特量化工程：从对称/非对称 INT8、QAT 到大模型 INT4 `AWQ`

将 32 位/16 位浮点张量 $r$ 线性仿射映射为低位宽整数 $q$（比例因子 $S$，零点偏移 $Z$）：
$$q = \text{clip}\Big(\text{round}\big(\frac{r}{S}\big) + Z, \; Q_{\min}, \; Q_{\max}\Big), \quad \hat{r} = S \cdot (q - Z)$$

- **为什么硬件乘法器偏爱权重的对称量化（$Z_W = 0$）？** 展开 $(S_W q_W)(S_X (q_X - Z_X))$ 你会发现：只要权重零点 $Z_W = 0$，交叉项 $- S_W S_X q_W Z_X$ 只依赖预先已知的静态权重和，可以在编译期离线折叠进偏置项（Bias）里；反之若 $Z_W \neq 0$，硬件脉动阵列每拍都必须额外实时累加动态输入激活和，平白烧掉大量加法器功耗！
- **训练后量化（PTQ）vs. 量化感知训练（QAT）与 SmoothQuant / AWQ**：课程深入拆解大语言模型激活值中普遍存在的跨通道极端离群值（Outliers，幅度比普通通道大 100 倍，直接撑爆整张激活张量的量化步长 $S$！）：如何通过 **SmoothQuant** 将激活量化难度数学等价地迁移到权重上，以及 **AWQ（Activation-aware Weight Quantization）** 为什么只需按输入激活幅度对 1% 的显著权重通道做等效通道缩放保护，就能在 **4-bit 权重（W4A16）**下实现几乎无损的大模型端侧推理！

### 3. 大模型推理的内存墙解剖：Prefill vs. Decode 与 `FlashAttention`

为什么跑一个 7B 参数（INT4 仅占 3.5 GB）的大模型逐词生成（Token Generation）时，算力高达数百 TOPS 的高端 GPU 利用率却连 5% 都不到？

- **计算受限的 Prefill vs. 彻底卡死在带宽的 Decode**：在首词提示词并行编码阶段（Prefill），大量 Token 拼成矩阵-矩阵乘（GEMM），算术强度高；而进入逐词自回归解码阶段（Decode, `batch=1`），每吐出 **1 个新词**，都必须把整个 3.5 GB 权重外加不断膨胀的历史 **KV-Cache** 从片外显存完整搬进芯片算一次矩阵-向量乘（GEMV，算术强度跌至 $\le 1\text{ OP/Byte}$！）——每秒能吐多少个词，纯粹等于**显存物理带宽 / 模型加 KV-Cache 字节数**！
- **`FlashAttention` 片上 SRAM 在线分块**：标准注意力机制把中间 $N \times N$ 的 $S = QK^\top$ 矩阵写回慢速 HBM 再读回来算 Softmax，引发 $O(N^2)$ 灾难性显存读写；`FlashAttention` 利用在线重缩放（Online Softmax Rescaling）统计最大值与指数累加分母，将 $Q, K, V$ 切块死死锁在高速片上 SRAM 内一次性流式算完输出，彻底消除了中间注意力矩阵的片外落地！

### 4. `MCUNet` 与 `TinyEngine`：在 256 KB SRAM 单片机上跑通视觉与语音智能

面向连操作系统和片外 DRAM 都没有的百毫瓦级微控制器（如 **256 KB SRAM、1 MB Flash** 的 STM32F7 / Cortex-M7）：**制约模型能否放进去的不是权重总参数量，而是前向推理前几层高分辨率特征图吃掉的峰值激活内存（Peak Activation SRAM）！** 课程展示了如何通过基于图像分块（Patch-based Inference）的重排调度与原地深度可分离卷积（In-place Depthwise Conv）编译生成零运行时解释开销的裸机 C 代码（`TinyEngine`），把峰值内存砍掉 3–4 倍。

---

## 动手迷你实验：35 行 Python 复现 `AWQ` 核心思想——显著激活通道保护的 INT4 分组权重量化

直接用 `python3 awq_demo.py`（仅需 `numpy` 或 `torch`）运行下面这段精炼实验，亲眼验证当输入激活存在 1% 幅度高达 50 倍的真实离群通道（Outlier Channels）时，**朴素 INT4 量化输出误差暴涨，而仅施加一行对角等价通道缩放 $W' = W \cdot \text{diag}(\mathbf{s}), X' = \text{diag}(\mathbf{s})^{-1} X$ 的激活感知量化就能将信噪比（SQNR）大幅拉升超过 +14 dB**：

```python
#!/usr/bin/env python3
"""Minimal INT4 Weight Quantization: Naive RTN vs. Activation-Aware Scaling (AWQ)."""
import numpy as np

def quant_dequant_int4_per_group(w: np.ndarray, group_size: int = 64) -> np.ndarray:
    """Symmetric signed INT4 [-7, +7] group-wise quantization & dequantization."""
    out_c, in_c = w.shape
    w_g = w.reshape(out_c, in_c // group_size, group_size)
    max_abs = np.maximum(np.max(np.abs(w_g), axis=-1, keepdims=True), 1e-8)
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

    # Inject realistic LLM activation outliers on 1% of channels (50x magnitude!)
    outlier_idx = [13, 77, 190, 311, 442]
    X[:, outlier_idx] *= 50.0
    Y_fp = X @ W.T  # Exact floating-point linear layer output

    # 1. Naive INT4 Round-to-Nearest (treats all weight channels equally)
    W_naive = quant_dequant_int4_per_group(W)
    Y_naive = X @ W_naive.T

    # 2. Activation-Aware Channel Scaling (AWQ principle: scale W up by act^alpha)
    act_scale = np.mean(np.abs(X), axis=0)              # Per-channel mean |X|
    s = np.power(act_scale, 0.5)                        # Optimal alpha ~ 0.5
    s = np.clip(s / np.sqrt(np.max(s) * np.min(s)), 0.1, 20.0)

    # Quantize scaled weights (W * s), absorb 1/s into upstream LayerNorm/activation!
    W_awq_scaled = quant_dequant_int4_per_group(W * s[None, :])
    Y_awq = (X / s[None, :]) @ W_awq_scaled.T

    print(f"Naive INT4 Output SQNR : {sqnr_db(Y_fp, Y_naive):6.2f} dB")
    print(f"AWQ   INT4 Output SQNR : {sqnr_db(Y_fp, Y_awq):6.2f} dB  (+{sqnr_db(Y_fp, Y_awq)-sqnr_db(Y_fp, Y_naive):.1f} dB gain!)")
```

---

## 端侧 AI 软硬协同避坑准则

!!! warning "硬件部署与高效深度学习研究中的两个常见陷阱"
    - **只模拟“伪量化（Fake Quantization FP16 乘以 0/1 掩码）”，从未落到真实整数打包内核**：许多算法实验只在 PyTorch 里调了 `torch.round()` 然后转回 `float16` 调标准 `cuBLAS`，不仅测不出任何加速，还忽略了 **INT4 解包移位开销（Dequantization Overhead）** 与通道数未对齐 16/32 倍数引发的硬件张量核填充浪费！验证加速比必须跑真实打包权重算子（如 `TinyEngine`、`TensorRT-LLM` 或下一节的 `TVM TensorIR`）。
    - **忽视片上累加器（Accumulator）位宽溢出**：两个 INT8 乘积是 16-bit，在长度为 $K=1024$ 的通道维度累加时，必须配备 **24-bit 或 32-bit（INT32）硬件累加器寄存器**，最后再做一次重缩放（Re-quantization）移位截断回 INT8 写回片上 SRAM；绝不能在每次乘加中间提前截断回 8-bit！

### 面向端侧芯片架构师的重点实验建议

在刷通课程配套 Colab / 本地代码实验（可对照下方 `tinyml-efficient-dl` 参考仓库逐节核验）时，建议重点深挖以下三个直接决定硬件流片指标的定量问题：

1. **剪枝粒度与硬件控制开销的盈亏平衡点**：实测通道剪枝（Channel Pruning）与细粒度非结构化剪枝在真实移动 CPU / GPU 上的延迟曲线，计算稀疏索引元数据吃掉的额外片上 SRAM 面积；
2. **权重量化分组粒度（Group Size = 32 / 64 / 128）的硬件代价**：分组越细精度越高，但每组都需要独立存储一个 FP16 缩放因子 $S$ 并在数据通路内增加浮点乘法反量化单元——定量核算每个权重平摊的额外比特开销（例如 Group Size 64 下每个 INT4 权重实际占用 $4 + 16/64 = 4.25\text{ bits}$）；
3. **KV-Cache 分页管理与低比特压缩**：测算长上下文（8K / 32K Tokens）下 KV-Cache 何时反超模型权重本身成为第一显存吞吐瓶颈，理解现代边缘 NPU 为什么必须原生支持硬件在线 INT4/FP8 KV 解压缩。

---

## 公开资源与参考仓库

- **MIT 6.5940 官方公开课门户（`efficientml.ai`，免费公开全套最新高清授课视频、精美 PPT 与 Colab 实验笔记）**：<https://efficientml.ai/>
- **MIT HAN Lab `MCUNet` & `TinyEngine` 微控制器极小内存部署开源库**：<https://github.com/mit-han-lab/mcunet>
- **MIT HAN Lab `llm-awq` 激活感知 INT4 大模型量化官方开源库**：<https://github.com/mit-han-lab/llm-awq>
- **配套完整课程实验参考实现仓库（`appleweiping/tinyml-efficient-dl`）**：<https://github.com/appleweiping/tinyml-efficient-dl>
