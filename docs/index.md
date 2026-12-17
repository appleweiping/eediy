# 前言

<p align="center">
  <img class="ee-home-mark" src="assets/images/eediy-mark.png" alt="EEDIY Logo" width="220" height="220">
</p>

如果你读过北大的 [CS自学指南 (csdiy.wiki)](https://csdiy.wiki/)，一定会感慨：为什么计算机科学有如此清晰、硬核、靠一台笔记本就能刷穿世界名校 Lab 的路线图，而**电子与计算机工程（Electrical & Computer Engineering, EE / ECE）**却很少有一份真正能落地的自学指南？

过去最大的阻碍在于**工具与硬件门槛**：在传统高校教学里，学模拟集成电路要连进学院服务器开昂贵的 Cadence Virtuoso 与商业闭源 PDK；学数字芯片后端要用 Synopsys VCS / Design Compiler / IC Compiler；做信号、射频与电路实验要守着上万元的示波器、矢量网络分析仪和信号发生器。脱离了学校的机房和实验台，网上的公开课往往沦为“只看视频不做实验”的纸上谈兵。

**但在今天，这道墙已经被开源芯片与现代仿真生态彻底打破了：**

- **模拟与混合信号 IC**：借助 Google 与 SkyWater 开源的 **SKY130 (130 nm CMOS) 真实制造工艺库**，配合 [`xschem` + `ngspice`](tools/analog-spice-sky130.md) 与现代 **$g_m/I_D$ 查表设计法**，你可以直接在个人电脑上完成带隙基准、折叠共源共栅运放、比较器的前仿真、45-corner PVT 工艺角扫描与蒙特卡洛失配分析。
- **数字系统、体系结构与开源流片**：借助 [`Verilator` + `GTKWave`](tools/digital-rtl-openroad.md) 可以跑出比传统商业仿真器还快的周期精确 SystemVerilog 仿真；借助 **`Yosys` + `OpenROAD` + `KLayout`** 与 **TinyTapeout**，个人学习者花几百元人民币就能把自己写的 RISC-V 核或硬件加速器真正送到晶圆厂流片并拿回实体芯片。
- **PCB、嵌入式与信号射频实验**：[`KiCad`](tools/pcb-bench-embedded.md) 已成为媲美商业 EDA 的开源多层板设计标准；配合百元级逻辑分析仪、NanoVNA 矢网、RTL-SDR 软件无线电棒，以及 [`Python` / `GNU Radio` / `ROS 2` / `Drake`](tools/scientific-sdr-robotics.md)，90% 的本科核心实验都能在书桌上闭环验证。

---

## 本指南的选课铁律

市面上不缺把几百门 MOOC 链接堆在一起的“收藏夹”，缺的是**替自学者踩过坑之后的严选**。EEDIY 严格遵循三条收录标准：

1. **绝不收录没有公开材料的“空壳名校课”**：无论一门课名气多大，如果它的讲义、视频、作业全部锁在校内 Canvas / CalNet 后面，本指南一律剔除，绝不用空洞的课程大纲充数。本指南精选的 **38 门课程**全部具备**公开完整的授课视频或高质量讲义 + 可独立完成的作业 / 仿真 / 代码实验**。
2. **理论直觉与工程手感并重**：EE 最怕陷进繁琐的代数泥潭却看不见物理图像。我们优先挑选那些大师级讲授者——如模拟电路界的 **Behzad Razavi (UCLA)** 与 **Ali Hajimiri (Caltech)**、现代 $g_m/I_D$ 方法学的 **Boris Murmann (Stanford)**、信号处理的 **Alan Oppenheim (MIT)** 与 **Miki Lustig (UC Berkeley)**、计算机体系结构的 **Onur Mutlu (ETH Zurich)** 与 **Christopher Batten (Cornell)**、欠驱动机器人的 **Russ Tedrake (MIT)**、电力电子的 **Robert Erickson (CU Boulder)**。
3. **每门课都配齐“开源平替实验方案”**：原课程如果使用了校内闭源商业软件或停产实验箱，我们都在课程页的**「自学实验攻略与避坑指南」**里给出了可直接运行的开源工具链替代路线，并在多门核心课下附上了经过实测验证的参考实验代码仓库。

---

## 如何使用本指南

每门课程页面顶部都采用与 `csdiy.wiki` 一致的速览卡片，标明**开课院校与讲授者、硬性先修要求、实验与仿真工具栈、难度星级（🌟）与预计投入学时**：

- **第一步 — 先配齐吃饭的家伙**：花一个周末通读 **[必学工具与开源芯片栈](tools/index.md)**，把 `LTspice` / `ngspice`、`Verilator` + `GTKWave`、`Python` 科学计算栈装好跑通第一个波形。EE 不看波形就像写代码不编译，永远只是幻觉。
- **第二步 — 选定主干与一条专精分支**：电子工程分支极广（芯片、硬件、通信、控制横跨数个物理尺度），**千万不要试图把 38 门课从头到尾全刷完**。请打开 **[EE 学习规划与路线图](roadmap.md)**，打牢公共底盘（线性代数、微分方程、电路、信号与数字逻辑）后，从**模拟/射频 IC、数字体系结构与 VLSI、信号通信与控制机器人、嵌入式与电力电子**四条主线里选定 1–2 条打穿。
- **第三步 — 教材与课程互补**：很多公开课视频重在物理直觉，严谨的定理与工程查表细节仍需经典教材支撑，选书前可对照 **[好书推荐](books.md)**。

!!! tip "中英双语切换 / Bilingual Reading"
    点击页面右上角导航栏的语言图标即可在 **简体中文** 与 **[English](en/index.md)** 之间无缝切换对应页面。仓库完全开源在 [github.com/appleweiping/eediy](https://github.com/appleweiping/eediy)，欢迎提交 Issue 或 PR 分享你的实验仓库与勘误。
