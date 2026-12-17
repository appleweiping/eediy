# EDA 算法、形式化验证与硬件安全导引

当你在前面的章节中用 Verilog 或 Chisel 写出了一颗五级流水线 RISC-V 处理器，或者在 `xschem` 里调通了一个两级密勒补偿运算放大器之后，往往会产生一种“我已经会设计芯片了”的错觉。然而，真正将实验室原型与工业级可量产硅片隔开的，是横亘在电路设计与晶圆代工厂（Foundry）GDSII 掩模之间的三大底层支柱：**电子设计自动化（EDA）核心算法、数学级形式化验证（Formal Verification），以及硅片物理侧信道与硬件安全（Hardware Security）**。

绝大多数高校的传统微电子课程只把 EDA 工具当作“黑盒菜单”来教：点一下 `compile_ultra` 做综合，点一下 `place_opt` 做布局，遇到 Setup/Hold 时序违例就盲目降频。一旦面对千万门级 SoC 的布线拥塞、跨时钟域（CDC）协议在极端握手交错下的死锁、加密引擎在电源采样电阻上暴露的汉明重量泄漏，或是模拟电路在 45 个 PVT 工艺角下的联合参数整定，不理解工具底层数学模型的人立刻就会陷入“盲改脚本—重跑十小时—换个地方报错”的死胡同。

本章精选了 **5 门全部配备开源工具链与可复现代码实验的硬核课程与专题**，带你掀开现代 EDA 求解器、形式化模型检验器与物理安全攻防引擎的引擎盖。

---

## 本章五门核心课程横向对比

| 课程 / 专题名称 | 核心技术问题与覆盖算法 | 实验工具与代码栈 | 难度与建议学时 | 适合人群 |
| --- | --- | --- | --- | --- |
| **[Rutenbar VLSI CAD：从逻辑综合到布局布线](rutenbar-vlsi-cad.md)** | 布尔代数在计算机内如何紧凑表示？百万标准单元如何自动摆放并绕开障碍物连通金属线？覆盖 **ROBDD 规范图、CDCL SAT 求解器、Espresso/ABC 逻辑综合、解析法二次规划布局与 A*/Lee 迷宫布线** | `Python 3`（手写 ROBDD / 布局迷宫求解器）、`Yosys`、`Berkeley ABC` | 🌟🌟🌟🌟<br>75–95 小时 | 数字前端/后端工程师、EDA 算法研发者、想彻底读懂 `Yosys`/`OpenROAD` 内部原理的造芯学习者 |
| **[UCSD CSE 241A & OpenSTA：静态时序分析与物理设计](ucsd-sta-physical-design.md)** | 芯片最高到底能跑多少 MHz？连线寄生 RC 如何拖垮信号斜率？覆盖 **Setup/Hold Slack 方程、Elmore 与 Arnoldi 降阶互连延迟、时钟树综合（CTS）与有用偏斜（Useful Skew）、MCMM 多角多模签核** | `OpenSTA`、`OpenROAD` (`LibreLane`)、`SkyWater SKY130` 标准单元 `.lib` 与 `.sdc` | 🌟🌟🌟🌟<br>80–100 小时 | 数字 IC 后端物理实现工程师、高性能 RTL 微架构师、FPGA/ASIC 时序收敛负责人 |
| **[ZipCPU Formal：SystemVerilog 形式化验证实战](zipcpu-formal-verification.md)** | 为什么跑了一千万周期随机仿真没挂的模块，上板三天就总线锁死？覆盖 **并发断言（SVA）、`$past()` 初始拍陷阱、有界模型检验（BMC）与 $k$-归纳法（$k$-Induction）、Skid Buffer 与 AXI-Lite 无死锁数学证明** | `SymbiYosys` (`sby`)、`Yosys`、`Z3` / `Bitwuzla` SMT 求解器、`GTKWave` 反例追踪 | 🌟🌟🌟🌟<br>55–75 小时 | 所有写 RTL 的数字芯片与 FPGA 工程师（强烈建议与 RTL 编码同步学习！） |
| **[ChipWhisperer：硬件安全、侧信道分析与故障注入](hardware-security-chipwhisperer.md)** | 数学上不可攻破的 AES-128 为什么在真实单片机上 50 条波形就被扒光密钥？覆盖 **CMOS 动态翻转功耗汉明重量泄漏、相关性功耗分析（CPA）、时钟/电压毛刺故障注入与掩码（Masking）抗侧信道 RTL 防御** | `Python` (`NumPy` 向量化 CPA 攻击引擎)、`ChipWhisperer` 开源 Jupyter 波形集与硬件靶板 | 🌟🌟🌟🌟<br>60–80 小时 | 安全芯片/SoC 架构师、密码硬件工程师、高安全嵌入式固件研发人员 |
| **[模拟电路自动化综合：从凸几何规划到多保真度贝叶斯寻优](analog-eda-sizing-automation.md)** | 模拟 IC 能否摆脱人工试凑管子尺寸的作坊模式？覆盖 **Boyd 运放凸几何规划（GP）、$g_m/I_D$ 物理空间重参数化、SPICE-in-the-Loop 高斯过程代理模型、多保真度 PVT 约束贝叶斯优化与开源框架 `SPECTRA`** | `Python`、`CVXPY` (`gp=True`)、`ngspice` 批处理网表引擎、`BoTorch`、`SkyWater SKY130` | 🌟🌟🌟🌟🌟<br>70–95 小时 | 模拟/混合信号 IC 设计者、AI for EDA（模拟电路自动定参/辅助生成）科研人员 |

---

## 为什么这三大方向必须放在一起学？

在现代先进工艺节点与开源硅片生态中，**EDA 优化、形式化验证与硬件安全在底层共享同一套离散与连续数学引擎**：

1. **SAT / SMT 布尔可满足性求解器是数字前端的共同心脏**：你在 [Rutenbar VLSI CAD](rutenbar-vlsi-cad.md) 中学到的 **CDCL SAT 求解器**与组合逻辑等价性检查（CEC Miter 电路），不仅用于验证逻辑综合前后网表没有被优化改错，同样也是 [ZipCPU 形式化验证](zipcpu-formal-verification.md) 中 `SymbiYosys` 将时序电路展开 $k$ 拍寻找断言反例（Counterexample Trace）的底层算力引擎，更是硬件木马检测与掩码电路侧信道泄漏形式化证明的核心工具。
2. **物理实现与硬件安全存在直接的对抗张力**：[UCSD 静态时序分析](ucsd-sta-physical-design.md) 追求压榨每一皮秒的建立时间裕量（Setup Slack）与功耗优化；而 [ChipWhisperer 硬件安全](hardware-security-chipwhisperer.md) 则揭示了攻击者恰恰利用精确的**单周期时钟毛刺（人为制造瞬态 Setup 违例）**跳过安全启动的签名校验指令，并利用 CMOS 电容充放电的微小动态电流相关性反推密钥。不懂 STA 与 CMOS 瞬态功耗物理，就永远写不出真正抗毛刺、抗侧信道的安全 RTL。
3. **从解析凸近似到仿真器闭环寻优的范式演进**：无论是数字后端用二次规划近似半周长线长（HPWL），还是 [模拟电路自动化综合](analog-eda-sizing-automation.md) 先用单项式/正项式几何规划（Geometric Programming）快速锁定全局数量级、再交由多保真度 `ngspice` 贝叶斯代理模型跨越深亚微米短沟道非理想鸿沟，本质上都是在做**“物理先验降维 + 精确求解器签核”**的工程折中。

---

## 分方向进阶学习路线建议

不必按顺序从头啃到尾，请根据你的主攻赛道选择最高效的切入序列：

- **赛道 A · 数字前端 RTL 与 SoC 验证工程师（最普适刚需）**：
  优先精读 **[ZipCPU SystemVerilog 形式化验证](zipcpu-formal-verification.md)**，立刻用 `SymbiYosys` 给自己写的 FIFO、仲裁器与 AXI 外设加上 `f_past_valid` 与 $k$-归纳证明；随后学习 **[UCSD CSE 241A & OpenSTA](ucsd-sta-physical-design.md)** 掌握 `.sdc` 约束编写与跨时钟域时序路径排查；若涉及加解密、Root-of-Trust 安全启动或车规芯片，继续攻克 **[ChipWhisperer 硬件安全](hardware-security-chipwhisperer.md)**。
- **赛道 B · 数字 EDA 算法研发与开源后端核心开发者**：
  先修完《数学与物理基石》中的线性代数（`MIT 18.06`）与凸优化（`Stanford EE 364A`），随后按顺序打穿 **[Rutenbar VLSI CAD](rutenbar-vlsi-cad.md)**（亲手用 Python 实现 ROBDD 与解析布局器）$\rightarrow$ **[UCSD CSE 241A & OpenSTA](ucsd-sta-physical-design.md)**（深入阅读 C++ 开源引擎 `OpenSTA` 与 `OpenROAD` 的图遍历及增量重定时源码）$\rightarrow$ **[ZipCPU Formal](zipcpu-formal-verification.md)**（理解 AIG 图重写与 SMT 模型检验接口）。
- **赛道 C · 模拟/混合信号 IC 设计自动化（Analog EDA / AI4EDA）研究者**：
  务必先扎实修完《模拟集成电路核心》中的 **`Stanford EE 214B`（$g_m/I_D$ 现代设计方法）** 以及 **`Stanford EE 364A`（凸优化）**，确保自己具备手算两级运放极零点、压摆率与热噪声的物理直觉；在此基础上直接切入 **[模拟电路自动化综合](analog-eda-sizing-automation.md)**，用 `ngspice` + `SkyWater SKY130` 复现从几何规划到多保真度贝叶斯寻优的全链路闭环。
