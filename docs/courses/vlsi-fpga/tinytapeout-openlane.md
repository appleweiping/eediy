# TinyTapeout & LibreLane：开源 RTL-to-GDSII 数字芯片物理实现与真实流片实战

> - **开课社区 / 核心导师**：开源硅片社区（TinyTapeout & Zero to ASIC Course） / Matt Venn 及 OpenROAD 开源后端核心开发者团队
> - **先修要求**：扎实掌握可综合 Verilog / SystemVerilog 设计与 `Verilator` / `cocotb` 自校验仿真基础
> - **实验与仿真工具栈**：`Yosys`（逻辑综合）、`OpenROAD` / `LibreLane`（OpenLane 现代化继任架构，全自动布局布线）、`OpenSTA`（多工艺角静态时序签核）、`Magic` / `KLayout`（版图查看与 DRC/LVS 物理验证）、`SkyWater SKY130` / `IHP SG13G2` 开源可制造 PDK
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：50–80 小时（从本地跑通全开源 RTL-to-GDSII 数字物理后端签核与门级后仿，到提交真实多项目晶圆 MPW 流片）

## 课程定位：推倒横亘四十年的商业 EDA 围墙，让独立自学者亲手触摸自己设计的真实硅片

在过去四十年里，“把一行自己亲手敲下的 Verilog 代码变成半导体晶圆厂光刻腐蚀出来的真实集成电路裸片（ASIC Tapeout）”一直是全世界极少数顶尖高校微电子课题组与商业芯片公司的专属特权——动辄数十万美元一年的商业后端 EDA 许可证、严苛封闭的晶圆代工厂 NDA 保密协议，以及高达数万美元的 MPW（多项目晶圆）入场门槛，将绝大多数电子工程学生与独立开发者挡在了真实物理硅片门外，只能停留在 FPGA 比特流层面凭空想象芯片后端究竟发生了什么。

自 2020 年 Google 联合美国 SkyWater 晶圆厂正式开源 **SKY130（130nm 真实可量产 CMOS 工艺设计套件 PDK）**，紧接着欧洲 IHP 微电子研究所开源性能更强的 **SG13G2（130nm SiGe BiCMOS 开源工艺库）**，配合 **Yosys + OpenROAD（现由新一代 Python 模块化引擎 `LibreLane` 统一编排）** 数字后端工具链以及 Matt Venn 发起的 **TinyTapeout** 拼车流片计划，电子工程自学的边界被彻底拓宽：**今天，任何一位自学者不仅能在自己的笔记本电脑上零成本跑通从 RTL 到 GDSII 光刻版图的完整工业级物理签核（Signoff）全流程，甚至只需花费几十到一百多美元（一顿聚餐或一本外文教材的价格），就能把自己的 RISC-V 微核、硬件语音合成器或脉冲神经网络真正送进晶圆厂流片，并收到一块焊接好你专属芯片的测试开发板！**

## 亲手走完完整的 RTL-to-GDSII 数字物理后端七步流水线

跟随 **LibreLane**（原 OpenLane 2，底层调用成熟的 OpenROAD C++ 引擎）与 TinyTapeout 实战文档，你将亲眼见证行为级代码如何一步步蜕变为纳米级多层金属几何多边形：

1. **逻辑综合与工艺映射（Logic Synthesis — `Yosys` + `ABC`）**：将可综合 SystemVerilog 解析优化后，精确映射为目标开源 PDK 标准单元库（如 `sky130_fd_sc_hd` 高密度库）中的物理与非门、复合逻辑门（AOI/OAI）、多路器与带复位 D 触发器网表。
2. **版图规划与电源分配网络（Floorplanning & PDN — `OpenROAD`）**：划定核心硅片面积（Die / Core Area）与标准单元利用率（Utilization，通常控制在 50%–65% 以留出布线缓冲通道）、固定边界引脚位置（IO Pin Placement），并铺设纵横交错的高层厚金属电源环与电源条带（`VPWR` / `VGND` Power Straps），抑制供电压降（IR Drop）。
3. **全局与详细合法化布局（Global & Detailed Placement）**：采用电静力学解析算法将数千颗标准单元均匀摆放到供电行（Site Rows）格点上，自动插入防止闩锁效应（Latch-up）的衬底接触单元（Tap Cells）与稳压去耦电容单元（Decap Cells）。
4. **时钟树综合与保持时间自动修补（CTS — `TritonCTS` & Hold Repair）**：构建对称平衡的时钟缓冲器树，将到达全芯片所有触发器的时钟偏斜（Clock Skew）压缩至几十皮秒以内；**一旦真实时钟树长成，`OpenROAD` 立即基于真实偏斜扫描最短污染路径，在违反保持时间（Hold Time）的快速支路上自动插入延迟缓冲器（Delay Buffers）**。
5. **全局与详细多层金属布线（Routing — `FastRoute` & `TritonRoute`）**：在 `met1` 至 `met5` 五层立体金属互连线与通孔（Via）迷宫中完成成千上万根信号线寻路，并自动在长金属线上插入**天线效应保护二极管（Antenna Diodes）**，防止晶圆厂等离子体刻蚀（Plasma Etching）期间长金属线收集静电荷击穿脆弱的 MOSFET 栅极氧化层！
6. **寄生 RC 提取与多工艺角静态时序签核（RC Extraction & Multi-Corner STA — `OpenSTA`）**：从布线完成后的版图中提取真实金属走线的分布电阻与耦合电容（`.spef` 文件），同时在 **Slow-Slow（高温 100°C + 低压 1.60V，最严苛检查 Setup 建立时间）** 与 **Fast-Fast（低温 -40°C + 高压 1.95V，最严苛检查 Hold 保持时间）** 等极端 PVT 工艺角下证明所有时序路径裕量 `Slack >= 0`。
7. **物理验证与光刻版图导出（DRC & LVS Signoff — `Magic` & `KLayout`）**：逐层核查数百万个几何多边形的最小线宽、最小间距与金属密度是否 **100% 零违例通过晶圆厂设计规则检查（DRC Clean）**，并证明从物理版图反提出来的晶体管网表与逻辑综合网表完全等价（**LVS Clean**），最终流片导出交付光刻制版的 `.gds` / `.oas` 文件！

## 标准芯片顶层封装与 `LibreLane` 自动化物理实现配置范式

在 TinyTapeout 中，所有用户设计都封装在统一的标准化顶层接口（8 路专用输入、8 路专用输出、8 路双向三态 IO、单主时钟与低有效硬复位）内，再由片上多路复用矩阵连接到封装管脚。下面是一个带外部异步输入两级同步与三态总线规范控制的 **SystemVerilog 流片顶层骨架**，以及驱动 `LibreLane` 生成 GDSII 的核心 JSON 配置切片：

```systemverilog
// TinyTapeout 标准可流片 ASIC 顶层模块接口规范 (SKY130 / IHP SG13G2 通用)
`default_nettype none
module tt_um_eediy_alu_demo (
    input  wire [7:0] ui_in,    // 8 路专用芯片外部输入引脚
    output wire [7:0] uo_out,   // 8 路专用芯片外部输出引脚
    input  wire [7:0] uio_in,   // 8 路双向 IO 的输入通路
    output wire [7:0] uio_out,  // 8 路双向 IO 的输出驱动通路
    output wire [7:0] uio_oe,   // 8 路双向 IO 的方向使能 (1=输出, 0=高阻输入)
    input  wire       ena,      // 多项目晶圆当前 Tile 选通使能
    input  wire       clk,      // 系统主时钟 (例如 50 MHz -> 周期 20 ns)
    input  wire       rst_n     // 外部低电平有效复位信号
);
    // ASIC 铁律 1：外部输入异步信号进入内部状态机前，必须经过双触发器同步防亚稳态
    logic [7:0] cmd_sync_s1, cmd_sync_s2;
    logic [7:0] acc_reg;

    // ASIC 铁律 2：绝不依赖 FPGA 上电自动清零！每一个状态寄存器都必须有确定性的硬件复位初值！
    always_ff @(posedge clk) begin
        if (!rst_n) begin
            cmd_sync_s1 <= 8'h00;
            cmd_sync_s2 <= 8'h00;
            acc_reg     <= 8'h00;
        end else begin
            cmd_sync_s1 <= ui_in;
            cmd_sync_s2 <= cmd_sync_s1;
            acc_reg     <= acc_reg + cmd_sync_s2;
        end
    end

    // ASIC 铁律 3：所有未使用的输出与双向使能引脚必须显式绑死为确定电平，严禁悬空产生 X 态或漏电！
    assign uo_out  = acc_reg;
    assign uio_out = 8'h00;
    assign uio_oe  = 8'h00; // 全部配置为安全输入态
    wire _unused_ok = &{ena, uio_in, 1'b0};
endmodule
```

```json
{
  "DESIGN_NAME": "tt_um_eediy_alu_demo",
  "VERILOG_FILES": ["dir::src/tt_um_eediy_alu_demo.sv"],
  "CLOCK_PORT": "clk",
  "CLOCK_PERIOD": 20.0,
  "FP_CORE_UTIL": 55,
  "PL_TARGET_DENSITY_PCT": 60,
  "RUN_LINTER": true,
  "QUIT_ON_SYNTH_CHECKS": true,
  "QUIT_ON_TIMING_VIOLATIONS": true,
  "QUIT_ON_MAGIC_DRC": true,
  "QUIT_ON_LVS_ERROR": true
}
```

## 硅片没有 `Ctrl+Z`：流片签核前生死攸关的三道铁律

!!! danger "第一次参加 ASIC 流片最容易导致整颗芯片报废的三大陷阱"
    1. **漏写复位导致上电未知 `X` 态传染锁死（必跑门级后仿 GLS！）**：FPGA 加载比特流时会自动把全部触发器清零，惯坏了无数初学者。**真实 CMOS 硅片上电瞬间，每一个触发器都处于随机的 `0` 或 `1` 状态！** 只要反馈环路（如累加器、环形移位器或 valid 位）里漏复位一颗触发器，门级网表后仿真（**Gate-Level Simulation, GLS**：将布局布线生成的真实标准单元网表连同 `.sdf` 反标时序延迟送入 `Verilator`/`Icarus Verilog` + `cocotb`）就会立刻暴露满屏标红的 `X` 态传播！**未跑通带 SDF 的门级后仿，绝不提交 GDSII！**
    2. **在严格面积与引脚预算下学会微架构瘦身**：TinyTapeout 一个基础 Tile 面积约为 $160 \times 100\,\mu\text{m}^2$（可容纳约 1,000 个 D 触发器或数千组合标准单元），总共只有二十几个引脚。这会逼着你练就极高超的芯片精简手艺：把吃面积大户 32×32 单拍并行乘法器改造成 32 拍移位串行乘法器、把片上大容量指令/音频数组外移至片外 QSPI PSRAM 流式读取！
    3. **内部严禁使用真实三态总线与锁存器时序环路**：片内数据多路复用一律用标准 MUX 实现（三态驱动仅允许出现在最外层芯片 IO Pad 接口上），并在 `.sdc` 约束文件中为所有输入输出引脚赋予合理的 `set_input_delay` 与 `set_output_delay`。

### 提交 GDSII 晶圆流片前的终极签核清单（Tapeout Signoff Checklist）

- **前仿与带时序反标的门级后仿（GLS）双百通过**：同一套 `cocotb` 自动化测试套件，既要在行为级 RTL 前仿下跑通，又必须在加载 `LibreLane` 最终导出的物理门级标准单元网表与最大/最小延迟 `.sdf` 时序文件后，在硬复位释放后零 `X` 态扩散、零断言报错完整跑通；
- **多工艺角静态时序与扇出电容违例清零**：打开 `OpenSTA` 签核总结报告，确认在高温低压最慢角（Slow-Slow）下建立时间裕量大于零，在低温高压最快角（Fast-Fast）下全部保持时间裕量大于零，同时确认无任何高扇出网络超出标准单元库的最大转换时间（Max Slew）与最大电容负载限制；
- **物理版图几何与电气规则全绿**：确认 `Magic` 与 `KLayout` 两套独立引擎的设计规则检查（DRC）违例数、版图与原理图一致性比对（LVS）错误数以及天线效应（Antenna）超标数全部严格归零，最后在三维版图查看器中人工目视核验顶层引脚命名与金属层连接无误，方可安心交付流片。

## 公开资源与开源硅片工具链入口

- **TinyTapeout 官方网站（免费数字芯片交互工作坊、GitHub Actions 云端零配置生成 GDSII、3D 版图浏览器与真实流片班车时间表）**：<https://tinytapeout.com/>
- **Zero to ASIC Course 主页（Matt Venn 开源芯片全流程深度解析与流片工程师访谈）**：<https://zerotoasiccourse.com/>
- **LibreLane 现代开源 RTL-to-GDSII 自动化后端编排框架（OpenLane 继任者）**：<https://github.com/librelane/librelane>
- **The OpenROAD Project 开源全自动数字物理实现平台**：<https://theopenroadproject.org/>
- **Yosys 开源逻辑综合套件**：<https://yosyshq.net/yosys/> · **KLayout 高性能 GDSII/OASIS 版图查看与 DRC 引擎**：<https://www.klayout.de/>
- **开源真实可制造晶圆厂工艺套件（Open PDKs）**：SkyWater SKY130 (<https://github.com/google/skywater-pdk>) · IHP 130nm SG13G2 (<https://github.com/IHP-GmbH/IHP-Open-PDK>)
