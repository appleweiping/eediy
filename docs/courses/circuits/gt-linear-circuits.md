# Georgia Tech ECE 2040: Linear Circuits 1 & 2（线性电路分析基础与交流稳态）

> - **开课院校 / 授课教师**：Georgia Institute of Technology / Bonnie H. Ferri
> - **先修要求**：单变量微积分（MIT 18.01）、复数代数运算与基础电磁物理概念
> - **实验与仿真工具栈**：`LTspice`（配合 Python 计算复矩阵相量方程核验手算结果）
> - **课程难度**：🌟🌟🌟
> - **预计学时**：50–65 小时（Linear Circuits 1: DC Analysis + Linear Circuits 2: AC Analysis 两门紧凑专项课 + 习题与 SPICE 对账）

## 为什么在 MIT 6.002 之外，你还需要一门专治“手算基本功不牢”的硬核训练营？

**MIT 6.002** 和 **UCB EECS 16A/B** 在抽象架构与跨学科视野上登峰造极，但很多自学者在推进到后续的 **UCLA Razavi 模拟集成电路** 或 **电力电子** 时，常常暴露出一个致命短板：**电路基本功肌肉记忆不过关**——看到带受控源（Dependent Sources，如晶体管跨导 `g_m v_gs` 和输出电导 `r_o`）的三节点网络列不准节点电压方程；碰到复阻抗串并联相量（Phasor）算错相位象限；看到三相或无功功率因数校正一头雾水；画 Bode 图渐近线时把零极点斜率叠加和转折点 `-3 dB` / `±45°` 相移搞混。

佐治亚理工学院（Georgia Tech，全美规模最大、工程训练最扎实的 ECE 重镇之一）副院长 **Bonnie Ferri** 教授主讲的 **ECE 2040（在线公开版拆分为 Coursera 上的 *Linear Circuits 1: DC Analysis* 与 *Linear Circuits 2: AC Analysis*）**，正是补齐这套硬桥硬马电路基本功的最佳靶场。它没有冗长玄虚的铺垫，每一讲短小精悍、直奔高频工程拓扑，堪称“模拟电路与电力系统之前的标准化肌肉记忆训练营”。

## 核心训练模块与工程硬功夫

### 第一部分：直流网络、受控源等效与一阶瞬态（DC Analysis）

1. **系统化节点电压法（Nodal Analysis）与网孔电流法（Mesh Analysis）**
   彻底练熟超级节点（Supernode，跨接在两个非参考节点之间的独立/受控电压源）与超级网孔（Supermesh）的标准列写流程。**特别要重点攻克含压控电流源（VCCS）与流控电压源（CCVS）的电路**——因为在后续一切模拟 IC 小信号分析中，每一颗晶体管本质上都是一个受控电流源！
2. **戴维南/诺顿端口输出阻抗测定法（Test-Source Method）**
   当网络内部含有受控源时，不能再简单“关断电源串并联求电阻”，必须熟练运用**外加测试电压源 `v_test` 求注入电流 `i_test`（`R_th = v_test / i_test`）**的标准手法——这正是日后在 Razavi 课上手算共源共栅（Cascode）放大器超高输出阻抗 `≈ g_m r_o²` 的唯一法定招式。
3. **经典运算放大器负反馈积木块与一阶 `RC`/`RL` 开关瞬态**
   系统梳理同相、反相、差分仪表放大、求和器、电压跟随缓冲器的输入/输出阻抗特性（看清为什么反相放大器的输入阻抗只有 `R_1` 会拖垮高内阻传感器，而仪表放大器三运放结构能同时兼顾高输入阻抗与高共模抑制比 CMRR），并建立三要素法 `x(t) = x(∞) + [x(0⁺) - x(∞)] e^(-t/τ)` 秒解任意一阶开关切换瞬态的速度。

### 第二部分：交流相量稳态、复功率与频率响应滤波器（AC Analysis）

1. **相量域变换（Phasor Domain）与复阻抗代数**
   将正弦稳态微分方程彻底转换到复频域 `V = I · Z(jω)`，在相量域内无缝复用直流学过的节点法、叠加定理和戴维南等效（包括最大共轭功率传输定理 `Z_L = Z_th*`，即射频阻抗匹配网络的起点）。
2. **瞬时功率、有功/无功/视在复功率与功率因数校正（PFC）**
   这是 MIT 6.002 几乎略过、但在电机驱动、电网并网逆变器与工业电源设计中不可或缺的板块：搞清复功率 `S = P + jQ = ½ V I*`、感性负载滞后功率因数 `cos(θ)` 以及并联补偿电容提升输电效率的定量计算。
3. **传递函数、Bode 幅相渐近线手绘与无源/有源滤波器综合**
   练就“看一眼传递函数 `H(s)` 分子分母因式分解，30 秒内徒手画出幅频 dB/decade 折线与相频曲线”的本领，涵盖一阶/二阶低通、高通、带通、陷波（Notch，如滤除 `50/60 Hz` 工频干扰）无源及运放有源（Sallen-Key 等）拓扑。

## 公开资源与经典教材搭配

- **Coursera 公开课第 1 部 — *Linear Circuits 1: DC Analysis*（Georgia Tech，支持免费旁听 Audit 观看完整教学视频与讲义）**：<https://www.coursera.org/learn/linear-circuits-dcanalysis>
- **Coursera 公开课第 2 部 — *Linear Circuits 2: AC Analysis***：<https://www.coursera.org/learn/linear-circuits-ac-analysis>
- **Georgia Tech ECE 学院主页**：<https://ece.gatech.edu/>
- **仿真对账利器 `LTspice`**：<https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html>
- **推荐刷题参考书**：Charles K. Alexander & Matthew N. O. Sadiku, *Fundamentals of Electric Circuits*（俗称 Alexander & Sadiku《电路基础》，例题极其丰富清晰，非常适合哪里薄弱翻哪章针对性强化）。

## 自学高效通关策略：手算 + `LTspice` 自检闭环

如果你是配合 **MIT 6.002** 同步学习，只需花费 **25–30 小时** 专攻本课的 **含受控源戴维南等效、交流相量矩阵、复功率与有源滤波器 Bode 图** 四个模块即可；如果是零基础起步，先刷完这门课再去听 MIT 6.002 会如履平地。

**没有自动批改权限时如何 100% 保证做题正确率？** `LTspice` 就是你永远不会算错的随身助教：

- 手算完一道含受控源的戴维南等效题，在 `LTspice` 里用 `bi`（任意行为电流源）或 `g`（压控电流源）搭出原图，跑一次 `.tf V(out) Vin` 指令，仿真器直接吐出精确到小数点后六位的戴维南增益、输入阻抗与输出阻抗；
- 手绘完一道二阶带通或陷波滤波器的 Bode 折线图，立刻用 `.ac dec 100 1 1Meg` 扫频叠印，检查自己在极点转折频率处的真实峰值（由 `Q` 值决定）与折线近似偏差了几分贝。做到 30 道题手算与 SPICE 零误差对上，你的线性电路基本功就彻底过关了。
