# Stanford CS 149 / CMU 15-418：现代多核 SIMD 与 GPU 并行计算架构（Parallel Computing）

> - **开课院校 / 授课教师**：斯坦福大学（Stanford University） & 卡内基梅隆大学（CMU） / Kayvon Fatahalian & Kunle Olukotun（片上多核处理器 CMP 先驱、IEEE Fellow）
> - **先修要求**：熟练掌握 C/C++、熟悉单核流水线与缓存层次结构（建议先修完 `UCB CS 61C` 或 [CMU 15-213 CS:APP](cmu-15213-csapp.md)）
> - **实验与仿真工具栈**：`C++17` (`std::thread` / `OpenMP`)、Intel `ISPC`（显式 SPMD 硬件 SIMD 向量编译器）、`NVIDIA CUDA`（含完整编程实验参考仓库 [`appleweiping/cs149-parallel`](https://github.com/appleweiping/cs149-parallel)）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：85–110 小时（全套精炼讲义 + 4 个从多核 SIMD、任务图调度一路压榨到 CUDA 光栅化渲染器极限吞吐的经典实验）

## 课程定位：打破“开 16 个线程就能快 16 倍”的天真幻想，真正从微架构晶体管预算理解并行

很多写过 `pthread` 或 `PyTorch` 的工程师对硬件并行抱有一种极其危险的错觉：以为芯片有 16 个核心，开 16 个线程速度就该乘 16；一旦发现程序开满线程不仅没快、反而比单线程还慢了一半，就只能盲目猜是“操作系统线程切换开销太大”。

由 **Kayvon Fatahalian** 教授最初在 CMU 开创（经典课号 **CMU 15-418**）、后携全套精华迁至斯坦福并联手多核处理器奠基人 **Kunle Olukotun** 共同执教的 **Stanford CS 149**，是全世界把**“现代并行微架构硅片硬件物理”与“极致高性能并行编程”缝合得最严丝合缝**的殿堂级名课。

这门课从第一讲开始就把你拉回芯片设计师的视角：**给定固定面积的硅片晶体管预算与功耗墙，我们究竟该拿晶体管去造复杂的乱序超标量分支预测器（压榨指令级并行 ILP），还是砍掉控制逻辑铺满 8/16 路宽的 SIMD 向量算术单元（压榨数据级并行 DLP），还是塞进支持硬件多线程切换（SMT / GPU Warp 零开销上下文切换）的寄存器堆来掩盖几百拍的 DRAM 访存延迟？** 读懂了这套底层账本，无论是做多核 SoC 互连设计、雷达/通信高速 DSP 向量加速，还是手写 CUDA / Triton 底层算子，你都能一眼看穿瓶颈到底卡在算力、一致性流量还是显存带宽上。

---

## 四大硬核微架构与软件优化支柱

### 1. 三种正交的硬件并行维度：超标量 ILP、硬件多线程（SMT）与 SIMD 向量通道（`ISPC`）

在 Assignment 1 中，你会在同一颗现代多核 CPU 上亲手对比三种截然不同的硬件加速机制：

- **指令级并行（Superscalar Out-of-Order ILP）**：硬件在指令窗口内自动挖掘无依赖指令并发执行，但受限于控制流与硅片功耗平方律，单核 IPC 很快撞上天花板；
- **显式 SIMD 单指令多数据流（Intel `ISPC` / AVX2 / AVX-512 / RISC-V Vector `RVV`）**：一套取指译码单元同时广播控制 8 路或 16 路 32-bit 浮点 ALU（Vector Lanes）锁步运算！当代码遇到 `if (x < 0)` 分支发散（Vector Divergence）时，硬件并不会跳转，而是生成**通道掩码寄存器（Lane Execution Mask）**——先让掩码为 1 的通道跑完 `if` 分支（其余通道空转屏蔽写回），再翻转掩码跑 `else` 分支！一旦一个 8 路向量组里哪怕只有 1 个元素走了慢速长循环分支，其余 7 路算力就必须陪着它一起坐牢空等！
- **硬件同时多线程（SMT / Hyper-Threading 与 GPU 延迟隐藏）**：核心不是为了“同时算得更快”，而是在每个核心内复制多套架构寄存器现场；一旦线程 A 遭遇 L3 Cache Miss 要等 250 拍去片外 DRAM 取数，硬件在下一拍**零软件上下文切换开销**直接切去发射线程 B 的就绪指令，把算术单元喂饱！

### 2. 多核缓存一致性协议（MESI Snooping / Directory）与伪共享（False Sharing）惨案

当 8 个 CPU 核心各自拥有私有 L1/L2 D-Cache 并同时读写同一片共享物理内存时，硬件怎样保证核 0 刚改写的值能被核 1 立刻看到？

- **MESI 四态状态机（Modified / Exclusive / Shared / Invalid）**：通过总线侦听（Snooping）或片上目录（Directory）跟踪每一个 **64 字节缓存行（Cache Line）**的独占与共享权限。任何一个核心要想写入某个处于 `Shared` 状态的缓存行，必须先在片上互连网络（NoC / Ring Bus）广播 `Read-For-Ownership (RFO) / Invalidate` 作废消息，强行把其他所有核心里的同名缓存行全部打成 `Invalid`！
- **致命的伪共享（False Sharing）**：如果新手定义一个紧凑全局数组 `int partial_sum[16];` 让线程 `tid` 高频累加 `partial_sum[tid]++`——虽然 16 个线程在逻辑上访问的是**完全互不相干的变量**，但 16 个 4 字节整数刚好全部挤在**同一个 64 字节硬件缓存行**里！结果 16 个核心在纳秒级疯狂互发一致性作废广播，缓存行在多核 L1 之间来回乒乓搬运（Cache-Line Ping-Pong），16 核并行跑得比单核还慢 10 倍！只需改为局部变量寄存器累加最后写回，或用 `alignas(64)` 按缓存行边界填充隔离，吞吐率瞬间飙升数十倍。

### 3. GPU SIMT 微架构深度解剖：Warp 发散、全局访存合并与 32-Bank 共享内存冲突

进入 Assignment 2 & 3（CUDA 并行前缀和 `exclusive_scan` 与分块并行圆片光栅化渲染器），课程彻底剥开了现代 GPU 流式多处理器（SM）的神秘面纱：

- **32 线程锁步束（Warp）与零开销延迟隐藏**：每个 SM 内部驻留多达 64 个活跃 Warp（2,048 个硬件驻留线程寄存器！），Warp 调度器每拍挑一个没有卡在显存读取依赖上的就绪 Warp 发射指令；
- **全局显存合并访问（Global Memory Coalescing）**：一个 Warp 内 32 个连续线程 `tid = 0..31` 在同一拍访问连续对齐的 `data[tid]` 时，硬件内存控制器将其合并为 **1 次 128 字节突发显存事务**；反之若跨步随机离散访问（如结构体内大步长跨跃 AoS 布局，而非数组结构体 SoA 布局），有效显存带宽直接暴跌至峰值的 1/16！
- **片上共享内存（Shared Memory）32-Bank 冲突消除**：GPU 片上高速 SRAM 被物理切分为 32 个独立读写端口的存储体（Bank 0..31，每 4 字节轮换一个 Bank）。如果 32 个线程同时访问步长为 32 个 `float` 的列元素 `tile[threadIdx.x][col]`，32 个请求会同时撞向同一个物理 SRAM Bank，硬件被迫将其**串行化拆成 32 拍顺序执行（32-Way Bank Conflict）**！而在声明二维数组时仅仅多加一列无用填充 `__shared__ float tile[32][32 + 1];` 错开模 32 相位，冲突瞬间归零！

### 4. 工作高效并行算法思维：Blelloch 树状前缀和与任务窃取负载均衡

并行编程绝不是在串行代码外面套一层 `#pragma omp parallel for`。课程教你如何设计 $O(N)$ 工作高效的 **Up-Sweep / Down-Sweep 并行前缀扫描树（Prefix Sum / Scan）**，在 GPU 上把动态可变长输出紧凑过滤（Stream Compaction）转化为无锁无冲突的纯并行计算；并通过工作队列**动态任务窃取（Work Stealing）**解决不均匀图形场景或稀疏矩阵下的长尾负载倾斜。

---

## 动手迷你实验：亲眼见证多核 MESI 伪共享（False Sharing）引发的 8 倍性能雪崩

在任何多核电脑上执行 `g++ -O3 -pthread false_sharing.cpp -o fs && ./fs`，无需任何专业探针，1 秒钟就能在真实硅片上测量到 64 字节缓存行一致性乒乓效应与 `alignas(64)` 硬件对齐修复的震撼对比：

```cpp
// File: false_sharing.cpp  ---  Compile: g++ -O3 -pthread false_sharing.cpp -o fs
#include <chrono>
#include <cstdint>
#include <iostream>
#include <thread>
#include <vector>

constexpr int NUM_THREADS = 4;
constexpr uint64_t ITERS  = 200'000'000ULL;

// BAD: All 4 counters sit inside the SAME 64-byte L1 cache line -> MESI invalidation storm!
struct PackedCounters {
    volatile uint64_t count[NUM_THREADS];
};

// GOOD: Each counter isolated onto its own dedicated 64-byte hardware cache line!
struct alignas(64) PaddedSlot {
    volatile uint64_t value;
    uint8_t pad[64 - sizeof(uint64_t)];
};

template <typename Fn>
double bench_ms(Fn worker_launcher) {
    auto t0 = std::chrono::steady_clock::now();
    worker_launcher();
    auto t1 = std::chrono::steady_clock::now();
    return std::chrono::duration<double, std::milli>(t1 - t0).count();
}

int main() {
    PackedCounters bad{};
    PaddedSlot good[NUM_THREADS]{};

    double t_bad = bench_ms([&]() {
        std::vector<std::thread> pool;
        for (int t = 0; t < NUM_THREADS; ++t) {
            pool.emplace_back([&, t]() {
                for (uint64_t i = 0; i < ITERS; ++i) bad.count[t] += 1;
            });
        }
        for (auto &th : pool) th.join();
    });

    double t_good = bench_ms([&]() {
        std::vector<std::thread> pool;
        for (int t = 0; t < NUM_THREADS; ++t) {
            pool.emplace_back([&, t]() {
                for (uint64_t i = 0; i < ITERS; ++i) good[t].value += 1;
            });
        }
        for (auto &th : pool) th.join();
    });

    std::cout << "False-Sharing Packed (1 cache line) : " << t_bad  << " ms\n";
    std::cout << "Cache-Line Padded (alignas(64))     : " << t_good << " ms\n";
    std::cout << "Hardware Coherence Speedup          : " << (t_bad / t_good) << "x\n";
    return 0;
}
```

---

## 并行系统评测与排障避坑指南

!!! warning "并行加速论文与工程实践中最常见的两个严重误区"
    - **拿未优化的串行烂代码当 `1.0x` 基准刷虚假加速比**：如果你拿一个关了 `-O3`、充斥着冗余内存拷贝的慢速单线程程序当基准，声称“我的 8 核并行代码取得了 15 倍超线性加速”，在严谨的体系结构审稿人眼里是典型的低级错误。**所有并行加速比（Speedup）必须以当前硬件上最优单核（含合理算法与编译器向量化）耗时作为分母！**
    - **撞上 DRAM 带宽墙（Memory-Bandwidth Bound）还继续盲目堆核数**：像向量加法 `C[i] = A[i] + B[i]` 这类每做 1 次浮点加法就要读写 12 字节内存的低算术强度算子，通常开到 4 个核就已经把双通道 DDR4/DDR5 的物理内存带宽彻底吃满（100% 饱和）；此时再从 4 核扩到 32 核，总耗时几乎纹丝不动！动手调优前务必先算 **FLOPs / Byte 算术强度与硬件带宽上限**。

---

## 公开资源与参考仓库

- **Stanford CS 149 官方最新课程主页（含全套精美图解讲义幻灯片与 Assignments 1–4 公开仓库链接）**：<https://gfxcourses.stanford.edu/cs149/>
- **CMU 15-418 姊妹课历史公开视频与讲义档案（Kayvon Fatahalian 经典授课版）**：<https://15418.courses.cs.cmu.edu/>
- **Intel `ISPC` 开源 SPMD SIMD 向量编译器官网**：<https://ispc.github.io/>
- **配套完整编程实验参考与性能剖析仓库（`appleweiping/cs149-parallel`）**：<https://github.com/appleweiping/cs149-parallel>
