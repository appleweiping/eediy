# Zero to ASIC & TinyTapeout：开源 RTL-to-GDSII 数字芯片流片实战

> - **开课院校 / 授课教师**：开源芯片社区（Zero to ASIC Course & TinyTapeout） / Matt Venn 等资深开源硅片工程师
> - **先修要求**：掌握可综合 Verilog / SystemVerilog 设计与 `Verilator` / `cocotb` 自校验仿真基础
> - **实验与仿真工具栈**：`Yosys`（逻辑综合）、`OpenROAD` / `LibreLane`（原 OpenLane 2 自动布局布线）、`OpenSTA`（静态时序签核）、`Magic` / `KLayout`（物理版图与 DRC/LVS 验证）、`SkyWater SKY130` / `IHP SG13G2` 开源 PDK
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：50–80 小时（从本地跑通全开源 RTL-to-GDSII 物理实现，到提交真实多项目晶圆流片并编写门级网表后仿测试）

## 课程定位：打破四十年的 EDA 围墙，让自学者亲手摸到自己设计的真实硅片！

在过去四十年里，“把一行自己写的 Verilog 变成晶圆厂光刻出来的真实硅片（ASIC Tapeout）”是全世界极少数顶尖高校微电子实验室与芯片巨头才能触碰的特权——动辄数十万美元的商业 EDA 许可证、严苛的晶圆厂 NDA 保密协议以及高昂的 MPW（多项目晶圆）席位费将所有独立学习者拒之门外。

2020 年 Google 与 SkyWater 晶圆厂开源 **SKY130（130nm 真实可制造工艺设计套件 PDK）**，随后欧洲 IHP 微电子研究所开源更先进的 **SG13G2（130nm SiGe BiCMOS 工艺）**，配合 **Yosys + OpenROAD** 开源数字后端工具链与 Matt Venn 发起的 **TinyTapeout** 共享多项目晶圆计划，彻底改写了电子工程教育的历史：**现在，任何一个自学者都可以在自己的 Linux 笔记本上跑通从 RTL 到 GDSII 版图的完整工业签核（Signoff）流程，甚至仅花几十到一两百美元就能把自己的 RISC-V 微核、DSP 滤波器或复古音频合成器真正流片回焊接好的开发板上电测试！**

## 亲手走完完整的 RTL-to-GDSII 数字后端八步流水线

通过 **LibreLane**（OpenLane 的现代化架构继任者，底层编排 OpenROAD 工具集）与 Matt Venn 的实战教程，你将把抽象代码一步步转化为纳米级多边形物理几何版图：

1. **逻辑综合（Logic Synthesis — `Yosys` + `ABC`）**：将行为级 SystemVerilog 解析映射为目标开源 PDK（如 `sky130_fd_sc_hd` 高密度标准单元库）中的具体与非门、多路器与扫描链 D 触发器网表。
2. **版图规划与电源网络生成（Floorplanning & PDN — `OpenROAD`）**：确定芯片核心面积（Die / Core Area）、引脚排布位置（IO Placement）、宏单元摆放，并铺设纵横交错的多层金属电源环与电源条带（Power Straps），防止压降（IR Drop）烧毁或拖慢局部逻辑。
3. **全局与详细布局（Global & Detailed Placement）**：将数千乃至数万颗标准单元合法摆放到供电行（Site Rows）上，插入衬底偏置 Tap Cells 与去耦电容单元（Decap），并在拥塞区与连线长度之间做数学优化。
4. **时钟树综合（Clock Tree Synthesis, CTS — `TritonCTS`）**：构建平衡的 H 树或对称缓冲器网络，将时钟偏斜（Clock Skew）与插入延迟压缩到最小，随后针对生成后的真实时钟树立即执行保持时间违例（Hold Violation）缓冲器自动插补。
5. **全局与详细布线（Global & Detailed Routing — `FastRoute` & `TritonRoute`）**：在 `met1`–`met5` 多层金属布线网格与通孔（Via）之间为成千上万根信号线寻路，同时插入天线效应保护二极管（Antenna Diodes）防止等离子刻蚀电荷击穿栅氧化层。
6. **寄生参数提取与多工艺角静态时序签核（RC Extraction & Multi-Corner STA — `OpenSTA`）**：提取金属连线真实寄生电阻电容（SPEF），在 **Slow-Slow（高温低压，严查 Setup）** 与 **Fast-Fast（低温高压，严查 Hold）** 等多个 PVT 工艺角下验证时序裕量（Slack $\ge 0$）。
7. **物理验证与版图流片导出（DRC / LVS Signoff — `Magic` & `KLayout`）**：检查所有金属线宽、间距、包边是否 100% 符合晶圆厂设计规则检查（DRC Zero Violations），确认版图提取电路与综合网表完全一致（LVS Clean），最终导出可交付代工厂光刻制版的 `.gds` / `.oas` 文件，并在 `KLayout` 或 TinyTapeout 3D GDS Viewer 中欣赏你亲手打造的芯片三维金属层结构！

## 流片前生死攸关的工程铁律（第一次流片最容易翻车的地方）

!!! danger "硅片没有 `Ctrl+Z`——流片签核前必须死磕的三道关卡"
    1. **严防 `X` 态（未初始化寄存器）传染整颗芯片**：FPGA 上电时配置比特流会自动把所有寄存器清零，很多初学者因此养成了漏写复位逻辑的恶习。**真实 ASIC 上电瞬间所有触发器处于完全随机状态！** 必须在**门级网表后仿真（Gate-Level Simulation, GLS，带标准单元功能/时序模型）**中验证硬复位引脚能在几个周期内把所有控制状态机和计数器干净确定地拉回初始态。
    2. **面积与引脚预算下的极致精简微架构**：TinyTapeout 单个标准 Tile 面积约为 $160 \times 100\,\mu\text{m}^2$（约可容纳 1,000 个左右 D 触发器或数千组合逻辑门），输入输出引脚极为珍贵。你会切身体会到把 32 位全并行乘法器改成串行移位加法器、把片上大数组外移到 QSPI PSRAM 所带来的巨大面积收益！
    3. **异步外部引脚一律双触发器同步**：所有来自芯片管脚外部的按键、SPI/UART 输入相对于片内时钟都是异步信号，进入状态机前必须经过两级同步触发器，并在 SDC 约束中正确配置输入/输出延迟（`set_input_delay` / `set_output_delay`）。

## 公开资源与开源工具链入口

- **TinyTapeout 官方网站（免费在线工作坊教程、GitHub Actions 云端一键生成 GDSII 与低成本 MPW 流片通道）**：<https://tinytapeout.com/>
- **Zero to ASIC Course 主页（Matt Venn 开源芯片访谈与深度博客）**：<https://zerotoasiccourse.com/>
- **The OpenROAD Project 开源全自动数字后端平台**：<https://theopenroadproject.org/>
- **LibreLane / OpenLane 开源 RTL-to-GDSII 编排流**：<https://github.com/librelane/librelane>
- **Yosys 开源逻辑综合套件**：<https://yosyshq.net/yosys/> · **KLayout 版图查看与 DRC 引擎**：<https://www.klayout.de/>
- **开源工艺设计套件（Open PDKs）**：SkyWater SKY130 (<https://github.com/google/skywater-pdk>) · IHP SG13G2 (<https://github.com/IHP-GmbH/IHP-Open-PDK>)
