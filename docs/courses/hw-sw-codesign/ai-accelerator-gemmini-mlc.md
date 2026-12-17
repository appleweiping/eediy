# 专用 AI 加速器与机器学习编译：脉动阵列、Roofline 模型与 Apache TVM（`Gemmini` & `MLC`）

> - **核心开源项目与公开课程**：加州大学伯克利分校（UC Berkeley BAR）**`Gemmini` 开源 RISC-V 脉动阵列生成器** + 卡内基梅隆大学（CMU）陈天奇教授 **`MLC`（Machine Learning Compilation / `Apache TVM`）公开课**
> - **先修要求**：数字芯片流水线/体系结构基础、C++ 与 Python 矩阵计算（建议先修完 [Stanford CS 149](stanford-cs149-parallel.md) 与 [MIT 6.5940](mit-65940-tinyml.md)）
> - **实验与仿真工具栈**：`Apache TVM` (`TensorIR`)、`UCB Gemmini`（集成于 `Chipyard` SoC，支持 `Spike` 功能指令仿真与 `Verilator` 周期精确 RTL 仿真）（含完整编译实验参考仓库 [`appleweiping/mlc-exercises`](https://github.com/appleweiping/mlc-exercises)）
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：85–115 小时（`mlc.ai` 张量程序变换与硬件映射 45 小时 + `Gemmini` 脉动阵列微架构、双缓冲 DMA 与自定义矩阵指令协同 50 小时）

## 专题定位：没有编译器栈支撑的 NPU 硬件，只是一块昂贵的硅片砖头

在高校数字 IC 毕设和初创 AI 芯片团队里，最惨痛的教训莫过于此：硬件组花了大半年时间用 Verilog 或 Chisel 攒出了一个算力标称 16 TOPS 的 $16 \times 16$ 乘加阵列，流片回来却发现——没有任何现成的编译器能把 PyTorch 里的 `Conv2d` 或 `Transformer` 自动切块调度到这块自定义片上 Scratchpad SRAM 上！算法团队被迫为每一个新网络层手写几千行痛苦不堪的内联汇编和裸机 DMA 搬运代码，实测硬件利用率甚至不到峰值算力的 12%。

现代 AI 芯片（从 Google **TPU**、NVIDIA Tensor Core 到各类端侧 RISC-V NPU）早已不再是单纯的 RTL 设计竞赛，而是**“专用张量微架构 + 机器学习编译器（ML Compiler）”的一体两面**。本专题将开源硬件界最具代表性的 **UC Berkeley `Gemmini` 全栈脉动阵列生成器**与开源编译界领军人陈天奇主讲的 **`MLC`（`mlc.ai` / `Apache TVM`）** 合璧精讲，带你一次性打通从**脉动数据流（Dataflow）、Roofline 带宽屋顶边界、双缓冲 DMA Scratchpad 硬件控制器，一直到 `TensorIR` 循环切块与 `tensorize` 硬件内联指令映射**的完整工业级闭环！

---

## 四大软硬协同核心架构与编译支柱

### 1. 脉动阵列微架构与数据流取舍（Systolic Array Dataflows: WS vs. OS）

为什么 Google TPU 和 `Gemmini` 不做成传统 CPU 那样“每做一次乘加都去读写一次中央寄存器堆”？因为中央多端口寄存器堆的布线面积和功耗随端口数呈平方级爆炸！**脉动阵列（Systolic Array）**把 $N \times N$（如 $16 \times 16 = 256$ 个）极简处理单元（PE）排成二维网格，每个 PE 只与上下左右相邻 PE 用极短的局部寄存器连线传递操作数与部分和——就像心脏搏动泵血一样，从阵列边缘喂入一次数据，就能在阵列内部连续复用 $N$ 次乘加而不碰全局 SRAM！

`Gemmini` 支持通过 Chisel 参数在编译期一键切换并对比两种主流硅片数据流：

- **权重驻留（Weight-Stationary, WS，如 Google TPU v1）**：先把 $16 \times 16$ 权重块预加载锁死在每个 PE 内部寄存器里不动，让输入激活从左向右水平流过、部分和（`INT32`）从上向下垂直累加流出——极大节省高复用卷积/大 Batch 线性层的权重读取能耗，但要求边缘配备高精度 `INT32` 累加器 SRAM（Accumulator SRAM）；
- **输出驻留（Output-Stationary, OS）**：让 `INT32` 累加寄存器原地驻留在每个 PE 内部不动，输入激活水平流入、权重垂直流入并在 PE 内就地累加到底，算完整个内积通道维度 $K$ 后再一次性移出降精度量化结果——消除了宽位宽部分和在阵列内的频繁搬运，非常适合通道维度 $K$ 极大的算子。

### 2. 算术强度与 Roofline 屋顶性能模型（Operational Intensity & Roofline Bound）

给定一颗峰值计算吞吐为 $\pi_{\text{peak}}$（单位：$\text{GOPS}$）、片外内存带宽为 $\beta_{\text{DRAM}}$（单位：$\text{GB/s}$）的加速芯片，任意算子的实际可达性能上限由著名的 **UCB Roofline 方程**严格封顶：
$$P \le \min\Big(\pi_{\text{peak}}, \;\; \beta_{\text{DRAM}} \times I\Big), \quad \text{其中算术强度 } I = \frac{\text{总算术操作数 (OPs)}}{\text{片外内存读写字节数 (Bytes)}}$$

两条线的交点 $I_{\text{ridge}} = \pi_{\text{peak}} / \beta_{\text{DRAM}}$ 即**屋脊拐点（Ridge Point）**：

- 以 `INT8` $M \times M \times M$ 分块矩阵乘 $C += A \times B$ 为例：需要 $2 M^3$ 次乘加操作，从外存搬入 $A, B$ 并写出 `INT32`（或量化后 `INT8`）$C$ 约需 $3 M^2$ 字节，故算术强度 $I \approx \frac{2}{3}M\text{ OPs/Byte}$！
- 如果一颗 NPU 峰值算力为 $512\text{ GOPS}$、AXI 总线带宽为 $16\text{ GB/s}$，则屋脊拐点 $I_{\text{ridge}} = 32\text{ OPs/Byte}$——这直接给出了你的**片上 Scratchpad SRAM 最小容量铁律**：分块尺寸必须满足 $\frac{2}{3}M \ge 32 \implies M \ge 48$（即片上必须装得下三块 $48 \times 48$ 缓冲块，外加双缓冲翻倍），否则无论你在硅片上堆多少个 PE，阵列大部分时间都只能饥饿空转等内存！

### 3. 显式 Scratchpad 存储管理与异步 DMA 双缓冲（Ping-Pong Double-Buffering）

与依赖硬件自动猜测淘汰的 CPU Cache 不同，专用 AI 加速器一律采用**软件显式寻址的多体片上暂存器（Scratchpad SRAM）+ 异步 DMA 引擎**。在 `Gemmini` 中，硬件通过 RISC-V 自定义 **RoCC 协处理器指令**暴露给软件：

- `mvin` / `mvout`（由 DMA 控制器走片上总线批量搬运外存张量块进出片上 Scratchpad）；
- `preload` / `compute_preloaded`（驱动脉动阵列在片上 SRAM 地址之间全速吞吐）。
- **乱序重排序队列（Reservation Station / ROB）与乒乓双缓冲**：将片上 Scratchpad 切为 `Bank A` 与 `Bank B` 两半——当脉动执行控制器正在 `Bank A` 上全速计算第 $t$ 块矩阵乘时，DMA 控制器同时在后台把第 $t+1$ 块数据预取填入 `Bank B`！硬件队列通过依赖令牌自动同步，将漫长的片外 DRAM 延迟 100% 隐藏在脉动计算阴影之下！

### 4. 机器学习编译（`MLC` & `Apache TVM` TensorIR）：算法与硬件调度的解耦

手写双缓冲分块与自定义 RoCC 汇编显然不可持续。陈天奇教授的 **`MLC` 课程**系统展示了现代张量编译器核心表示 **`TensorIR`**：

1. 先用与硬件无关的纯数学嵌套循环声明算子语义（`@T.prim_func`）；
2. 在不触碰算法源码的前提下，通过变换调度原语（`sch.split` 多级分块匹配 L2/Scratchpad/PE 尺寸、`sch.reorder` 重排循环轴确保空间局部性、`sch.cache_read` / `sch.cache_write` 映射片上暂存区、`sch.vectorize` / `sch.unroll`）；
3. 最终一步点睛之笔——**张量化原语 `sch.tensorize(inner_loop, "gemmini_16x16_int8_intrin")`**：编译器通过语法树同构匹配，自动把最内层 $16 \times 16 \times 16$ 的三重标量小循环整体替换为硬件加速器的单条微内核矩阵指令（在 CPU 上对应 `AVX-512 VNNI/AMX`，在 GPU 上对应 `wmma` Tensor Core，在 RISC-V SoC 上直接对应 `Gemmini` RoCC 指令序列）！

---

## 动手迷你实验：用 `Apache TVM` TensorIR 将朴素矩阵乘变换为适配 $16 \times 16$ 硬件微内核的分块向量化调度

安装 `pip install apache-tvm`（或参考 `mlc.ai` 预构建包），运行下面这段完整脚本，亲眼观看 `TensorIR` 如何把一段三层朴素循环自动重写为适配片上缓冲与 16 宽硬件向量/脉动单元的 6 层分块 IR，并在本地 LLVM JIT 编译验证数值 100% 一致：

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
    # Allocate local register/accumulator write cache tile
    c_local = sch.cache_write(block_c, 0, "local")

    i, j, k = sch.get_loops(block_c)
    # Tile M, N, K dimensions into 16x16x16 hardware systolic/vector blocks
    io, ii = sch.split(i, factors=[None, 16])
    jo, ji = sch.split(j, factors=[None, 16])
    ko, ki = sch.split(k, factors=[None, 16])

    # Reorder: outer tile loops -> reduction tile ko -> inner 16x16 micro-kernel!
    sch.reorder(io, jo, ko, ki, ii, ji)
    # Move accumulator write-back outside the K-reduction loop!
    sch.reverse_compute_at(c_local, jo)

    # Vectorize inner spatial dimension ji (16-lane SIMD) & unroll ii
    sch.vectorize(ji)
    sch.unroll(ii)
    return sch

if __name__ == "__main__":
    sch = build_hardware_tiled_schedule()
    print("=== Transformed Hardware-Tiled TensorIR ===")
    print(sch.mod.script())

    # Compile to native CPU machine code & verify numerical equivalence vs NumPy
    rt_mod = tvm.build(sch.mod, target="llvm")
    a_np = np.random.randn(256, 256).astype("float32")
    b_np = np.random.randn(256, 256).astype("float32")
    c_tvm = tvm.nd.empty((256, 256), "float32")
    rt_mod(tvm.nd.array(a_np), tvm.nd.array(b_np), c_tvm)

    np.testing.assert_allclose(c_tvm.numpy(), a_np @ b_np, rtol=1e-5)
    print("TVM JIT Compiled & Verified against NumPy (max err < 1e-5)!")
```

---

## AI 加速器架构与编译实战避坑指南

!!! warning "自研 NPU 与算子编译器联调最容易撞上的两堵南墙"
    - **非对齐长尾维度导致的脉动阵列空泡灾难（Tile Padding Under-utilization）**：如果硬件固化成了 $32 \times 32$ 的大脉动阵列，而边缘端网络某一层的 Batch 或序列长度只有 $M = 4$，每一拍阵列里都有 $28/32 = 87.5\%$ 的乘加器在算填零垃圾！这也是为什么端侧芯片倾向选择 $8 \times 8$ 或 $16 \times 16$ 适中粒度阵列配合多个独立阵列核，并在编译器 Pass 中做自动 `Im2Col` 折叠重排。
    - **异步 DMA 流与计算流缺少硬件栅栏导致读写踩踏（RAW/WAR Hazard）**：在双缓冲 Scratchpad 中，如果第 $t$ 轮计算还没把 `Bank A` 里的累加结果通过 `mvout` 搬完，异步预取通道的 `mvin` 就抢先往 `Bank A` 同地址灌入了第 $t+2$ 轮新权重，输出张量会瞬间出现随机花屏错数！无论是在 `Gemmini` 硬件重排序控制器还是自研 NPU 驱动队列里，务必用形式化验证（参考前章 [ZipCPU Formal](../eda-verification/zipcpu-formal-verification.md)）严格锁死跨队列地址冲突依赖。
    - **把算子融合（Operator Fusion）留到写回片外 DRAM 之后**：如果脉动阵列算完矩阵乘先把结果写回片外 DDR，再让主核 CPU 读回来做 `ReLU`、残差相加（Residual Add）与量化移位，那昂贵的片外往返带宽瞬间就把脉动阵列省下来的时间全部吞光了！任何合格的 AI 加速器都必须在累加器输出端紧贴片上后处理向量流水线（Vector Epilogue Unit），而编译器必须在 `TensorIR` 层把逐元素后处理直接融合进 `mvout` 出口。

---

## 公开资源与参考仓库

- **陈天奇教授 `Machine Learning Compilation (MLC)` 官方免费双语在线课程（含完整视频、`TensorIR` 交互教程与作业）**：<https://mlc.ai/>
- **UC Berkeley `Gemmini` 开源全栈 RISC-V 脉动阵列神经网络加速器仓库（含 ISS `Spike` 插件、Chisel RTL 源码与 C/ONNX 软件栈）**：<https://github.com/ucb-bar/gemmini>
- **`Apache TVM` 开源深度学习编译器官方文档站**：<https://tvm.apache.org/>
- **配套 `MLC` 课程完整练习与 `TensorIR` 算子调优参考仓库（`appleweiping/mlc-exercises`）**：<https://github.com/appleweiping/mlc-exercises>
