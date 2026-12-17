# UCB EECS 149：嵌入式与信息物理系统导论（Introduction to Embedded and Cyber-Physical Systems）

> - **开课院校 / 授课教师**：加州大学伯克利分校（UC Berkeley） / Edward A. Lee & Sanjit A. Seshia
> - **先修要求**：嵌入式 C 编程基础、信号与系统/微分方程常识，以及基本状态机与计算机组成概念（建议先修完 CS 107E 或 EE 319K）
> - **实验与仿真工具栈**：嵌入式 C、nRF52840 / Kobuki 移动机器人平台、`Lingua Franca`（确定性并发 CPS 协同框架）、形式化模型检验工具（`SPIN` / `NuSMV` / UPPAAL 思想）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：95–120 小时（精读 Lee & Seshia 经典免费教材 + 传感器融合/机器人状态机实验 + 实时形式化分析习题）

## 课程定位：为什么飞控、自动驾驶与医疗起搏器的代码绝不能靠“跑着没崩”来验证？

学完裸机驱动（CS 107E）和外设接口（EE 319K）后，你已经能让电机转起来、能读出 IMU 陀螺仪数据了。但当你真正设计一架四旋翼无人机飞控、汽车防抱死制动系统（ABS）或电网同步相量控制器时，一个致命的工程质变出现了：**在通用软件里，“计算耗时从 2 ms 变成 25 ms”只是用户体验卡了一下；而在信息物理系统（Cyber-Physical Systems, CPS）里，25 ms 的控制环路抖动会直接破坏反馈系统的相位裕度（Phase Margin），导致无人机空中发散炸机！**

由 CPS 学科奠基人 **Edward A. Lee** 与形式化验证领军学者 **Sanjit A. Seshia** 在伯克利亲自创立并编写同名权威教材的 **EECS 149**，是全世界唯一一门将**连续物理动力学（微分方程）、离散并发混合状态机（Hybrid Systems）、硬实时操作系统调度数学（RMS / EDF / 优先级反转协议）以及时序逻辑形式化验证（LTL 模型检验）**熔铸为一体的殿堂级系统架构课。

## 四大核心理论与工程支柱

### 1. 连续物理世界与离散软件的混合建模（Hybrid Systems & Extended FSMs）

真实机器人与控制系统既不是纯连续微分方程，也不是纯离散状态机，而是**混合自动机（Hybrid Automata）**：例如恒温器或自动巡航赛车在某一个离散模态（Mode）下遵循一套非线性动力学微分方程 $\dot{x}(t) = f(x, u)$，一旦跨越某个物理阈值守卫条件（Guard），系统瞬间发生离散跃迁并重置状态变量。课程深刻剖析了离散建模中极易忽略的病态缺陷——**芝诺行为（Zeno Behavior，有限物理时间内发生无限次状态瞬时切换）**与传感器边界颤振（Chattering，如何通过迟滞区间 Hysteresis 消除）。

### 2. 并发计算模型与确定性时间语义（Concurrency, Threads & `Lingua Franca`）

Edward Lee 有一篇震动系统界的著名檄文 *The Problem with Threads*：在多线程共享内存与互斥锁之上修修补补，本质上是在把不确定的交错顺序（Nondeterminism）引入生死攸关的安全关键系统。EECS 149 带你对比同步反应式模型（Synchronous-Reactive）、数据流（Dataflow）、Actor 模型以及团队近年开源的确定性反应式协调语言 **`Lingua Franca`（LF）**——将**物理时间（Physical Time）与逻辑时间（Logical Time）**提升为编程语言的一等公民，在架构层面消灭数据竞争与时序不确定性。

### 3. 硬实时调度理论与火星探路者号事故复盘（Real-Time Scheduling: RMS, EDF & Priority Inversion）

不再靠拍脑袋给 RTOS 任务分配优先级！课程给出严格的数学可调度性判据：

- **单调速率调度（Rate Monotonic Scheduling, RMS）**：周期越短的任务赋予越高静态优先级，推导著名的 Liu & Layland 利用率上界 $\sum_{i=1}^n \frac{C_i}{T_i} \le n(2^{1/n} - 1)$（当 $n \to \infty$ 时收敛至 $\ln 2 \approx 69.3\%$），并指出何时利用率超过 $69.3\%$ 依然可调度的精确响应时间分析法；
- **最早截止期优先（Earliest Deadline First, EDF）**：动态优先级如何在单核无互斥阻塞理想条件下达到 **100% CPU 利用率可调度充要边界**，以及它在过载（Overload）工况下发生多米诺骨牌式连锁违约的工程软肋；
- **优先级反转（Priority Inversion）与优先级继承/天花板协议（PIP / PCP）**：完整复盘 1997 年 NASA 火星探路者号（Mars Pathfinder）在火星表面频繁看门狗重启的经典真实事故——一个中优先级气象通信任务如何抢占了持有共享总线互斥锁的低优先级任务，从而把最高优先级的总线管理任务活活饿死，以及 VxWorks 如何通过开启一行 **优先级继承（Priority Inheritance）** 标志远程救活探测车！

### 4. 线性时序逻辑与安全关键系统形式化验证（LTL Specification & Model Checking）

测试只能证明 Bug 存在，永远无法证明极端时序交错下 Bug 不存在。Sanjit Seshia 教授用极清晰的工程语言引入**线性时序逻辑（Linear Temporal Logic, LTL）**——用 `G`（Globally 永远满足安全性 Safety）、`F`（Finally 终将达成活性 Liveness）、`U`（Until）、`X`（Next）精确形式化刻画诸如“一旦安全气囊碰撞传感器触发，制动执行器必须在 5 ms 内且在下一帧复位前响应”，并通过可达性状态空间搜索（Reachability & Model Checking）自动生成反例轨迹（Counterexample Trace）揪出隐藏极深的协议死锁。

## 传感器—计算—执行器全链路延迟与抖动预算实战

在配套的机器人实验（基于 ARM Cortex-M4F `nRF52840`、六轴加速度计/陀螺仪倾角互补滤波与移动底盘避障攀爬状态机）中，你将亲手测量并核算**端到端传感器到执行器延迟预算（Sensor-to-Actuator Latency Budget）**：从 I2C/SPI 传感器内部抗混叠低通滤波器群延迟、总线传输耗时、中断排队抢占抖动、WCET（最坏情况执行时间）边界，一直到 PWM 电机驱动周期死区——真正建立起系统级总师的全局视角。

## 公开资源与免费权威教材

- **Lee & Seshia 经典教材官方免费下载站（*Introduction to Embedded Systems: A Cyber-Physical Systems Approach*, MIT Press 第二版完整高清 PDF 合法免费公开！）**：<https://ptolemy.berkeley.edu/books/leeseshia/>
- **UC Berkeley EECS 149 官方课程目录与大纲档案**：<https://www2.eecs.berkeley.edu/Courses/EECS149/>
- **Lingua Franca 开源确定性并发与实时 CPS 语言框架（现代 EECS 149 实验核心工具）**：<https://www.lf-lang.org/>
