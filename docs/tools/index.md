# 必学工具与开源芯片栈总览

在北大的 `csdiy.wiki` 里，MIT 的 *Missing Semester*（Shell、Git、Vim、Make、Docker）被称为每个 CS 学生的第一堂必修课。对于 **EE / ECE 自学者**来说，除了同样要熟练使用 Linux 命令行、Git 与 Python 之外，真正决定你能不能脱离高校机房独立成才的，是**四套零商业许可证（Zero Commercial License）的开源工程工具栈**。

传统电子系教学最大的问题之一，是让学生在大二、大三花费大量时间去点击某个昂贵闭源软件的古老图形菜单，一旦毕业或离开校园 VPN 就彻底失去了实验环境。本专章为你整理了当前工业界、开源芯片社区（FOSSi Foundation / Efabless / TinyTapeout）与顶尖高校科研中最成熟、个人电脑即可直接跑通的四套主力工具链：

---

## 四大核心工具栈速查表

| 工程领域 | 商业机房传统软件 | 我们的开源 / 免费自研标准栈 | 覆盖课程与产出物 |
| --- | --- | --- | --- |
| **[模拟与混合信号 IC](analog-spice-sky130.md)** | Cadence Virtuoso + Spectre + 闭源 Foundry PDK | **`LTspice`**（板级与入门）<br>**`xschem` + `ngspice 42` + `SkyWater SKY130 PDK`** + `Magic` / `KLayout` | 从分立运放仿真一路做到 130nm CMOS 真实工艺的 $g_m/I_D$ 查表设计、AC/噪声/瞬态、45-corner PVT 与蒙特卡洛失配签核 |
| **[数字 RTL 与 ASIC 流片](digital-rtl-openroad.md)** | Synopsys VCS + Design Compiler + ICC2 | **`Verilator` + `GTKWave` + `CocoTB`**（前端验证）<br>**`Yosys` + `OpenROAD` (`LibreLane`) + `OpenSTA` + `KLayout`** | 周期精确的 SystemVerilog C++ 联合仿真、RISC-V 软核验证，直至生成可送 TinyTapeout 真实流片的 GDSII 版图 |
| **[PCB 硬件与桌面测量](pcb-bench-embedded.md)** | Altium Designer + 万元台式仪器 | **`KiCad 8/9`** + 开源符号封装库<br>**百元级桌面实验室**（USB 逻辑分析仪 + `PulseView`、ADALM2000 / 便携示波器、NanoVNA、STM32 / PYNQ-Z2） | 四层阻抗控制 PCB 投板（嘉立创/JLCPCB DFM）、SPI/I2C 协议抓包、射频天线驻波比实测、裸机固件联调 |
| **[计算、通信与机器人仿真](scientific-sdr-robotics.md)** | MATLAB 全家桶 + Simulink + 昂贵射频信源 | **`Python`** (`NumPy`, `SciPy`, `CVXPY`, `python-control`)<br>**`GNU Radio` + `PySDR` + RTL-SDR**<br>**`Drake` + `ROS 2` + `MuJoCo`** | 凸优化滤波器综合、实时空中无线电 IQ 采样解调、LQR/MPC 欠驱动动力学控制与 SLAM 激光导航 |

---

## Linux / WSL2 环境底座建议

虽然 `LTspice` 和 `KiCad` 在 Windows / macOS 原生运行体验极佳，但**芯片级开源 EDA 工具链（`xschem`、`ngspice`、`Magic`、`Yosys`、`OpenROAD`、`Verilator`、`ROS 2`）一律强烈建议运行在 Ubuntu 22.04 / 24.04（Windows 用户直接开启 WSL2 + WSLg 图形转发即可）或官方开源芯片容器（如 [IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS)）中**：

1. **避免编译依赖地狱**：奥地利林茨大学（JKU）维护的 `IIC-OSIC-TOOLS` Docker 镜像已经预装并配好了 `SkyWater SKY130`、`GF180MCU`、`IHP SG13G2`（含高速 SiGe HBT 射频器件！）三大开源 PDK 以及全套模拟/数字开源 EDA 工具，一条命令即可开箱启动。
2. **用脚本驱动仿真而非纯手点 GUI**：无论是用 Python 批量生成 `ngspice` 工艺角扫描网表，还是用 `CocoTB` + `pytest` 跑 `Verilator` 回归测试，养成**“网表/RTL + 自动化测试脚本全部进 Git 版本控制”**的习惯，你的学习产出直接就是工业级与科研级的硬核作品集。
