# Stanford CS 149 / CMU 15-418: Parallel Computing Architecture & Programming

> - **Institution & Instructors**: Stanford University & Carnegie Mellon University / Kayvon Fatahalian & Kunle Olukotun (Chip-Multiprocessor pioneer, IEEE/ACM Fellow)
> - **Prerequisites**: Solid C/C++ proficiency and single-core CPU/cache fundamentals (complete `UCB CS 61C` or [CMU 15-213 CS:APP](cmu-15213-csapp.md) first)
> - **Lab & Simulation Stack**: `C++17` (`std::thread` / `OpenMP`), Intel `ISPC` (explicit SIMD vector compiler), `NVIDIA CUDA` (complete lab reference repository [`appleweiping/cs149-parallel`](https://github.com/appleweiping/cs149-parallel))
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 85–110 hours (richly illustrated lecture decks + 4 hands-on labs scaling from multicore `ISPC` SIMD and task-graph runtimes to high-throughput `CUDA` prefix-scan & tile renderers)

## Understanding Parallel Silicon From a Transistor & Bandwidth Budget

Developers new to parallel computing routinely assume that spawning 16 threads on a 16-core processor will run 16× faster—and feel baffled when the 16-thread version actually runs *slower* than a single core.

Created at CMU as **15-418** by **Kayvon Fatahalian** and co-taught at Stanford as **CS 149** alongside multicore architecture pioneer **Kunle Olukotun**, this course is a masterclass in **hardware-grounded parallel systems engineering**. From Lecture 1, it frames every software optimization through the physical trade-offs faced by a silicon architect under a fixed die-area and thermal budget: **should we spend transistors on wide out-of-order superscalar branch predictors (chasing Instruction-Level Parallelism), replicate 8- or 16-wide lockstep SIMD vector ALUs (Data-Level Parallelism), or duplicate architectural register files for Simultaneous Multithreading (SMT / GPU warps) to hide 300-cycle DRAM memory latency?**

Once you internalize how SIMD execution masks, MESI cache-coherence traffic, DRAM burst channels, and 32-bank GPU shared SRAM actually behave cycle by cycle, performance bottlenecks across multicore CPUs, DSPs, and GPUs become completely transparent.

---

## Four Core Architectural & Programming Pillars

### 1. Orthogonal Forms of Hardware Parallelism: ILP, Hardware Multithreading & SIMD (`ISPC`)

In Assignment 1, you benchmark and combine three distinct silicon execution mechanisms on the same chip:

- **Superscalar Out-of-Order ILP**: Hardware dynamically extracts independent instructions across a reorder buffer, hitting diminishing returns against power and control complexity walls;
- **Explicit SIMD Vector Lanes (Intel `ISPC` / AVX-512 / RISC-V Vector `RVV`)**: Amortizing one instruction fetch/decode unit across 8 or 16 lockstep 32-bit ALUs. When lanes diverge on `if (x < 0)`, hardware does *not* branch independently—it computes a **per-lane predicate execution mask**, running the `if` body with inactive lanes masked off and then running the `else` body! If 1 lane out of 16 takes a 200-iteration Mandelbrot loop while 15 lanes finish in 5 iterations, 93% of your vector silicon stalls idle;
- **Hardware Multithreading (SMT & GPU Latency Hiding)**: Replicating register contexts on a core does *not* add ALU peak FLOPs—it lets hardware switch in a single clock cycle (zero OS context-switch overhead!) to a ready thread whenever another thread stalls on an L3 cache miss.

### 2. Multicore Cache Coherence (`MESI`) and the False-Sharing Cliff

When 8 cores hold private L1/L2 caches backed by shared DRAM, hardware maintains a single coherent memory image at **64-byte cache-line granularity**:

- **Snooping & Directory-Based `MESI` Protocols**: Tracking `Modified`, `Exclusive`, `Shared`, and `Invalid` permissions per cache line. Before Core 0 can write even a single byte into a `Shared` line, interconnect hardware must broadcast `Invalidate` / `Read-For-Ownership (RFO)` transactions to shoot down copies in Cores 1–7!
- **False Sharing**: Allocating `uint64_t sum[8];` so Thread `t` increments `sum[t]++` places all eight logically independent counters inside the **exact same 64-byte cache line**. Cores 0–7 blast continuous coherence invalidation storms across the interconnect ring/mesh, bouncing the cache line back and forth (**cache-line ping-pong**) and running 5–10× slower than one thread! Accumulating inside a private register or padding slots via `alignas(64)` immediately restores linear scaling.

### 3. GPU SIMT Microarchitecture: Warp Divergence, Coalescing & 32-Bank Shared SRAM

Assignments 2 and 3 move onto `CUDA` GPUs—building work-efficient parallel prefix sums and a high-throughput tile-based circle renderer while accounting for every Streaming Multiprocessor (SM) constraint:

- **32-Thread Lockstep Warps**: SMs schedule dozens of resident 32-thread warps concurrently across a massive on-chip register file to hide off-chip GDDR/HBM latency;
- **Global Memory Coalescing**: Adjacent threads `tid = 0..31` reading contiguous `float` addresses coalesce into a single 128-byte DRAM burst transaction (Structure-of-Arrays, **SoA**), whereas strided Array-of-Structures (**AoS**) gathers waste up to 90% of memory bus bandwidth;
- **32-Bank Shared Memory Conflicts**: GPU on-chip shared SRAM is partitioned into 32 independent 4-byte-wide SRAM banks. If all 32 threads in a warp access column stride-32 addresses (`tile[threadIdx.x][col]`), all 32 requests collide on the exact same physical SRAM bank—forcing hardware to serialize access over **32 cycles**! Declaring `__shared__ float tile[32][32 + 1];` shifts row offsets by one bank, eliminating bank conflicts completely.

### 4. Work-Efficient Parallel Algorithms & Dynamic Work-Stealing

Parallelism requires algorithmic redesign: replacing inherently sequential prefix dependencies with $O(N)$ **Blelloch Up-Sweep / Down-Sweep prefix-scan trees** for lock-free stream compaction, and replacing static spatial partitioning with **dynamic work-stealing queues** whenever irregular workloads skew thread execution times.

---

## Hands-On Mini-Lab: Measuring an 8× Multicore `MESI` False-Sharing Slowdown in C++

Compile and run `g++ -O3 -pthread false_sharing.cpp -o fs && ./fs` on any multicore laptop to measure real hardware coherence invalidation traffic versus `alignas(64)` cache-line isolation in under two seconds:

```cpp
// File: false_sharing.cpp  ---  Compile: g++ -O3 -pthread false_sharing.cpp -o fs
#include <chrono>
#include <cstdint>
#include <iostream>
#include <thread>
#include <vector>

constexpr int NUM_THREADS = 4;
constexpr uint64_t ITERS  = 200'000'000ULL;

// BAD: All 4 counters pack into ONE 64-byte L1 cache line -> MESI invalidation ping-pong!
struct PackedCounters {
    volatile uint64_t count[NUM_THREADS];
};

// GOOD: Each counter isolated onto its own dedicated 64-byte hardware cache line!
struct alignas(64) PaddedSlot {
    volatile uint64_t value;
    uint8_t pad[64 - sizeof(uint64_t)];
};

template <typename Fn>
double bench_ms(Fn launch) {
    auto t0 = std::chrono::steady_clock::now();
    launch();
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

## Parallel Benchmarking & Architecture Pitfalls

!!! warning "Two Classic Mistakes in Parallel Performance Engineering"
    - **Benchmarking Against an Unoptimized `1.0x` Serial Strawman**: Reporting "14× speedup on 8 cores" against an `-O0` unvectorized serial baseline with redundant allocations is meaningless. True parallel speedup is always measured against the **fastest single-core algorithm compiled with `-O3` and vector extensions**.
    - **Throwing More Cores at a Memory-Bandwidth-Saturated Kernel**: Streaming kernels with low arithmetic intensity (like `SAXPY` $y_i = a x_i + y_i$: 2 FLOPs per 12 bytes transferred) saturate dual-channel DRAM bandwidth using just 3–4 CPU cores. Scaling from 4 to 32 cores yields zero speedup until you fuse operators in on-chip SRAM to cut off-chip traffic!

---

## Public Resources & Reference Repositories

- **Official Stanford CS 149 Course Portal (complete illustrated slide decks & Assignments 1–4 starter repos)**: <https://gfxcourses.stanford.edu/cs149/>
- **CMU 15-418 Companion Archive (Kayvon Fatahalian full lecture videos & readings)**: <https://15418.courses.cs.cmu.edu/>
- **Intel `ISPC` Open-Source SPMD Vector Compiler**: <https://ispc.github.io/>
- **Complete Lab Reference Implementations & Profiling Notes (`appleweiping/cs149-parallel`)**: <https://github.com/appleweiping/cs149-parallel>
