# 好书推荐

在电子工程里，一本写得糟糕的教材杀伤力极大：它会在第一章突然扔给你十几个没有物理来由的偏微分方程或等效电路参数，让你误以为自己没有学硬件的天赋。相反，真正优秀的教材从来不会藏着掖着——作者会先告诉你**工程师当年遇到了什么物理瓶颈、为了绕开它做了什么近似假设、这个近似在什么频率或尺寸下会失效**。

下面按本书的 17 个专业板块，挑出经过时间检验、真正适合自学精读或放在案头随时备查的经典书籍。许多作者甚至已将全书合法免费公开在课程主页上。

---

## 一、数学、概率优化与半导体器件物理

| 书名与作者 | 对应方向 | 为什么值得读 & 阅读建议 |
| :--- | :--- | :--- |
| ***Introduction to Linear Algebra***<br/>Gilbert Strang | 线性代数 | 配套 [MIT 18.06](courses/math-physics/mit-1806.md)。从四个基本子空间与投影视角讲透最小二乘、特征值与奇异值分解（SVD），彻底告别死算行列式。 |
| ***Div, Grad, Curl, and All That***<br/>H. M. Schey | 矢量场论与电磁数学 | 薄薄一百多页的小册子，用静电与流体直觉把散度、旋度、高斯定理和斯托克斯定理讲得通透无比，是啃麦克斯韦方程前的最佳减震垫。 |
| ***Convex Optimization***<br/>Stephen Boyd & Lieven Vandenberghe | 凸优化（[官方免费 PDF](https://web.stanford.edu/~boyd/cvxbook/)） | 配套 [Stanford EE 364A](courses/math-physics/stanford-ee364a.md)。无论做模拟电路自动综合、天线波束赋形、压缩感知还是机器人 MPC 轨迹优化，这本开源巨著都是共同的数学武器库。 |
| ***Modern Semiconductor Devices for Integrated Circuits***<br/>Chenming Hu（胡正明） | 半导体与 CMOS 器件（[官方免费 PDF](https://www.chu.berkeley.edu/modern-semiconductor-devices-for-integrated-circuits-chenming-calvin-hu-2010/)） | 配套 [UCB EE 130](courses/semiconductor-photonics/ucb-ee130-devices.md)。FinFET 发明人胡正明教授撰写，不堆砌繁琐量子力学推导，直击能带图、PN 结、MOS 电容 C-V 与短沟道效应物理图像。 |
| ***Silicon Photonics Design: From Devices to Systems***<br/>Lukas Chrostowski & Michael Hochberg | 硅基光电子 | 配套 [UBC Phot1x](courses/semiconductor-photonics/ubc-siepic-photonics.md)。把波导模式、定向耦合器、微环谐振器与 FDTD/紧凑模型仿真和晶圆厂 PDK 版图设计真正串了起来。 |

---

## 二、电路、模拟 IC、混合信号芯片与板级高速硬件

| 书名与作者 | 对应方向 | 为什么值得读 & 阅读建议 |
| :--- | :--- | :--- |
| ***Foundations of Analog and Digital Electronic Circuits***<br/>Anant Agarwal & Jeffrey Lang | 电路与电子导论 | 配套 [MIT 6.002](courses/circuits/mit-6002.md)。把集总参数电路、MOS 开关逻辑、暂态响应与小信号放大自然融为一炉，比传统先啃半年纯电阻网络网孔法的教材现代得多。 |
| ***The Art of Electronics (3rd Ed.)***<br/>Paul Horowitz & Winfield Hill | 板级模拟与混合硬件实战 | 哈佛物理系实验室走出来的实战宝典，几乎没有多余数学花架子，全是真实元器件选型、低噪声前端、精密恒流源、电源纹波抑制与接地避坑经验，适合放在实验台边随时翻阅。 |
| ***Design of Analog CMOS Integrated Circuits (2nd Ed.)***<br/>Behzad Razavi | 模拟集成电路核心 | 俗称“拉扎维模电”。电路拓扑直觉极强，从单级放大、电流镜、差分对、频率响应、噪声、反馈一路推到两级运放补偿与带隙基准，是建立 CMOS 电路语感的必经之路。 |
| ***Systematic Design of Analog CMOS Circuits: Using Pre-Computed Lookup Tables***<br/>Paul Jespers & Boris Murmann | 现代 $g_m/I_D$ 模拟 IC 设计 | 配套 [Stanford EE 214B](courses/analog-ic/stanford-ee214b.md)。补齐传统教材“手算平方律在纳米工艺失准”的关键缺口，手把手教你用预计算查找表做噪声-带宽-功耗折中正向综合。 |
| ***Understanding Delta-Sigma Data Converters (2nd Ed.)***<br/>Shanthi Pavan, Richard Schreier & Gabor Temes | 数据转换器（ADC/DAC） | 配套 [Delta-Sigma 课程](courses/mixed-signal-ic/delsig-oversampling-adc.md) 与开源 `delsig` 工具箱，从过采样噪声整形直觉一直讲到连续时间 $\Delta\Sigma$ 环路延迟补偿与 DAC 失配整形。 |
| ***Signal and Power Integrity — Simplified (3rd Ed.)***<br/>Eric Bogatin | 高速 PCB 信号/电源完整性 | 配套 [SI/PI 课程](courses/pcb-highspeed-hw/bogatin-feranec-sipi.md)。完全不用枯燥的场方程吓人，把特征阻抗、端接反射、差分串扰、参考平面跨分割与目标阻抗去耦网讲得一清二楚。 |
| ***Electromagnetic Compatibility Engineering***<br/>Henry W. Ott | 硬件 EMC / 接地与屏蔽 | 配套 [EMC 课程](courses/pcb-highspeed-hw/emc-grounding-esd.md)。破除“模拟地数字地随便割开单点连个磁珠”等玄学迷信，从高频回流最小电感路径讲透辐射与抗扰度。 |

---

## 三、数字逻辑、计算机体系结构、EDA 与软硬协同

| 书名与作者 | 对应方向 | 为什么值得读 & 阅读建议 |
| :--- | :--- | :--- |
| ***Digital Design and Computer Architecture (RISC-V Edition)***<br/>Sarah Harris & David Harris | 数字逻辑入门与 CPU 数据通路 | 配套 [ETHZ DDCA](courses/digital-arch/ethz-ddca.md)。插图幽默直观，从 CMOS 逻辑门、组合/时序电路、SystemVerilog 一直带你写出单周期、多周期与五级流水线 RISC-V 处理器。 |
| ***Computer Architecture: A Quantitative Approach (6th Ed.)***<br/>John Hennessy & David Patterson | 高级体系结构与加速器 | 图灵奖得主撰写的“量化研究方法”。后几章关于乱序超标量、存储层次、多线程向量/GPU 以及领域专用加速器（DSA / TPU）的定量分析是所有芯片架构师的共同读本。 |
| ***CMOS VLSI Design: A Circuits and Systems Perspective (4th Ed.)***<br/>Neil Weste & David Harris | 数字集成电路物理与电路级实现 | 架起“Verilog 逻辑门”到“晶体管版图与静态时序功耗”之间的桥梁：逻辑努力（Logical Effort）、SRAM 6T 单元读写裕度、加法器树、时钟树分布与低功耗门控讲得极细致。 |
| ***VLSI Physical Design: From Graph Partitioning to Timing Closure (2nd Ed.)***<br/>Andrew B. Kahng, Jens Lienig 等 | 数字后端与 EDA 算法 | 配套 [UCSD CSE 241A](courses/eda-verification/ucsd-sta-physical-design.md)。清晰梳理划分、布图规划、全局/详细布局、时钟树综合（CTS）、全局/详细布线与时序收敛的核心算法流程。 |
| ***Computer Systems: A Programmer's Perspective (CS:APP, 3rd Ed.)***<br/>Randal Bryant & David O'Hallaron | 软硬交界系统底层 | 配套 [CMU 15-213](courses/hw-sw-codesign/cmu-15213-csapp.md)。站在硬件指令集、流水线、Cache 与虚拟内存页表之上看 C 程序、链接器与操作系统进程，打通软硬件任督二脉。 |

---

## 四、信号处理、无线通信、控制机器人、射频与电力电子

| 书名与作者 | 对应方向 | 为什么值得读 & 阅读建议 |
| :--- | :--- | :--- |
| ***Signals and Systems (2nd Ed.)*** & ***Discrete-Time Signal Processing (3rd Ed.)***<br/>Alan V. Oppenheim 等 | 信号与系统 & 数字信号处理 | 配套 [MIT RES.6-007](courses/signals-dsp/mit-res6007.md) 与 [RES.6-008](courses/signals-dsp/mit-res6008-ee123.md)。推导极其严密，课后习题梯度极佳，建议配合 Python 绘图对照时频性质阅读。 |
| ***Fundamentals of Wireless Communication***<br/>David Tse & Pramod Viswanath | 无线通信（[官方免费 PDF](https://web.stanford.edu/~dntse/wireless_book.html)） | 配套 [无线通信与 OFDM](courses/communications-wireless/tse-wireless-ofdm.md)。从多径物理无线信道直接切入相干时间/带宽、分集、OFDM 与 MIMO 空时编码，完全贴合现代 4G/5G/Wi-Fi 物理层架构。 |
| ***Information Theory, Inference, and Learning Algorithms***<br/>David J. C. MacKay | 信息论与纠错码（[官方免费 PDF](https://www.inference.org.uk/itprnn/book.pdf)） | 配套 [MacKay 信息论](courses/communications-wireless/mackay-itila.md)。把香农信道容量、低密度奇偶校验码（LDPC）、因子图置信传播与贝叶斯推断融会贯通，充满奇思妙想。 |
| ***Feedback Systems: An Introduction for Scientists and Engineers (2nd Ed.)***<br/>Karl Johan Åström & Richard M. Murray | 反馈控制（[官方免费在线版](https://fbsbook.org/)） | 配套 [经典与现代反馈控制](courses/control-systems/douglas-mit-6302.md)。同时兼顾状态空间与频域回路成形（Loop Shaping），彻底讲清鲁棒稳定裕度与积分抗饱和等工程痛点。 |
| ***Modern Robotics: Mechanics, Planning, and Control*** & ***Underactuated Robotics***<br/>Kevin Lynch & Frank Park / Russ Tedrake | 机器人运动学与最优控制（均官方免费公开） | 前者（`modernrobotics.org`）用旋量指数积优雅取代繁琐易错的 DH 参数法；后者（`underactuated.mit.edu`）将非线性动力学、轨迹优化、LQR/MPC 与 `Drake` 代码实验无缝结合。 |
| ***Microwave Engineering (4th Ed.)*** & ***RF Microelectronics (2nd Ed.)***<br/>David M. Pozar / Behzad Razavi | 微波无源网络 & 射频芯片设计 | Pozar 讲透传输线、史密斯圆图、S 参数矩阵、功分器与微带滤波器；Razavi 讲透板级收发机架构指标预算（NF / IIP3 / 相噪）如何分解到片上 LNA、混频器与 VCO。 |
| ***Fundamentals of Power Electronics (3rd Ed.)***<br/>Robert W. Erickson & Dragan Maksimović | 开关电源与电力电子 | 配套 [CU Boulder ECEN 5797](courses/power-energy/cuboulder-ecen5797.md)。从伏秒平衡、电荷平衡到平均开关小信号线性化、环路补偿、软开关与磁性元件设计，结构清晰严密。 |
