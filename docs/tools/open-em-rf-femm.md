# 开源三维电磁场、射频网络与磁路多物理场仿真：`openEMS`、`scikit-rf` 与 `FEMM`

一旦电路的工作频率迈入数百兆赫兹至毫米波频段，或者开关电源的功率电感进入高频大电流非均匀磁饱和区，纯集总参数的 [SPICE 电路网表](spice-simulation.md) 就会触及物理边界——因为 SPICE 求解的是基尔霍夫电压电流近似方程，它看不见微带贴片天线向自由空间辐射的电磁波，也算不出铁氧体磁芯气隙边缘扩散磁通（Fringing Flux）在铜绕组里切割出的高频涡流损耗。

过去，全波三维电磁场、微波网络综合与二维磁路有限元完全被高昂的商业软件（Ansys HFSS / Maxwell、CST Studio、Keysight ADS）垄断。如今，由 **`openEMS`（三维全波 FDTD 电磁求解器）**、**`scikit-rf`（Python 微波网络与史密斯圆图引擎）** 以及 **`FEMM`（二维电磁/静磁有限元分析器）** 组成的开源多物理场三剑客，让你用纯 Python 脚本就能把麦克斯韦方程组直接接入天线设计、射频阻抗匹配与电机/电感磁路优化中。

---

## 一、 三维全波电磁场仿真：`openEMS`（Python `CSXCAD` 脚本化 FDTD）

由德国杜伊斯堡-埃森大学 Thorsten Liebig 博士团队开源维护的 **[openEMS](https://www.openems.de/)**（已预装于 [IIC-OSIC-TOOLS 容器](env-git-makefile.md) 中，支撑 [Balanis & openEMS 天线全波课](../courses/em-rf-antennas/antenna-openems.md) 与 [计算电磁学 CEM](../courses/em-rf-antennas/cem-fdtd-mom.md)），采用**等效电路时域有限差分法（EC-FDTD）**在三维 Yee 交错网格上直接推进电场 $\mathbf{E}$ 与磁场 $\mathbf{H}$。

相比商业点选 GUI，它的最大工程优势是**全部三维几何建模、介质赋材、集总/波导端口激励与非均匀网格剖分都由原生 Python 脚本驱动**——只需一个 `for` 循环就能借助 `scipy.optimize` 自动迭代微带天线长度，直到 $2.45\,\text{GHz}$ 处谐振回波损耗 $S_{11} < -25\,\text{dB}$！

### FDTD 网格剖分的三大成败铁律

新手第一次跑 `openEMS` 算不准谐振频率或仿真慢如蜗牛，95% 是网格（Mesh）画错了：

1. **最大网格尺寸约束（防数值色散）**：在整个仿真域内，最大网格步长必须小于最高关注频率在介质内部最小波长的 $1/15 \sim 1/20$，即 $\Delta_{\max} \le \frac{c_0}{20 \cdot f_{\max}\sqrt{\varepsilon_r}}$。
2. **相邻网格平滑渐变比（Smooth Grading）**：从微带线边缘 `0.1 mm` 的精细网格过渡到空气盒 `5 mm` 的粗网格时，相邻步长放大倍率必须控制在 `1.3 ~ 1.5` 以内（直接调用 `SmoothMeshLines` 自动插值），严禁步长突变十倍引发虚假内部网格反射！
3. **金属薄铜皮边缘的“三分之一/三分之二法则（Thirds Rule）”**：微带线边缘电荷密度呈奇异尖峰，切忌把网格线直接压在金属边缘上，而应在金属边界内侧 `1/3` 精细步长、外侧 `2/3` 精细步长处各布一条网格线，谐振频率精度瞬间逼近商业 FEM 求解器。
4. **吸收边界留足空气缓冲距**：外围 `MUR` 或 **`PML_8`（8 层完美匹配吸收层）** 距离辐射天线结构至少留出 $\lambda_0 / 4 \sim \lambda_0 / 2$ 的自由空间间隔，计算完成后可导出 `.vtk` 时变场文件拖入开源 **[ParaView](https://www.paraview.org/)** 直观渲染三维电磁波辐射表面电流与远场方向图！

---

## 二、 微波射频网络与史密斯圆图自动化：`scikit-rf` (`skrf`)

在学习 [Pozar 微波工程](../courses/em-rf-antennas/pozar-microwave-skrf.md) 和 [UCLA Razavi RFIC](../courses/em-rf-antennas/ucla-razavi-rfic.md) 时，开源 Python 库 **[scikit-rf](https://scikit-rf.org/)** 是替代商业 Keysight ADS S 参数面板与连接真实 [NanoVNA 矢量网络分析仪](bench-debugging.md) 的主力武器（一行 `pip install scikit-rf matplotlib` 即可安装）。

无论是 `openEMS` 仿真导出的天线单端口 `.s1p`、村田官网下载的真实高频贴片电感参数、还是射频低噪放晶体管厂商提供的双端口 **Touchstone `.s2p`** 文件，`scikit-rf` 都能在十行代码内完成级联去嵌入（De-embedding）、Rollett 绝对稳定性判据（$K > 1$ 且 $|\Delta| < 1$）、史密斯圆图阻抗轨迹绘制以及时域反射计（TDR）阶跃阻抗定位。

### 可直接运行的 `scikit-rf` 射频放大器稳定性与 L 型阻抗匹配脚本

下面这段自包含 Python 脚本演示了如何构建一个 $2.45\,\text{GHz}$ 失配天线复阻抗负载（$Z_L = 18 - j24\,\Omega$），用解析公式与 `scikit-rf` 电路模块综合出串电感并电容的 **L 型无损匹配网络**，验证整个频段上的 $S_{11}$ 回波损耗与驻波比（VSWR）：

```python
import numpy as np
import skrf as rf

# 1. 定义 2.0 GHz ~ 3.0 GHz 扫频轴与 50 Ohm 参考特征阻抗媒质
freq = rf.Frequency(start=2.0, stop=3.0, npoints=201, unit="GHz")
media = rf.DefinedGammaZ0(freq, z0=50.0)

# 2. 假设在 f0 = 2.45 GHz 处实测天线输入阻抗为 Z_L = 18 - j24 Ohm
f0 = 2.45e9
w0 = 2 * np.pi * f0
r_l, x_l = 18.0, -24.0
z0 = 50.0

# 3. 解析计算将 R_L < Z0 变换到 50 Ohm 的 L 型匹配元件值（天线端串联补偿电感 L_s + 源端并联电容 C_p）
q_match = np.sqrt(z0 / r_l - 1.0)
x_series_needed = q_match * r_l - x_l          # 既抵消原本 -j24 容抗，又补足 +j*Q*R_L 感抗
b_shunt_needed  = q_match / z0

l_series_nh = (x_series_needed / w0) * 1e9
c_shunt_pf  = (b_shunt_needed / w0) * 1e12
print(f"Matched @ 2.45 GHz -> Series L = {l_series_nh:.2f} nH, Shunt C = {c_shunt_pf:.2f} pF")

# 4. 使用 scikit-rf 搭建完整级联射频电路并提取 S11 与驻波比 VSWR
port1 = rf.Circuit.Port(freq, name="Port1", z0=50.0)
c_p   = media.capacitor(c_shunt_pf * 1e-12, name="C_shunt")
l_s   = media.inductor(l_series_nh * 1e-9, name="L_series")
gnd   = rf.Circuit.Ground(freq, name="GND")
# 构造等效天线复负载单端口网络 (18 Ohm 串联 2.71 pF 呈现 2.45 GHz 处 -j24 Ohm)
ant_load = media.resistor(r_l) ** media.capacitor(1.0 / (w0 * abs(x_l))) ** media.short()
ant_load.name = "Antenna"

cnx = [
    [(port1, 0), (c_p, 0), (l_s, 0)],
    [(c_p, 1), (gnd, 0)],
    [(l_s, 1), (ant_load, 0)],
]
matched_ntwk = rf.Circuit(cnx).network
idx_f0 = np.argmin(np.abs(freq.f - f0))
print(f"S11 @ 2.45 GHz = {matched_ntwk.s_db[idx_f0, 0, 0]:.2f} dB, VSWR = {matched_ntwk.s_vswr[idx_f0, 0, 0]:.3f}")

# 若在桌面环境取消下面两行注释，即可直接弹出出版级矢量史密斯圆图！
# matched_ntwk.plot_s_smith(m=0, n=0)
```

---

## 三、 二维磁路、功率电感气隙与电机磁场有限元：`FEMM` (`pyfemm`)

在学习 [CU Boulder 电力电子](../courses/power-energy/cuboulder-ecen5797.md) 自行绕制高频铁氧体功率电感/平面变压器，或学习 [MIT 6.685 电机学](../courses/power-energy/mit-6685-electric-machines.md) 与 [无刷电机 FOC 矢量控制](../courses/robotics-perception/foc-motor-control.md) 时，David Meeker 博士开发的免费轻量级二维/轴对称有限元求解器 **[FEMM 4.2 (Finite Element Method Magnetics)](https://www.femm.info/)**（Windows 原生极速运行，Linux/WSL2 下通过 Wine 完美运行，且自带官方 Python 控制包 `pip install pyfemm`）是不可多得的直观物理显微镜。

### 为什么高频电感与电机设计离不开 `FEMM`？

1. **看见气隙边缘扩散磁通（Air-Gap Fringing Flux）烧毁绕组的元凶**：
   为了防止大直流偏置把高磁导率铁氧体磁芯（$\mu_r \approx 2000$）瞬间推入磁饱和，功率电感中柱必须开一道 `0.3~1.0 mm` 的空气隙（Air Gap）。手算磁路欧姆定律看不出的是：**磁力线在跨过气隙时会像鼓肚子一样向外剧烈膨胀扩散**！如果你把多股铜漆包线紧贴着中柱气隙绕制，外鼓的高频交变磁力线会垂直刺穿铜线，产生比正常趋肤效应大十倍的**气隙切割涡流发热**。在 `FEMM` 里画出轴对称 PQ/EE 磁芯截面跑一次 100 kHz 谐波磁场求解，一眼就能看出绕组需要距离气隙退避多少毫米！
2. **`pyfemm` 几行代码算准非线性磁饱和曲线 $L(I)$ 与电磁转矩**：
   `FEMM` 内置了常用硅钢片（`M-19 Steel`）、钕铁硼永磁体（`NdFeB 40 MGOe`）与软磁铁氧体的真实非线性 $B\text{-}H$ 磁化曲线：

```python
# 使用 pyfemm 自动驱动 FEMM 求解带气隙磁路在不同直流偏置下的微分/表观电感下降曲线
import femm

femm.openfemm(1)  # 1 = 后台静默无弹窗运行
femm.opendocument("gapped_ee25_inductor.fem")

for i_dc in [1.0, 3.0, 6.0, 10.0, 15.0]:
    femm.mi_modifycircprop("PrimaryWinding", 1, i_dc)
    femm.mi_analyze(1)
    femm.mi_loadsolution()
    # 读取电路电流、端电压与总磁链 Psi，直接算出磁芯局部饱和后的真实电感量 L = Psi / I
    curr, volt, flux_linkage = femm.mo_getcircuitproperties("PrimaryWinding")
    print(f"I_DC = {curr:5.1f} A -> Flux = {flux_linkage*1e3:6.3f} mWb -> L_eff = {(flux_linkage/curr)*1e6:6.2f} uH")

femm.closefemm()
```

!!! tip "多物理场联合工作流建议"
    先用 **`FEMM`** 提取功率电感随电流变化的饱和电感表 $L(i)$ 或高频交流等效串联电阻 $R_{ac}(f)$，把提取出的非线性电感模型代回 **[`LTspice` / `ngspice`](spice-simulation.md)** 验证开关电源环路瞬态；在射频侧，先用 **`openEMS`** 算出 PCB 过孔和微带滤波器的宽带 `.s2p` 散射矩阵，再无缝导进 **`scikit-rf`** 与晶体管 S 参数级联——全套零许可证费用，物理深度却直达工业研发一线。

---

## 四、 电磁与磁路仿真结果走偏的四大物理自检清单

全波电磁场与有限元求解器不像数字仿真那样只有对错之分——网格稍粗或边界设错，求解器照样会画出一张看似光滑的曲线。在把仿真得到的天线尺寸拿去嘉立创投板或绕制电感前，务必逐条核对以下四项：

1. **普通 FR-4 板材高频介电常数色散与损耗角正切（$\tan\delta$）陷阱**：
   板厂廉价多层板所用的环氧玻璃布基板（FR-4）在低频时相对介电常数约为 $\varepsilon_r \approx 4.4\sim 4.6$，但在 `2.45 GHz` 下往往掉到 `4.1~4.3` 左右且批次波动较大，介质损耗角正切高达 $\tan\delta \approx 0.02$（而专用罗杰斯高频板 `RO4350B` 仅为 `0.0037`）。用普通 FR-4 做 `2.4 GHz` 窄带贴片天线时，务必在 `openEMS` 中对 $\varepsilon_r \in [4.0, 4.5]$ 做灵敏度扫参，确认频偏仍在天线 $-10\,\text{dB}$ 阻抗带宽覆盖范围内；到了 `5.8 GHz` 及毫米波频段则建议果断换用高频板材。
2. **检查 FDTD 时域能量衰减是否真正收敛到底**：
   如果在高 Q 值谐振滤波器仿真中，时域电磁能量还没衰减完（例如只衰减了 `-15 dB`）就提前到达最大时间步截断，傅里叶变换算出来的 $S_{11}$ 曲线会出现剧烈的吉布斯虚假波纹（甚至算出 $|S_{11}| > 0\,\text{dB}$ 违反无源能量守恒！）。务必确保 `openEMS` 终止判据 `EndCriteria` 至少设在 `1e-4`（`-40 dB`）至 `1e-5`（`-50 dB`）。
3. **同轴接头（SMA）焊盘过渡区的寄生电容不可忽略**：
   很多同学只仿真了理想微带线本身，焊上边装式 SMA 母座后用 `NanoVNA` 一测发现高频回波损耗掉到 `-8 dB`——因为 SMA 中心粗针搭在窄微带线上会引入额外的对地并联电容，往往需要在 SMA 中心焊盘正下方的 L2 地平面做局部挖空（Anti-Pad Cutout）做容性补偿。
4. **`FEMM` 平面二维（Planar）与轴对称（Axisymmetric）坐标系切勿选反**：
   仿真直槽电机横截面或长条形母排时选 `Planar` 并填准叠片轴向积厚（Depth）；仿真圆形罐形磁芯、螺线管或中柱为圆柱形的 PQ 磁芯时应选 `Axisymmetric`（此时 `r=0` 轴必须严格对齐纵轴且所有几何体位于 $r \ge 0$ 右半平面），选错坐标系会导致算出的电感量与磁通密度偏差数倍。

---

## 核心参考资料与官方文档

- **openEMS 开源三维全波 FDTD 电磁场求解器官网与 Python 教程**：[docs.openems.de](https://docs.openems.de/)
- **scikit-rf 开源 Python 微波射频网络工程文档**：[scikit-rf.readthedocs.io](https://scikit-rf.readthedocs.io/)
- **FEMM 4.2 磁路/静电场/热传导有限元官网与 `pyfemm` 手册**：[femm.info](https://www.femm.info/wiki/HomePage)
- **ParaView 开源三维科学场量可视化引擎**：[paraview.org](https://www.paraview.org/)
