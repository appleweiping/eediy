# 工程计算、软件无线电与机器人仿真栈

在十年前的电子系课堂上，信号处理、通信仿真、控制系统和凸优化几乎百分之百绑定在商业 MATLAB / Simulink 工具箱上。今天，**现代 Python 科学计算与开源物理引擎不仅完全覆盖了这些课程的实验需求，而且能无缝衔接深度学习、嵌入式 C++ 部署与真实传感器硬件**。

---

## 一、 全面接管 MATLAB 工具箱的 Python 核心四件套

建议直接用 `uv` 或 `conda` 建一个干净的 `ee-lab` Python 3.12 环境，一次性装齐以下四个工业级开源库：

```bash
pip install numpy scipy matplotlib jupyter cvxpy control
```

1. **`NumPy` + `SciPy` (`scipy.signal`, `scipy.fft`, `scipy.linalg`)**：
    - 完美支撑 [MIT 18.06](../courses/math-physics/mit-1806.md)、[MIT RES.6-007 & UCB EE 120](../courses/signals-comms/mit-res6007.md) 与 [UCB EE 123 数字信号处理](../courses/signals-comms/mit-res6008-ee123.md)。
    - `scipy.signal.remez`（Parks-McClellan 最优等波纹 FIR 设计）、`butter`/`cheby1`、`sosfilt`（二阶节级联滤波，彻底避免高阶 IIR 直接型系数数值爆炸！）、`welch` 功率谱密度估计与 MATLAB Signal Processing Toolbox 一一对应。
2. **`CVXPY`（斯坦福 Stephen Boyd 团队官方维护）**：
    - [Stanford EE 364A 凸优化](../courses/math-physics/stanford-ee364a.md) 的官方实验语言。把数学纸面上的目标函数与凸约束几乎原样敲进 10 行 Python，底层自动调用 Clarabel / OSQP / SCS 求解线性规划、二阶锥规划（SOCP）与半定规划（SDP）——无论是设计任意频响掩模的数字滤波器、阵列天线波束综合，还是模型预测控制（MPC），写起来都极度优雅。
3. **`python-control`（加州理工 Richard Murray 等维护）**：
    - [Control Bootcamp & MIT 6.302](../courses/control-robotics/brunton-control-6302.md) 的完美搭档。原生支持传递函数 `ct.tf`、状态空间 `ct.ss`、根轨迹 `ct.root_locus`、Bode/Nyquist 稳定裕度 `ct.margin`，以及一行代码求解连续/离散代数黎卡提方程的 **`ct.lqr`** 与卡尔曼增益 **`ct.lqe`**。

---

## 二、 软件定义无线电（SDR）：`PySDR` + `GNU Radio` + `RTL-SDR`

很多同学学完《通信原理》和《射频电路》考了 90 分，却从来没在频谱上见过真实的 QPSK 星座图旋转和载波频偏。

- **纯软件零成本起步**：直接用 Python 生成复基带 $I/Q$ 采样序列（$s[n] = I[n] + jQ[n]$），手动加上多径衰落信道、高斯白噪声（AWGN）与本振频偏 $\Delta f$，亲手写一个**根升余弦脉冲成形器 + 科斯塔斯环（Costas Loop）载波同步 + 定时恢复环**，看着散乱的圆环收敛成四个清晰的星座点——[MIT 6.02](../courses/signals-comms/mit-602-6450.md) 和 [Razavi RF & PySDR](../courses/em-rf-power/razavi-rf-pysdr.md) 瞬间就活了。
- **接上百元 `RTL-SDR` 接收真实电磁波**：安装 `pyrtlsdr` 或 **[GNU Radio](https://www.gnuradio.org/)**，插上一根 30 美元的 USB 软件无线电接收棒，你就能在 Jupyter Notebook 里实时拉取 `100 MHz` 附近的空中 FM 广播立体声多路信号、解码 `1090 MHz` 头顶民航客机的 ADS-B 位置电文，或者接收 `137 MHz` 过境气象卫星云图。

---

## 三、 机器人动力学与移动导航：`Drake` + `MuJoCo` + `ROS 2`

在学习 [MIT 6.832 欠驱动机器人](../courses/control-robotics/mit-6832.md) 与 [ETHZ 自主移动机器人](../courses/control-robotics/ethz-amr-ros2.md) 时，开源动力学与机器人中间件已经做到了学术界最顶尖水准：

- **[Drake](https://drake.mit.edu/)（MIT Russ Tedrake 团队与丰田研究院开源）**：专为多刚体非线性动力学、基于平方和规划（SOS）的李雅普诺夫稳定域形式化验证、直接配点轨迹优化（Direct Collocation）和实时 MPC 打造，支持本地 `pip install drake` 一键安装并在浏览器 Meshcat 中实时渲染 3D 机械臂、双足与四旋翼飞行器。
- **[MuJoCo](https://mujoco.org/)（DeepMind 开源物理引擎）**：极速精确的接触动力学仿真器，`pip install mujoco` 秒装，适合强化学习与足式/灵巧手控制对比验证。
- **[ROS 2 (Jazzy / Humble)](https://docs.ros.org/)**：现代机器人工业标准通信与导航栈。在 Ubuntu / WSL2 下配合轻量仿真器跑通激光雷达里程计、扩展卡尔曼滤波（EKF）与粒子滤波 SLAM 建图、以及 Nav2 局部避障规划，就能平滑迁移到任何实体移动底盘上。

---

## 核心参考链接

- **CVXPY 凸优化建模库**：[cvxpy.org](https://www.cvxpy.org/)
- **Python Control Systems Library**：[python-control.readthedocs.io](https://python-control.readthedocs.io/)
- **PySDR 交互式软件无线电与 DSP 教程**：[pysdr.org](https://pysdr.org/)
- **GNU Radio 开源软件无线电生态**：[gnuradio.org](https://www.gnuradio.org/)
- **MIT Drake 动力学与最优控制引擎**：[drake.mit.edu](https://drake.mit.edu/)
- **ROS 2 官方文档**：[docs.ros.org](https://docs.ros.org/)
