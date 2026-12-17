# ETHZ 高级计算机体系结构：乱序微架构、硬件预取与现代内存系统

> - **开课院校 / 授课教师**：苏黎世联邦理工学院（ETH Zürich） / Onur Mutlu（原 CMU 18-740 核心体系演进版）
> - **先修要求**：熟练掌握五级流水线处理器、基础 Cache 组织与 C++ 编程（强烈建议先完成 ETHZ DDCA 或 Cornell ECE 4750）
> - **实验与仿真工具栈**：现代 C++（C++20）、`Ramulator 2.0`（周期精确级开源 DRAM 与内存系统仿真器）、指令/访存轨迹驱动微架构仿真器
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：110–140 小时（约 28 讲高密度前沿微架构讲座 + 5 个基于 `Ramulator 2.0` 与乱序/预取仿真器的研究级实验 + 顶会论文精读）

## 课程定位：击穿“内存墙”，直抵现代高性能处理器与体系结构科研最前线

当你完成了五级顺序流水线与基础阻塞式 Cache 的学习后，如果打开一颗现代苹果 M 系列、AMD Zen 或 Intel Xeon 处理器的芯片版图与性能计数器，你会发现两个颠覆本科直觉的工程现实：

1. **核心内部早已不是顺序五级流水线**：为了在单线程程序中榨干指令级并行度（ILP），前端取指背后立着极其精巧的 **TAGE / 感知机混合分支预测器**，中端通过 **寄存器重命名（RAT）、保留站（Reservation Stations）、重排序缓冲区（ROB）与访存消歧队列（LSQ）** 同时在窗口内乱序追踪数百条飞行指令；
2. **真正卡死全芯片算力与能效的咽喉是“内存墙（Memory Wall）”**：一次片外主存（DRAM）缺失动辄消耗数百个 CPU 时钟周期，且数据在芯片引脚与 DRAM 之间搬运消耗的能量比一次 64 位浮点乘加运算高出两到三个数量级！

苏黎世联邦理工学院 Onur Mutlu 教授主讲的研究生旗舰课 **Computer Architecture（ETHZ 秋季高阶课）**，是目前全球公开资料最完整、直通体系结构顶级会议（ISCA / MICRO / HPCA / ASPLOS）科研前线的高阶微架构课程。它的核心价值在于：**彻底撕开现代乱序超标量核心与物理 DRAM 内存控制器的黑盒，让你用工业界与学术界广泛采用的最新开源周期精确内存仿真器 `Ramulator 2.0` 亲手量化每一个架构设计的性能、公平性与硬件安全代价**。

## 五大核心深水区技术板块

### 1. 超标量乱序执行与精确异常恢复（Tomasulo, RAT, ROB & LSQ）

深入拆解为什么仅有经典 Tomasulo 算法的保留站与公共数据总线（CDB）还造不出商用 CPU：硬件必须结合**物理寄存器堆（PRF）与寄存器别名表（RAT）**彻底消除假数据依赖（WAR / WAW 冒险），并依靠**重排序缓冲区（Reorder Buffer, ROB）**保证指令“乱序发射执行、严格按序提交（In-Order Commit）”——唯有如此，当某条乱序提前算完的指令前面突然爆出除零异常、缺页中断或分支预测失败时，处理器才能精准丢弃推测状态、恢复架构寄存器现场。同时深入剖析最棘手的 **Load-Store Queue（LSQ）内存地址消歧**与推测性 Load 转发回滚机制。

### 2. 现代高准确率分支预测器（Perceptron & TAGE）

超越本科课本里的两比特饱和计数器与基础 GShare，直击现代商用高端 CPU 实装的两大主力流派：

- **感知机分支预测器（Perceptron Predictor，曾实装于 AMD 高性能核心）**：将过去数十次分支跳转历史表示为 $\pm 1$ 向量，在硬件中用极简整数加法点积权重向量 $y = w_0 + \sum x_i w_i$ 捕捉超长全局分支相关性；
- **TAGE（TAgged GEometric History Length）预测器家族**：利用按几何级数增长（如 $L_i = \alpha^i L_1$，从几比特跨度到数百比特历史）的多张带部分标签预测表，通过有用性计数器（Useful Counter）动态分配长历史表项，成为当今指令前端预测准确率的标杆架构。

### 3. 硬件数据预取器设计与污染博弈（Hardware Prefetching）

系统剖析流预取器（Stream / Next-Line）、步长预取器（Stride Prefetcher）、捕获指针追逐不规则模式的 **Markov / 关联预取器** 以及偏移量预取器（Sandbox / Best-Offset Prefetcher）。核心训练你评估预取器的四个正交指标：**覆盖率（Coverage）、准确率（Accuracy）、及时性（Timeliness）**，以及过度激进预取挤占正常缓存行并阻塞内存带宽的负面效应。

### 4. 物理 DRAM 微架构、多核内存控制器调度与近存计算（PIM）

这是 Mutlu 团队享誉全球的看家本领。课程深入 DRAM 阵列物理层，剖析 **Channel → Rank → Bank Group → Bank → Subarray → Mat** 全层级与行缓冲器（Row Buffer）局部性：

- **内存调度策略演进**：为什么经典的 **FR-FCFS（行命中优先、先来先服务）** 策略在多核混跑时会被高行局部性的流式恶意线程“饿死”延迟敏感型交互线程？深入学习批处理感知调度（**PAR-BS**）、线程集群内存调度（**TCM**）以及利用子阵列级并行（**SALP**）掩盖 `tRP` 预充电延迟的微架构改造；
- **内存内计算（Processing-in-Memory, PIM）**：从真实商业近存架构（如 UPMEM DPU、三星 HBM-PIM）到利用三行同时激活模拟电荷共享实现原位按位与/或运算的 **Ambit** 内存内体计算原理。

### 5. DRAM 硬件物理安全：RowHammer 机理与轻量级硬件防御

当攻击程序在单个刷新周期（如 64 ms / 32 ms）内以极高频率反复激活（`ACT` -> `PRE`）同一 DRAM Bank 内的相邻“侵略者行（Aggressor Rows）”数万次时，字线电磁耦合与电荷泄漏会导致物理相邻的“受害者行（Victim Rows）”在从未被访问的情况下发生比特翻转，从而直接提权攻破操作系统页表！课程不仅剖析了从 DDR3/DDR4 到现代 DDR5 片内纠错下的 RowHammer 演进，还带你用硬件计数器算法（如 **PARA** 概率相邻行激活、**Graphene** 紧凑频繁项追踪与 **TRR** 目标行刷新绕过分析）在面积开销极小的约束下构建防御控制器。

## 科研实战工作流：基于 `Ramulator 2.0` 定制内存调度与防御插件

本课的实验已全面拥抱 SAFARI 课题组用现代模块化 C++20 重构的开源内存仿真标准框架 **`Ramulator 2.0`**。你无需从零写繁琐的 DDR5 JEDEC 时序检查器，只需通过清晰的 YAML 架构配置文件组合前端核心轨迹与后端 DDR4/DDR5/HBM3 控制器，并在 C++ 插件接口中专注实现你的调度器或 RowHammer 缓解算法：

```yaml
# Ramulator 2.0 实验配置示例 (ddr5_research_config.yaml)：评估多核争用下的 DDR5 调度与防御插件
Frontend:
  impl: LoadStoreTrace
  path: ./traces/multicore_spec_mix.trace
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
      impl: FRFCFS          # 实验任务：对照并替换为自定义的 BLISS / PAR-BS 公平调度器
    RowPolicy:
      impl: OpenRowPolicy
    plugins:
      - ControllerPlugin:
          impl: PARA        # 挂载概率相邻行激活 RowHammer 硬件缓解插件
          probability_threshold: 0.005
```

```cpp
// Ramulator 2.0 自定义控制器插件核心钩子（C++20 模块化扩展范式）：
// 每当内存控制器向 DRAM 发出一条行激活 (ACT) 命令时自动触发监测
void update(bool request_found, ReqBuffer::iterator& req_it) override {
    if (!request_found) return;
    // 仅拦截实际发往 DRAM 阵列的激活行命令 (ACT)
    if (req_it->command == m_acti_cmd) {
        int bank_id = req_it->addr_vec[m_bank_level];
        int row_id  = req_it->addr_vec[m_row_level];
        // 以极低概率 p 无需存储巨型计数器表，直接向物理相邻行 (row_id +/- 1) 注入预防性刷新请求
        if (m_rng_dist(m_generator) < m_prob_threshold) {
            issue_preventive_neighbor_refresh(bank_id, row_id - 1, row_id + 1);
        }
    }
}
```

## 自学踩坑指南与高效科研入门建议

!!! tip "如何避免在数百篇延伸论文海洋中迷失方向？"
    Mutlu 教授每堂课的 PPT 往往厚达 100–200 页，末尾列出数十篇顶会文献。**最高效的自学姿势是以 5 个编程仿真 Lab 为锚点倒推精读**：

    1. 每周只精读讲义标注为 **Required Reading** 的 1–2 篇奠基性经典论文（例如 Tomasulo 1967 / Smith & Pleszkun 精确异常、Rixner 2000 FR-FCFS、Kim et al. ISCA 2014 RowHammer 开山论文），用三句话写下它的“核心瓶颈观察（Key Observation）→ 硬件微架构机制（Mechanism）→ 面积/延迟开销（Overhead）”；
    2. 立刻编译 `Ramulator 2.0` 跑通对应实验的基准轨迹，画出 IPC（每周期指令数）、最大减速比公平性（Maximum Slowdown）与能耗柱状图——在体系结构领域，**能用干净的周期级仿真数据复现并证伪一个微架构假设，远比泛读五十篇论文更有含金量**。

!!! warning "警惕脱离硬件成本的“纯算法式”架构设计"
    在编写分支预测器、预取器或内存调度器实验时，软件背景学生极易在 C++ 仿真类里随手开一个 `std::unordered_map<uint64_t, Entry>` 存几百万个历史地址。在真实芯片里，**任何需要每拍查找的表结构都对应着极其昂贵的片上 CAM（内容可寻址存储器）或多端口 SRAM 面积与关键路径延迟**！写每一行仿真器状态前，务必先折算你的硬件存储预算（Storage Budget，例如严格限制在 32 KB SRAM 以内，并明确哈希索引位宽与替换策略）。

## 公开资源与开源工具链入口

- **ETHZ SAFARI 高级计算机体系结构官方课程门户（含历年秋季全套讲义 PDF、必读顶会论文清单与全套开源实验指导书）**：<https://safari.ethz.ch/architecture/>（可直接查阅近年完整归档如 <https://safari.ethz.ch/architecture/fall2024/>）
- **Ramulator 2.0 现代模块化开源 DRAM 与内存系统仿真器官方仓库**：<https://github.com/CMU-SAFARI/ramulator2>
- **Onur Mutlu 官方高清课程与前沿研讨会录像频道**：<https://www.youtube.com/@OnurMutluLectures>
- **课程周期级仿真实验参考仓库（缓存、分支预测、硬件预取与 DRAM 内存调度）**：<https://github.com/appleweiping/ethz-computer-architecture>
- **配套经典与进阶参考书**：John L. Hennessy & David A. Patterson, *Computer Architecture: A Quantitative Approach (6th Edition)*；Bruce Jacob, Spencer Ng & David Wang, *Memory Systems: Cache, DRAM, Disk*（深入 DRAM 物理时序与控制器的权威专著）
