# `KiCad` 四层板阻抗与回流路径设计、DRC 规范及嘉立创 Gerber/BOM/SMT 打样贴片全流程

许多初学者画第一块 PCB 时总以为“只要飞线（Ratsnest）全部连完、DRC 没报短路，板子就能正常工作”。等到样板焊完一上电，却发现 STM32 的 ADC 读数跳动几十个 LSB、USB 高速枚举频繁掉线、或者 Buck 降压芯片一接重负载就莫名其妙烧毁。

在真实高频与大动态电流物理世界里，**PCB 铜箔不是理想导线，而是具有寄生电感（约 `1 nH/mm`）、特征阻抗与电磁场耦合的传输线结构**。依托由 CERN 与 Linux 基金会深度支持的开源工业标准 **[KiCad 8 / 9](https://www.kicad.org/)** 以及国内成熟的快板 SMT 生态（如嘉立创 JLCPCB、华秋、PCBWay），本指南将带你走通从 **四层板层叠阻抗规划、高频镜像回流路径控制、制造约束（DFM）预设，到命令行一键导出 Gerber/BOM/CPL 贴片投产文件** 的完整工程闭环（配套课程详见 [Phil's Lab KiCad 实战](../courses/pcb-highspeed-hw/philslab-kicad-stm32.md) 与 [Bogatin 信号完整性](../courses/pcb-highspeed-hw/bogatin-feranec-sipi.md)）。

---

## 一、 为什么直接从四层板起步？层叠结构与高频回流路径物理

过去学生爱画两层板是为了省钱；如今在嘉立创等快板厂，`10 cm × 10 cm` 以内的**四层样板打样与两层板几乎同价（甚至经常免费或仅几元人民币）**，却能从电磁场物理根源上帮你消灭 80% 的信号完整性（SI）与电磁兼容（EMC）灾难。

### 1. 黄金四层板层叠方案与特征阻抗计算

对于绝大多数包含 MCU/FPGA、高速接口（USB / SPI / Ethernet / RF）与开关电源的混合信号板，首选以下两种标准四层层叠：

- **方案 A（推荐首选）：`L1: Signal + Components` / `L2: Solid GND` / `L3: Solid GND (局部拉电源干线)` / `L4: Signal`**
- **方案 B（传统高密度电源板）：`L1: Signal` / `L2: Solid GND` / `L3: Power Plane` / `L4: Signal`**

为什么表层与底层紧邻的内电层必须是**绝对完整、不割裂的地平面（Solid GND Plane）**？
- **低频电流走电阻最小路径，高频电流走回路电感最小路径！**当一个 `3.3 V` GPIO 以 `1 ns` 的上升时间翻转时（即使时钟只有 `1 MHz`，其有效膝点频率 $f_{\text{knee}} \approx \frac{0.5}{t_r} = 500\,\text{MHz}$！），信号电流的返回电流（Return Current）并不是漫无目的地散开，而是**紧紧吸附在表层走线正下方的 L2 地平面上镜像回流**，以使正反电流围成的磁场环路面积最小。
- **跨分割大忌**：如果你在 L2 地平面上鲁莽地拉了一道长长的槽或电源走线，切断了表层高速线正下方的地铜皮，镜像回流电流被迫绕出一个巨大的圆弧，环路电感暴增十倍——结果就是严重的过冲振铃、邻线串扰，同时这块电路板直接变成一根高效向外发射电磁干扰的缝隙天线！

### 2. 用 `KiCad` 内置计算器匹配板厂层叠阻抗（$50\,\Omega$ 单端与 $90\,\Omega$ 差分）

投画射频微带线（$50\,\Omega$）或 USB 2.0 高速差分对（$90\,\Omega$ 差分阻抗）前，**必须先去板厂官网选定具体半固化片（Prepreg）层叠编号**（例如嘉立创常用的 `JLC04161H-3313`：L1 到 L2 介质厚度仅 `0.10 mm`，介电常数 $\varepsilon_r \approx 4.05$；若误选 `7628` 厚介质层，`50 Ohm` 线宽会粗到 `0.35 mm` 根本接不进 QFN 引脚！）：

1. 打开 **`KiCad -> PCB Calculator -> TransLine`**（或直接在板厂网页免费阻抗神器核对）。
2. 在 `JLC04161H-3313` 层叠下，表层 $50\,\Omega$ 共面微带线宽约为 `0.16~0.18 mm`；USB $90\,\Omega$ 差分对典型参数约为线宽 `0.15 mm` / 线距 `0.15 mm`。将其填入 `Board Setup -> Design Rules -> Net Classes` 中，布线时按快捷键 `U` 或启用差分对交互布线即可自动锁定线宽线距。

---

## 二、 布局布线四大工程铁律：去耦、热回路与换层回流过孔

1. **去耦电容（Decoupling MLCC）“先电容、后芯片”与最短过孔对**：
   每颗 IC 的每个电源脚旁必须紧贴一颗 `100 nF` 0402/0603 X7R 陶瓷电容。电源走线应先流经电容焊盘再进芯片引脚，且电容的 `GND` 焊盘必须在**焊盘侧面就近直接打过孔下 L2 地平面**（切忌拉一根 8 mm 细线去共用远处的地过孔——8 nH 引线电感会让去耦电容在 `50 MHz` 以上彻底沦为电感而失效！）。
2. **开关电源（Buck / Boost）高频 $di/dt$ 热回路面积压到极致**：
   在设计 [CU Boulder 电力电子](../courses/power-energy/cuboulder-ecen5797.md) 实验板时，注意电感电流其实是连续平缓的，真正包含极陡跳变边沿（高 $di/dt$）的**热回路（Hot Loop）**是：**输入高频陶瓷电容 $C_{\text{IN}}$ $\to$ 上管 MOSFET $\to$ 同步下管/续流二极管 $\to$ 回到 $C_{\text{IN}}$ 地端**。这几个器件必须在同层紧挨摆放并用短粗铜皮铺连！
3. **信号换层必须伴随“伴随地过孔（Stitching Return Via）”**：
   当一根高速信号线通过过孔从 `L1` 换层到 `L4` 时，它的镜像回流电流也必须从 `L2` 平面转移到 `L3` 地平面。务必在信号过孔旁 `1~2 mm` 内并排打一颗连接 `L2` 与 `L3` 的地过孔，为回流电流搭桥！
4. **不要迷信“模拟地 `AGND` 与数字地 `DGND` 割裂单点连接”**：
   如 [Ott EMC 接地教程](../courses/pcb-highspeed-hw/emc-grounding-esd.md) 反复强调：95% 的中低频混合信号板一旦把地平面切开成两半，只要有一根 SPI/I2C 控制线跨越了割缝就会引发灾难。更稳妥的现代工业做法是：**全板共用一整张完整不割裂的 `GND` 平面，但在物理空间分区上严格实行“模拟器件与走线居左、数字与开关电源居右”**——既然高频数字回流只走数字线正下方，它根本不会窜入另一侧的精密模拟放大区！

---

## 三、 布线前导入板厂制程约束（DFM）与 `kicad-cli` 自动化制造导出

画第一根线之前，打开 `File -> Board Setup -> Constraints`，按板厂**无额外加价的常规安全制程**填入硬底线（给极限工艺留一点安全余量良率更高）：

- 最小线宽 / 最小线距（Min Track Width / Clearance）：`0.127 mm`（`5 mil`，普通信号推荐走 `0.15~0.25 mm`，电源干线 `>= 0.5 mm`）
- 最小过孔尺寸 / 钻孔直径（Min Via Size / Drill）：**外径 `0.60 mm` / 内孔 `0.30 mm`**（四层板常规免费过孔底线，BGA 高密板可按板厂规则下探至 `0.45 mm / 0.20 mm`）
- 铺铜到板框内缩距离（Copper to Edge Clearance）：`>= 0.30 mm`

### 用 `kicad-cli` 一键跑 DRC 并导出标准 Gerber + 钻孔 + 坐标文件

除了安装开源社区广受欢迎的 **`Fabrication Toolkit`（一键嘉立创导出插件）** 外，`KiCad 8/9` 原生自带了强大的无头命令行工具 **`kicad-cli`**，非常适合写进 [Makefile 或 GitHub Actions](env-git-makefile.md) 实现每次提交自动跑 DRC 门禁并打包生产文件：

```bash
# 1. 运行严格 DRC 检查：若存在任何未连接飞线 (--check-all-track-errors) 或规则违例则直接返回非零错误码阻断投板！
kicad-cli pcb drc --severity-error --exit-code-violations \
    --output build/drc_report.rpt hardware/stm32_daq.kicad_pcb

# 2. 导出四层铜皮、阻焊、丝印与板框外形 Gerber 文件（使用 Protel 扩展名并关闭老旧孔径宏提高板厂 CAM 兼容性）
mkdir -p build/gerbers
kicad-cli pcb export gerbers \
    --layers "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts" \
    --no-x2 --subtract-soldermask \
    --output build/gerbers/ hardware/stm32_daq.kicad_pcb

# 3. 导出金属化孔 (PTH) 与非金属化定位孔 (NPTH) Excellon 钻孔文件
kicad-cli pcb export drill --format excellon --excellon-units mm \
    --generate-map --map-format gerberx2 \
    --output build/gerbers/ hardware/stm32_daq.kicad_pcb

# 4. 导出 SMT 贴片机贴装坐标文件 (CPL / POS)
kicad-cli pcb export pos --format csv --units mm --side both \
    --output build/cpl_positions.csv hardware/stm32_daq.kicad_pcb
```

---

## 四、 嘉立创 / PCBWay SMT 贴片打样避坑清单

现在哪怕只打 2 块或 5 块样板，把阻容和细间距 QFN/LQFP 交给板厂顺手做单面经济型 SMT 贴片也仅需几十元手工费，比自己拿烙铁焊 80 颗 `0402` 电阻省心十倍。下单付款前务必完成以下四步终审：

!!! warning "SMT 贴片下单前生死四查"
    1. **优先选用板厂“基础库（Basic Parts）”阻容**：在立创商城（LCSC）选型时（详见 [Datasheet 与 BOM 选型指南](datasheet-bom.md)），常用 `0402/0603` 电阻电容、LDO、晶振尽量挑选标有 **`基础库`** 的 `Cxxxxxx` 编号——基础库免收换料上机费，而每多选一种冷门“扩展库（Extended Part）”都会额外产生一笔换料费！
    2. **在板厂网页 3D DFM 预览界面逐颗核对芯片 1 脚极性圆点（Pin-1 Orientation）！**不同封装库定义的 0 度初始旋转角与贴片机编带出料方向常常相差 `90°` 或 `180°`。**绝不能上传完 CPL 坐标文件闭眼直接付款**，必须在板厂在线贴片预览图里放大检查每一颗运放、MCU、二极管阴极杠与极性钽电容的 1 脚红点是否与丝印圆点严丝合缝，发现偏转直接在网页点“旋转 90°/180°”修正！
    3. **留出光学定位点（Fiducials）与调板测试环**：若有 `0.5 mm` 间距 QFN/FPC 座，在板对角线放 3 颗 `1 mm` 裸铜阻焊开窗 `Fiducial` 光学基准点；把所有电源轨、`GND`、`SWD` 烧录口（`SWDIO`, `SWCLK`, `NRST`, `3V3`, `GND`）引出清晰标号焊盘，方便后续按 [桌面实验室排障指南](bench-debugging.md) 联调。
    4. **打开 `Gerber Viewer` 独立复查最终压缩包**：把准备上传给板厂的 `gerbers.zip` 用 `KiCad Gerber Viewer` 重新打开看一遍——确认过孔塞油/开窗正确、内电层散热花焊盘连线正常、`Edge.Cuts` 外框完全闭合无重线，同时用 1:1 比例在普通 A4 纸上打印出顶层焊盘图，把买回来的异形接插件、OLED 排线座和电感实物直接摆在纸上比对孔距与机械干涉，这一步零成本动作能挽救无数次接插件画反或外壳装不进去的低级返工。

---

## 核心参考资料与官方文档

- **KiCad 8/9 官方文档与 `kicad-cli` 命令手册**：[docs.kicad.org](https://docs.kicad.org/)
- **KiCad Fabrication Toolkit（一键导出嘉立创 Gerber/BOM/CPL 坐标并自动修正旋转角插件）**：[github.com/bennymeg/JLC-Plugin-for-KiCad](https://github.com/bennymeg/JLC-Plugin-for-KiCad)
- **嘉立创（JLCPCB）多层板制程能力与标准阻抗层叠参数表**：[jlcpcb.com/capabilities/pcb-capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)
- **Rick Hartley —《How to Achieve Proper Grounding》（经典高频回流路径与四层板分层工程讲座）**：配合 [Ott EMC 与高速硬件课](../courses/pcb-highspeed-hw/emc-grounding-esd.md) 研读
