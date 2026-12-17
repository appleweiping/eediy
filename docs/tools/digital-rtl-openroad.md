# 开源数字 ASIC 后端与百元真实流片：`Yosys` + `OpenROAD`/`LibreLane` 时序收敛（STA）与 `TinyTapeout`

写完一段在 [Verilator 与 Cocotb](digital-verilator-cocotb.md) 中通过了全部功能回归测试的 SystemVerilog 代码，距离它真正变成晶圆厂光刻机里的 **`GDSII` 物理版图**还有漫长的下半场。在真实硅片上，导线不再是零延迟的理想连线，每一颗标准单元与翻转触发器都会消耗动态电流并产生电源压降（IR Drop），时钟信号到达芯片不同角落的寄存器也会出现几十到几百皮秒的偏斜（Clock Skew）。

过去，数字后端物理设计（RTL-to-GDSII）完全被高昂的商业 EDA 套件（Design Compiler + Innovus / ICC2 + PrimeTime）垄断。如今，借助美国 DARPA 孵化的 **[The OpenROAD Project](https://theopenroadproject.org/)** 与开源社区接力演进的 **`LibreLane`（原 OpenLane 2，基于 Nix / Docker 构建的模块化数字后端流）**，任何自学者都能在笔记本上把一个 RISC-V 内核跑通完整的工业级物理实现与多工艺角静态时序签核（STA），甚至通过 **[TinyTapeout](https://tinytapeout.com/)** 花几百元人民币把自己的设计刻进真实的 130 nm 硅晶圆！

---

## 一、 从 RTL 到 `GDSII`：数字 ASIC 后端六大核心工序全解

现代标准单元（Standard-Cell）数字后端流水线由以下六个环环相扣的物理阶段组成（对应 [UCSD CSE 241A 静态时序与物理设计](../courses/eda-verification/ucsd-sta-physical-design.md) 与 [TinyTapeout & LibreLane 课程](../courses/vlsi-fpga/tinytapeout-openlane.md)）：

1. **逻辑综合（Logic Synthesis — `Yosys` + `ABC`）**：
   读取行为级 SystemVerilog 与目标工艺库（如 `sky130_fd_sc_hd` 高密度标准单元库或 `sg13g2_stdcell`）的 `.lib`（Liberty 时序功耗表），将算术逻辑与状态机映射为具体的与非门、多路选择器、全加器和 D 触发器门级网表。在进后端前，养成用 `yosys -p "read_verilog -sv rtl/top.sv; synth -top top; stat"` 检查等效门数与关键路径深度的习惯。
2. **布局规划与电源分配网络（Floorplan & PDN — `OpenROAD`）**：
   划定芯片核心区面积（Die/Core Area）与**核心面积利用率（Core Utilization，初学者建议设在 `40%~55%`，留足后期插入时序缓冲器的空间！）**，摆放边界 I/O 引脚、防止闩锁效应的衬底接触单元（Tap Cells）与去耦电容单元（Decap Cells），并在高层厚金属上交错铺设 `VDD/VSS` 电源网格（Power Straps），防止翻转瞬间产生严重 IR 压降。
3. **全局与详细布局（Global & Detailed Placement — `RePlAce` / `OpenDP`）**：
   用静电势场优化算法将数以万计的标准单元均匀铺开并对齐到合法标准单元行（Site Rows）上，同时在此阶段做第一轮高扇出网缓冲与驱动强度调整（Gate Sizing）。
4. **时钟树综合（Clock Tree Synthesis — `TritonCTS`）**：
   在布局确定了所有触发器的真实物理坐标后，从时钟输入引脚出发构建 H 树或平衡缓冲树，使时钟沿尽可能同时到达全芯片数千个寄存器，最小化**时钟偏斜（Clock Skew）**并修复短路径保持时间（Hold）风险。
5. **全局与详细布线及天线效应修复（Routing — `FastRoute` / `TritonRoute`）**：
   在多层金属走线通道内完成全部信号连接且零短路；对于过长金属线在等离子体刻蚀工艺中积累电荷可能击穿薄栅氧的**天线效应（Antenna Violation）**，自动在栅极旁跳层（Layer Jumping）或插入反向泄放二极管（Antenna Diode）。
6. **寄生提取、多角静态时序签核与物理验证（PEX + STA + DRC/LVS）**：
   提取全芯片互连线寄生电阻电容生成 `.spef` 文件，喂给 **`OpenSTA`** 检查所有工艺角时序裕量，再用 **`Magic` / `KLayout` + `netgen`** 完成最终 DRC 几何规则检查、LVS 网表一致性核对并导出 `GDSII` 制造文件。

---

## 二、 静态时序分析（`OpenSTA`）核心不等式与排障指南

数字后端最核心的签核指标是 **`OpenSTA`** 报告中的 **WNS（Worst Negative Slack，最差负裕量）** 与 **TNS（Total Negative Slack，总负裕量）**——**建立时间（Setup）与保持时间（Hold）的 WNS 必须同时 $\ge 0$！**

设源触发器到目的触发器的时钟周期为 $T_{\text{clk}}$，时钟偏斜 $\Delta t_{\text{skew}} = t_{\text{clk,capt}} - t_{\text{clk,launch}}$：

### 1. 建立时间约束（Setup / Max Delay Check）—— 决定芯片最高能跑多少 MHz
$$\text{Slack}_{\text{setup}} = (T_{\text{clk}} + \Delta t_{\text{skew}}) - \left(t_{cq} + t_{\text{logic,max}} + t_{\text{wire,max}} + t_{\text{setup}}\right) \ge 0$$

- **何时最严苛**：在**最慢高温低压工艺角（`SS, 125°C, 1.62 V`）**下晶体管电流最小、门延迟最慢，最容易出现 `Setup WNS < 0`。
- **工程修复手段**：**降低目标时钟频率（增大 `CLOCK_PERIOD`）**；**回到 RTL 拆分过深的组合逻辑（比如把单拍 32 位大除法或三级级联乘法拆成两级流水线插入寄存器！）**；在综合中开启性能优化策略而非纯面积策略。

### 2. 保持时间约束（Hold / Min Delay Check）—— 一旦违例降频也救不活！
$$\text{Slack}_{\text{hold}} = \left(t_{cq,\min} + t_{\text{logic,min}} + t_{\text{wire,min}}\right) - (\Delta t_{\text{skew}} + t_{\text{hold}}) \ge 0$$

!!! danger "为什么 Hold 违例是流片头号杀手？"
    请仔细看上面的保持时间公式：**里面根本没有时钟周期 $T_{\text{clk}}$！**
    如果流片回来的芯片出现了 **Setup 违例**，你在测试板上把外部晶振从 `50 MHz` 降到 `25 MHz` 芯片依然能正常工作；但如果芯片内部某条极短路径在**最快低温高压角（`FF, -40°C, 1.98 V`）**下发生了 **Hold 违例**（上一拍刚打出来的数据跑得太快，在同一拍时钟沿把下一级触发器正在采样的旧值冲掉了），**无论你把外部时钟降到 `1 Hz` 芯片都照样彻底报废！**因此 `LibreLane` 会在布线前后自动在短路径上插入延迟缓冲器（Hold Buffers），流片前务必确认 `ff` 角下的 `hold_wns >= 0.0`！

---

## 三、 可直接运行的 `LibreLane` 工程配置与 SDC 约束模板

在安装了 `LibreLane`（或进入 [IIC-OSIC-TOOLS 容器](env-git-makefile.md)）后，一个最小数字模块只需准备 RTL 源码、一个 **`config.json`** 和可选的自定义 **`.sdc` 时序约束文件**：

```json
{
  "DESIGN_NAME": "axis_linear_mac",
  "VERILOG_FILES": ["dir::rtl/axis_fir_tap.sv"],
  "CLOCK_PORT": "clk",
  "CLOCK_PERIOD": 20.0,
  "FP_CORE_UTIL": 45,
  "PL_TARGET_DENSITY_PCT": 55,
  "PNR_SDC_FILE": "dir::constraints/base.sdc",
  "SIGNOFF_SDC_FILE": "dir::constraints/base.sdc"
}
```

配套的标准 `constraints/base.sdc` 时序约束（约束 `50 MHz` / `20 ns` 时钟、预留输入输出外部板级/片上接口占比延迟与时钟抖动不确定度）：

```tcl
# 定义 20ns (50 MHz) 主时钟与 0.25ns 时钟抖动裕量
create_clock -name clk -period 20.0 [get_ports clk]
set_clock_uncertainty 0.25 [get_clocks clk]

# 约束所有非时钟同步输入/输出端口相对主时钟的外部到达与采样预算 (20% 周期)
set clk_input [get_ports clk]
set non_clk_inputs [lsearch -inline -all -not -exact [all_inputs] $clk_input]
set_input_delay  4.0 -clock [get_clocks clk] $non_clk_inputs
set_output_delay 4.0 -clock [get_clocks clk] [all_outputs]
set_load 0.05 [all_outputs]
```

在终端运行一条命令即可全自动跑完从 `Yosys` 综合到 `GDSII` 签核的全流程，并在 `KLayout` 中弹出多层三维金属版图：

```bash
librelane --pdk sky130A config.json
# 流程结束后在 runs/<timestamp>/final/gds/ 下查看生成的 GDSII 版图：
klayout runs/*/final/gds/axis_linear_mac.gds
```

---

## 四、 个人百元级真实硅片流片直通车：`TinyTapeout`

过去想把自己的版图送进晶圆厂做多项目晶圆（MPW）流片，起步门槛动辄数万至数十万元人民币。由 Matt Venn 发起的 **[TinyTapeout](https://tinytapeout.com/)** 彻底打破了这道围墙：它将一整块芯片划分为数百个标准尺寸的微瓦片（Tile，例如约 $160 \times 100\,\mu\text{m}$，可容纳约一千个标准逻辑门——足够塞进一个精简 8/16 位 CPU、UART+SPI 外设、PWM 音频合成器或硬件神经网络算子），通过片上多路复用矩阵共享封装引脚：

1. **零本地安装也能跑通 GDS**：Fork 官方 GitHub 模板仓库，放入你的 SystemVerilog 代码并修改 `info.yaml`，**GitHub Actions 云端流水线会自动调用 `LibreLane` 生成完整 `GDSII` 版图、时序报告与浏览器在线 3D 硅片渲染视图**。
2. **收到可插电脑调试的实体芯片板**：现在 `TinyTapeout` 同时提供 **`SkyWater SKY130`** 与 **`IHP SG13G2`**（支持更高主频与开源射频/混合信号拼车！）班车。几十到一两百美元拼车费即可买下一块焊接好你专属流片晶圆（ASIC Die）且自带 RP2040 控制器与测试排针的完整开发底板，亲手用逻辑分析仪抓出自己设计的真实硅片波形！

---

## 五、 新手跑通第一次 `LibreLane` 流片签核的四大高频排障锦囊

第一次将自己写的处理器或加速器塞进 `LibreLane` 跑物理后端时，遇到报错中断是家常便饭。按以下清单对症下药，能迅速打通从综合到 `GDSII` 的最后一公里：

1. **详细布线阶段报拥塞溢出（`Routing Congestion / DRC Violations > 0`）**：
   最常见的原因是你在 `config.json` 里贪心把核心面积利用率 `FP_CORE_UTIL` 设到了 `75%` 以上，或者模块内部使用了巨大的多端口寄存器堆（比如用触发器硬搭 4 KB RAM，导致交叉走线呈平方级爆炸）。**对策**：将 `FP_CORE_UTIL` 降至 `40%~50%`，并将大容量存储替换为 OpenRAM / DFFRAM 宏单元或拆小位宽。
2. **综合后大量逻辑神秘消失（门数只剩几十个门）**：
   检查 `Yosys` 综合日志！如果顶层某个关键使能输入恒接死，或者输出端口忘了引出到模块顶层引脚，`Yosys` 的无用逻辑剪枝优化（Dead-Code Elimination）会顺藤摸瓜把你整颗 CPU 核心全部优化删除！每次跑完第一步综合务必打开 `1-yosys-synthesis/reports/stat.rpt` 核对触发器（`dfxtp`）和标准单元总数是否符合架构预期。
3. **多时钟域或异步复位未约束导致 `OpenSTA` 报海量虚假违例**：
   如果你的设计包含 JTAG 调试时钟与系统主时钟两个异步时钟域，必须在 `.sdc` 文件中显式声明 `set_clock_groups -asynchronous -group [get_clocks sys_clk] -group [get_clocks tck]`（前提是你已经在 RTL 里按规范加好了双触发器同步器或异步格雷码 FIFO！），否则静态时序引擎会试图在两个毫无相位关系的时钟沿之间强算皮秒级建立时间而报错。
4. **最终签核必看三份核心报告**：
   流片提交前，永远亲自打开 `final/summary` 确认三项硬指标全部归零：**① 全工艺角 `setup_wns >= 0` 且 `hold_wns >= 0`**；**② `Magic` 与 `KLayout` 双引擎 `drc_violations == 0`**；**③ `netgen` `lvs_errors == 0` 且天线违例已清零**。

---

## 核心参考资料与官方文档

- **The OpenROAD Project 官方网站与文档**：[openroad.readthedocs.io](https://openroad.readthedocs.io/)
- **LibreLane（原 OpenLane 2）开源数字后端文档**：[librelane.readthedocs.io](https://librelane.readthedocs.io/)
- **Yosys 开源逻辑综合手册**：[yosyshq.readthedocs.io](https://yosyshq.readthedocs.io/)
- **OpenSTA 开源静态时序分析引擎**：[github.com/parallaxsw/OpenSTA](https://github.com/parallaxsw/OpenSTA)
- **TinyTapeout 个人开源芯片流片计划**：[tinytapeout.com](https://tinytapeout.com/)
