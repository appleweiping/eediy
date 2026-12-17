# 前言

<p align="center">
  <img class="ee-hero-banner" src="assets/images/eediy-hero.svg" alt="EEDIY · 电子与计算机工程自学指南" width="720">
</p>

**🚀 最新更新：全书重构至 17 大专业章节、95 门严选公开课与 14 篇 EE 工具/流片指南（中英双语独立检索），新增 [分人群使用指南](guide.md)、[混合信号 IC](courses/mixed-signal-ic/index.md)、[EDA 与形式化验证](courses/eda-verification/index.md)、[高速硬件 SI/PI](courses/pcb-highspeed-hw/index.md) 与 [电机 FOC / 宽禁带电源](courses/power-energy/index.md)。**

这是一本电子工程与计算机工程（Electrical & Computer Engineering, EE / ECE）的自学指南，也是一份写给所有不甘心把硬件与芯片课学成“期末背公式”的同学们的实操笔记。

读过北大 [CS自学指南 (`csdiy.wiki`)](https://csdiy.wiki/) 的同学大概都有过同一种触动：在计算机科学里，只要有一台普通笔记本电脑，你就可以跟着 UC Berkeley 的 CS 61A/B/C 写解释器和 RISC-V 流水线，跟着 MIT 6.1810 改 `xv6` 内核，跟着 CMU 15-445 写数据库存储引擎——所有讲义、代码框架与自动评测脚本全公开，学完一门课，手里就留下一个实打实跑得通的几千行工程。

但回到电子与计算机工程（EE / ECE），很多人的大学前两年却是另一种体验。

---

## 为什么自学 EE 曾经那么痛苦？

刚接触电路、模电、信号和数字逻辑时，我最深的挫败感来自**“纸面推导”和“真实物理系统”之间的断层**。

课堂上花两周背熟了基尔霍夫方程、小信号混合 $\pi$ 模型手算公式和拉普拉斯变换表，一到自己搭电路或写硬件代码就处处碰壁：算出来的放大器静态工作点放进 `130 nm` 真实工艺模型里偏差两倍以上，运放接上一小段同轴电缆输出就开始几兆赫兹自激振荡，自己写的 Verilog 状态机在仿真波形里看着全对、烧进 FPGA 板子却因为跨时钟域亚稳态每隔几秒死机一次。

更现实的阻碍是**工具链与实验台门槛**：在传统高校培养体系里，学模拟芯片要连进学院服务器开商业闭源的 Cadence Virtuoso 和受 NDA 保密的晶圆厂 PDK；学数字芯片综合与布局布线要用昂贵的 Synopsys / Cadence 工具链；做射频、电磁和自动控制实验要排队等实验室的矢量网络分析仪、示波器和电机台架。一旦离开学校机房，网上的公开课视频很容易沦为“只看不练”的催眠曲。

转机发生在两件事交汇之后：一是真正刷进海外与国内开源化程度极高的硬核工程课——比如第一次在 [UCB EECS 16A/B](courses/circuits/ucb-ee16ab.md) 里用自己搭的麦克风阵列和线性代数最小二乘跑通声源定位，第一次在 [ETHZ DDCA](courses/digital-arch/ethz-ddca.md) 和 [一生一芯 (YSYX)](courses/vlsi-fpga/ysyx-oscpu.md) 里看着自己写的 RISC-V 处理器通过差分测试跑起 C 程序，第一次在 [Stanford EE 214B](courses/analog-ic/stanford-ee214b.md) 里放下早已在纳米工艺失效的手算平方律、用 Python 生成 $g_m/I_D$ 查找表一次命中五项运放指标；二是**近几年开源芯片与低成本桌面仪器生态的成熟**，彻底推倒了横在自学者面前的那堵墙：

- **模拟与混合信号 IC**：借助 Google 与 SkyWater 开源的真实可制造 **SKY130 (130 nm CMOS)** 与 IHP **SG13G2 (130 nm SiGe BiCMOS)** 工艺库，配合 [`xschem` + `ngspice` + `KLayout`](tools/analog-spice-sky130.md)，个人电脑就能跑通从原理图、45-corner PVT 工艺角、蒙特卡洛失配到版图 DRC/LVS/寄生参数提取后仿真的完整闭环。
- **数字体系结构、EDA 验证与真实流片**：[`Verilator` + `Cocotb`](tools/digital-verilator-cocotb.md) 让 RTL 仿真拥有接近现代软件单测的开发体验；[`SymbiYosys`](tools/formal-symbiyosys.md) 能在几十秒内用数学归纳法证明你的总线握手绝无死锁；而借助 [`Yosys` + `OpenROAD` + `TinyTapeout`](tools/digital-rtl-openroad.md)，花几百元人民币就能把自己设计的 GDSII 版图真正送上晶圆厂多项目晶圆（MPW）流片并拿回焊接好的实体芯片。
- **板级硬件、射频微波、信号与机器人**：[`KiCad`](tools/pcb-bench-embedded.md) 配合国内成熟的四层阻抗板打样生态，加上百元级 USB 逻辑分析仪、[`NanoVNA` 矢量网络分析仪](tools/bench-debugging.md)、[`RTL-SDR` / `PlutoSDR`](tools/scientific-sdr-robotics.md) 以及开源三维电磁场求解器 [`openEMS` / `scikit-rf` / `FEMM`](tools/open-em-rf-femm.md)，九成以上的本科与研究生核心实验都能在宿舍或家里的书桌上复现。

---

## 本书包含什么，以及三条选课铁律

市面上不缺把几百个 MOOC 链接堆在一起的资源收藏夹，缺的是**替后来者踩过坑之后的取舍与实验落地路线**。全书目前包含以下模块：

1. **[如何使用本书](guide.md)**：针对「低年级科班打底」「CS/物理跨专业转芯片硬件」「半年求职突击」「本科进组做 IC/EDA/系统/机器人科研」四类人群，给出按学期拆解的选课处方。
2. **[EE 学习规划与全景路线图](roadmap.md)**：用依赖拓扑图梳理公共数理电路底盘与四大专精主线之间的先修耦合关系，帮你避开盲目刷课的弯路。
3. **[必学工具与开源芯片栈（14 篇）](tools/index.md)**：从 WSL2/Docker EDA 容器、SPICE 不收敛排障、开源模拟/数字流片、形式化验证、Datasheet 十分钟拆解法、桌面示波器接地环路排障，一路讲到 `ISSCC/DAC/JSSC` 文献检索与 `LaTeX + CircuiTikZ + WaveDrom` 论文电路时序绘图。
4. **[好书推荐](books.md)**：如果你觉得某门课像天书，很多时候不是你笨，而是手头那本教材抽掉了全部物理直觉。这里按 17 个方向挑出真正值得反复翻阅的经典教材与工程手册。
5. **17 大专业章节与 95 门严选公开课**：每个章节首页均设有**横向选课对比导读页**（点击左侧章节名即可查看同方向课程对比表与精简选课建议）。收录课程严格遵守三条铁律：
   - **绝不收录无材料的“空壳名校课”**：无论课程名头多响，只要讲义、视频和实验说明全部锁在校内内网后面，一律剔除。书中 95 门课全部具备公开完整的视频或讲义，以及可独立动手的实验/作业体系。
   - **物理直觉与工程闭环并重**：优先挑选既讲透物理本质（如 Razavi、Hajimiri、Murmann、Mutlu、Oppenheim、Boyd、Tedrake、Erickson 等学者主讲课程），又逼着你看波形、调代码、查时序的硬核课程。
   - **每门课必给开源/桌面实验平替方案与防失联资源**：原课若依赖校内昂贵软件或停产实验箱，书中均给出开源工具链替代路线，并在每课底部汇总官方入口、归档镜像及经实测可访问的开源实验参考仓库。

!!! tip "中英双语独立检索与开源共建"
    点击右上角翻译图标即可在 **简体中文** 与 **English** 对应页面之间一键直切（两个语种的站内搜索索引完全独立，互不干扰）。如果你做完了某门课的实验、发现了失效链接或希望补充新课，非常欢迎前往 GitHub 仓库 [appleweiping/eediy](https://github.com/appleweiping/eediy) 提交 Issue、PR 或在 Discussions 交流心得。
