# 计算电磁学（CEM）：从零手写 FDTD 与矩量法（MoM）求解器

> - **开课院校 / 开源教材**：Washington State University（John B. Schneider《Understanding the FDTD Method》全开源教科书）& Brigham Young University / Clemson CEM 矩量法公开讲义体系
> - **先修要求**：麦克斯韦旋度方程与积分形式（参考 [MIT 6.013](mit-6013.md)）、偏微分方程中心差分近似、线性代数稠密/稀疏矩阵求解（[MIT 18.06](../math-physics/mit-1806.md)）、Python `NumPy` 矢量化编程
> - **实验与仿真工具栈**：纯 Python (`NumPy`, `SciPy`, `Matplotlib` 动画渲染；进阶可选 `Numba` / `CuPy` GPU 加速并行网格)，开源全波引擎参考对照：`openEMS` (FDTD) 与麻省理工开源光子学 FDTD 引擎 `Meep`
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：80–105 小时（Schneider 开源教材第 1–11 章逐章写代码实现 + 手写 1D/2D Yee 网格 FDTD + PML 吸收边界 + 50 行 Python 细线静电/散射矩量法 MoM 求解器）

## 课程定位：亲手掀开 HFSS、CST 与 `openEMS` 的引擎盖

用过三维电磁全波仿真软件（无论是商业界的 CST / HFSS / Momentum，还是开源界的 `openEMS` 与 MIT `Meep`）的同学一定好奇过：为什么仿真宽带脉冲天线时大家爱用**时域有限差分法（FDTD）**，仿真金属线天线或平面微带射频板时常选**矩量法（Method of Moments, MoM）**，而仿真复杂异形微波腔体时又偏爱**有限元法（FEM）**？为什么你的网格尺寸稍微设错一点，或者时间步长调大了一点，仿真波形会在几十步之内指数爆炸成 `NaN`？为什么“吸收边界（PML）”明明是写在计算数组边缘的几行数学阻尼系数，却能模拟出无边无际的宇宙真空，让向外辐射的电磁波一去不复返？

正如学图形学不能只调 Unity 而不亲手写一个百行光线追踪器，真正吃透高频电磁场的最佳捷径，就是**不依赖任何第三方电磁库，自己用纯 `NumPy` 从零写出一个时域麦克斯韦微分求解器（FDTD）和一个频域积分方程求解器（MoM）**！

华盛顿州立大学（WSU）**John B. Schneider** 教授在官网完全免费公开的教科书 **《Understanding the FDTD Method》**，是整个计算电磁学领域极少见“每一章每一个物理概念都直接对应几十行干净可运行代码、把数值色散与吸收边界讲得毫无玄学”的实战佳作。配合经典的 **Harrington 矩量法（MoM）细线分段匹配（Pulse Basis + Point Matching）**，你只需不到两百行 Python 代码，就能把计算电磁学两大流派的数学灵魂彻底握在手中。

## 计算电磁学核心算法与三大主流流派对比

| 数值求解器流派 | 控制方程与核心离散机制 | 计算复杂度与适用主战场 | 代表工业/开源引擎 |
| :--- | :--- | :--- | :--- |
| **时域有限差分法（FDTD）**<br>*(本课核心手写 1)* | 直接离散时域麦克斯韦双旋度偏微分方程；**Kane Yee (1966) 空间半步交错网格 + 时间半步蛙跳（Leapfrog）显式递推**（无需矩阵求逆！） | 内存 $O(N_{\text{grid}})$ 极省，**一次时域脉冲仿真通过 FFT 直接拿齐超宽带全频谱 $S(f)$**！极适合宽带天线、光子晶体、雷达散射截面与人体生物电磁 | **`openEMS`**、**MIT `Meep`**、`gprMax`、商业 CST 时域求解器 |
| **矩量法（Method of Moments, MoM）**<br>*(本课核心手写 2)* | 利用自由空间**格林函数（Green's Function $G(\mathbf{r},\mathbf{r}') = \frac{e^{-jkR}}{4\pi R}$）**将边界积分方程离散为金属表面电流基函数，自动满足无穷远辐射边界！ | 只需划分金属导体/介质表面网格（无需网格化周围空气！），但生成**稠密复阻抗矩阵 $Z I = V$**（直接求逆 $O(N^3)$，快速多极子 MLFMM 加速至 $O(N\log N)$） | 开源 `NEC2` (八木/线天线)、商业 Keysight ADS Momentum / FEKO |
| **频域有限元法（FEM）**<br>*(对比视野拓展)* | 在非结构化四面体网格上离散矢量波动方程 $\nabla \times (\mu_r^{-1}\nabla\times\mathbf{E}) - k_0^2 \varepsilon_r \mathbf{E} = -j\omega\mu_0\mathbf{J}$，使用棱边元（Nedelec Edge Elements）消除伪解 | 组装大型**稀疏复线性方程组 $A x = b$**；四面体贴合任意曲面几何精度极高，适合高 Q 腔体滤波器、高速连接器过孔与芯片封装联合提取 | 开源 `Palace` (AWS 超导量子/微波 FEM)、` Elmer FEM`、商业 Ansys HFSS |

## 手写电磁场求解器三大数值物理铁律

!!! warning "写 FDTD 与 MoM 代码必撞的三道物理与数值高墙"
    1. **违背 Courant-Friedrichs-Lewy (CFL) 稳定性极限导致场量指数爆炸！** FDTD 是显式时间推进算法：信息在数值网格上每一步最多跨过一个空间步长 $\Delta x$，因此数值传播速度 $\Delta x / \Delta t$ 必须大于等于物理电磁波光速 $c$（信息绝不能在一拍之内跑出差分模板的感知范围！）。在三维均匀网格 $\Delta x = \Delta y = \Delta z = \Delta$ 下，**最大允许时间步长严格受限于 $c \Delta t \le \frac{\Delta}{\sqrt{3}}$**（一维为 $c\Delta t \le \Delta x$，二维为 $c\Delta t \le \Delta / \sqrt{2}$）。哪怕把库朗数 $S_c = \frac{c\Delta t}{\Delta}$ 在三维下设成 `0.58`（仅比 $1/\sqrt{3} \approx 0.57735$ 超出千分之五！），高频棋盘格误差也会在几十拍内放大 $10^{30}$ 倍直接炸毁整个仿真！
    2. **Yee 网格半步交错偏移与“硬激励源（Hard Source）”人为全反射假象**：在 Yee 网格中，电场节点 $E_z[i]$ 与磁场节点 $H_y[i + \frac{1}{2}]$ 在空间和时间上都严格错开半格（二阶中心差分精度 $O(\Delta x^2, \Delta t^2)$）。许多初学者在网格中央加激励源时直接赋值 `Ez[src] = sin(w*t)`（硬源 Hard Source）——殊不知把某个网格节点的电场强行锁死，对回传的反射波而言就等价于在那里插了一堵**理想全反射金属墙（PEC）**！正确做法是使用**软电流源累加 `Ez[src] += pulse(t)`** 或 **总场/散射场（TF/SF）单向平面波注入边界**。
    3. **网格欠采样引发的“数值色散（Numerical Dispersion）”——真空在粗网格里竟然有色散和各向异性！** 在真实连续真空中，任何频率、任何方向的电磁波都以恒定光速 $c$ 传播；但在离散 Yee 网格上，当每个波长内划分的网格数少于 10 格（$\Delta x > \lambda / 10$）时，高频短波分量跑得比低频长波明显更慢，且沿网格对角线 $45^\circ$ 传播的速度比沿坐标轴传播更快！工程全波仿真必须保证最高工作频率在介质最密处的最短波长至少覆盖 **$\lambda_{\min} / \Delta \ge 15\text{–}20$ 个网格单元**。

下面这段不到 75 行的纯 `NumPy` 脚本，让你亲手见证计算电磁学两大流派的数学威力：**上半场用 30 行代码手写带精确辐射边界与介质板透射反射的 1D Yee 蛙跳 FDTD 全波引擎**，通过脉冲激励 + FFT 精确抽出半波介质罩（Radome）的无反射全透射谐振频点；**下半场用 35 行代码手写细金属导线静电/低频电容与电荷分布矩量法（MoM）积分方程求解器（$Z I = V$）**，复现自由空间有限长金属棒两端的“尖端电荷奇异富集效应”：

```python
import numpy as np

# === 引擎 1: 30 行手写 1D Yee 交错网格 FDTD 全波求解器 (验证雷达罩半波介质板 100% 无反射透射!) ===
c0, eps0, mu0 = 299_792_458.0, 8.854187817e-12, 4e-7 * np.pi
eta0 = np.sqrt(mu0 / eps0)
Nx = 400
dx = 1.0e-3               # 空间网格 1.0 mm
dt = dx / c0              # 1D 精确魔步 Courant 数 Sc = c0 * dt / dx = 1.0
Ez = np.zeros(Nx)
Hy = np.zeros(Nx - 1)

# 在网格 [200:230] 放置一块厚 d = 30 mm、相对介电常数 er = 4.0 (折射率 n = 2) 的介质板
# 物理预言: 半波长谐振频率 f_half = c0 / (2 * n * d) = c0 / (2 * 2 * 0.03) = 2.498 GHz 处反射系数必归零!
er = np.ones(Nx)
er[200:230] = 4.0
ceze_h = dt / (eps0 * er * dx)
chyh_e = dt / (mu0 * dx)

inc_record, refl_probe = [], []
Ez_prev_left, Ez_prev_right = 0.0, 0.0

for n in range(1400):
    # 1. 更新磁场 Hy (空间半步交错 i + 1/2)
    Hy += chyh_e * (Ez[1:] - Ez[:-1])
    # 保存边界旧值用于一阶 Mur 精确无反射吸收边界 (Sc = 1 时在空气端精确零反射!)
    left_next, right_next = Ez[1], Ez[-2]
    # 2. 更新电场 Ez + 软高斯导数宽带脉冲源注入 @ x = 80
    Ez[1:-1] += ceze_h[1:-1] * (Hy[1:] - Hy[:-1])
    Ez[0], Ez[-1] = Ez_prev_left, Ez_prev_right
    Ez_prev_left, Ez_prev_right = left_next, right_next

    tau = (n - 60.0) / 18.0
    pulse = -tau * np.exp(-0.5 * tau**2)
    Ez[80] += pulse  # 软源注入 (双向传播, 不阻挡来自右侧介质板的反射波)
    # 在 x=140 处记录: 前 260 步为纯粹向右入射波, 260 步之后为介质板向左反射回波!
    inc_record.append(Ez[140] if n < 250 else 0.0)
    refl_probe.append(Ez[140] if n >= 250 else 0.0)

freqs = np.fft.rfftfreq(len(inc_record), dt)
S11_fdtd = np.abs(np.fft.rfft(refl_probe)) / (np.abs(np.fft.rfft(inc_record)) + 1e-15)
i_res = np.argmin(np.abs(freqs - 2.50e9))
i_off = np.argmin(np.abs(freqs - 1.25e9))  # 四分之一波长最高反射频点 (理论 |Gamma| = (4-1)/(4+1) = 0.600)
print(f"[FDTD 全波提取] 1.25 GHz (λ/4 强反射点) |S11| = {S11_fdtd[i_off]:.3f} (解析真值 0.600) | "
      f"2.50 GHz (λ/2 半波雷达罩谐振透射点) |S11| = {S11_fdtd[i_res]:.4f} (解析真值 0.0000)")

# === 引擎 2: 25 行手写细金属导线矩量法 (Method of Moments, MoM) 积分方程求解器 Z * q = V ===
# 求解长 L = 1.0 m、半径 a = 1.0 mm 的悬浮导体棒充电至 V0 = 1.0 V 时的表面线电荷分布与总自电容
L_wire, a_rad, M_seg = 1.0, 1.0e-3, 50
dl = L_wire / M_seg
z_centers = (np.arange(M_seg) + 0.5) * dl
Z_mom = np.zeros((M_seg, M_seg))

for m in range(M_seg):
    for k in range(M_seg):
        if m == k:
            # 对角自阻抗奇异积分解析闭式解: (1 / 4*pi*eps0) * 2 * ln(dl / a) (细线近似 dl >> a)
            Z_mom[m, k] = np.log((0.5 * dl + np.sqrt((0.5 * dl)**2 + a_rad**2)) / (-0.5 * dl + np.sqrt((0.5 * dl)**2 + a_rad**2))) / (4.0 * np.pi * eps0)
        else:
            dist = np.hypot(z_centers[m] - z_centers[k], a_rad)
            Z_mom[m, k] = dl / (4.0 * np.pi * eps0 * dist)

rho_line = np.linalg.solve(Z_mom, np.ones(M_seg))  # 脉冲基函数 + 点匹配求解线电荷密度 (C/m)
C_total_pf = np.sum(rho_line * dl) * 1e12
print(f"[MoM 积分方程] 1m 金属细棒自由空间总自电容 = {C_total_pf:.2f} pF | "
      f"末端尖端电荷密度 / 中央电荷密度比值 = {rho_line[0] / rho_line[M_seg // 2]:.2f}x (经典末端边缘场富集!)")
```

## 循序渐进手写 CEM 求解器通关路线

1. **阶段一（第 1–3 周，1D FDTD、总场/散射场 TF/SF 与吸收边界）**：打开 John B. Schneider 教授的免费开源教科书 *Understanding the FDTD Method* 第 1–5 章。完全手写你自己的 1D FDTD Python 框架，依次加上有耗电导率材料 $\sigma$、**总场/散射场（TF/SF）单向入射波注入**以及二阶高吸收边界，并用离散傅里叶变换验证分层介质平板的宽带反射/透射系数与 [Pozar](pozar-microwave-skrf.md) 级联 ABCD 矩阵解析解达到小数点后三位一致。
2. **阶段二（第 4–6 周，2D $\text{TM}_z / \text{TE}_z$ FDTD、数值色散与 Berenger PML 完美匹配层）**：攻克 Schneider 第 8–11 章。用 `NumPy` 切片矢量化（无需写慢速双重 `for` 循环，二维 $400\times 400$ 网格每秒可跑上千时间步！）实现二维 $\text{TM}_z$ 电磁波对金属圆柱、介质透镜聚焦与双缝衍射的动态波动可视化；随后亲手在四周边界实现 **分裂场或卷积完美匹配层（CPML）**，测试斜入射波在边界处的反射压制达 $-60\text{ dB}$ 以下！
3. **阶段三（第 7–9 周，频域波克林顿/哈伦细线散射矩量法 MoM 与开源大引擎源码导读）**：由上方静电矩量法升级一步：把静态格林函数 $\frac{1}{4\pi\varepsilon_0 R}$ 替换为**时谐自由空间推迟标量/并矢格林函数 $G(R) = \frac{e^{-jk_0 R}}{4\pi R}$**，组装 Pocklington 细线天线积分方程的复阻抗矩阵 $Z I = V$（中心单元间隙电压源激励 `V[M//2] = 1.0`），在 60 行 `NumPy` 内直接算出半波偶极子天线著名的输入阻抗 $Z_{\text{in}} \approx 73 + j42.5\ \Omega$ 与正弦驻波电流分布！完成这两座里程碑后，再去阅读 **`openEMS`** 或麻省理工光子学全波引擎 **[`Meep`](https://meep.readthedocs.io/)** 的底层架构，你会发现商业与开源全波软件中所有的网格端口参数再无半点秘密。

## 精选免费开源教材与计算电磁学代码资源

- **FDTD 首选免费开源完整教科书（John B. Schneider 教授维护，含完整推导与代码）**：[Understanding the FDTD Method — Free PDF & HTML Book (`eecs.wsu.edu/~schneidj/ufdtd/`)](https://eecs.wsu.edu/~schneidj/ufdtd/)
- **计算电磁学三大算法全景研究生教材**：
    - David B. Davidson, *Computational Electromagnetics for RF and Microwave Engineering* (2nd Edition, Cambridge University Press)——同时涵盖 FDTD、MoM（含快速多极子）与矢量棱边元 FEM 三大支柱，工程可读性极强。
    - Roger F. Harrington, *Field Computation by Moment Methods* (IEEE Press)——开创计算电磁学矩量法的奠基原著，篇幅短小精炼。
    - Allen Taflove & Susan C. Hagness, *Computational Electrodynamics: The Finite-Difference Time-Domain Method* (3rd Edition, Artech House)——FDTD 领域百科全书级工业参考巨著。
- **值得对照研读的现代开源全波电磁场引擎**：
    - 麻省理工学院开源光子学与电磁波 FDTD Python/C++ 仿真包：[NanoComp/meep (`meep.readthedocs.io`)](https://meep.readthedocs.io/)
    - 射频微带与天线三维 FDTD 求解器：[thliebig/openEMS](https://github.com/thliebig/openEMS)
    - AWS 开源大规模超导量子与微波三维有限元（FEM）电磁求解器：[awslabs/palace](https://github.com/awslabs/palace)
