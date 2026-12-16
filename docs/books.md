# 好书推荐

公开课视频最擅长帮你在前 20 分钟建立**物理直觉（Physical Intuition）**，但电子工程里大量关乎成败的细节——比如小信号模型的极点零点近似条件、BSIM 跨导效率曲线查表、跨时钟域亚稳态平均无故障时间（MTBF）推导、开关电源状态空间平均法——必须靠翻烂一本经典教材并亲手推完课后题才能真正内化。

这里不列冗长的书单，每个子方向只推荐 **1–2 本经过全球顶尖院系几十年检验的“看家圣经”**。

---

## 一、 电路、模电与模拟/射频集成电路

- ***Foundations of Analog and Digital Electronic Circuits*** — **Anant Agarwal & Jeffrey H. Lang**
    - **对应课程**：[MIT 6.002](courses/circuits/mit-6002.md)
    - **推荐理由**：可能是全世界把“电路分析 → 数字开关 → 模拟放大器 → 瞬态响应”讲得最连贯的入门教材。开篇提出的**集总参数约束（Lumped-Matter Discipline）**直接点透了电路理论作为麦克斯韦方程组低频近似的物理边界，比一上来就背基尔霍夫套公式的传统教材高出一个维度。
- ***Microelectronic Circuits*（第 8 版）** — **Adel S. Sedra, Kenneth C. Smith 等**
    - **对应课程**：本科模电 / 微电子全周期案头字典
    - **推荐理由**：俗称“Sedra & Smith 大砖头”。如果你觉得单看讲义做不出题，这本书提供了最详尽的分立与集成 BJT/MOS 电路例题库和循序渐进的习题阶梯，适合当工具书随查随练。
- ***Design of Analog CMOS Integrated Circuits*（第 2 版）** — **Behzad Razavi**
    - **对应课程**：[UCLA Razavi 电子学](courses/analog-ic/ucla-razavi-electronics.md)、[UCB EE 140](courses/analog-ic/ucb-ee140-240.md)
    - **推荐理由**：模拟 IC 界人手一本的“拉扎维蓝皮书”。从单级放大器、差分对、电流镜、频率响应、噪声、反馈一路讲到运放、稳定性补偿、带隙基准和锁相环。最大优点是几乎不靠死算大矩阵，处处教你“一眼看穿阻抗与主极点”的电路直觉。进阶混合信号与深亚微米器件效应时，可与 **Gray, Hurst, Lewis & Meyer**（*Analysis and Design of Analog Integrated Circuits*，第 5 版）互为补充。
- ***Systematic Design of Analog CMOS Circuits: Using Pre-Computed Lookup Tables*** — **Paul G. A. Jespers & Boris Murmann**
    - **对应课程**：[Stanford EE 214B](courses/analog-ic/stanford-ee214b.md)
    - **推荐理由**：从“课本平方律习题”迈向“真实纳米工艺流片”的分水岭之作。系统讲透如何提取并利用预计算的 BSIM $g_m/I_D$ 查表曲线，把增益、带宽、热噪声与功耗约束精确映射为晶体管的 $(W, L, I_D)$，与我们的 [xschem + ngspice + SKY130 开源模拟设计流](tools/analog-spice-sky130.md) 是天作之合。
- ***The Art of Electronics*（第 3 版）** — **Paul Horowitz & Winfield Hill**
    - **对应课程**：[MIT 6.101](courses/circuits/mit-6101.md) 及一切板级硬件实战
    - **推荐理由**：哈佛物理系长盛不衰的“电子学艺术”。几乎没有繁琐微积分，全是真实元器件选型、精密运放失调/输入偏置电流暗坑、低噪声前端、ADC/DAC 接口与电源去耦的实战真经。只要你画 PCB 或调板子，案头必放一本。
- ***RF Microelectronics*（第 2 版）** & ***Microwave Engineering*（第 4 版）** — **Behzad Razavi** / **David M. Pozar**
    - **对应课程**：[MIT 6.013](courses/em-rf-power/mit-6013.md)、[Razavi RF & PySDR](courses/em-rf-power/razavi-rf-pysdr.md)
    - **推荐理由**：Pozar 负责无源微波网络、传输线、史密斯圆图与散射参数（S 参数）；Razavi 负责有源 CMOS 射频收发机系统预算、LNA、混频器、VCO 相位噪声与频率综合器。两本合看即可打通天线到基带的完整射频链路。

---

## 二、 数字设计、计算机体系结构与数字 VLSI

- ***Digital Design and Computer Architecture*（RISC-V Edition）** — **Sarah L. Harris & David Harris**
    - **对应课程**：[ETHZ DDCA](courses/digital-arch/ethz-ddca.md)、[UCB CS 61C](courses/digital-arch/ucb-cs61c.md)
    - **推荐理由**：从 MOS 管开关、布尔代数、SystemVerilog RTL 编码规范（严格区分阻塞与非阻塞赋值）丝滑过渡到单周期、多周期和五级流水线 RISC-V 处理器设计，行文极其清爽幽默，零废话。
- ***Computer Organization and Design*（RISC-V Edition）** & ***Computer Architecture: A Quantitative Approach*（第 6 版）** — **David A. Patterson & John L. Hennessy**
    - **对应课程**：[UCB CS 61C](courses/digital-arch/ucb-cs61c.md)、[MIT 6.004](courses/digital-arch/mit-6004.md)、[Cornell ECE 4750](courses/digital-arch/cornell-ece4750.md)
    - **推荐理由**：图灵奖得主经典的“软硬件接口”与“量化研究方法”双璧。前者打牢流水线、Cache 与虚拟内存底盘；后者深入乱序执行（ Tomasulo ）、分支预测、多核缓存一致性协议与领域专用加速器（DSA）。
- ***CMOS VLSI Design: A Circuits and Systems Perspective*（第 4 版）** — **Neil H. E. Weste & David Harris**
    - **对应课程**：[MIT 6.375](courses/vlsi-fpga/mit-6375.md)、[TinyTapeout & OpenLane](courses/vlsi-fpga/tinytapeout-openlane.md)
    - **推荐理由**：数字芯片前后端全栈百科全书。涵盖逻辑努力（Logical Effort）延迟估算、静态与动态标准单元电路、功耗与互连线寄生、SRAM 阵列架构、时钟树综合以及可测性设计（DFT）。

---

## 三、 信号、通信、信息论与优化控制

- ***Signals and Systems*（第 2 版）** & ***Discrete-Time Signal Processing*（第 3 版）** — **Alan V. Oppenheim 等**
    - **对应课程**：[MIT RES.6-007](courses/signals-comms/mit-res6007.md)、[MIT RES.6-008 & UCB EE 123](courses/signals-comms/mit-res6008-ee123.md)
    - **推荐理由**：奥本海姆的这两本著作定义了全世界信号处理教学的标准语言。课后习题按 Basic / Advanced / Extension 分级，做透前两档，傅里叶、拉普拉斯、Z 变换与多速率滤波器组就再也不会混淆。
- ***Convex Optimization*** — **Stephen Boyd & Lieven Vandenberghe**（[作者官网免费公开 PDF](https://web.stanford.edu/~boyd/cvxbook/)）
    - **对应课程**：[Stanford EE 364A](courses/math-physics/stanford-ee364a.md)
    - **推荐理由**：现代电子信息工程的“通用数学外挂”。无论是 FIR 滤波器切比雪夫逼近、MIMO 无线功率分配、机器人最优轨迹还是模拟电路几何规划尺寸优化，这本书都能教你如何一眼识别或松弛成凸问题并直接交给求解器。
- ***Information Theory, Inference, and Learning Algorithms*** — **David J. C. MacKay**（[剑桥官网免费公开 PDF](https://www.inference.org.uk/itila/book.html)）
    - **对应课程**：[MacKay & MIT 6.050J](courses/signals-comms/mackay-itila.md)
    - **推荐理由**：罕见地把香农信息论、现代纠错码（LDPC / Turbo 码因子图）与贝叶斯统计推断、蒙特卡洛采样融为一炉的神作，满书都是可以马上用几十行 Python 跑出结果的趣味算法。无线通信方向可再加读 **David Tse & Pramod Viswanath** 的 *Fundamentals of Wireless Communication*（同样官网免费公开）。
- ***Feedback Systems: An Introduction for Scientists and Engineers*（第 2 版）** & ***Underactuated Robotics*** — **Karl J. Åström & Richard M. Murray** / **Russ Tedrake**
    - **对应课程**：[Control Bootcamp & MIT 6.302](courses/control-robotics/brunton-control-6302.md)、[MIT 6.832](courses/control-robotics/mit-6832.md)
    - **推荐理由**：两本均由作者在官网完全免费开源（[FBSwiki](https://fbswiki.org/) 与 [underactuated.mit.edu](https://underactuated.mit.edu/)）。前者把状态空间与经典频域控制无缝统一；后者直接把你带进现代非线性控制、李雅普诺夫凸优化验证与机器人运动规划的最前沿。

---

## 四、 嵌入式系统与电力电子

- ***Introduction to Embedded Systems: A Cyber-Physical Systems Approach*（第 2 版）** — **Edward A. Lee & Sanjit A. Seshia**（[官网免费公开 PDF](https://ptolemy.berkeley.edu/books/leeseshia/)）
    - **对应课程**：[UCB EECS 149](courses/embedded/ucb-eecs149.md)
    - **推荐理由**：跳出“教你怎么调某款单片机寄存器”的低维手册，从并发状态机、连续物理动力学耦合、实时可调度性理论与时序逻辑规约的高度帮你建立工业级嵌入式架构观。
- ***Fundamentals of Power Electronics*（第 3 版）** — **Robert W. Erickson & Dragan Maksimović**
    - **对应课程**：[CU Boulder ECEN 5797](courses/em-rf-power/cuboulder-power-electronics.md)
    - **推荐理由**：现代开关电源与电力电子领域无可争议的第一经典。从电感伏秒平衡、电容电荷平衡出发，一步步推导出 DC-DC 变换器的稳态等效电路、小信号传递函数、电流模控制与高频磁性元件设计。
