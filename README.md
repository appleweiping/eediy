<p align="center">
  <img src="overrides/assets/images/eediy-hero.svg" alt="EEDIY Banner" width="760">
</p>

<h1 align="center">EEDIY · 电子与计算机工程自学指南 (ECE Self-Learning Guide)</h1>

<p align="center">
  <a href="https://appleweiping.github.io/eediy/"><strong>📖 在线阅读 (简体中文)</strong></a> ·
  <a href="https://appleweiping.github.io/eediy/en/"><strong>🌐 Read Online (English)</strong></a> ·
  <a href="https://appleweiping.github.io/eediy/roadmap/"><strong>🧭 学习路线图 (Roadmap)</strong></a> ·
  <a href="CONTRIBUTING.md"><strong>🤝 参与共建 (Contributing)</strong></a>
</p>

---

**EEDIY** 是一本面向**电子工程与计算机工程（Electrical & Computer Engineering, EE / ECE）**的中英双语开源自学指南，定位与体量直接对标计算机领域的 [CS自学指南 (`csdiy.wiki`)](https://csdiy.wiki/)，并针对硬件与芯片学科长期存在的“商业软件封锁、实验脱离个人电脑”痛点给出了全套开源工具链与桌面实验平替方案。

### 核心规模与架构 (What's Inside)

- **17 个核心专业章节 + 章节横向选课导读**：完整覆盖数学物理基石、半导体器件与硅基光电/MEMS、电路与模拟电子、模拟 IC（`gm/Id`）、混合信号 IC（ADC / Delta-Sigma / PLL / SerDes / PMIC）、数字逻辑与计算机体系结构、现代敏捷造芯（一生一芯 YSYX / Chisel & Chipyard / FPGA / TinyTapeout）、EDA 算法与形式化验证及硬件安全、软硬协同与并行/AI 芯片加速、嵌入式 RTOS 与 Linux 内核驱动、高速 PCB 信号完整性（SI/PI）与 EMC、信号处理与统计/雷达成像、数字通信与无线 Massive MIMO、经典/现代/最优控制（MPC）与欠驱动机器人、机器人运动学/SLAM 与电机 FOC 矢量控制、电磁微波射频芯片（RFIC）与天线仿真、电力电子宽禁带（SiC/GaN）与现代电力系统。
- **95 门严选公开名校与开源硬件课程**：坚持不收录无讲义无实验的“空壳课”，每门课均配备先修关系、核心工程难点剖析、开源仿真/硬件复现指南、防失联归档入口与开源参考仓库。
- **14 篇 EE 必学工具与科研工程栈指南**：涵盖 WSL2/容器与 Makefile 硬件工作流、`ngspice`/`LTspice` 收敛排障、`SkyWater SKY130` 开源模拟 IC、`Verilator + Cocotb` Python 敏捷验证、`SymbiYosys` 形式化验证、`Yosys + OpenROAD` 数字流片、FPGA 工具链、`KiCad` 四层板与嘉立创 SMT、芯片 Datasheet 十分钟拆解与 BOM 选型、桌面示波器/逻辑分析仪/`NanoVNA` 实测排障、`openEMS`/`scikit-rf`/`FEMM` 开源多物理场仿真、以及 EE 顶会顶刊检索与 `LaTeX + CircuiTikZ + WaveDrom` 论文绘图。
- **双语物理隔离独立构建（总计 262 页手写文档）**：中文站（`/`）与英文站（`/en/`）拥有独立搜索索引、独立导航与底部翻页，同时支持任意页面右上角一键同页中英切换。

### 本地预览与严格校验 (Local Development)

```bash
python -m pip install --require-hashes -r requirements.lock

# 构建中英双站点（开启 --strict 零警告检查）
python -m mkdocs build --config-file mkdocs.yml --strict --site-dir site
python -m mkdocs build --config-file mkdocs.en.yml --strict --site-dir site/en

# 运行双语对偶性、文风去浮夸化与内容完整性测试
python -m pytest -q

# 本地热重载预览中文站或英文站
python -m mkdocs serve --config-file mkdocs.yml
```

### 许可协议 (License)

文本内容采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 许可，配置、测试与页面内嵌代码示例采用 [MIT License](LICENSE)。
