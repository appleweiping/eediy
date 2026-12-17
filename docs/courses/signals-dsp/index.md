# 信号处理、统计推断与雷达成像导览

在电子与计算机工程（EE / ECE）的课程版图中，**信号处理（Signal Processing）**扮演着承上启下的枢纽角色：向下，它直接对接模拟前端的抗混叠滤波器、高速 ADC/DAC 数据转换器与射频混频链路；向上，它为无线通信基带解调、反馈控制状态估计、毫米波自动驾驶雷达、声呐阵列与医院核磁共振（MRI）断层重建提供统一的数学语言与算法引擎。

国内许多本科教学容易把这一板块拆成几门彼此孤立的“公式背诵课”：《信号与系统》花大量课时手算分段卷积与部分分式展开，《数字信号处理》死记基-2 FFT 蝶形连线，到了研究生阶段面对含强噪声的传感器流、相控阵多天线回波或欠采样物理测量时，却不知道该从确定性滤波、统计最优估计还是稀疏逆问题求解切入。

本章按照**“确定性 LTI 变换 → 傅里叶数学物理纵深 → 实时流式 DSP 与软件无线电 → 随机过程与维纳/卡尔曼统计推断 → 毫米波 FMCW 雷达与阵列超分辨测向 → 医学断层成像与压缩感知重建”**六级阶梯，为你串联起从本科核心基石直达工业界算法岗与成像科研前沿的完整路径。

---

## 本章六门核心课程横向对比

| 课程名称 | 核心理论主线 | 编程与硬件实验载体 | 难度 / 建议学时 | 下游工程与科研落点 |
| :--- | :--- | :--- | :--- | :--- |
| **[MIT RES.6-007 & UCB EE 120 · 信号与系统](mit-res6007.md)** | 连续与离散 LTI 系统、卷积、四大傅里叶变换、采样混叠、Laplace 与 Z 变换收敛域（ROC） | Python (`NumPy`, `SciPy.signal`) + UCB EE 120 Jupyter 实验 | 🌟🌟🌟<br>70–90 h | 模拟/数字滤波器零极点综合、ADC 抗混叠预算、闭环稳定性基石 |
| **[Stanford EE 261 · 傅里叶变换及其应用](stanford-ee261.md)** | 希尔伯特正交投影、广义函数与冲激串 $\text{III}_T(t)$、泊松求和、加窗频谱泄漏、二维空间频率 | Python (`scipy.fft`) + Osgood 420 页开源讲义推导与频谱实验 | 🌟🌟🌟🌟<br>55–75 h | 高动态范围频谱测试、光学孔径衍射、二维图像频域分析与断层理论前导 |
| **[MIT RES.6-008 & UCB EE 123 · 数字信号处理](mit-res6008-ee123.md)** | 流式分块卷积、Parks-McClellan 等波纹 FIR、二阶节（SOS）IIR、多相（Polyphase）多速率抽取、小波 | Python + 百元级 USB `RTL-SDR` 接收机实时捕获空中无线电波 | 🌟🌟🌟🌟<br>85–110 h | 实时音频/基带流水线、商业立体声 FM + RDS 解调、APRS 业余无线电数据包接收 |
| **[MIT 6.011 · 统计信号处理、维纳与卡尔曼滤波](mit-6011-stat-dsp.md)** | 宽平稳（WSS）随机过程、Wiener-Khinchin 功率谱密度 $S_{xx}(j\omega)$、因果/非因果 Wiener 滤波、LMMSE、离散卡尔曼滤波 | Python (`scipy.signal.welch`, `scipy.linalg`) 随机谱估计与状态跟踪器 | 🌟🌟🌟🌟<br>75–95 h | 强背景噪声微弱信号提取、自适应回声消除、传感器融合与导航状态估计 |
| **[TI mmWave · 阵列信号处理与 FMCW 雷达 DSP](fmcw-radar-array-dsp.md)** | 线性调频差拍频率 $f_b = \frac{2SR}{c}$、快慢时间 2D-FFT 距离-多普勒矩阵、CA-CFAR 检测、ULA 相控阵与 Capon/MUSIC 超分辨测向 | Python 雷达数据立方体仿真 / 可选 TI IWR6843 / AWR1843 原始 ADC 采集 | 🌟🌟🌟🌟<br>65–85 h | 77 GHz 车载毫米波雷达、室内生命体征感知、声呐波束成形与无线空间谱估计 |
| **[Stanford EE 369B & UCB EE 123 · 医学成像与稀疏重建](medical-imaging-mri-dsp.md)** | CT Radon 中心切片定理与滤波反投影（FBP）、MRI 梯度磁场二维 $k$ 空间编码、不相干欠采样与 $\ell_1$/TV 迭代 FISTA 压缩感知 | Python (`NumPy`, `PyWavelets`, `SigPy`) 断层反演与欠采样 MRI 重建 Notebook | 🌟🌟🌟🌟🌟<br>70–95 h | CT / MRI / 超声计算成像算法、工业无损探伤、求解欠定物理逆问题 |

---

## 三次关键认知跃迁：如何避免学完只会背公式？

1. **从“双边无穷积分”到“有限长截断与流式实时块处理”**：课本里的傅里叶变换默认观测时间 $t \in (-\infty, +\infty)$，但真实 ADC 每次只给你一段长度 $N = 1024$ 或 $4096$ 的离散缓冲区。学完 [Stanford EE 261](stanford-ee261.md) 与 [UCB EE 123](mit-res6008-ee123.md) 后，你必须形成条件反射：有限截断必然引发主瓣展宽与旁瓣泄漏；对连续到达的数据流做滤波必须维护跨帧状态（`Overlap-Add` / `Overlap-Save` 或 `sosfilt` 状态向量），否则块边界圆周卷绕会直接毁掉信号质量。
2. **从“确定性波形”到“二阶统计量与功率谱推断”**：真实物理世界里的热噪声、无线散射杂波和陀螺仪漂移无法写出确定性的时间函数 $x(t)$，但它们的自相关函数 $R_{xx}[\tau]$ 与功率谱密度 $S_{xx}(e^{j\Omega})$ 却高度稳定。[MIT 6.011](mit-6011-stat-dsp.md) 正是教你不再盯着单次噪声样本抖动，而是利用信号与噪声在频域或状态空间协方差结构上的差异，构造均方误差最小的线性估计器（Wiener 与 Kalman 滤波）。
3. **从“奈奎斯特均匀网格”到“多维物理场编码与稀疏逆问题”**：当信号从一维电压扩展到空间电磁波束（[FMCW 雷达阵列 DSP](fmcw-radar-array-dsp.md)）与人体内部自旋磁化分布（[医学成像 $k$ 空间重建](medical-imaging-mri-dsp.md)）时，“采样点”变成了天线阵元位置或磁共振梯度积分轨迹。此时不仅要理解空间混叠（栅瓣与图像卷绕伪影），还要学会利用目标在角度域或小波域的**稀疏先验**，突破传统线性傅里叶分辨率或采样速度瓶颈。

---

## 按目标方向的选课组合路线

- **嵌入式仪器、音频与 FPGA 基带开发者路线**：`MIT RES.6-007 & UCB EE 120` → `MIT RES.6-008 & UCB EE 123`（重点吃透多相抽取、CIC/半带结构、定点字长效应与二阶节 SOS IIR）→ 衔接下一章 [UMD PySDR 软件无线电实战](../communications-wireless/pysdr-lichtman.md)。
- **自动驾驶感知、雷达与无线物理层算法路线**：`MIT RES.6-007` → `Stanford EE 261` → `MIT 6.011`（打牢随机过程 PSD、Welch 谱估计与卡尔曼跟踪）→ `TI mmWave 阵列与 FMCW 雷达 DSP` → 衔接 [Björnson 多天线与 Massive MIMO](../communications-wireless/bjornson-massive-mimo.md)。
- **计算成像、医疗器械与科学计算科研路线**：`MIT RES.6-007` → `Stanford EE 261`（重点精读分布论与高维傅里叶切片定理）→ `UCB EE 123` → `Stanford EE 369B 医学成像 k 空间与压缩感知重建`（建议同步配合数学基石章的 [Stanford EE 364A 凸优化](../math-physics/stanford-ee364a.md)）。

!!! tip "零商业软件依赖的本地 DSP 实验台配置"
    本章全部六门课程均可使用纯开源 Python 科学计算栈完成，无需安装商业 MATLAB Signal Processing / Phased Array Toolbox：
    ```bash
    pip install numpy scipy matplotlib pywavelets jupyterlab
    # 若选修 UCB EE 123 空中无线电实验或 MRI 进阶重建，可按需加装：
    pip install pyrtlsdr scikit-image sigpy
    ```
    所有课程附带的参考仿真代码均控制在数十行核心逻辑以内，强烈建议每学完一门课都在本地新建一个 Jupyter Notebook，亲手修改信噪比、窗函数、阵元间距或欠采样率，观察物理指标如何随参数变化甚至崩溃。
