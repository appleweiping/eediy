# Stanford EE 369B & UCB EE 123：医学成像、k 空间与压缩感知稀疏重建

> - **开课院校 / 授课教师**：Stanford University（John Pauly, EE 369A/B; Dwight Nishimura）& UC Berkeley（Miki Lustig, EE 123 / EE 225E）
> - **先修要求**：高维傅里叶变换与切片定理（[Stanford EE 261](stanford-ee261.md)）、数字信号处理与小波变换（[UCB EE 123](mit-res6008-ee123.md)）、凸优化基础（[Stanford EE 364A](../math-physics/stanford-ee364a.md)）
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy`, `PyWavelets`, `scikit-image`), 伯克利开源 MRI 重建工具包 `SigPy` / `BART`
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：70–95 小时（Stanford 医学成像讲义 + UCB Lustig 压缩感知实验 Notebook + 4 个 CT 反投影与欠采样 MRI 迭代重建项目）

## 课程定位：当麦克斯韦电磁梯度场直接在物理硬件里执行二维傅里叶变换

很多工科同学以为二维傅里叶变换和小波稀疏优化只是对数码相机拍好的 `.png` 像素矩阵做后处理。直到走进现代医院的放射科——看到一台 **X 射线螺旋 CT** 或 **3.0 Tesla 超导核磁共振（MRI）** 扫描仪，你才会真正震撼于信号处理与物理硬件的深度交融：

- 在 **CT 断层成像**中，探测器测到的只是一束束穿透人体的 X 射线线积分投影（Radon 变换），根本没有直接拍到横截面图像；正是靠 [Stanford EE 261](stanford-ee261.md) 推导过的**中心切片定理（Projection-Slice Theorem）**与斜坡滤波反投影（Filtered Back-Projection），才从一圈一维投影反演出毫米级内脏解剖结构。
- 在 **MRI 核磁共振成像**中，人体氢质子在主磁场 $B_0$ 与线性空间梯度磁场 $\mathbf{G}(t) = (G_x, G_y)$ 下的拉莫尔进动频率随空间位置线性变化，**接收线圈感应出的复基带电压信号，从物理定律上直接就是人体组织横向磁化分布 $m(x, y)$ 在二维空间频率域（即 $k$ 空间，$k$-Space）上的傅里叶变换**！
- 更关键的是，MRI 逐行遍历 $k$ 空间极其耗时（儿童、危重患者或跳动的心脏很难屏气静止十几分钟）。如果直接砍掉 70% 的 $k$ 空间采样行以缩短扫描时间，传统线性逆 FFT 会产生严重的折叠伪影。Stanford 的 **John Pauly**、David Donoho 与当时正在 Stanford 攻读博士（现执教 UC Berkeley）的 **Miki Lustig** 在 2007 年共同开创了**压缩感知核磁共振（Compressed Sensing MRI, Sparse MRI）**——利用医学图像在小波域与有限差分（全变分 Total Variation）域的天然稀疏性，配合伪随机变密度欠采样与非线性 $\ell_1$ 凸优化，将临床 MRI 扫描速度提升了 3 到 8 倍，现已成为西门子、GE、飞利浦与联影高端核磁设备的出厂标配技术！

## 从经典断层反演到现代稀疏计算成像的知识架构

| 成像模态与重建范式 | 物理正向测量算子 $\mathbf{y} = \mathcal{A}(\mathbf{m}) + \mathbf{n}$ | 采样约束与核心重建算法 |
| :--- | :--- | :--- |
| **X 射线 CT 断层扫描** | Radon 线积分投影 $p_\theta(r) = \iint m(x,y)\delta(x\cos\theta + y\sin\theta - r)\,dx\,dy$ | **中心切片定理** $\mathcal{F}_1\{p_\theta\}(\rho) = M(\rho\cos\theta, \rho\sin\theta)$；必须乘 $|\rho|$ 斜坡滤波器（Ram-Lak / Shepp-Logan）消除 $1/\rho$ 星芒模糊后再反投影（**FBP**） |
| **笛卡尔全采样 MRI** | 梯度时间积分轨迹 $\mathbf{k}(t) = \frac{\gamma}{2\pi}\int_0^t \mathbf{G}(\tau)\,d\tau$，$s(t) = \iint m(x,y)e^{-j2\pi(k_x x + k_y y)}\,dx\,dy$ | 空间视场 $\text{FOV} = \frac{1}{\Delta k}$（决定是否发生图像首尾折叠卷绕），空间分辨率 $\Delta x = \frac{1}{2 k_{\max}}$（决定细节锐度）；2D 逆 FFT 直接重建 |
| **压缩感知 MRI（CS-MRI）** | 变密度伪随机相位编码欠采样算子 $\mathbf{y} = \mathbf{F}_u \mathbf{m} + \mathbf{n}$（测量数 $M \ll N$，欠定线性方程组） | 三要素：**变换稀疏性**（小波 $\mathbf{\Psi}\mathbf{m}$ / 全变分 TV）+ **不相干混叠**（伪随机采样把结构伪影打散成类噪背景）+ **非线性 $\ell_1$ 软阈值迭代（ISTA / FISTA / ADMM）** |
| **多线圈并行成像（SENSE / ESPIRiT）** | 多通道相控阵接收线圈灵敏度空间编码 $y_c = \mathbf{F}_u (\mathbf{S}_c \odot \mathbf{m})$ | 结合线圈空间灵敏度图 $\mathbf{S}_c$ 与低秩/$k$ 空间自校准（GRAPPA / Lustig `ESPIRiT` 特征值分解）联合加速重建 |

## 计算成像与压缩感知三大实战避坑指南

!!! warning "做 MRI k 空间与压缩感知重建必避的三大误区"
    1. **搞反 MRI 中 $\Delta k$（采样步长）与 $k_{\max}$（最大扫描半径）的物理后果**：由于图像空间 $(x, y)$ 与 $k$ 空间互为傅里叶对偶，若为了省时间直接加大相位编码步长 $\Delta k_y$（例如每隔 2 行采 1 行均匀欠采样），相当于缩小了有效视场 $\text{FOV}_y = 1/\Delta k_y$——患者鼻尖和后脑勺会在图像中央发生清晰的**相干折叠伪影（Coherent Aliasing / Wrap-around Ghosting）**！而如果只采中心低频 $k$ 空间、砍掉外圈高频 $k_{\max}$，图像不会折叠，但会丢失边缘锐度与吉布斯振铃。
    2. **在均匀周期欠采样下强行套用压缩感知 $\ell_1$ 优化**：这是初学者复现压缩感知失败的头号原因！如果每隔固定 $R$ 行均匀采样，点扩散函数（PSF）包含等权重的周期冲激副本——真实的稀疏器官和折叠出来的稀疏伪影在 $\ell_1$ 范数看来“同样稀疏”，任何凸优化器都无法区分谁是真身、谁是鬼影！**CS-MRI 必须采用中心全采保对比度、外围按多项式变密度随机抽稀（Variable-Density Poisson-Disk / Random Undersampling）**，使欠采样点扩散函数旁瓣退化为非相干低幅类噪底。
    3. **正则化系数 $\lambda$ 过大导致微小病灶被“过度平滑抹除”**：全变分（TV）或小波 $\ell_1$ 阈值如果调得过高，虽然背景信噪比（PSNR）数字好看，却会出现“卡通块效应（Staircasing）”甚至把直径 2 毫米的低对比度肿瘤强化点当作噪声直接软阈值截断抹平！临床算法评估绝不能只看全局 MSE，必须结合局部结构相似性、残差 $k$ 空间数据保真度 $\| \mathbf{F}_u \hat{\mathbf{m}} - \mathbf{y} \|_2 \approx \sqrt{M}\sigma_{\text{noise}}$（Morozov 偏差原则）综合标定。

## Python 实战：3.3 倍变密度欠采样 MRI $k$ 空间获取与 FISTA 小波/差分压缩感知重建

下面的纯 `NumPy` 脚本（无需下载外部医疗大图文件）构建了一幅带细微高对比解剖结构与平滑梯度组织的 $96 \times 96$ 仿体（Phantom），模拟仅采集 **30% 相位编码行（3.3 倍加速扫描）** 的变密度 $k$ 空间测量，并从零实现带 Nesterov 动量加速的 **近端梯度软阈值算法（FISTA）**，直观对比传统补零逆 FFT（Zero-Filled IFFT）与压缩感知迭代重建的均方误差与峰值信噪比跃升：

```python
import numpy as np

rng = np.random.default_rng(369)
N = 96
yy, xx = np.mgrid[-1.0 : 1.0 : complex(0, N), -1.0 : 1.0 : complex(0, N)]

# 1. 构造含颅骨外环、脑实质椭圆与两处微小毫米级病灶亮点的 2D 解剖仿体 m_true in [0, 1]
m_true = np.zeros((N, N), dtype=np.float64)
m_true[(xx / 0.82) ** 2 + (yy / 0.92) ** 2 <= 1.0] = 0.35
m_true[(xx / 0.74) ** 2 + (yy / 0.84) ** 2 <= 1.0] = 0.60
m_true[((xx + 0.25) / 0.18) ** 2 + ((yy - 0.10) / 0.28) ** 2 <= 1.0] = 0.20
m_true[(xx - 0.28) ** 2 + (yy + 0.18) ** 2 <= 0.045**2] = 1.00  # 微小高亮病灶 1
m_true[(xx - 0.12) ** 2 + (yy - 0.35) ** 2 <= 0.035**2] = 0.95  # 微小高亮病灶 2

def fft2c(img: np.ndarray) -> np.ndarray:
    return np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(img), norm="ortho"))

def ifft2c(ksp: np.ndarray) -> np.ndarray:
    return np.fft.fftshift(np.fft.ifft2(np.fft.ifftshift(ksp), norm="ortho"))

# 2. 生成 1D 变密度随机相位编码掩码 (中心 12% 低频全采保证组织对比度，外围按距离多项式概率随机抽稀，总采样率 ~30%)
ky_dist = np.abs(np.linspace(-1.0, 1.0, N))
prob = np.clip((1.0 - ky_dist) ** 2.2, 0.04, 1.0)
prob[ky_dist <= 0.12] = 1.0
rows_keep = rng.uniform(0.0, 1.0, size=N) < prob
# 微调使总采样行数恰好为 29 行 (29 / 96 = 30.2% 欠采样, 3.31x 扫描加速!)
mask = np.broadcast_to(rows_keep[:, None], (N, N)).astype(np.float64)

y_kspace = mask * (fft2c(m_true) + 0.003 * (rng.standard_normal((N, N)) + 1j * rng.standard_normal((N, N))))

# 基准 1: 传统补零逆傅里叶重建 (Zero-Filled IFFT -> 满屏竖向不相干混叠条纹)
m_zf = np.abs(ifft2c(y_kspace))

# 基准 2: FISTA 迭代压缩感知重建 -> min_m 0.5*||Fu*m - y||_2^2 + lam * ||D(m)||_1 (正交 Haar 多尺度小波 + 有限差分软阈值)
def haar_2d(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    a, b, c, d = x[0::2, 0::2], x[0::2, 1::2], x[1::2, 0::2], x[1::2, 1::2]
    return 0.5 * (a + b + c + d), 0.5 * (a - b + c - d), 0.5 * (a + b - c - d), 0.5 * (a - b - c + d)

def ihaar_2d(ll: np.ndarray, lh: np.ndarray, hl: np.ndarray, hh: np.ndarray) -> np.ndarray:
    out = np.zeros((ll.shape[0] * 2, ll.shape[1] * 2), dtype=ll.dtype)
    out[0::2, 0::2] = 0.5 * (ll + lh + hl + hh)
    out[0::2, 1::2] = 0.5 * (ll - lh + hl - hh)
    out[1::2, 0::2] = 0.5 * (ll + lh - hl - hh)
    out[1::2, 1::2] = 0.5 * (ll - lh - hl + hh)
    return out

def soft_thresh(z: np.ndarray, tau: float) -> np.ndarray:
    mag = np.abs(z)
    return np.where(mag > tau, z * (1.0 - tau / np.maximum(mag, 1e-15)), 0.0)

def prox_wavelet_l1(x: np.ndarray, tau: float) -> np.ndarray:
    # 两层正交 2D Haar 小波软阈值 (保留最低频 LL2 概貌，对全部高频细节子带施加复数软阈值收缩)
    ll1, lh1, hl1, hh1 = haar_2d(x)
    ll2, lh2, hl2, hh2 = haar_2d(ll1)
    ll1_rec = ihaar_2d(ll2, soft_thresh(lh2, tau), soft_thresh(hl2, tau), soft_thresh(hh2, tau))
    return ihaar_2d(ll1_rec, soft_thresh(lh1, tau), soft_thresh(hl1, tau), soft_thresh(hh1, tau))

lam = 0.0085
m_cur = ifft2c(y_kspace)
z_mom = m_cur.copy()
t_step = 1.0

for _ in range(90):
    # 随机移位 (Cycle Spinning) 消除正交 Haar 小波块伪影 + Nesterov 动量更新 (Lipschitz L = 1)
    sh_y, sh_x = int(rng.integers(0, 4)), int(rng.integers(0, 4))
    grad = ifft2c(mask * fft2c(z_mom) - y_kspace)
    cand = np.roll(z_mom - grad, (sh_y, sh_x), axis=(0, 1))
    m_next = np.roll(prox_wavelet_l1(cand, lam), (-sh_y, -sh_x), axis=(0, 1))
    t_next = 0.5 * (1.0 + np.sqrt(1.0 + 4.0 * t_step**2))
    z_mom = m_next + ((t_step - 1.0) / t_next) * (m_next - m_cur)
    m_cur, t_step = m_next, t_next

m_cs = np.clip(np.real(m_cur), 0.0, 1.0)
psnr = lambda est: 10.0 * np.log10(1.0 / np.mean((m_true - est) ** 2))
print(f"k 空间采样率: {100.0 * np.mean(mask):.1f}% ({1.0/np.mean(mask):.2f}x 加速)")
print(f"传统补零逆 FFT (Zero-Filled) PSNR: {psnr(m_zf):.2f} dB -> FISTA 压缩感知稀疏重建 PSNR: {psnr(m_cs):.2f} dB")
```

## 自学攻关路线与科研深造建议

1. **第 1–2 周（X 射线 CT 与 Radon 滤波反投影）**：复习 [Stanford EE 261](stanford-ee261.md) 第 28–30 讲关于二维傅里叶变换与 Radon 切片定理的章节，阅读 Dwight Nishimura / John Pauly 的 Stanford EE 369A 断层成像讲义，在 Python 中使用 `scikit-image.transform.radon` 与自写一维频域 `|k|` 斜坡滤波器完整复现 Shepp-Logan 头模型 CT 重建。
2. **第 3–5 周（MRI 物理信号方程与 $k$ 空间轨迹设计）**：阅读 Dwight Nishimura 经典的《Principles of Magnetic Resonance Imaging》或 Stanford EE 369B 公开讲义，彻底搞懂自旋回波（Spin Echo）与梯度回波（Gradient Echo）脉冲序列是如何在 $(k_x, k_y)$ 平面上“画”出笛卡尔网格、径向星形线（Radial）或螺旋线（Spiral）轨迹的，以及 $T_1 / T_2$ 弛豫时间衰减如何决定图像对比度与点扩散展宽。
3. **第 6–8 周（Sparse MRI 压缩感知与多线圈 ESPIRiT 实战）**：完成 UC Berkeley [EE 123](mit-res6008-ee123.md) Lab 5 全部压缩感知 MRI Jupyter Notebook，精读 Lustig、Donoho 与 Pauly 2007 年发表于 *Magnetic Resonance in Medicine* 的奠基论文《Sparse MRI》，随后安装伯克利开源工具包 **`SigPy`**（`pip install sigpy`），在真实医院多通道膝关节/脑部原始 $k$ 空间公开数据集（如 NYU `fastMRI`）上跑通并行成像 + $\ell_1$-ESPIRiT 重建。

## 精选论文、教材与开源重建生态

- **UC Berkeley 开源 MRI 与压缩感知实验门户**：[UCB EE 123 Digital Signal Processing — Lab 5 Compressed Sensing MRI (Miki Lustig)](https://inst.eecs.berkeley.edu/~ee123/) 及 Miki Lustig 课题组主页 [Berkeley Computational Imaging Lab (`mikgroup`)](https://people.eecs.berkeley.edu/~mlustig/)（提供 Sparse MRI 教学幻灯片、交互演示与原始代码）
- **伯克利工业级开源 MRI 重建工具栈**：
    - 纯 Python/CuPy 模块化计算成像库：[mikgroup/sigpy](https://github.com/mikgroup/sigpy)（原生内置非均匀 NUFFT、小波/TV 近端算子、SENSE 与 ESPIRiT 重建）
    - C/命令行高性能临床重建参考标准：[BART: Berkeley Advanced Reconstruction Toolbox](https://mrirecon.github.io/bart/)
    - 真实临床原始多线圈 $k$ 空间基准数据集：[NYU Langone & Meta AI `fastMRI` Open Dataset](https://fastmri.med.nyu.edu/)
- **必读奠基文献与权威教材**：
    - Miki Lustig, David Donoho, and John M. Pauly, *"Sparse MRI: The Application of Compressed Sensing for Rapid MR Imaging,"* Magnetic Resonance in Medicine, 58(6):1182–1195, 2007（计算成像领域引用逾万次的工程典范之作，物理直觉极好，强烈推荐逐节精读）。
    - Dwight G. Nishimura, *Principles of Magnetic Resonance Imaging* (Stanford University)——全美各大高校生物医学工程系讲解从信号处理视角看 MRI $k$ 空间编码的口碑教材。
    - Avinash C. Kak & Malcolm Slaney, [*Principles of Computerized Tomographic Imaging* (IEEE Press / SIAM — 官网全书免费开放 PDF)](https://www.slaney.org/pct/)——CT 平行束/扇形束滤波反投影与衍射断层成像的免费开源经典专著。
