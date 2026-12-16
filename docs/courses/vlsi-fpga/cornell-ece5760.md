# Cornell ECE 5760：高级微控制器与 FPGA 片上系统硬件加速

> - **开课院校 / 授课教师**：康奈尔大学（Cornell University） / Bruce Land & V. Hunter Adams
> - **先修要求**：扎实的 Verilog/SystemVerilog 数字设计基础、C 语言嵌入式开发以及常微分方程/信号处理基础
> - **实验与仿真工具栈**：Verilog / SystemVerilog、ModelSim / `Verilator`、Intel Quartus Prime、Terasic DE1-SoC（Cyclone V：双核 ARM Cortex-A9 硬核 HPS + FPGA 可编程逻辑架构）
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：120–150 小时（高强度软硬件协同实验 + 极具创造力的实时物理/信号硬件加速大项目）

## 课程定位：把微分方程与物理世界直接“铸”进硅片并发阵列

如果说 MIT 6.111 教会你如何写出干净合规的工业级 FPGA 接口与流水线，那么康奈尔大学传奇老教授 **Bruce Land**（执教数十载、指导过数百个天马行空硬件作品的硬核极客导师）与 **Hunter Adams** 联袂打造的 **ECE 5760**，则会彻底引爆你对 **FPGA 空间并行计算与软硬件协同片上系统（SoC）** 的想象力。

在这门课里，你不再问“这段算法用 C 语言怎么写循环”，而是问：**“如果我有 80 颗硬件 DSP 乘法器和几百块双端口 SRAM 在同一个纳秒级时钟周期内同时点火，我能不能实时求解十万个网格点的二维声波波动偏微分方程（2D Wave Equation PDE），并把声音以 48 kHz 零抖动实时合成出来？”**

## 核心工程精髓：软硬件边界切割艺术

课程基于经典的异构 SoC 架构（硬核 ARM Linux 处理器 + 高速 AXI 桥接 FPGA 可编程逻辑），重点锤炼四大绝技：

1. **定点算术艺术（Fixed-Point Arithmetic：`s2.15` / `s7.20`）**：在 FPGA 上滥用 IEEE 754 单精度浮点单元会瞬间耗尽逻辑面积并拖垮流水线延迟。Bruce Land 亲自示范如何根据物理变量的动态范围（Dynamic Range）与稳定性精度要求，定制带符号定点格式（如 18-bit 或 27-bit 完美贴合 FPGA 硬核 DSP 乘法器原生位宽），手写防溢出饱和截断与快速移位缩放模块。
2. **直接数字频率合成（DDS）与硬件实时音频/物理仿真**：利用相位累加器查表（Phase Accumulator + Sinc/Sine LUT）与二阶 IIR / 状态空间硬件积分器（欧拉法 / 龙格库塔硬件流水线），在单拍或极少拍内并行更新成百上千个耦合非线性振子、鼓膜网格节点或洛伦兹混沌吸引子。
3. **空间并行度与时间复用折中（Spatial Parallelism vs. Time-Multiplexing）**：当仿真网格超出单周期全并行 DSP 预算时，如何设计深度流水线状态机与双端口 M10K BRAM 乒乓条带划分（Striping），让每一颗硬件乘法器在每个时钟周期都保持 100% 满载吞吐。
4. **ARM HPS 与 FPGA 软硬件总线协同（AXI Bridge & Memory-Mapped Peripherals）**：明确什么任务该交给运行 Linux 与 C 程序的 ARM 硬核（复杂 UI 控制、网络通信、参数配置与非实时调度），什么任务必须卸载（Offload）到 FPGA 硬件加速器中，并通过轻量级/重量级 AXI 总线映射寄存器与共享 DMA 缓冲区实现微秒级低延迟交互。

## 令人叹为观止的经典实验与项目选题

浏览 ECE 5760 公开沉淀了十余年的项目档案库，本身就是一场硬件工程盛宴：

- **Mandelbrot 分形集多核并行硬件渲染加速引擎**：自己定制数十个精简定点迭代计算核阵列，带负载均衡调度器，实现比纯 CPU 快数十倍的实时无级缩放渲染；
- **二维非线性鼓膜/浅水波方程实时有限差分（FDTD）声学合成器**：敲击虚拟鼓面任意坐标，FPGA 每秒完成数千万次网格拉普拉斯算子迭代并直接驱动音频编解码器发声；
- **Boids 鸟群集群仿真、硬件光线追踪器（Ray Tracer）与实时卡尔曼滤波视觉跟踪系统**。

## 自学踩坑指南与本地复现技巧

!!! tip "没有 DE1-SoC 开发板如何复现 ECE 5760 的精华？"
    DE1-SoC（Intel Cyclone V SoC）二手或高校实验室很常见，它的姊妹替代板 **DE10-Nano**（著名的开源复古游戏机 MiSTer FPGA 同款板卡）底层同样是 Cyclone V HPS + FPGA 架构，几乎可以直接无缝运行全部实验！
    
    即便完全没有硬件板卡，ECE 5760 最核心的**定点 PDE/ODE 硬件求解器、DDS 合成器与并行曼德勃罗加速器 RTL** 完全不依赖厂商专有 IP：直接用 `Verilator` 编写 C++ 测试外壳，在 C++ 端调用 `SDL2` 实时渲染 VGA 帧缓冲或把音频采样写入 `.wav` 文件，就能在笔记本上原汁原味复现整套硬件加速算法的定点数收敛与溢出调试过程！

- **定点数调试第一铁律**：千万不要直接上手写定点 Verilog！**永远先用 Python / MATLAB 写一个与硬件位宽逐比特完全一致的定点参考模型（Bit-Accurate Fixed-Point Golden Model）**，确认积分步长与截断舍入不会引发极限环振荡或数值爆炸后，再翻译成 RTL 并与 Python 输出逐拍对拍。

## 公开资源与官方链接

- **Cornell ECE 5760 主课程门户（含全套定点算术/AXI 总线教程及百余个开源带源码历届大项目！）**：<https://people.ece.cornell.edu/land/courses/ece5760/>
- **Hunter Adams 现代课程讲义与实验站点**：<https://vanhunteradams.com/>
- **Bruce Land 康奈尔大学官方完整课堂录像与项目演示频道**：<https://www.youtube.com/@BruceLandCornell>
