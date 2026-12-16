# EEDIY · 电子与计算机工程自学指南 (Electrical & Computer Engineering Self-Learning Guide)

**在线阅读 / Read Online:** [https://appleweiping.github.io/eediy/](https://appleweiping.github.io/eediy/)

受北大 [CS自学指南 (csdiy.wiki)](https://csdiy.wiki/) 启发，**EEDIY** 是一份纯手写、无八股套话的中英双语**电子与计算机工程（EE / ECE）自学指南**。

长期以来，很多同学觉得 CS 可以靠一台笔记本自学，而 EE 必须依赖昂贵的高校实验室和商业 EDA License（Cadence Virtuoso、Synopsys VCS/Design Compiler、万元示波器与频谱仪）。但随着 **SkyWater SKY130 开源工艺库、`xschem` + `ngspice`、`Verilator` + `Yosys` + `OpenROAD`（以及 TinyTapeout 开源流片）、`KiCad`、`GNU Radio`/RTL-SDR、`ROS 2`/Drake** 的成熟，个人学习者已经完全可以在一台普通电脑（配合百元级桌面测量工具）上，从拉扎维模拟 CMOS 放大器仿真一路做到 RTL-to-GDSII 数字芯片流片与闭环机器人控制。

## 收录原则 / Selection Criteria

1. **拒绝“无公开材料”的目录凑数**：只精选 **38 门**真正公开了完整讲义或授课视频、且自学者能够独立跑通作业/仿真/实验的世界顶尖高校神课（MIT、Stanford、UC Berkeley、ETH Zurich、Caltech、UCLA、Cornell、CU Boulder、Cambridge 等）。
2. **专属开源 EDA 与桌面实验替代方案**：每门课都明确标注可替代商业闭源软件的开源仿真与工具链（例如用 `xschem + ngspice + SKY130` 跑通 `gm/Id` 现代模拟 IC 设计，用 `Verilator + OpenROAD` 跑通数字系统与芯片后端），并附带部分课程的实测开源实验代码仓库。
3. **中英双语同构**：完整提供中文版（`/`）与英文版（`/en/`），纯 Markdown 维护，无 JSON 模板机器拼接。

## 涵盖板块 / Tracks

- **必学工具与开源芯片栈**：`LTspice` / `xschem` + `ngspice` + `SKY130` 模拟 IC 流、`SystemVerilog` + `Verilator` + `OpenROAD` 数字流片流、`KiCad` PCB 与百元桌面仪器、`Python` / `GNU Radio` / `ROS 2`
- **数学与物理基石**：MIT 18.06、MIT 18.03、MIT 6.041、Stanford EE 364A、MIT 8.02
- **电路与电子学入门**：MIT 6.002、UCB EECS 16A/B、Georgia Tech ECE 2040、MIT 6.101
- **微电子与模拟集成电路**：UCLA Razavi Electronics I/II、MIT 6.012、Caltech Hajimiri Analog Design、Stanford EE 214B (`gm/Id`)、UCB EE 140/240B
- **数字逻辑与计算机体系结构**：ETHZ DDCA、Nand2Tetris、HDLBits、UCB CS 61C、MIT 6.004、Cornell ECE 4750
- **数字 VLSI、FPGA 与开源流片**：MIT 6.111/6.205、Cornell ECE 5760、MIT 6.375、TinyTapeout & OpenLane
- **嵌入式与信息物理系统**：Stanford CS 107E、UT Austin EE 319K、UCB EECS 149
- **信号、通信与信息论**：MIT RES.6-007 & UCB EE 120、Stanford EE 261、MIT RES.6-008 & UCB EE 123、MIT 6.02/6.450、MacKay & MIT 6.050J
- **控制理论与机器人**：Control Bootcamp & MIT 6.302、MIT 6.832 Underactuated Robotics、ETHZ AMR & ROS 2
- **电磁、射频与电力电子**：MIT 6.013、UCLA Razavi RF & PySDR、CU Boulder ECEN 5797 Power Electronics

## 本地构建与预览 / Local Preview

```bash
pip install -r requirements.txt
python -m mkdocs serve
# 严格生产构建与质量测试
python -m pytest -q
python -m mkdocs build --strict --site-dir site
```

## 许可 / License

仓库配置与构建校验脚本采用 [MIT License](LICENSE)；原创课程评述与路线文档采用 [CC BY 4.0](CONTENT_LICENSE.md)。
