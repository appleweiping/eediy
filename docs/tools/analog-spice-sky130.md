# SPICE 与 SKY130 开源模拟 IC 设计栈

学电路和模拟集成电路，**第一周就要把 SPICE 仿真器变成你的“第二块黑板”**。任何手算出来的静态工作点、小信号增益、主极点频率和相位裕度，只有拉进仿真器里跟非线性器件模型对上号，才算真正学懂。

模拟仿真分为**两个阶段**：入门电路与板级电源阶段用 **`LTspice`**（最快、零配置）；进入微电子与 CMOS 模拟芯片阶段，立刻切换到 **`xschem` + `ngspice 42` + `SkyWater SKY130` 开源 PDK**。

---

## 阶段一：五分钟上手 `LTspice`（电路、分立模电与开关电源）

在学习 [MIT 6.002](../courses/circuits/mit-6002.md)、[MIT 6.101](../courses/circuits/mit-6101.md) 和 [CU Boulder 电力电子](../courses/em-rf-power/cuboulder-power-electronics.md) 时，Analog Devices 免费提供的 **[LTspice](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html)** 是最高效的草稿本：

- **必会四大仿真指令**：
    - `.op`：直流静态工作点（检查所有晶体管是否处于预期的饱和区 $V_{DS} > V_{GS} - V_{TH}$，而非不小心掉进线性区！）。
    - `.ac dec 100 1 10G`：小信号交流频响扫描（直接画出幅频与相频 Bode 图，读出直流增益 $A_0$、单位增益带宽积 GBW 与相位裕度 PM）。
    - `.tran 0 5m 0 100n`：大信号非线性瞬态仿真（观察压摆率 Slew Rate、输出摆幅削顶失真、开关电源电感电流纹波）。
    - `.noise V(out) Vin dec 100 1 100M`：输入/输出等效热噪声与 $1/f$ 闪烁噪声谱密度积分。
- **稳定性环路断开技巧**：测负反馈运放环路增益 $T(s)$ 时，不要直接把反馈环硬切断（会破坏直流偏置点！），应在反馈路径串入一个**超大电感（如 `1 TH`，直流通、交流断）**并在测试点挂一个**超大电容（如 `1 TF`，直流断、交流通）**注入小信号 AC 源，或者使用 Middlebrook 双注入法。

---

## 阶段二：`xschem` + `ngspice` + `SkyWater SKY130` 真实芯片级模拟流程

课本习题里总假设 $\mu_n C_{ox} = 200\,\mu\text{A/V}^2$、沟道长度调制系数 $\lambda = 0.1\,\text{V}^{-1}$ 的理想平方律（Square-Law）。但在 **180 nm 以下的真实晶圆厂工艺**里，速度饱和（Velocity Saturation）、短沟道效应（DIBL）、亚阈值弱反型导电让手算平方律误差高达 $200\%$。

**SkyWater SKY130** 是全球首个完整开源且可真实流片的 130 nm CMOS 制造工艺库（含 1.8 V 核心管 `sky130_fd_pr__nfet_01v8` / `pfet_01v8`、5 V 高压管、MiM 电容、多晶硅高阻电阻与完整的 TT/FF/SS/SF/FS 45-corner BSIM4 模型）。

### 1. 一键搭建开源模拟 IC 环境

在 Ubuntu / WSL2 下，除了可以用 `open_pdks` 编译安装外，最省心的方式是拉取预配置好的 [IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS) 或用包管理器安装核心三件套：

```bash
# Ubuntu 24.04 / WSL2 快速安装仿真器与版图查看器
sudo apt update && sudo apt install -y ngspice xschem klayout magic
# 使用 volare 一键拉取编译好的 SkyWater SKY130 开源 PDK
pip install volare
volare enable --pdk sky130 0fe599b2afb6708d281543108caf8310912f54af
```

### 2. 最小可运行的 SKY130 BSIM4 `ngspice` 网表（提取 $g_m/I_D$ 曲线）

把下面这段纯文本保存为 `sky130_gmid.sp`，即可直接用命令行 `ngspice -b sky130_gmid.sp` 跑出真实 130 nm NMOS 从亚阈值区到强反型区的跨导效率 $g_m/I_D$ 与本征增益 $g_m r_o$：

```spice
* SKY130 1.8V NMOS gm/Id Characterization Sweep
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" tt

Vgs G 0 DC 0.6
Vds D 0 DC 0.9
Vsb S 0 DC 0

* W = 10um, L = 0.5um (SKY130 dimensions in microns when scale is set in lib)
Xmn D G S S sky130_fd_pr__nfet_01v8 W=10 L=0.5

.control
save all @m.xmn.msky130_fd_pr__nfet_01v8[id] @m.xmn.msky130_fd_pr__nfet_01v8[gm] @m.xmn.msky130_fd_pr__nfet_01v8[gds]
dc Vgs 0.2 1.4 0.02
let id  = @m.xmn.msky130_fd_pr__nfet_01v8[id]
let gm  = @m.xmn.msky130_fd_pr__nfet_01v8[gm]
let gds = @m.xmn.msky130_fd_pr__nfet_01v8[gds]
let gmid = gm / id
let a0   = gm / gds
wrdata gmid_sky130_L0p5.txt gmid a0 id
quit
.endc
.end
```

### 3. 自学模拟 IC 的黄金验证清单（PVT + Mismatch）

当你学到 [Stanford EE 214B](../courses/analog-ic/stanford-ee214b.md) 与 [UCB EE 140](../courses/analog-ic/ucb-ee140-240.md) 设计折叠共源共栅 OTA 或带隙基准（Bandgap）时，不要只跑一个 `TT 27°C 1.8V` 标称点就以为设计完成了。请用 Python 脚本自动替换 `.lib ... <corner>` 与 `.temp <T>`，跑完工业级签核三步曲：

1. **多工艺角（Multi-Corner PVT）**：覆盖 `{tt, ff, ss, sf, fs}` $\times$ `{-40°C, 27°C, 125°C}` $\times$ `{1.62V, 1.80V, 1.98V}`，确保在最慢高温低压角（`SS, 125°C, 1.62V`）GBW 仍达标、所有尾电流源与负载管仍留有 $\ge 80\text{–}100\,\text{mV}$ 的过驱动饱和裕量。
2. **佩尔格罗姆失配（Pelgrom Mismatch Monte Carlo）**：将 `.lib` 切换为 `tt_mm`，跑 100 次蒙特卡洛仿真，检查差分输入对的输入失调电压 $\sigma(V_{\text{OS}})$ 是否与面积 $\frac{A_{VT}}{\sqrt{WL}}$ 定律吻合。
3. **版图与寄生参数后仿（Layout & Post-Layout PEX）**：在 `Magic` 或 `KLayout` 中画出共质心匹配（Common-Centroid `ABBA`）版图，跑 DRC 设计规则检查与 `netgen` LVS 网表一致性比对，提取寄生电容网表后再跑一次相位裕度验证。

---

## 核心参考链接

- **LTspice 官方下载**：[analog.com — LTspice Simulator](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html)
- **SkyWater SKY130 PDK 官方文档**：[skywater-pdk.readthedocs.io](https://skywater-pdk.readthedocs.io/)
- **xschem 原理图编辑器手册**：[xschem.sourceforge.io](https://xschem.sourceforge.io/)
- **ngspice 用户手册**：[ngspice.sourceforge.io](https://ngspice.sourceforge.io/docs.html)
- **Boris Murmann 开源 $g_m/I_D$ 启动包**：[github.com/bmurmann/Book-on-gm-ID-design](https://github.com/bmurmann/Book-on-gm-ID-design)
