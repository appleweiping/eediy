# 开源模拟 IC 全流程：`SkyWater SKY130` / `IHP SG13G2`、`xschem`、`Magic`/`KLayout` 版图 DRC/LVS 与 PEX 后仿

本科《模拟电子技术》课本里的习题总喜欢假设 $\mu_n C_{ox} = 200\,\mu\text{A/V}^2$、沟道长度调制系数 $\lambda = 0.1\,\text{V}^{-1}$ 的理想平方律公式（Square-Law）。但在 **180 nm 及以下的真实晶圆厂制造工艺**里，载流子速度饱和（Velocity Saturation）、纵向电场迁移率退化、漏致势垒降低（DIBL）以及中反型/亚阈值区工作，会让死套平方律算出来的跨导 $g_m$ 与输出阻抗 $r_o$ 偏离真实硅片两倍以上。

过去，个人自学者由于签不了晶圆厂严苛的保密协议（NDA），也用不起数十万美元一套的商业版图验证工具，只能在纸上画理想晶体管。如今，随着 **`SkyWater SKY130`**、**`GF180MCU`** 与 **`IHP SG13G2`** 等可真实制造的开源 PDK 发布，配合 **`xschem` + `ngspice` + `Magic` / `KLayout` + `netgen`**，你在自己的笔记本电脑上就能走完从 **$g_m/I_D$ 原理图设计、多工艺角与失配仿真、共质心物理版图绘制、DRC/LVS 签核直到寄生参数提取后仿（PEX）** 的完整模拟芯片工业闭环。

---

## 一、 三大主力开源可流片 PDK 工艺选型对比

在 [IIC-OSIC-TOOLS 容器](env-git-makefile.md) 或 `volare` 包管理器中，你可以直接调用以下三套包含完整器件模型、设计规则与提取参数的真实晶圆厂工艺库：

| 开源 PDK 名称 | 制程节点与金属层 | 核心有源与无源器件亮点 | 最适合支撑的课程与芯片项目 |
| --- | --- | --- | --- |
| **[SkyWater SKY130](https://skywater-pdk.readthedocs.io/)** | 130 nm CMOS（5 层铝/铜互连 + 局部互连层 `li1`） | `1.8 V` 核心管（`nfet_01v8` / `pfet_01v8`）、`5.0 V` 厚栅氧高压管、低阈值/原生管、多晶硅高阻电阻、MiM 金属电容；完整 45-corner BSIM4 模型 | [Stanford EE 214B](../courses/analog-ic/stanford-ee214b.md)、[UCB EE 140](../courses/analog-ic/ucb-ee140-240.md)、[Stanford EE 315 SAR ADC](../courses/mixed-signal-ic/stanford-ee315-adc.md) 及 TinyTapeout 模拟混合信号流片 |
| **[IHP SG13G2](https://github.com/IHP-GmbH/IHP-Open-PDK)** | 130 nm **SiGe BiCMOS**（5 层薄金属 + 2 层超厚顶层射频金属 `TopMetal1/2`） | `1.2 V` 核心 CMOS、`3.3 V` I/O 管，**外加 $f_T \approx 300\,\text{GHz}$ / $f_{\max} \approx 350\,\text{GHz}$ 的高速锗硅异质结双极晶体管（SiGe HBT）**（PSP + HICUM/L2 模型）及高品质因数片上螺旋电感 | [UCLA Razavi RFIC](../courses/em-rf-antennas/ucla-razavi-rfic.md) 低噪声放大器（LNA）、压控振荡器（VCO）、毫米波前端与高速 SerDes 电路 |
| **[GF180MCU](https://gf180mcu-pdk.readthedocs.io/)** | 180 nm CMOS（最高 6 层金属） | 原生 `3.3 V` / `5.0 V` / `6.0 V` 宽摆幅晶体管，大过驱动裕量对初学者极其友好 | [TAMU 电源管理芯片 (LDO/DC-DC)](../courses/mixed-signal-ic/tamu-pmic-ldo-dcdc.md)、带隙基准（Bandgap）与传感器模拟前端 |

如果你不使用 Docker 容器，也可以在 Ubuntu / WSL2 下用三条命令快速装齐本地工具与 `SKY130` PDK：

```bash
sudo apt update && sudo apt install -y xschem ngspice magic klayout netgen-lvs
pip install volare
export PDK_ROOT="$HOME/.volare"
volare enable --pdk sky130 0fe599b2afb6708d281543108caf8310912f54af
```

---

## 二、 前端设计：`xschem` 原理图输入与 $g_m/I_D$ 查表法建模

### 1. 用 `ngspice` 提取真实 130 nm 晶体管 $g_m/I_D$ 曲线族

现代模拟 IC 设计（Boris Murmann 体系）不再死背平方律，而是以**跨导效率 $g_m/I_D$（单位 $\text{S/A}$ 或 $\text{V}^{-1}$）**作为核心设计旋钮：高 $g_m/I_D \in [16, 22]\,\text{V}^{-1}$（中/弱反型区）换取极低功耗与小过驱动电压，代价是特征频率 $f_T = \frac{g_m}{2\pi C_{gg}}$ 较低；低 $g_m/I_D \in [6, 10]\,\text{V}^{-1}$（强反型区）换取高速度或高电流镜匹配精度。

将以下网表保存为 `sky130_gmid_lut.sp` 并执行 `ngspice -b sky130_gmid_lut.sp`，即可一键扫出 `SKY130` 1.8 V NMOS 的 $g_m/I_D$、本征增益 $g_m r_o$ 与电流密度 $I_D/W$ 数据表（有关 SPICE 收敛细节与脚本语法请参阅 [SPICE 电路仿真进阶](spice-simulation.md)）：

```spice
* SKY130 1.8V NMOS gm/Id, Intrinsic Gain (gm/gds), and fT Characterization
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" tt

Vgs G 0 DC 0.65
Vds D 0 DC 0.90
Vsb S 0 DC 0.00

* SKY130 scale factor inside sky130.lib.spice sets W and L units directly in microns (um)
Xmn D G S S sky130_fd_pr__nfet_01v8 W=10 L=0.5 nf=2

.control
save all @m.xmn.msky130_fd_pr__nfet_01v8[id]
+        @m.xmn.msky130_fd_pr__nfet_01v8[gm]
+        @m.xmn.msky130_fd_pr__nfet_01v8[gds]
+        @m.xmn.msky130_fd_pr__nfet_01v8[cgg]
dc Vgs 0.20 1.50 0.01

let id   = @m.xmn.msky130_fd_pr__nfet_01v8[id]
let gm   = @m.xmn.msky130_fd_pr__nfet_01v8[gm]
let gds  = @m.xmn.msky130_fd_pr__nfet_01v8[gds]
let cgg  = abs(@m.xmn.msky130_fd_pr__nfet_01v8[cgg])
let gmid = gm / id
let gain = gm / gds
let ft   = gm / (2 * pi * cgg)
let jdw  = id / 10.0

wrdata sky130_nmos_L0p5.txt gmid gain ft jdw
quit
.endc
.end
```

### 2. `xschem` 层次化模块与测试台（Testbench）分离规范

在 `xschem` 中启动项目时（务必在含 PDK `xschemrc` 的目录下执行 `xschem`），严格遵守**“被测芯片子电路（DUT Symbol）与外围激励测试台（Testbench）彻底分离”**的铁律：

- **DUT 原理图（如 `ota_5t.sch`）**：内部**严禁出现任何理想电压源 `vsource` 或理想电流源 `isource`**，只允许包含真实 PDK 器件与对外暴露的端口引脚（`IOPIN`: `VDD`, `VSS`, `VINP`, `VINN`, `IBIAS`, `VOUT`）！因为后续跑 LVS 版图比对时，版图里是不可能长出一个理想 SPICE 电压源的。
- **仿真测试台（如 `tb_ota_5t.sch`）**：实例化 `ota_5t.sym` 符号，在外部挂接 `1.8 V` 电源、偏置电流源、反馈网络、`5 pF` 负载电容以及代码块元件（`code.sym`，写入 `.lib ... tt` 与 `.control` 仿真脚本）。点击右上角 `Netlist -> Simulate` 即可驱动 `ngspice`。

---

## 三、 物理版图、DRC/LVS 签核与寄生参数后仿（PEX）

模拟电路与数字电路最大的分水岭在于：**数字版图只要连线不错且满足时序就能工作；模拟版图即便连通性完全正确，只要对称性被破坏或寄生电容偏大，芯片回来就可能失调高达几十毫伏甚至直接自激振荡。**

### 1. 模拟版图的四大物理匹配铁律（`Magic` / `KLayout`）

1. **单位管并联指状拆分（Multi-Finger Folding）**：不要画一根 $W=40\,\mu\text{m}$ 的细长晶体管（多晶硅栅极串联电阻会恶化高频热噪声与速度），应拆成例如 `nf=8` 根 $W_f=5\,\mu\text{m}$ 的并联指（Fingers），折叠共享源漏扩散区以大幅缩减漏极结电容 $C_{db}$。
2. **共质心交叉对称（Common-Centroid `ABBA`）与同方向电流**：差分输入对管 $M_1, M_2$ 必须拆为偶数指并按 `A-B-B-A` 或二维交叉阵列排布，抵消晶圆表面氧化层厚度与掺杂浓度的线性梯度，且所有管子电流方向严格保持一致。
3. **两端陪衬假管（Dummy Transistors）**：刻蚀多晶硅时，阵列最外侧两根栅极受到的光刻邻近效应（Etch Loading / LOD / WPE）与中间管不同。在阵列左右两端各放一根栅源漏短接到 `VSS`（NMOS）或 `VDD`（PMOS）的 Dummy 管，保护核心匹配管处于完全均匀的微观物理环境中。
4. **双层保护环（Guard Rings）防闩锁与衬底串扰**：在 NMOS 区外围打一圈密集的 `P+ tap` 接 `VSS`，在 PMOS 的 N 阱（N-Well）外围打一圈密集的 `N+ tap` 接 `VDD`，阻断开关数字噪声通过高阻硅衬底耦合进敏感模拟节点并彻底杜绝 CMOS 寄生可控硅闩锁效应（Latch-Up）。

### 2. 命令行一键完成 `netgen` LVS 网表比对与 `Magic` RC 寄生提取

画完 `ota_5t.mag` 并确认 `Magic` 实时 **DRC（Design Rule Check）违例数为 `0`** 后，使用以下批处理命令完成 **LVS（Layout Versus Schematic）** 以及带寄生电容电阻的 **PEX（Post-Layout Extraction）**：

```bash
# 第一步：在 Magic 无界面批处理模式下分别导出用于 LVS 的干净网表和带寄生 RC 的 PEX 后仿网表
magic -dnull -noconsole -rcfile "$PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc" << 'EOF'
load ota_5t.mag
select top cell
extract all

# 1. 导出不含寄生的纯拓扑网表供 netgen LVS 比对
ext2spice lvs
ext2spice -o ota_5t_lvs.spice

# 2. 开启亚飞法级寄生电容 (cthresh 0.01fF) 与互连寄生电阻提取，生成 PEX 后仿网表
ext2spice lvs
ext2spice cthresh 0.01
ext2spice rthresh 10
ext2spice subcircuit top on
ext2spice -o ota_5t_pex.spice
quit -noprompt
EOF

# 第二步：调用 netgen 比对版图提取网表与 xschem 导出的原理图网表（必须看到 "Circuits match uniquely"！）
netgen -batch lvs \
    "ota_5t_lvs.spice ota_5t" \
    "ota_5t_xschem.spice ota_5t" \
    "$PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl" \
    lvs_report.log
```

!!! danger "签核最后一关：PEX 后仿相位裕度与多工艺角复核"
    拿到 `Circuits match uniquely` 绝不代表模拟版图完工！请把测试台 `tb_ota_5t.spice` 中引用的原理想子电路 `ota_5t_xschem.spice` 替换为刚刚提取出来的 **`ota_5t_pex.spice`**，重新在 `{tt, ff, ss, sf, fs}` $\times$ `{-40°C, 27°C, 125°C}` 以及 `tt_mm`（100 次佩尔格罗姆失配蒙特卡洛）下跑一遍交流与瞬态阶跃响应：
    - 重点检查高阻次主极点（如折叠点、镜像节点）加上版图走线对地及跨接寄生电容后，**相位裕度（Phase Margin）是否从前仿的 $68^\circ$ 跌破了 $50^\circ$**，若是，必须回退调整补偿电容或缩短敏感节点高阻金属走线！

---

## 四、 初学者画第一块 130 nm 模拟芯片版图的常见排障问答

从纯原理图仿真跨越到真实物理版图（`Magic` / `KLayout`）时，几乎每位同学都会在 DRC 和 LVS 环节遇到以下四类高频报错，掌握其物理成因能省下大量摸索时间：

1. **LVS 报错 `Pin mismatch` 或 `Property mismatch (W/L)`**：
   在 `Magic` 中画多指折叠晶体管（例如 4 指并联，单指宽 $5\,\mu\text{m}$）时，版图提取器有时会把它提取为 4 颗独立并联的 `W=5` 晶体管，而如果你在 `xschem` 原理图里写的是 `W=20 nf=1`（单指宽 $20\,\mu\text{m}$），`netgen` 哪怕合并并联器件后发现栅极指状拓扑或源漏周长面积（`AD/AS/PD/PS`）不一致，也会报参数警告。**规范做法**：原理图器件参数必须与版图物理折叠严格一一对应（统一写成总宽 `W=20`、指数量 `nf=4`，或单位宽 `W=5`、并联倍数 `mult=4`）。
2. **衬底与阱电位未提取连通（`Substrate / Well node disconnected`）**：
   在原理图里你把所有 NMOS 的第四端（衬底端 `B`）连到了 `VSS`，把 PMOS 的第四端连到了 `VDD`；但在版图里如果忘了在有源区旁边放置足够近的 `P-substrate tap`（P+ 接触孔）和 `N-well tap`（N+ 阱接触孔）并用金属层真正连回 `VSS` / `VDD` 引脚，提取出来的网表第四端就会悬空变成孤立节点，导致 LVS 直接失败。
3. **金属最小面积与天线规则违例（`Min Area / Metal Density / Antenna`）**：
   真实晶圆厂光刻与化学机械抛光（CMP）要求每一层金属小碎片的面积不能低于最小阈值（否则刻蚀容易剥落），且长距离顶层金属直连薄栅氧多晶硅栅极会触发等离子体电荷击穿警告。连接栅极的长走线应在靠近晶体管栅极处通过过孔先跳到最高层小段金属再下穿回栅极（金属跳层泄放），或并联一颗反向偏置衬底二极管。
4. **仿真速度优化：合理设置 PEX 寄生电容过滤阈值 `cthresh`**：
   对小规模运算放大器或比较器，设 `cthresh 0.01`（提取 $\ge 0.01\,\text{fF}$ 的全部耦合电容）能让后仿极度精确；但当你把整个 10 位 SAR ADC 电容阵列连同数字控制逻辑一起提取时，成千上万个微小的跨网寄生电容会让 `ngspice` 矩阵膨胀十倍。此时可先将阈值放宽到 `cthresh 0.1` 或切换至多线程 [Xyce 求解器](spice-simulation.md) 加速全局混合信号闭环验证。

---

## 核心参考资料与官方文档

- **SkyWater SKY130 PDK 官方文档**：[skywater-pdk.readthedocs.io](https://skywater-pdk.readthedocs.io/)
- **IHP SG13G2 130nm BiCMOS 开源 PDK 仓库**：[github.com/IHP-GmbH/IHP-Open-PDK](https://github.com/IHP-GmbH/IHP-Open-PDK)
- **xschem 原理图设计手册**：[xschem.sourceforge.io](https://xschem.sourceforge.io/)
- **Magic VLSI 版图与寄生提取教程**：[opencircuitdesign.com/magic](http://opencircuitdesign.com/magic/)
- **netgen LVS 工具官方手册**：[opencircuitdesign.com/netgen](http://opencircuitdesign.com/netgen/)
- **Boris Murmann 开源 $g_m/I_D$ 启动仓库**：[github.com/bmurmann/Book-on-gm-ID-design](https://github.com/bmurmann/Book-on-gm-ID-design)
