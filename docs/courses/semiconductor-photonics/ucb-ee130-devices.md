# UCB EE 130 / 230A: Integrated-Circuit Devices（现代集成电路器件物理）

> - **开课院校 / 授课教师**：UC Berkeley / Chenming Hu（胡正明，FinFET 共同发明人与 BSIM 国际工业标准紧凑模型领军人）、Sayeef Salahuddin 等
> - **先修要求**：半导体固体物理与 PN 结基础（Purdue ECE 606 或同等能带/耗尽区概念）、基础电路分析（MIT 6.002）
> - **实验与仿真工具栈**：`ngspice` + 开源 `SkyWater SKY130 PDK`（真实 130 nm CMOS BSIM4 器件特征提取，推荐在 `IIC-OSIC-TOOLS` 环境中运行）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：70–90 小时（胡正明教授官方免费 8 章教材与课件精读 + 习题推导 + `ngspice` SKY130 $I$-$V$ / $C$-$V$ / $g_m/I_D$ 曲线提取实验）

## 课程定位：从能带方程走向真实晶圆厂 BSIM4 模型与 FinFET / GAA 器件架构

很多读模拟或数字集成电路的同学都有过这样的割裂感：本科《微电子器件》还在用 1970 年代微米级长沟道平方律公式手算题，一打开 `xschem + ngspice` 调真实晶圆厂工艺库（如 `SkyWater SKY130` 或 `IHP SG13G2`），却发现单个晶体管的 BSIM4 模型卡片里密密麻麻写着两百多个参数，短沟道管子的漏电流随 $V_{DS}$ 剧烈上翘，跨导在强反型区早早饱和为常数。

加州大学伯克利分校 **EE 130（本科高年级）/ EE 230A（研究生）** 及其由 **胡正明（Chenming Hu）教授**亲自撰写并全文免费公开的教材 *Modern Semiconductor Devices for Integrated Circuits*，正是弥合学术课本与现代代工厂 PDK 鸿沟的标杆课程。作为工业界标准 SPICE 器件模型 **BSIM** 的主持者以及三维 **FinFET** 的共同发明人，胡正明教授在书中的取舍极其干脆：**大幅压缩早已淘汰的古老双极型边角推演，把最核心的篇幅聚焦在现代 MOS 电容器、纳米短沟道 MOSFET 非理想物理、多栅极三维静电控制（FinFET / 环栅纳米片 GAA）以及高电子迁移率与光电器件上**。行文简明直白，每一个物理公式都直接指向电路设计师天天面对的电学曲线。

## 核心知识图谱与 IC 设计直接接口

1. **MOS 电容器静电学与高/低频 $C$-$V$ 诊断曲线**
   深入拆解金属-氧化物-半导体叠层在**积累区（Accumulation）**、**耗尽区（Depletion）**与**反型区（Inversion，$\phi_s \ge 2\phi_B$）**的能带弯曲与电荷分配；定量推导平带电压 $V_{\text{FB}}$、衬底偏置效应系数 $\gamma$ 以及为什么反型区少数载流子热产生跟不上兆赫兹交流小信号时，$C$-$V$ 曲线会维持在耗尽电容低谷而不回升到 $C_{\text{ox}}$（高频 vs. 准静态 $C$-$V$ 对比，以及多晶硅栅耗尽效应与量子反型层质心后退对有效氧化层厚度 EOT 的影响）。
2. **亚阈值摆幅热力学极限（Subthreshold Swing）与开关漏电折中**
   在栅压低于阈值电压（$V_{GS} < V_{\text{th}}$）的弱反型区，源端电子靠热激发翻越源-沟道势垒扩散输运，漏电流呈严格指数律 $I_{DS} \propto \exp\!\left(\frac{q V_{GS}}{n k_B T}\right)$。由此导出室温下亚阈值摆幅的**玻尔兹曼热力学下限**：

   $$
   S = \left(\frac{d \log_{10} I_{DS}}{d V_{GS}}\right)^{-1} = \ln(10)\frac{k_B T}{q}\left(1 + \frac{C_{\text{dep}}}{C_{\text{ox}}}\right) \ge 60\text{ mV/dec}
   $$

   这一公式一针见血地解释了为什么当代 CPU/SoC 供电电压 $V_{DD}$ 很难降到 $0.5\text{ V}$ 以下：要想关断态漏电流 $I_{\text{off}}$ 比导通电流低 $10^5$ 倍，阈值电压至少要留出 $5 \times 60\text{ mV} \approx 0.3\text{ V}$ 以上的安全余量；同时也解释了为什么模拟低功耗设计在弱反型区能获得最高跨导效率 $g_m / I_D = \frac{q}{n k_B T} \approx 28\text{–}32\text{ V}^{-1}$。
3. **深亚微米短沟道效应：速度饱和、$V_{\text{th}}$ 滚降与漏致势垒降低（DIBL）**
   - **速度饱和（Velocity Saturation）与垂直场迁移率退化**：当沟道横向电场超过临界场 $\mathcal{E}_{\text{sat}}$（电子在硅中约 $10^4\text{ V/cm}$）时，载流子漂移速度不再正比于电场，而是饱和在热散射极限 $v_{\text{sat}} \approx 10^7\text{ cm/s}$。此时饱和电流从长沟道平方律退化为**线性律 $I_{D,\text{sat}} = W C_{\text{ox}} v_{\text{sat}} (V_{GS} - V_{\text{th}} - V_{DS,\text{sat}})$**，跨导 $g_m$ 不再随过驱动电压增大！
   - **电荷共享（Charge Sharing）与 DIBL**：当沟道长度 $L$ 逼近源漏耗尽层宽度时，漏端高电位直接穿透进源端势垒底部，把势垒硬生生拉低（$\Delta V_{\text{th}} = -\eta V_{DS}$），导致短沟道管阈值电压滚降、关态漏电剧增、模拟本征增益 $g_m r_o$ 断崖下跌。
4. **自然特征长度 $\lambda$ 与 FinFET / 环栅纳米片（GAA）三维静电突围**
   通过求解沟道二维/三维泊松方程导出**自然静电特征长度 $\lambda$**（平面体硅 $\lambda \propto \sqrt{t_{\text{si}} t_{\text{ox}}}$，双栅 FinFET 减半，四面环栅 GAA Nanosheet 进一步收紧）：只有保证物理栅长 $L_g \ge (5 \sim 6)\lambda$，栅极才能压制漏极电场穿透。这是过去二十年摩尔定律从平面 CMOS 走向 FinFET 再迈向 2 nm GAA 纳米片的底层静电学总纲。

## 器件参数提取与电路设计常见深坑

!!! warning "避坑指南：手算平方律照搬进纳米工艺、忽略栅偏压依赖的寄生交叠电容"
    1. **禁止在 130 nm 及更先进节点硬套常数 $\mu_n C_{\text{ox}}$ 平方律手算偏置**：在真实 BSIM4 器件中，垂直栅电场引起的界面粗糙度散射使有效迁移率 $\mu_{\text{eff}}$ 随 $V_{GS}$ 显著衰减，同时输出电阻 $r_o = (\partial I_D / \partial V_{DS})^{-1}$ 随 $V_{DS}$ 呈现先升（沟道长度调制区）、再平（DIBL 主导区）、最后骤降（漏端强场碰撞电离热载流子区）的三段驼峰曲线。现代模拟设计必须以实测/提取的 $g_m/I_D$ 与 $g_m r_o$ 曲线为准（衔接 **Stanford EE 214B**）。
    2. **把 MOSFET 栅电容当成固定常数 $W L C_{\text{ox}}$**：在电路从截止切换至线性区和饱和区的瞬态过程中，栅-漏电容 $C_{gd}$ 从纯边缘交叠电容（饱和区米勒倍增敏感项！）跳变为含二分之一沟道电容（线性区），直接决定开关电源栅极驱动米勒平台（Miller Plateau）的持续时间。

!!! tip "学习配套建议：官方免费教材 + `ngspice` SKY130 随堂扫曲线"
    胡正明教授在伯克利官网无偿放出了全书 **8 章高清 PDF 原版教材与配套课堂 PPT 讲义**。每读完一章，花 15 分钟在本地 `ngspice` 中对 `SkyWater SKY130` 的 `nfet_01v8` 跑一次参数扫描，把书上的示意图变成你自己亲手测出来的真实晶圆厂器件曲线。

## `ngspice` + SKY130 实战实验：短沟道 vs. 长沟道 DIBL、亚阈值摆幅与 $g_m/I_D$ 提取网表

安装 `ngspice` 与开源 `SkyWater SKY130 PDK`（或直接启动 `IIC-OSIC-TOOLS` 容器）后，将下面这段完整网表保存为 `sky130_mos_extract.cir` 并执行 `ngspice sky130_mos_extract.cir`（若本地暂未下载 SKY130 库，网表下方的内置 BSIM4 等效测试模型亦可直接独立运行），一次性对比 $L = 0.15\,\mu\text{m}$ 最短沟道管与 $L = 1.0\,\mu\text{m}$ 长沟道管的 DIBL 阈值漂移、亚阈值摆幅 $S$ 以及从弱反型到强反型的 $g_m/I_D$ 演化：

```spice
* UCB EE 130 Lab: Short-Channel (L=150nm) vs Long-Channel (L=1um) BSIM4 Extraction in ngspice
* 若已安装 SKY130 PDK, 可取消下行注释并替换为真实 sky130_fd_pr__nfet_01v8 模型:
* .lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" tt

* 内置自包含 130nm 级 BSIM4.8 物理参数卡 (含真实速度饱和 vsat、DIBL eta0 与亚阈值耦合)
.model nmos_130 nmos level=54 version=4.8.2 tox=4.1e-9 vth0=0.42
+ u0=0.038 vsat=1.1e5 eta0=0.085 dsub=0.52 nfactor=1.35 pclm=1.2

Vgs G 0 DC 0.0
Vds D 0 DC 0.05

* 并行实例化两颗宽 W = 2 um 的 NMOS: M_short (L = 0.15 um) 与 M_long (L = 1.0 um)
Vd_s D Ds_s DC 0
Vd_l D Ds_l DC 0
M_short Ds_s G 0 0 nmos_130 W=2u L=0.15u
M_long  Ds_l G 0 0 nmos_130 W=2u L=1.00u

.control
  * 分别在线性低漏压 (Vds = 50 mV) 与饱和高漏压 (Vds = 1.8 V) 下扫描 Vgs 观察 DIBL 与 gm/Id
  dc Vgs 0.0 1.8 0.01 Vds 0.05 1.8 1.75
  let id_short = i(Vd_s)
  let gm_short = deriv(id_short)
  let gmid_short = gm_short / id_short
  let ss_mv_dec = 1000.0 / deriv(log10(abs(id_short) + 1e-18))

  echo "=== L=150nm 短沟道管在 Vgs=0.25V (亚阈值) 与 Vgs=1.2V (强反型) 关键指标 ==="
  meas dc ss_subth FIND ss_mv_dec AT=0.25
  meas dc gmid_weak FIND gmid_short AT=0.25
  meas dc gmid_strong FIND gmid_short AT=1.20
  quit
.endc
.end
```

## 章节精读节奏与 IC 设计师通关自检

胡正明教授的免费公开教材共 8 章，针对主攻集成电路设计的自学者，建议按以下高权重顺序精读并逐项打勾验收：

1. **第 1–4 章（固体能带、载流子输运与 PN 结 / 双极结型器件，约 2–3 周）**：作为对 **Purdue ECE 606** 的紧凑复盘，重点关注耗尽区势垒电容、扩散存储电容（决定开关二极管反向恢复死区时间）以及硅带隙基准核心双极晶体管的集电极电流与基区宽度调制（Early 效应）。
2. **第 5–6 章（MOS 电容器与长沟道 MOSFET 基础，约 2 周）**：必须能在白纸上不看书画出 p 型衬底 NMOS 电容从负栅压积累、平带、耗尽到正栅压弱反型与强反型的完整能带图及高低频 $C$-$V$ 曲线，准确说明衬底掺杂浓度抬高与氧化层减薄分别如何移动阈值电压。
3. **第 7–8 章（深亚微米 CMOS 非理想物理与 FinFET / 先进三维器件，约 3 周，全书核心）**：逐条与上面的 `ngspice` BSIM4 扫描曲线对照，透彻掌握亚阈值漏电温度敏感性（温度越高阈值电压越低、亚阈值斜率越缓，关态漏电成倍恶化！）、速度饱和导致的跨导封顶、热载流子注入（HCI）与负偏压温度不稳定性（NBTI）老化机理，以及多栅 FinFET / 纳米片抑制短沟道效应的几何设计准则。

## 公开资源与开源 PDK 工具链

- **胡正明（Chenming Hu）教授官方免费原版教材与全套课程幻灯片下载站（*Modern Semiconductor Devices for Integrated Circuits*，全 8 章高清 PDF）**：<https://www.eecs.berkeley.edu/~hu/Book-Chapters-and-Lecture-Slides-download.html>
- **UC Berkeley EE 130 课程大纲与历年教案索引页**：<https://www2.eecs.berkeley.edu/Courses/EE130/>
- **UC Berkeley BSIM Group 国际标准紧凑模型官方手册与源码站（BSIM4 / BSIM-CMG FinFET 模型物理文档）**：<https://bsim.berkeley.edu/>
- **开源 130 nm 晶圆厂工艺库 `SkyWater SKY130 PDK`**：<https://github.com/google/skywater-pdk>（推荐直接配合开箱即用的开源 IC 容器环境 **[IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS)** 与 **[ngspice](https://ngspice.sourceforge.io/)**）。
