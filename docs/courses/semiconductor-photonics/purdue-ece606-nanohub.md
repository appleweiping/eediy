# Purdue ECE 606 / nanoHUB: Solid State and Semiconductor Fundamentals（半导体固体物理基石）

> - **开课院校 / 授课教师**：Purdue University / Mark S. Lundstrom（普渡大学微纳米技术实验室与 `nanoHUB` 核心创建者之一）
> - **先修要求**：多元微积分（MIT 18.02）、电磁学高斯定律与电势（MIT 8.02）、常微分方程基础（MIT 18.03）
> - **实验与仿真工具栈**：`nanoHUB.org` 免费云端仿真套件（`ABACUS` / `PN Junction Lab`）+ Python（`NumPy` / `SciPy` 一维泊松-玻尔兹曼静电自洽求解器）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：65–85 小时（ECE 606 / nanoHUB-U 全套视频讲义 + 5 个 `nanoHUB` 在线器件物理实验 + 一维数值能带图编程实现）

## 课程定位：学会用“能带弯曲图”看穿一切半导体结器件的底层物理

很多本科《半导体物理》课程之所以让学生望而生畏，是因为前八周都在推导三维倒格矢、布里渊区有效质量张量和繁复的玻尔兹曼输运积分，等到期末终于碰到真实的 PN 结和双极型晶体管时已经草草收场。普渡大学电子与计算机工程系 **Mark Lundstrom** 教授主讲的研究生/高年级贯通核心课 **Purdue ECE 606（完整公开托管于 `nanoHUB.org`）** 采取了极具工程穿透力的教学架构：**一切物理概念最终都要落脚到“如何徒手画出任意偏压、任意掺杂与光照条件下的实空间能带图（Energy Band Diagram $E_c(x), E_v(x), E_{Fn}(x), E_{Fp}(x)$）”**。

客观评价 Lundstrom 的授课特色：他既是传统漂移-扩散（Drift-Diffusion）器件模型的资深学者，又是纳米尺度准弹道输运（Near-Equilibrium / Landauer Ballistic Transport）现代讲法的推动者。在 ECE 606 中，他把原本晦涩的能态密度、费米分布、肖克利-里德-霍尔（SRH）复合与异质结能带偏置，梳理成一套环环相扣的自洽方程组。只要真正练熟了他传授的“画能带四步法”（先画费米能级斜率看电流方向、再看静电势曲率判空间净电荷符号、看带阶判势垒注入、看准费米能级分裂判非平衡复合），无论是硅二极管、太阳能电池、LED 异质结还是后续 **UCB EE 130** 的深亚微米 MOSFET，在你眼里都将变成一目了然的电势滑梯。

## 核心知识图谱与工程物理支柱

1. **晶体周期势能带、有效质量、态密度 $g(E)$ 与费米-狄拉克统计**
   理解固体中电子为什么能用等效自由粒子有效质量 $m^*$ 简化描述；定量打通导带/价带有效态密度 $N_C, N_V$、费米-狄拉克占据概率 $f(E) = \frac{1}{1 + \exp((E - E_F)/k_B T)}$ 以及非简并近似下的玻尔兹曼质量作用定律 $np = n_i^2$。明确热平衡下“无论材料如何非均匀掺杂，空间费米能级 $E_F$ 必定处处水平（零净电流）”的热力学铁律。
2. **载流子散射、漂移-扩散输运与准费米能级（Quasi-Fermi Levels）**
   将声子散射与电离杂质散射浓缩为迁移率 $\mu$，通过爱因斯坦关系 $D / \mu = k_B T / q$ 统一电场漂移电流与浓度梯度扩散电流，最终归结为极其简洁的准费米能级梯度形式：

   $$
   J_n(x) = \mu_n n(x) \frac{d E_{Fn}(x)}{dx}, \qquad J_p(x) = \mu_p p(x) \frac{d E_{Fp}(x)}{dx}
   $$

   这一表达直接揭示了：**能带本身弯曲并不产生电流，只有准费米能级 $E_{Fn}(x)$ 出现空间斜率时才有净电子流！**
3. **非平衡产生-复合机制（SRH、辐射复合与俄歇复合）与连续性方程**
   拆解禁带深能级陷阱主导的 **Shockley-Read-Hall（SRH）复合**（决定硅间接带隙器件少子寿命与反向漏电流）、直接带隙半导体的带间辐射复合（LED 与半导体激光器的发光效率源泉）以及高注入/重掺杂下的三体**俄歇（Auger）复合**（大功率蓝光 LED 效率骤降与太阳电池开路电压上限的元凶）。
4. **泊松-漂移-扩散耦合方程组与 PN 结 / 肖特基结 / 异质结剖析**
   将静电泊松方程 $\frac{d^2\phi}{dx^2} = -\frac{q}{\varepsilon_s}(p - n + N_D^+ - N_A^-)$ 与电子/空穴连续性方程联立。从突变耗尽近似（Depletion Approximation）手算内建电势 $V_{\text{bi}}$、耗尽层宽度与结电容 $C_j(V_R) \propto (V_{\text{bi}} + V_R)^{-1/2}$（变容二极管压控振荡器 VCO 的核心元件），一路延伸到超越耗尽近似的完整数值自洽解、大注入效应、齐纳隧穿击穿与雪崩倍增击穿。

## 半导体器件建模常见深坑

!!! warning "避坑指南：电子能量轴与静电势符号反转、重掺杂简并失效"
    1. **能带图纵轴 $E_c(x)$ 与静电势 $\phi(x)$ 差一个负电荷符号**：电子带负电（$-q$），因此导带底能量与静电势满足 $E_c(x) = \text{const} - q\phi(x)$！**电势 $\phi$ 越高的地方，电子能带 $E_c$ 越往下凹（电子喜欢往能带低谷滚落，空穴则像水中的气泡一样往能带拱顶上浮）**；同理，内建电场指向电势降低方向，即 $\mathcal{E}(x) = -\frac{d\phi}{dx} = +\frac{1}{q}\frac{dE_c}{dx}$。符号一旦搞混，泊松方程二阶导数的凹凸性就会全盘颠倒。
    2. **重掺杂源漏区（$> 10^{19}\text{ cm}^{-3}$）盲目套用玻尔兹曼近似**：当掺杂浓度接近或超过有效态密度 $N_C, N_V$ 时，费米能级进入导带或价带内部（简并半导体），此时 $np = n_i^2$ 结合传统玻尔兹曼指数会严重高估载流子浓度，必须考虑费米-狄拉克积分 $F_{1/2}(\eta)$ 与重掺杂禁带变窄效应（Bandgap Narrowing）。

!!! tip "零配置使用普渡 `nanoHUB` ABACUS 云端实验室"
    注册一个免费的 **`nanoHUB.org`** 账号后，直接在网页端打开 **ABACUS（Assembly of Basic Applications for Coordinated Understanding of Semiconductors）** 工具集（内部直接调用工业级 Padre 漂移-扩散内核）：无需写一行网格剖分代码，拖动掺杂浓度、外加偏压和少子寿命滑块，就能实时对比你的手绘能带图与精确二维数值解的差异。

## Python 实战实验：超越耗尽近似的一维非线性泊松-玻尔兹曼 PN 结牛顿求解器

课本手算 PN 结假设耗尽区边界像刀切一样突变（电荷密度从 $qN_D$ 瞬间跳变为 $0$），而真实硅片内部受热扩散涂抹存在约几个德拜长度（Debye Length $L_D$）的平滑过渡尾迹。运行下面这段约 40 行的 Python 牛顿-拉夫逊（Newton-Raphson）非线性边值求解器，在室温硅不对称 $p^+$-$n$ 结上直接自洽求解完整非线性泊松-玻尔兹曼方程，输出精确内建电势、峰值电场与导带弯曲曲线：

```python
import numpy as np
from scipy import sparse
from scipy.sparse import linalg as spla

# 室温 300K 硅不对称 p+ - n 结一维非线性 Poisson-Boltzmann 自洽牛顿求解器
q = 1.60217663e-19
kB, T = 1.380649e-23, 300.0
Vt = kB * T / q                       # 热电压 ~0.02585 V
eps_si = 11.7 * 8.854187817e-12       # 硅介电常数 (F/m)
ni = 1.0e10 * 1e6                     # 硅本征载流子浓度 (m^-3)

# 空间网格: [-0.4 um, +0.8 um], x < 0 为 p+ 区 (Na = 1e17 cm^-3), x >= 0 为 n 区 (Nd = 1e16 cm^-3)
N = 601
x = np.linspace(-0.4e-6, 0.8e-6, N)
dx = x[1] - x[0]
dop = np.where(x < 0.0, -1e17 * 1e6, 1e16 * 1e6)  # 净电离掺杂 Nd+ - Na- (m^-3)

# 两端欧姆接触热平衡边界电势 (以本征费米能级与电势零点对齐: phi = Vt * asinh(dop / (2*ni)))
phi = Vt * np.arcsinh(dop / (2.0 * ni))

# 阻尼 Newton-Raphson 迭代求解 d2(phi)/dx2 + (q/eps_si)*(ni*exp(-phi/Vt) - ni*exp(phi/Vt) + dop) = 0
for it in range(30):
    n_c = ni * np.exp(phi[1:-1] / Vt)
    p_c = ni * np.exp(-phi[1:-1] / Vt)
    # 残差向量 F(phi_interior)
    res = (phi[:-2] - 2.0 * phi[1:-1] + phi[2:]) / dx**2 + (q / eps_si) * (p_c - n_c + dop[1:-1])
    if np.max(np.abs(res)) * dx**2 < 1e-11:
        break
    # 三对角雅可比矩阵对角线 dF_i / d(phi_i) = -2/dx^2 - (q / (eps_si * Vt)) * (p_c + n_c)
    main_diag = -2.0 / dx**2 - (q / (eps_si * Vt)) * (p_c + n_c)
    off_diag = np.ones(N - 3) / dx**2
    J = sparse.diags([off_diag, main_diag, off_diag], offsets=[-1, 0, 1], format="csc")
    phi[1:-1] -= spla.spsolve(J, res)

E_field = -np.gradient(phi, dx)       # 电场强度 E(x) = -d(phi)/dx (V/m)
V_bi = phi[-1] - phi[0]
print(f"牛顿迭代收敛步数: {it} | 自洽内建电势 V_bi = {V_bi:.4f} V")
print(f"冶金结处峰值内建电场 |E_max| = {np.max(np.abs(E_field))/1e6:.3f} MV/m (耗尽近似理论值: {np.sqrt(2*q*V_bi/eps_si/(1/(1e23)+1/(1e22)))/1e6:.3f} MV/m)")
```

## 自学四周通关路线与能带绘图自检标准

为了避免迷失在繁杂的固体物理微观推导中，建议按四个递进模块检验自己的真实掌握度：

1. **模块一（晶体能带与平衡态统计）**：学完第 1–10 讲后，给定任意掺杂浓度的硅或砷化镓样品，能熟练计算室温与高温下的费米能级相对本征能级的偏移量，并讲清为什么高温极限下掺杂半导体都会退化回本征区（热激发本征载流子淹没杂质电离载流子，决定芯片最高工作结温上限）。
2. **模块二（非平衡输运与复合寿命）**：掌握低场迁移率随温度与掺杂浓度的变化趋势、高场速度饱和、准费米能级分裂以及少数载流子扩散长度 $L_n = \sqrt{D_n \tau_n}$ 的物理含义。
3. **模块三（同质 PN 结与金属-半导体肖特基接触）**：在 `nanoHUB` 的 `PN Junction Lab` 中反复对比正向导通少子注入指数律、空间电荷区复合电流（理想因子 $n \approx 2$）与大注入串联电阻压降区；区分功函数匹配的欧姆接触（重掺杂隧穿薄势垒）与整流肖特基势垒二极管。
4. **模块四（双极型异质结与 MOS 静电导引）**：徒手画出不同偏压下的异质结能带不连续尖峰（Spike & Notch），完成后即可零阻力衔接到 **UCB EE 130** 深入现代 CMOS 工艺模型。

## 公开资源与参考教材

- **Purdue ECE 606 官方公开课全集（`nanoHUB` 托管，含 Mark Lundstrom 全套 39 讲高清视频、完整讲义幻灯片与作业）**：<https://nanohub.org/courses/ECE606>
- **nanoHUB-U 模块化精简短课 *Semiconductor Fundamentals*（适合快速热身）**：<https://nanohub.org/courses/SF>
- **`nanoHUB` ABACUS 在线交互式半导体器件仿真器（免安装直接跑 PN 结、MOS 电容、BJT 与 MOSFET TCAD 仿真）**：<https://nanohub.org/resources/abacus>
- **配套经典参考教材**：
  - Robert F. Pierret, *Semiconductor Device Fundamentals*（普渡大学经典本科/研究生衔接教材，能带图讲解与 ECE 606 一脉相承）；
  - Mark Lundstrom, *Fundamentals of Nanotransistors*（World Scientific，适合完课后深入了解纳米晶体管准弹道 Landauer 输运理论）。
