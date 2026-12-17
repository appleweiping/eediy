# ETHZ Graduate Computer Architecture: Out-of-Order Cores, Prefetching & DRAM Systems

> - **Institution & Instructors**: ETH Zürich / Onur Mutlu (evolved from CMU 18-740 flagship graduate architecture curriculum)
> - **Prerequisites**: Strong command of 5-stage pipelined processors, cache hierarchies, and modern C++ programming (complete ETHZ DDCA or Cornell ECE 4750 first)
> - **Lab & Simulation Stack**: Modern C++ (C++20), `Ramulator 2.0` (open-source cycle-accurate DRAM & memory-system simulator), trace-driven out-of-order/prefetching architectural simulators
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 110–140 hours (~28 research-depth lectures + 5 C++ microarchitecture & `Ramulator 2.0` simulation labs + foundational ISCA/MICRO paper critiques)

## Why This Course Defines the Modern Microarchitecture & Memory Frontier

Once you finish building an in-order 5-stage RISC-V processor and a basic blocking L1 cache, inspecting the die floorplan and hardware performance counters of an Apple M-series, AMD Zen, or Intel Xeon chip reveals two realities that dominate modern computer engineering:

1. **High-Performance Cores Are Deeply Out-of-Order Speculative Engines**: Extracting instruction-level parallelism (ILP) from complex software demands **TAGE and Perceptron branch predictors** feeding wide front-ends, backed by **Register Alias Tables (RAT), Physical Register Files (PRF), Reservation Stations, Reorder Buffers (ROB), and Load-Store Queues (LSQ)** tracking hundreds of speculative instructions simultaneously.
2. **The Memory Wall Dominates Both Performance and Energy**: Servicing a single off-chip DRAM miss stalls a multi-gigahertz core for hundreds of clock cycles, and moving 64 bytes across off-chip DDR/HBM channels burns two to three orders of magnitude more energy than executing a 64-bit floating-point multiply-accumulate inside the ALU.

Taught at ETH Zürich by Professor Onur Mutlu, **Graduate Computer Architecture** is the most comprehensive, research-connected advanced architecture course publicly available worldwide. It tears open commercial out-of-order execution engines, hardware prefetchers, and physical DRAM controllers—putting the open-source **`Ramulator 2.0`** simulator directly into your hands to run publication-grade memory scheduling, QoS fairness, and hardware security experiments.

## Five Research-Depth Technical Pillars

### 1. Superscalar Out-of-Order Execution & Precise Exceptions (Tomasulo, RAT, ROB & LSQ)

Dissects why classic 1967 Tomasulo reservation stations and a Common Data Bus (CDB) alone are insufficient for real microprocessors: modern cores pair explicit **Register Renaming (RAT + PRF)** to eliminate false WAR/WAW register dependencies with a circular **Reorder Buffer (ROB)** enforcing **out-of-order execution with strict in-order architectural retirement**. That invariant guarantees precise state recovery whenever an older instruction triggers a page fault or branch misprediction. Lectures also tackle the hardest block inside any OoO core: **Load-Store Queue (LSQ) memory address disambiguation**, store-to-load forwarding, and speculative load replay.

### 2. High-Accuracy Branch Prediction (Perceptron & TAGE)

Moves far past textbook 2-bit saturating counters into the predictors deployed inside modern commercial silicon:

- **Perceptron Branch Predictors** (deployed in commercial AMD architectures): Representing dozens of recent global branch outcomes as bipolar $\pm 1$ vectors and computing fast integer dot products $y = w_0 + \sum x_i w_i$ in hardware to exploit long-distance correlations without exponential table growth;
- **TAGE (TAgged GEometric History Length)**: Indexing multiple partially tagged predictor banks using geometrically increasing global history lengths ($L_i = \alpha^i L_1$, spanning from a few branches out to hundreds) arbitrated by usefulness counters—the accuracy benchmark of contemporary CPU front-ends.

### 3. Hardware Data Prefetchers & Cache-Pollution Tradeoffs

Covers stream/stride prefetchers, pointer-chasing **Markov correlation prefetchers**, Best-Offset prefetchers, and runahead execution. You learn to evaluate prefetchers across four competing axes—**Coverage, Accuracy, Timeliness, and Bandwidth/Cache Pollution**—and design dynamic throttling controllers that prevent aggressive prefetch streams from evicting hot demand lines.

### 4. Physical DRAM Internals, Multicore Memory Scheduling & Processing-in-Memory (PIM)

This is the SAFARI group's signature domain. You trace memory requests down through **Channel → Rank → Bank Group → Bank → Subarray → Mat** and sense-amplifier row buffers:

- **Memory Controller Scheduling**: Why standard **FR-FCFS (First-Ready, First-Come-First-Served)** maximizes row-buffer hit rate yet allows streaming bandwidth hogs to starve latency-sensitive threads on multicore SoCs—motivating **PAR-BS** (Parallelism-Aware Batch Scheduling), **TCM** (Thread Cluster Memory Scheduling), **BLISS**, and **Subarray-Level Parallelism (SALP)** to hide `tRP` precharge latency;
- **Processing-in-Memory (PIM)**: Contrasting near-bank compute architectures (UPMEM DPUs, HBM-PIM) against bulk analog in-DRAM bitwise execution (**Ambit** triple-row activation charge sharing).

### 5. DRAM Physical Security: RowHammer Physics & Low-Overhead Mitigations

Repeatedly activating and precharging (`ACT` → `PRE`) aggressor DRAM rows tens of thousands of times within a 32 ms / 64 ms refresh window induces electromagnetic wordline coupling that flips bits inside physically adjacent, unaccessed **victim rows**—enabling unprivileged processes to corrupt OS page tables. You study RowHammer scaling into modern DDR5 on-die ECC chips and implement hardware defenses such as **PARA** (Probabilistic Adjacent Row Activation), **Graphene** Misra-Gries frequent-item tracking, and **TRR** (Target Row Refresh) security analysis under tight SRAM area budgets.

## Hands-On Research Workflow with Open-Source `Ramulator 2.0`

Course labs run on **`Ramulator 2.0`**, CMU/ETHZ SAFARI's modular C++20 cycle-accurate DRAM simulator supporting DDR4, DDR5, LPDDR5, GDDR6, and HBM3 JEDEC state machines out of the box. You compose experiments declaratively via YAML and plug in custom C++20 schedulers or RowHammer trackers cleanly:

```yaml
# Ramulator 2.0 experiment config (ddr5_multicore_lab.yaml): DDR5 scheduling + RowHammer defense
Frontend:
  impl: LoadStoreTrace
  path: ./traces/multicore_workload_mix.trace
  clock_ratio: 4

MemorySystem:
  impl: GenericDRAM
  clock_ratio: 3
  DRAM:
    impl: DDR5
    org:
      preset: DDR5_16Gb_x8
      channel: 1
      rank: 2
    timing:
      preset: DDR5_4800B
  Controller:
    impl: Generic
    Scheduler:
      impl: FRFCFS          # Lab experiment: benchmark FRFCFS against custom BLISS / PAR-BS
    RowPolicy:
      impl: OpenRowPolicy
    plugins:
      - ControllerPlugin:
          impl: PARA        # Attach stateless probabilistic RowHammer neighbor-refresh plugin
          probability_threshold: 0.005
```

```cpp
// Ramulator 2.0 custom ControllerPlugin hook (modular C++20 extension idiom):
// Invoked every memory-controller cycle whenever a DRAM command is scheduled
void update(bool request_found, ReqBuffer::iterator& req_it) override {
    if (!request_found) return;
    // Intercept row-activate (ACT) commands dispatched to the physical DRAM bank
    if (req_it->command == m_acti_cmd) {
        int bank_id = req_it->addr_vec[m_bank_level];
        int row_id  = req_it->addr_vec[m_row_level];
        // Stateless PARA defense: refresh physical neighbors (row_id +/- 1) with small probability p
        if (m_uniform_dist(m_rng) < m_prob_threshold) {
            enqueue_preventive_victim_refresh(bank_id, row_id - 1, row_id + 1);
        }
    }
}
```

## Self-Study Pacing & Hardware-Realism Discipline

!!! tip "Anchor Your Paper Reading Around the 5 Simulation Labs"
    Mutlu's slide decks regularly span 120+ slides and cite dozens of papers per lecture. **Do not try to read every supplementary paper before writing code.** Read the 1–2 marked **Required Readings** per topic (e.g., Smith & Pleszkun on precise exceptions, Rixner ISCA 2000 on FR-FCFS, Kim et al. ISCA 2014 on RowHammer), summarize each paper's *Bottleneck → Hardware Mechanism → Area/Power Overhead* in five bullet points, and immediately test those ideas inside `Ramulator 2.0`.

!!! warning "Never Write Unbounded `std::unordered_map` Tables in Architectural Simulators"
    The classic mistake software engineers make in architecture labs is instantiating unconstrained C++ hash maps storing millions of 64-bit addresses inside a prefetcher or scheduler. On real silicon, **every per-cycle lookup table costs precious multi-ported SRAM or CAM area and critical-path wire delay**. Always size your simulator data structures strictly to realistic hardware bit budgets (e.g., a 16 KB indexed SRAM array with explicit tag width and replacement policy).

## Public Resources & Open-Source Simulation Stack

- **ETHZ SAFARI Graduate Computer Architecture Official Portal (complete Fall slide PDFs, required paper lists & open lab handouts)**: <https://safari.ethz.ch/architecture/> (see recent full archives such as <https://safari.ethz.ch/architecture/fall2024/>)
- **Ramulator 2.0 Modular Cycle-Accurate DRAM Simulator Repository**: <https://github.com/CMU-SAFARI/ramulator2>
- **Onur Mutlu Official Graduate Lecture & Seminar Recordings**: <https://www.youtube.com/@OnurMutluLectures>
- **Simulator-Based Architecture Labs Reference Repository (Caching, Branch Prediction, Prefetching & Memory Scheduling)**: <https://github.com/appleweiping/ethz-computer-architecture>
- **Recommended Companion Books**: John L. Hennessy & David A. Patterson, *Computer Architecture: A Quantitative Approach (6th Edition)*; Bruce Jacob, Spencer Ng & David Wang, *Memory Systems: Cache, DRAM, Disk*
