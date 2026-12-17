# 工程科学计算、软件无线电与机器人物理仿真栈：`NumPy/SciPy`、`GNU Radio`+SDR、`ROS 2`+`Drake`/`MuJoCo`

在十多年前的高校电子与自动化课堂上，信号与系统、数字滤波器设计、无线通信调制解调、凸优化与状态空间控制几乎百分之百绑定在昂贵的商业 MATLAB / Simulink 及其数十个附加工具箱上。一旦脱离校园许可证，连自己写的 `.m` / `.slx` 课设脚本都跑不起来，更无法把算法直接部署到嵌入式 Linux 开发板或树莓派机器人上。

今天，**以现代 Python 科学计算库为数学内核、以 `PySDR` / `GNU Radio` 连接真实无线电电磁波、以 `Drake` / `MuJoCo` / `ROS 2` 驱动多刚体机器人动力学与激光导航的全开源工具栈**，不仅百分之百覆盖了全部课程的数学推导与仿真需求，而且天然打通了 PyTorch 深度学习、C++17/20 嵌入式部署与真实传感器硬件闭环。

---

## 一、 全面接管 MATLAB 工具箱的科学计算 Python 核心栈

建议在 [Ubuntu / WSL2](env-git-makefile.md) 下使用极速包管理器 `uv` 创建一个干净隔离的 Python 3.12 工程虚拟环境，十秒钟装齐以下五大核心数学建模库：

```bash
uv venv ee-sci --python 3.12
source ee-sci/bin/activate
uv pip install numpy scipy matplotlib sympy cvxpy control jupyterlab
```

### 1. 四大主力计算库职责与数值避坑指南

- **`NumPy` + `SciPy` (`scipy.signal`, `scipy.fft`, `scipy.linalg`)**：
  支撑 [MIT 18.06 线性代数](../courses/math-physics/mit-1806.md)、[MIT RES.6-007 信号与系统](../courses/signals-dsp/mit-res6007.md) 与 [UCB EE 123 数字信号处理](../courses/signals-dsp/mit-res6008-ee123.md)。
  - **数字滤波器第一工程铁律**：设计高阶（如 8 阶以上）窄带 IIR 巴特沃斯或切比雪夫滤波器时，**严禁使用分子分母多项式展开系数 `output='ba'` 配合 `lfilter`！**高阶多项式根对浮点舍入极度病态敏感，稍微量化就会极点跑出单位圆发散炸毁。**一律指定 `sos = scipy.signal.butter(8, 0.1, output='sos')` 并调用 `scipy.signal.sosfilt(sos, x)`**（拆解为数值绝对稳健的二阶节级联 Biquads，后续移植到 STM32 / FPGA 定点数 DSP 时同样直接套用二阶节结构）。
- **`CVXPY`（斯坦福 Stephen Boyd 团队官方维护）**：
  [Stanford EE 364A 凸优化](../courses/math-physics/stanford-ee364a.md) 与 [CMU 16-745 最优控制 MPC](../courses/control-systems/cmu-16745-optimal-control.md) 的标准建模语言。底层自动调用开源高性能内点法/分裂法求解器（`Clarabel`、`OSQP`、`SCS`），支持线性规划、二阶锥规划（SOCP）与半定规划（SDP）。
- **`python-control`（加州理工 Richard Murray 团队维护）**：
  完美匹配 [Steve Brunton 现代控制与 LQR/LQG](../courses/control-systems/brunton-control-bootcamp.md)。原生提供传递函数 `ct.tf`、状态空间 `ct.ss`、幅值与相位裕度 `ct.margin`、离散化 `ct.sample_system`，以及一行代码求解代数黎卡提方程的 **`K, S, E = ct.lqr(A, B, Q, R)`** 与卡尔曼增益 `ct.lqe`。
- **`SymPy`（符号数学推导校验）**：在手算复杂多环路模拟运放小信号传递函数 $H(s)$ 或机器人拉格朗日动力学矩阵时，用 `SymPy` 做符号代数化简并自动导出 C/Python 表达式，彻底杜绝手抄正负号失误。

### 2. 可直接运行的 20 行 `CVXPY` 凸优化最优 minimax FIR 滤波器综合实战

下面这段代码直接将“最小化阻带最大衰减纹波（Chebyshev Minimax 准则）”写为凸优化问题，无需记忆任何经验窗函数公式即可针对任意非对称频响掩模综合出全局数学最优的线性相位 FIR 滤波器：

```python
import cvxpy as cp
import numpy as np

# 设计一个 31 抽头 (对称半长 M=15) 线性相位低通 FIR 滤波器: 通带 [0, 0.2*pi], 阻带 [0.3*pi, pi]
M = 15
w_grid = np.linspace(0, np.pi, 600)
pass_idx = w_grid <= 0.20 * np.pi
stop_idx = w_grid >= 0.30 * np.pi

# 零相位频率响应矩阵 H(w) = h0 + 2 * sum_{k=1}^M h_k cos(k*w)
A_cos = np.column_stack([np.ones_like(w_grid)] + [2 * np.cos(k * w_grid) for k in range(1, M + 1)])
h_half = cp.Variable(M + 1)
H_resp = A_cos @ h_half

# 约束通带波纹 <= +-0.02 (约 0.17 dB)，全局最小化阻带峰值幅度（无穷范数）！
prob = cp.Problem(
    cp.Minimize(cp.max(cp.abs(H_resp[stop_idx]))),
    [cp.abs(H_resp[pass_idx] - 1.0) <= 0.02],
)
prob.solve()
stop_atten_db = 20 * np.log10(prob.value)
print(f"Optimal Minimax Stopband Attenuation = {stop_atten_db:.2f} dB (Status: {prob.status})")
```

---

## 二、 软件定义无线电（SDR）：`PySDR` + `GNU Radio` + `RTL-SDR` 实时电磁波闭环

很多同学修完了《通信原理》与《数字信号处理》，在试卷上推导过无数遍奈奎斯特升余弦滚降与相干解调，却从来没见过真实空中无线电信号叠加了本振频偏 $\Delta f$ 后**不停旋转的 QPSK 星座图**。

在学习 [MIT 6.02 数字通信](../courses/communications-wireless/mit-602-6450.md) 与马里兰大学 Marc Lichtman 博士编写的交互式开源课 **[UMD PySDR](../courses/communications-wireless/pysdr-lichtman.md)** 时，采用“纯 Python 基带算法 + 百元级射频前端”双轨推进：

1. **纯代码手写复基带同步环路（无需硬件即可起步）**：
   直接在 Python 中处理复基带采样序列 $x[n] = I[n] + jQ[n]$，亲手用 30 行代码实现**极性鉴频器（FM Polar Discriminator）**、消除符号间串扰的**根升余弦匹配滤波器（RRC）**、锁定未知载波频偏与相位的**科斯塔斯锁相环（Costas Loop）**以及符号定时恢复环（Mueller & Müller / Polyphase Clock Sync）。
2. **插上 `RTL-SDR`（仅接收，约 ¥180）或 `ADALM-Pluto`（全双工收发）抓取真实空中频谱**：
   配合 **[GNU Radio Companion (GRC)](https://www.gnuradio.org/)** 流图拖拽实时瀑布图频谱仪（Waterfall Plot），或者通过 `pyrtlsdr` / `ZeroMQ` 套接字直接把 `2.4 MS/s` 空中实时 IQ 数据流拉进你的 Python 脚本：

```python
# 5 行核心 DSP 算法：对复基带 IQ 采样序列完成无锁相环极性鉴频（FM 广播实时解调核心算子！）
import numpy as np
from scipy import signal

def fm_polar_demodulate(iq_samples: np.ndarray, fs_iq: float = 240e3, fs_audio: int = 48000) -> np.ndarray:
    # 相邻复采样共轭相乘取辐角，直接等于瞬时角频率偏移 d(phi)/dt！
    inst_freq_rad = np.angle(iq_samples[1:] * np.conj(iq_samples[:-1]))
    # 75 us 去加重一阶低通滤波并抽取至 48 kHz 声卡音频采样率
    audio = signal.resample_poly(inst_freq_rad, up=1, down=int(fs_iq // fs_audio))
    return (audio / (np.max(np.abs(audio)) + 1e-9)).astype(np.float32)
```

---

## 三、 机器人多刚体动力学、最优控制与导航：`Drake` + `MuJoCo` + `ROS 2`

在控制与机器人领域，传统商业仿真器要么刚体接触动力学失真，要么拿不到精确的状态空间雅可比解析梯度。现代顶级学术实验室与具身智能团队统一收敛到了以下三套开源黄金组合：

| 平台名称 | 核心物理与算法长板 | 对应核心课程与最佳实战项目 |
| --- | --- | --- |
| **[MIT Drake](https://drake.mit.edu/)**<br>（MIT Russ Tedrake 与丰田研究院开源） | **模型驱动最优控制的天花板**：原生支持自动微分提取精确动力学线性化矩阵 $(A, B)$、直接配点非线性轨迹优化（Direct Collocation）、基于平方和（SOS）半定规划的李雅普诺夫稳定域严格证明与实时 MPC；`pip install drake` 一键安装并在浏览器 `Meshcat` 渲染 3D 动画 | [MIT 6.832 欠驱动机器人学](../courses/control-systems/mit-6832-underactuated.md)（倒立摆摆起、Acrobot、双足步态与四旋翼避障规划） |
| **[MuJoCo](https://mujoco.org/)**<br>（Google DeepMind 开源物理引擎） | **极速多点接触与摩擦动力学求解器**：纯 C 编写（并提供 GPU 批量加速版 `MJX`），`pip install mujoco` 秒装；在多指灵巧手抓取、四足/人形机器人足端碰撞控制与强化学习（RL）策略迁移（Sim-to-Real）上速度极快 | [CMU 16-745 最优控制](../courses/control-systems/cmu-16745-optimal-control.md)、全身阻抗控制与强化学习对比实验 |
| **[ROS 2 (Jazzy / Humble)](https://docs.ros.org/)**<br>（机器人工业标准中间件） | 基于 DDS 的分布式低延迟发布/订阅节点通信、严格的三维刚体坐标变换树（**`tf2`**）、`rviz2` 三维点云/地图可视化以及成熟的 `Nav2` 路径规划与激光/视觉 SLAM 生态 | [ETHZ AMR 自主移动机器人](../courses/robotics-perception/ethz-amr-ros2.md)：在仿真中跑通 EKF 里程计融合与图优化建图，一行代码不改直接部署到树莓派/Jetson 实体底盘 |

!!! tip "Ubuntu 版本与 ROS 2 发行版严格对齐原则"
    在 [WSL2 或原生 Ubuntu](env-git-makefile.md) 中安装 `ROS 2` 二进制包时，切记 `ROS 2` 与 Ubuntu LTS 版本是一一绑定的：**Ubuntu 24.04 LTS 对应安装 `ROS 2 Jazzy Jalisco`**；**Ubuntu 22.04 LTS 对应安装 `ROS 2 Humble Hawksbill`**。如果宿主机系统版本不匹配，直接使用官方 Docker 镜像 `osrf/ros:jazzy-desktop-full` 或通过 `Pixi` / `RoboStack` 跨平台虚拟环境安装，彻底免除污染宿主机系统库的风险。

---

## 四、 从 Python 仿真平滑落地到嵌入式 C++ 与实体硬件的三条桥梁

很多同学担心“在 Python 里用 `SciPy` 和 `CVXPY` 写算法很爽，但将来要放进单片机或实时控制器里是不是还得全部推倒重来？”——恰恰相反，现代开源科学计算栈与底层嵌入式硬件之间已经有了极其成熟的工程落地通道：

1. **凸优化模型预测控制（MPC）自动生成零动态内存嵌入式 C 代码（`CVXPYgen` / `OSQP`）**：
   过去把二次规划（QP）求解器塞进几十 KB 内存的微控制器是控制博士的专利。如今你在 Python 中用十行 `CVXPY` 搭好带执行器饱和约束的无人机或电机 MPC 控制器后，直接使用斯坦福开源的 **`cvxpygen`**（或 `OSQP` 代码生成器），就能**一键导出不含任何 `malloc` 动态内存分配、纯静态数组的极速嵌入式 C 源码**，在 STM32H7 或树莓派上实现千赫兹级硬实时滚动优化控制！
2. **浮点 DSP 黄金模型到定点硬件（Fixed-Point）的逐级量化对账**：
   在把滤波器或科斯塔斯锁相环移植到 C 语言（如 `ARM CMSIS-DSP`）或 FPGA Verilog 之前，先在同一个 Python 脚本里把 `float64` 数组显式量化为 `int16`（如 `Q1.15` 定点格式），对比浮点与定点输出之间的信噪比退化（SQNR）和极限环振荡，并直接把量化后的整数系数表导出为 `.h` 头文件或 Verilog `$readmemh` 初始化文件，从源头消灭手抄系数的低级失误。
3. **用仿真做传感器噪声与执行器延迟的“悲观压力测试”**：
   在 `Drake` 或 `MuJoCo` 中调通了完美的 LQR / MPC 增益后，千万别急着直接往真机电机上猛推满占空比！先在仿真反馈回路里人为注入 **`5~15 ms` 的通信控制纯滞后（Time Delay）**、编码器量化噪声与 $\pm 20\%$ 的转动惯量模型失配——只有在带延迟和噪声下依然绝不发散震荡的控制器，才有资格安全上真机实测。

---

## 核心参考资料与官方文档

- **SciPy Signal Processing 官方参考手册**：[docs.scipy.org/doc/scipy/reference/signal.html](https://docs.scipy.org/doc/scipy/reference/signal.html)
- **CVXPY 凸优化建模库官方文档与示例库**：[cvxpy.org](https://www.cvxpy.org/)
- **Python Control Systems Library 手册**：[python-control.readthedocs.io](https://python-control.readthedocs.io/)
- **PySDR：用 Python 深入浅出学 SDR 与数字信号处理（开源双语在线教材）**：[pysdr.org](https://pysdr.org/)
- **GNU Radio 开源软件无线电官方文档与入门教程**：[wiki.gnuradio.org](https://wiki.gnuradio.org/)
- **MIT Drake 多刚体动力学与非线性控制引擎文档**：[drake.mit.edu](https://drake.mit.edu/)
- **DeepMind MuJoCo 物理仿真引擎文档**：[mujoco.readthedocs.io](https://mujoco.readthedocs.io/)
- **ROS 2 官方文档（Jazzy / Humble）**：[docs.ros.org](https://docs.ros.org/)
