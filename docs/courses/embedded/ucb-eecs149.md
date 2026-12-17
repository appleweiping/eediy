# UCB EECS 149：嵌入式与信息物理系统导论（Introduction to Embedded and Cyber-Physical Systems）

> - **开课院校 / 授课教师**：加州大学伯克利分校（UC Berkeley） / Edward A. Lee & Sanjit A. Seshia
> - **先修要求**：嵌入式 C 编程基础、信号与系统/常微分方程常识，以及基本状态机与计算机组成概念（建议先修完 [Stanford CS 107E](stanford-cs107e.md) 或 [UT Austin ECE 319K](utaustin-ee319k.md)）
> - **实验与仿真工具栈**：嵌入式 C、`nRF52840` / Kobuki 机器人平台、`Lingua Franca`（确定性并发 CPS 协同语言）、`Python` 实时可调度性与模型检验分析，以及异构 SoC 软硬协同实践（含多板 **Xilinx Zynq `PYNQ-Z2`** 实战参考项目 [`Embedded-Cry-Detection-and-Soothing-System`](https://github.com/appleweiping/Embedded-Cry-Detection-and-Soothing-System)）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：95–120 小时（精读 Lee & Seshia 免费 MIT Press 权威教材 + 传感器融合/混合状态机实验 + 硬实时响应时间分析与形式化验证习题）

## 课程定位：为什么飞控、自动驾驶与医疗监护仪绝不能靠“跑了半天没死机”来签核？

学完裸机驱动、外设接口与 RTOS 内核后，你已经能熟练读出六轴 IMU 陀螺仪数据并驱动电机运转了。然而当你真正主持设计一架四旋翼无人机飞控、汽车防抱死制动系统（ABS）、精密医疗监护执行器或电网继电保护装置时，一个严酷的物理质变横亘在面前：**在通用桌面或互联网软件里，“某次计算耗时从 2 ms 抖动到了 25 ms”最多让网页动画掉一帧；而在与连续物理世界闭环耦合的信息物理系统（Cyber-Physical Systems, CPS）里，25 ms 的反馈环路相位滞后会直接吃光控制器的相位裕度（Phase Margin），导致无人机在空中剧烈振荡发散坠毁！**

由 CPS 学科奠基人 **Edward A. Lee** 与形式化验证领军学者 **Sanjit A. Seshia** 在伯克利联手创立并编写同名免费 MIT Press 教材的 **EECS 149**，是将**连续物理动力学（微分方程）、离散混合自动机（Hybrid Automata）、硬实时调度精确数学证明（RMS / EDF / 响应时间分析 RTA）以及线性时序逻辑形式化模型检验（LTL Model Checking）**熔铸为一体的系统架构总师课。

---

## 四大核心理论与系统架构支柱

### 1. 连续物理动力学与离散软件的混合建模（Hybrid Systems & Extended FSMs）

真实机器人与机电受控对象既不是纯连续微分方程，也不是孤立的离散状态机，而是**混合自动机（Hybrid Automata）**：系统在某一个离散模态（如“恒速巡航”或“再生制动”）下演化一套非线性常微分方程 $\dot{\mathbf{x}}(t) = f(\mathbf{x}(t), \mathbf{u}(t))$；一旦物理状态跨越某个守卫阈值条件（Guard），系统瞬间发生离散模态跃迁并执行状态重置映射（Reset Map）。课程深入剖析了两类导致真实硬件毁损的建模病态缺陷：

- **芝诺行为（Zeno Behavior）**：在有限物理时间内触发无限次离散状态瞬时切换（导致数字仿真器时间彻底卡死、物理继电器高频打火烧毁）；
- **边界噪声颤振（Boundary Chattering）**：ADC 采样叠加毫伏级热噪声在单一阈值上下抖动引发执行器疯狂启停，以及如何通过具有数学稳定性保证的**迟滞状态机（Hysteresis Guards）**彻底根除颤振。

### 2. 超越脆弱的共享内存多线程：确定性并发与 `Lingua Franca`

基于 Edward Lee 震动系统界的经典论文 *The Problem with Threads*，课程一针见血地指出：在传统多线程共享内存与互斥锁之上修修补补，本质上是把天文数字级的非确定性执行交错（Nondeterminism）主动请进了安全关键系统。EECS 149 系统对比了同步反应式模型（Synchronous-Reactive）、数据流 Actor 模型，以及伯克利团队开源的新一代确定性反应式协调语言 **`Lingua Franca`（LF）**——将**逻辑时间标签与物理截止期（`deadline(5 msec)`）**提升为语言一等公民，在架构编译期彻底消灭数据竞争。

### 3. 硬实时调度精确数学：超越 69.3% 界限的响应时间分析（RTA）

不再靠拍脑袋给 RTOS 任务拍优先级！课程给出严格的可调度性数学证明链条：

- **单调速率调度（Rate Monotonic Scheduling, RMS）**：周期 $T_i$ 越短的任务赋予越高的固定静态优先级。虽然著名的 Liu & Layland 充分条件利用率上界为 $\sum_{i=1}^n \frac{C_i}{T_i} \le n(2^{1/n} - 1) \to \ln 2 \approx 69.3\%$，但课程进一步教你使用**精确最坏响应时间不动点迭代方程（Exact Response-Time Analysis, RTA）**：
  $$R_i^{(k+1)} = C_i + \sum_{j \in hp(i)} \left\lceil \frac{R_i^{(k)}}{T_j} \right\rceil C_j$$
  精准判定那些总 CPU 利用率高达 85%–95%（例如谐波周期任务集！）是否依然 100% 满足硬截止期 $R_i \le D_i$！
- **最早截止期优先（EDF）与优先级反转**：证明动态优先级 EDF 在单核无阻塞理想条件下达到 **100% CPU 利用率充要边界**，剖析过载工况下的连锁违约效应，并定量核算加入**优先级继承（PIP）/ 优先级天花板协议（PCP）**后的最大阻塞时间项 $B_i$。

### 4. 线性时序逻辑（LTL）与安全关键状态空间形式化验证

台架测试只能抽样有限条物理轨迹，永远无法证明极端并发输入下协议死锁不存在。Sanjit Seshia 教授引入**线性时序逻辑（Linear Temporal Logic, LTL）**——用 `G`（Globally 全局安全性）、`F`（Finally 最终活性）、`U`（Until）、`X`（Next）严密刻画诸如“一旦异常音频/碰撞告警触发（`alarm`），致动器必须在 10 ms 内进入安抚/制动模态且在传感器恢复前绝不提前掉电”，并通过模型检验器自动搜索整个可达状态空间输出最短违规反例轨迹。

---

## 动手迷你实验：30 行 Python 实现硬实时任务集精确最坏响应时间（RTA）签核引擎

下面这段零依赖 Python 脚本实现了工业界航电与车规实时操作系统（AUTOSAR / OSEK）标准采用的**含互斥锁阻塞项 $B_i$ 的精确响应时间不动点迭代算法**——你会亲眼看到一个总利用率达 **88.0%**（远超 Liu-Layland 78.0% 充分上界，朴素公式无法判断！）的三任务机电控制系统，如何被精确数学证明每一项任务的硬截止期均 100% 收敛达标：

```python
#!/usr/bin/env python3
"""Exact Hard-Real-Time Response-Time Analysis (RTA) with Mutex Blocking B_i."""
import math

# Task tuple: (name, WCET C_i [ms], Period T_i [ms], Deadline D_i [ms], Max Blocking B_i [ms])
# Ordered strictly by Rate-Monotonic priority (shortest period = highest priority)
TASKS = [
    ("FOC_Current_Loop",  0.35,  1.0,  1.0, 0.05),  # U = 35.0%
    ("IMU_Attitude_EKF",  1.40,  5.0,  5.0, 0.15),  # U = 28.0%
    ("Sonar_Obstacle_SM", 5.00, 20.0, 20.0, 0.00),  # U = 25.0% -> Total U = 88.0%!
]

def verify_rta_schedulability(tasks: list[tuple[str, float, float, float, float]]) -> None:
    n = len(tasks)
    total_u = sum(c / t for _, c, t, _, _ in tasks)
    ll_bound = n * (2.0 ** (1.0 / n) - 1.0)
    print(f"Total CPU Utilization : {total_u*100:.1f}% (Liu-Layland Sufficient Bound: {ll_bound*100:.1f}%)\n")

    for i, (name, c_i, t_i, d_i, b_i) in enumerate(tasks):
        # Fixed-point iteration: R_{k+1} = C_i + B_i + sum_{j < i} ceil(R_k / T_j) * C_j
        r = c_i + b_i
        while True:
            interference = sum(math.ceil(r / tasks[j][2]) * tasks[j][1] for j in range(i))
            r_next = c_i + b_i + interference
            if r_next > d_i:
                print(f"[FAIL] {name:18s} | WCRT > {d_i:.2f} ms DEADLINE MISSED!")
                break
            if abs(r_next - r) < 1e-9:
                slack_pct = (d_i - r_next) / d_i * 100.0
                print(f"[PASS] {name:18s} | WCRT = {r_next:5.2f} ms <= D = {d_i:5.2f} ms (Margin: {slack_pct:4.1f}%)")
                break
            r = r_next

if __name__ == "__main__":
    verify_rta_schedulability(TASKS)
```

---

## 异构软硬协同 CPS 系统集成参考案例：多板 `PYNQ-Z2` 端侧感知与执行闭环

EECS 149 最推崇通过一个端到端异构硬件大项目，将**物理声学/运动传感器采样、边缘信号特征提取、跨节点通信协议与确定性状态机执行器控制**串联成闭环系统：

- **实战工程参考（[`appleweiping/Embedded-Cry-Detection-and-Soothing-System`](https://github.com/appleweiping/Embedded-Cry-Detection-and-Soothing-System)）**：该开源项目基于多块 **Xilinx Zynq-7000 `PYNQ-Z2`（双核 ARM Cortex-A9 + Artix-7 FPGA 可编程逻辑）** 异构开发板构建了一套完整的端侧婴儿啼哭实时声学检测、多板状态协同与自动安抚闭环信息物理系统。你可以对照项目源码观察如何拆解**传感器—特征计算—跨板通信—电机/音频致动器全链路延迟预算（Sensor-to-Actuator Latency Budget）**，以及如何用层次化状态机隔离传感器瞬态误触发（迟滞防抖守卫）与物理执行器安全互锁。

---

## CPS 工程实战避坑准则

!!! warning "信息物理系统设计中最危险的两个工程盲区"
    - **把“平均执行时间（Average Execution Time）”错当成“最坏情况执行时间（WCET）”代入调度公式**：桌面跑分看平均值，硬实时系统只看最坏情况尾延迟！一次冷指令缓存未命中（I-Cache Miss）、一次触发动态 `malloc` 碎片合并或一个未设迭代上限的数据相关循环，足以让平时耗时 0.2 ms 的任务瞬间暴涨到 4.5 ms 击穿整个系统的截止期证明。硬实时关键环路严禁动态堆内存分配，且所有循环必须有静态上界！
    - **忽略采样抖动（Sampling Jitter）等价于注入高频相位噪声**：即使控制器算完没有超时，如果 ADC 触发采样时刻不是由硬件定时器（Hardware Timer Trigger）直接硬连线启动、而是靠软件任务 `vTaskDelay(1)` 醒来后再手动触发转换，RTOS 高优先级任务抢占带来的 $\Delta t$ 采样时刻抖动在高频信号 $x(t)$ 上会直接转化为 $\Delta V \approx \frac{dx}{dt}\Delta t$ 的巨大等效幅值测量误差！**周期数据采集务必使用“硬件定时器直接触发 ADC + DMA 搬运完成再中断唤醒任务”的零抖动架构。**

---

## 公开资源、免费教材与项目链接

- **Lee & Seshia 权威教材官方合法免费高清 PDF 下载站（*Introduction to Embedded Systems: A Cyber-Physical Systems Approach, 2nd Edition*, MIT Press）**：<https://ptolemy.berkeley.edu/books/leeseshia/>
- **UC Berkeley EECS 149 官方课程主页与最新实验手册档案**：<https://www2.eecs.berkeley.edu/Courses/EECS149/>
- **`Lingua Franca` 开源确定性并发与实时 CPS 协同语言官网**：<https://www.lf-lang.org/>
- **多板异构 `PYNQ-Z2` 端侧感知与自动闭环控制 CPS 项目参考仓库（`Embedded-Cry-Detection-and-Soothing-System`）**：<https://github.com/appleweiping/Embedded-Cry-Detection-and-Soothing-System>
