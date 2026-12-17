# UBC ELEC 413 / edX Phot1x: Silicon Photonics Design, Fabrication and Data Analysis（硅基光电子集成电路）

> - **开课院校 / 授课教师**：University of British Columbia (UBC) / Lukas Chrostowski & Michael Hochberg
> - **先修要求**：电磁学与麦克斯韦导波物理（MIT 8.02 / 6.013）、复数相量与传递矩阵、Python 科学计算基础
> - **实验与仿真工具栈**：开源 `KLayout` + `SiEPIC-Tools` + `SiEPIC_EBeam_PDK`（光芯片版图与电路网表仿真）、MIT `Meep`（开源全波 FDTD 电磁仿真）+ Python
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：75–95 小时（edX Phot1x 课程模块 + 教材精读 + 开源 PDK 马赫-曾德尔/微环版图与光谱数据分析闭环）

## 课程定位：像设计 CMOS 芯片一样在绝缘体上硅（SOI）晶圆上画光路并流片验证

在人工智能算力集群迈向 `800G / 1.6T / 3.2T` 互连速率的今天，铜缆与 PCB 微带线的趋肤效应和介质损耗已经逼近能耗极限，**硅基光电子集成电路（Silicon Photonics, SiPh）与共封装光学（Co-Packaged Optics, CPO）** 成为数据中心高速通信、片上调频连续波（FMCW）激光雷达与量子光学芯片的核心技术支柱。然而传统高校的《导波光学》大多停留在手推均匀平板波导超越方程，学生学完一学期也不知道一颗真实的硅光芯片长什么样、怎么画版图（GDSII）、怎么把光纤耦合进几百纳米宽的硅波导。

不列颠哥伦比亚大学（UBC）**Lukas Chrostowski** 教授与 **Michael Hochberg** 教授联手打造的 **UBC ELEC 413 / edX Phot1x**（及其配套专著 *Silicon Photonics Design: From Devices to Systems*），是全球集成光电子领域极具开创性的**全开源 PDK 实战公开课**。这门课按真实流片（Tape-out）全生命周期组织：**先设计单个无源/有源光子器件 $\rightarrow$ 组装干涉仪与微环光路传递矩阵 $\rightarrow$ 在免费开源的 `KLayout + SiEPIC-Tools` 中完成带光纤光栅耦合器对准结构的 GDSII 版图与自动设计规则检查（DRC） $\rightarrow$ 最后直接处理电子束光刻（E-Beam Lithography）实测晶圆返回的透射光谱数据，提取工艺线宽误差！**

## 核心知识架构与硅光器件全链条

1. **标准 `220 nm` SOI 条形光波导（Strip Waveguides）与色散物理**
   利用硅芯层（$n_{\text{Si}} \approx 3.48$，对 `1550 nm` 通信波段透明）与二氧化硅包层（$n_{\text{SiO}_2} \approx 1.44$）之间的超高折射率差，将光场死死束缚在典型截面 `500 nm × 220 nm` 的单模条形波导内（弯曲半径可缩至 $5\,\mu\text{m}$ 而不发生严重辐射泄漏！）。彻底厘清**相速度有效折射率 $n_{\text{eff}}(\lambda)$** 与决定干涉群延迟的**群折射率 $n_g = n_{\text{eff}} - \lambda \frac{dn_{\text{eff}}}{d\lambda}$** 之间的巨大差异（在强限制硅波导中 $n_{\text{eff}} \approx 2.4$，而 $n_g \approx 4.2$！）。
2. **光场分束耦合器件：Y 分支、定向耦合器（Directional Couplers）与多模干涉仪（MMI）**
   分析两条紧邻平行波导之间的消逝场（Evanescent Field）奇偶超模拍频耦合，推导交叉耦合功率比 $\kappa^2 = \sin^2\!\left(\frac{\pi \Delta n_{\text{eff}}}{\lambda} L_c\right)$ 与弯曲过渡区附加耦合修正；对比对工艺刻蚀偏差更鲁棒的 $1 \times 2$ / $2 \times 2$ 多模干涉耦合器（MMI）与亚波长光栅耦合器（Grating Coupler，负责将约 $10\,\mu\text{m}$ 模场直径的标准单模光纤垂直耦合进 $220\text{ nm}$ 硅芯片平面）。
3. **干涉滤波积木：马赫-曾德尔干涉仪（MZI）与微环谐振器（Microring Resonators, MRR）**
   用复振幅散射传递矩阵（S-Parameters / Transfer Matrix Method）精确推导不等臂长 $\Delta L$ MZI 的余弦干涉透射谱，以及全通型/上下话路型（Add-Drop）微环谐振器的自由光谱范围 $\text{FSR} = \frac{\lambda^2}{n_g L_{\text{rt}}}$、精细度（Finesse）、品质因数 $Q$ 以及**临界耦合条件（Critical Coupling，即直通透射系数恰好等于环内单圈损耗时谐振谷消光比趋于无穷大）**。
4. **等离子体色散有源调制器、锗硅光电探测器与晶圆级统计变异（Corner & Monte Carlo）**
   硅是中心对称晶体，不存在线性泡克耳斯（Pockels）电光效应；现代高速硅光调制器主要依靠在脊形波导（Rib Waveguide）内横向制作反向偏置 **PN 结载流子耗尽型移相器**（利用自由载流子等离子体色散效应改变 $\Delta n_{\text{eff}}$ 与吸收系数 $\Delta\alpha$），以及微环热光移相调谐器（$\text{dn/dT} \approx 1.86 \times 10^{-4}\text{ K}^{-1}$）和外延锗（Ge-on-Si）高速雪崩/PIN 光电二极管。

## 硅光芯片版图与仿真四大工程深坑

!!! warning "避坑指南：把 $n_{\text{eff}}$ 当作 $n_g$ 导致 FSR 算错近一倍、刻蚀偏差导致相位随机化"
    1. **误用有效折射率 $n_{\text{eff}}$ 计算干涉仪与微环自由光谱范围（FSR）**：这是所有硅光初学者第一次流片最痛的翻车点！由于 `500 nm × 220 nm` 硅波导几何色散极强，$\frac{dn_{\text{eff}}}{d\lambda}$ 为很大的负值，使得群折射率 $n_g \approx 4.19$ 远大于 $n_{\text{eff}} \approx 2.44$。计算 $\text{FSR} = \frac{\lambda^2}{n_g \Delta L}$ 时一旦错代入 $n_{\text{eff}}$，设计出的波长通道间隔会与实测偏差 **70% 以上**！
    2. **以为硅波导能像电子延时线一样精确设定绝对直流初相位**：在 `1550 nm` 下，晶圆不同位置只要存在 **`1 nm` 的波导宽度或硅膜厚度工艺涨落**，$\Delta n_{\text{eff}}$ 就会漂移约 $10^{-3}$，经过仅 `1 mm` 波导传播后光相位就彻底随机漂移超过 $2\pi$！因此几乎所有实用微环与谐振型调制器都必须预留**片上钛氮（TiN）或掺杂硅微加热器（Thermal Tuner）闭环锁相**。
    3. **版图多边形离散网格引发侧壁散射损耗与波导端口未严格对齐**：在 `KLayout` 中切勿手拖波导锚点，务必启用 `SiEPIC-Tools` 的路径转波导自动捕捉（Waveguide Snap & Path-to-Waveguide）与连接性验证（Verification），否则 `1 nm` 的亚网格断缝或折角就会导致严重背向反射并无法通过流片 DRC。

!!! tip "零商业软件全开源替代栈：`KLayout SiEPIC` + MIT `Meep`"
    课程中部分早期演示曾调用商业工具 Lumerical INTERCONNECT / FDTD，但 UBC `SiEPIC` 社区与开源电磁界早已提供完整的免费闭环：**版图、DRC 与基于开源紧凑模型的频域电路级仿真直接在 `KLayout + SiEPIC-Tools + SiEPIC_EBeam_PDK` 内一键跑通**；单个波导弯曲、定向耦合器或光栅的全波麦克斯韦电磁场仿真则可直接调用 MIT 开源的 **`Meep`（Python FDTD 库）**！

## Python 硅光回路仿真实验：计入波导色散的微环谐振器临界耦合与热调谐光谱解算

下面这段可直接运行的 Python 脚本采用与 `SiEPIC_EBeam_PDK` 完全一致的 `500 nm × 220 nm` 条形波导泰勒色散模型（精确区分 $n_{\text{eff}}(\lambda)$ 与 $n_g \approx 4.19$），求解一颗半径 $R = 10\,\mu\text{m}$ 的硅微环谐振器在欠耦合、**临界耦合（消光比 $> 40\text{ dB}$）**与过耦合三种间隙设计下的透射光谱、真实 FSR 与升温 $\Delta T = +15\text{ K}$ 热光红移量：

```python
import numpy as np

# SiEPIC 220nm x 500nm TE 单模硅条形波导在 lambda0 = 1550 nm 附近的真实色散紧凑模型
lam0 = 1.55e-6
neff0, ng0 = 2.445, 4.190
dn_dlam = -(ng0 - neff0) / lam0           # 一阶波导色散斜率 dn_eff / d(lambda)
dn_dT = 1.86e-4                           # 硅热光系数 (K^-1)

R = 10.0e-6                               # 微环半径 10 um
L_rt = 2.0 * np.pi * R                    # 环路周长 (~62.83 um)
alpha_dB_cm = 2.5                         # 波导传播损耗 2.5 dB/cm
a_rt = 10.0 ** (-(alpha_dB_cm * (L_rt * 100.0)) / 20.0)  # 单圈振幅透过率 a (~0.9982)

lams = np.linspace(1.540e-6, 1.560e-6, 80001)

def ring_through_db(t_self, dT=0.0):
    neff = neff0 + dn_dlam * (lams - lam0) + dn_dT * dT
    phi = (2.0 * np.pi / lams) * neff * L_rt
    # 全通型微环直通端口复振幅传递函数 E_pass / E_in = (t - a * exp(j*phi)) / (1 - t * a * exp(j*phi))
    H = (t_self - a_rt * np.exp(1j * phi)) / (1.0 - t_self * a_rt * np.exp(1j * phi))
    return 20.0 * np.log10(np.abs(H) + 1e-12)

for label, t_val in [("欠耦合 (t > a)", 0.9995), ("临界耦合 (t = a)", a_rt), ("过耦合 (t < a)", 0.9850)]:
    T_db = ring_through_db(t_val)
    print(f"{label:18s} | 谐振谷最大消光深度: {-np.min(T_db):6.2f} dB")

# 提取相邻两个谐振谷波长间隔验证真实 FSR = lambda^2 / (n_g * L_rt)
T_crit = ring_through_db(a_rt, dT=0.0)
T_warm = ring_through_db(a_rt, dT=15.0)
dips = lams[np.where((T_crit[1:-1] < T_crit[:-2]) & (T_crit[1:-1] < T_crit[2:]) & (T_crit[1:-1] < -20.0))[0] + 1]
dips_warm = lams[np.where((T_warm[1:-1] < T_warm[:-2]) & (T_warm[1:-1] < T_warm[2:]) & (T_warm[1:-1] < -20.0))[0] + 1]
fsr_sim_nm = (dips[1] - dips[0]) * 1e9
fsr_theory_nm = (lam0**2 / (ng0 * L_rt)) * 1e9
shift_nm = (dips_warm[np.argmin(np.abs(dips_warm - (dips[0] + 1e-9)))] - dips[0]) * 1e9
print(f"微环仿真 FSR = {fsr_sim_nm:.3f} nm | 群折射率理论 FSR = {fsr_theory_nm:.3f} nm (若误套 neff 会算成 {(lam0**2/(neff0*L_rt))*1e9:.2f} nm!)")
print(f"升温 +15 K 谐振波长热光红移量 ≈ {shift_nm:+.3f} nm")
```

如果你已在 Linux / WSL2 中通过 `conda install -c conda-forge pymeep` 装好 **MIT `Meep`**，还可以进一步对一段 `220 nm` SOI 弯曲波导或 $2 \times 2$ 定向耦合器跑三维/有效折射率二维 FDTD 全波脉冲激励，亲自提取其跨波段 S 参数矩阵并导入 `SiEPIC-Tools`！

## 四步走完硅光芯片设计到数据分析全闭环

建议自学者严格模拟 Phot1x 课程的工业流片流程，在四周内完成以下四项里程碑产出：

1. **波导色散与分束器建模**：掌握条形波导与脊形波导横电模（TE）和横磁模（TM）的有效折射率与群折射率提取，计算双波导间距在 `150 nm–300 nm` 变化时的 3 dB 交叉耦合长度。
2. **不对称马赫-曾德尔干涉仪（MZI）版图实操**：在免费版图工具 `KLayout` 中安装 `SiEPIC-Tools` 与 `SiEPIC_EBeam_PDK`，放置一对输入/输出垂直光栅耦合器、两颗 Y 分支以及臂长差为 $\Delta L = 120\,\mu\text{m}$ 的波导回路，跑通自动连接性检查与流片级 DRC 零报错签核。
3. **晶圆工艺涨落与实测光谱曲线拟合**：加载 PDK 示例库中的真实电子束流片晶圆透射光谱数据，剥离光栅耦合器的高斯包络基线损耗，从干涉条纹周期反演提取晶圆局部的实际群折射率 $n_g$ 与线宽刻蚀偏差。
4. **有源高速调制链路预算**：计算载流子耗尽型微环或行波 MZM 调制器的半波电压长度积 $V_\pi L$、插入损耗与 `RC` 电学带宽上限，理解它与 CMOS 高速驱动放大器（Driver）及跨阻放大器（TIA）的协同匹配。

## 公开资源与开源硅光 EDA 仓库

- **UBCx Phot1x 硅基光电子设计公开课入口（edX 平台，UBC 官方硅光课程体系）**：<https://www.edx.org/school/ubcx>
- **`SiEPIC-Tools` 开源硅光版图自动化、DRC 验证与回路仿真插件（运行于免费版图软件 `KLayout` 内）**：<https://github.com/SiEPIC/SiEPIC-Tools>
- **`SiEPIC_EBeam_PDK` 开源 `220 nm` SOI 电子束光刻标准单元库（含光栅耦合器、Y 分支、定向耦合器紧凑模型与完整测试芯片范例）**：<https://github.com/SiEPIC/SiEPIC_EBeam_PDK>
- **MIT `Meep` 开源全波时域有限差分（FDTD）电磁与光子仿真引擎**：<https://github.com/NanoComp/meep>（官方 Python 教程含硅波导与微环专题：<https://meep.readthedocs.io/>）
- **核心配套教材**：Lukas Chrostowski & Michael Hochberg, *Silicon Photonics Design: From Devices to Systems*（Cambridge University Press，与 Phot1x 和 `SiEPIC_EBeam_PDK` 同源配套）。
