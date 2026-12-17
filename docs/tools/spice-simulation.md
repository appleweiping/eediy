# SPICE 电路仿真器进阶：`ngspice` / `LTspice` / `Xyce` 收敛性排障与批量脚本

在学习 [MIT 6.002](../courses/circuits/mit-6002.md)、[MIT 6.101](../courses/circuits/mit-6101.md) 或 [UCLA Razavi 微电子学](../courses/analog-ic/ucla-razavi-electronics.md) 时，很多同学只把 SPICE 当作“画完原理图点一下运行看波形的黑盒”。一旦遇到稍微复杂一点的高增益折叠共源共栅运放、带死区时间的开关电源桥臂或环形振荡器，屏幕上立刻弹出冷冰冰的 **`Timestep too small`** 或 **`Singular matrix / No convergence in DC operating point`**，新手往往束手无策。

真正精通 SPICE，意味着你不仅知道每个仿真指令背后的数值求解器在算什么（牛顿-拉夫逊非线性迭代 + 梯形/Gear 隐式数值积分），还能**系统性排障不收敛问题，并用脚本一次性跑完几十组工艺角（PVT）与蒙特卡洛统计分析**。

---

## 一、 三大免费/开源 SPICE 引擎精准定位与选型

不要陷入“哪个仿真器最好”的争论，工程上按场景混用最高效：

| 仿真引擎 | 核心优势与适用场景 | 局限性 |
| --- | --- | --- |
| **[LTspice](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html)**（ADI 免费闭源） | 板级分立模电、运算放大器应用、**开关电源（Buck/Boost/LLC）瞬态仿真速度极快**；自带 ADI/LT 海量电源管理与精密运放宏模型；图形化探针点选极其顺滑 | 闭源，Linux 需通过 Wine 运行；不原生适配开源晶圆厂复杂 Verilog-A / 多目录 PDK 生态 |
| **[ngspice](https://ngspice.sourceforge.io/)**（开源主力，v42+） | **开源模拟/混合信号芯片标准仿真器**；原生完美支持 `SkyWater SKY130` / `IHP SG13G2` BSIM4 与 PSP 模型（通过 OSDI/OpenVAF 编译 Verilog-A）；内置强大的 `.control` 脚本语言与共享库 Python 接口 | 大规模提取寄生网表（数万节点以上后仿）单机多线程扩展性有限 |
| **[Xyce](https://xyce.sandia.gov/)**（美国桑迪亚国家实验室开源） | 专为超大规模电路设计的 **MPI 并行 SPICE 求解器**；与 `ngspice` 网表高度兼容，在跑数万至数十万寄生 RC 节点的全芯片 PEX 后仿时速度优势明显 | 交互式小电路调试不如 `LTspice` 与 `ngspice` 轻便 |

---

## 二、 五大核心分析指令与极易踩坑的细节

### 1. 静态工作点与直流扫描（`.op` & `.dc`）
一切小信号分析（`.ac`, `.noise`）的第一步都是先求非线性方程组 $f(\mathbf{v}) = \mathbf{0}$ 的直流工作点（DC Operating Point）。
- **必查项**：跑完 `.op` 后，永远先确认所有放大管与电流源管满足 $V_{DS} > V_{DS,\text{sat}}$（留足至少 `80~150 mV` 饱和裕量），绝不要只看 `.ac` 增益很高就窃喜——管子不小心卡在亚阈值或偏置电压超出电源轨时，理想电流源模型照样能算出虚假的高增益！

### 2. 小信号交流与稳定性环路增益（`.ac`）
`.ac dec 100 1 10G` 会在刚才求出的 `.op` 工作点处将所有非线性晶体管**泰勒展开线性化**为小信号跨导 $g_m$、输出电导 $g_{ds}$ 与结电容 $C_{gs}, C_{gd}$，因此 **`.ac` 完全看不出大信号压摆率（Slew Rate）限制与输出削顶失真**！
- **测环路增益 $T(s)$ 绝不能硬断直流环路**：对于高增益运放，直接断开反馈网会导致微小输入失调乘上开环增益直接把输出顶死在 VDD 或 GND。标准做法是在高阻反馈节点串入超大电感 `L_break 1 TH`（直流通、交流断）并通过超大电容 `C_inj 1 TF` 注入 `AC 1` 测试源，或使用 **Tian / Middlebrook 双注入法**精确计入双向阻抗加载效应。

### 3. 大信号非线性瞬态与傅里叶失真（`.tran` & `.four`）
- **最大步长陷阱**：写 `.tran 1n 10u` 时，第一个参数只是打印/绘图步长提示，仿真器在波形平缓区会自动放大内部积分步长，有时甚至会直接跳过窄脉冲或压制振荡器起振！在测高 Q 值振荡器或总谐波失真（THD）时，**务必显式指定第四个参数最大内部步长 `Tmax`**（如 `.tran 1n 100u 0 5n`），并加上 `.options plotwinsize=0`（LTspice 中关闭波形有损压缩），随后用 `.four 100k V(out)` 才能算出准确的 `-80 dBc` 级谐波失真。
- **慎用 `UIC`（Use Initial Conditions）**：在 `.tran ... uic` 下仿真器会完全跳过 `.op` 求解，直接从 0V 硬启动，极易产生几百安培的非物理电容冲击电流。模拟振荡器起振更推荐在电源轨上使用 `PWL(0 0 100n 1.8)` 真实斜坡上电，或注入一纳秒的微弱电流脉冲触发不对称性。

### 4. 等效噪声谱分析（`.noise`）
`.noise V(out) Vin dec 50 1 100M` 会逐频点计算每个电阻的 $4kTR$ 热噪声与每个 MOSFET 的沟道热噪声及 $1/f$ 闪烁噪声传递到输出端的功率谱密度 `onoise_spectrum`（单位 $\text{V}^2/\text{Hz}$ 或 $\text{V}/\sqrt{\text{Hz}}$），并除以 `Vin` 到 `V(out)` 的传递函数折算回输入等效噪声 `inoise_spectrum`。在宽带采样电路（如开关电容 ADC 前端）中，务必对 `onoise_spectrum` 在全频段积分验证是否逼近理论的 $kT/C$ 热噪声底。

---

## 三、 收敛性排障实战手册：告别 `Timestep too small`

当牛顿-拉夫逊迭代在某一步无法使基尔霍夫电流定律残差 $\Delta I$ 小于容差（`Abstol` + `Reltol` $\cdot |I|$），仿真器就会不断砍半时间步长 $\Delta t$，直到跌破最小飞秒阈值报出 **`Timestep too small`**；若在 $t=0$ 直流工作点就无法收敛，则报 **`No convergence in DC OP / Singular matrix`**。

!!! warning "九成不收敛源于你自己写的“反物理理想电路”"
    在乱改仿真器容差参数前，先按以下四条物理清单排查你的原理图/网表：
    1. **悬空高阻节点（Floating DC Node）**：两个串联电容中间的节点、理想电流源对顶而没有直流泄放路径的节点（例如纯开关电容共模反馈未加偏置或初始条件），会导致导纳矩阵不可逆（**Singular Matrix**）。对策：在纯电容浮空节点对地挂一个 `10 GOhm` 超大泄放电阻或使用 `.nodeset`。
    2. **理想电压源/电感并联回路**：两个理想电压源直接并联（哪怕电压相同）或给理想电容瞬间切入阶跃电压源，导纳矩阵都会发散。对策：给电源和去耦电容串入真实的毫欧级等效串联电阻（如 `Rser = 10m` ~ `50m`）。
    3. **行为级模型不连续拐点**：手写 `B` 源时如果用了硬阶跃 `if(V(x)>0, 1.8, 0)`，导数在 `0` 处不存在（无穷大），牛顿切线法会在拐点两侧无限震荡！对策：改用连续可微的平滑双曲正切函数 `0.9 * (1 + tanh(20 * V(x)))`，并在输出端挂 `1 kOhm + 10 fF` 低通极点。
    4. **晶体管/二极管无结电容**：极简理想开关或自建 `.model D()` 若所有寄生电容全为 `0`，在开关跳变瞬间节点电压可以在 $\Delta t \to 0$ 内瞬移，令步长缩减失效。

### `ngspice` 工业级收敛急救参数组合

当确认电路拓扑物理合理，仅因高增益强非线性（如带正反馈迟滞比较器、双稳态锁存器或复杂 BSIM4 偏置网）难以收敛时，可在网表中逐步加入以下辅助指令：

```spice
* 1. 提供直流迭代初值猜测（注意：.nodeset 只在迭代初期用软弹簧拉一把，最终收敛后自动撤除，绝不会篡改真实静态工作点！）
.nodeset V(out)=0.9 V(bias_cascode)=1.1

* 2. 适度放宽极端高阻/大动态电路容差，并为所有节点对地垫入极微小寄生电容 cshunt (例如 1fF) 拯救瞬态步长崩溃
.options gmin=1e-12 abstol=1e-12 vntol=1e-6 reltol=0.001
.options cshunt=1e-15 method=gear itl1=500 itl4=100
```

- **`method=gear`**（二阶 Gear 数值积分）相比默认的梯形法（`trapezoidal`）自带轻微高频数值阻尼，能瞬间消除梯形法在刚性（Stiff）开关电源电路中常见的“锯齿状伪数值振铃（Trapezoidal Ringing）”。（注：跑高 Q 值无损 LC 振荡器时则不要用 `gear`，以免数值阻尼把真实振荡抹平。）

---

## 四、 可直接运行的 Python + `ngspice` 多工艺角（PVT）批量回归脚本

工业界从不靠手点图形菜单验证十几个温度电压组合。下面给出一个完整的纯文本闭环范例：**被测参数化网表 `rc_stage.sp` + 自动扫描并汇总指标的 Python 驱动脚本 `sweep_pvt.py`**。

先保存参数化 SPICE 模板 `rc_stage.sp`：

```spice
* Parameterized Active Filter / Amplifier Testbench Template
.param VDD_VAL=1.80 R_SCALE=1.0
.temp 27

Vdd vdd 0 DC {VDD_VAL}
Vin in  0 DC 0.9 AC 1.0

* 示例网络（实际工程中此处替换为 .include "ota_netlist.spice" 与 .lib PDK corner）
R1 in  mid {10k * R_SCALE}
C1 mid 0   1.59p
Eamp out 0 mid 0 10.0
Rout out 0 1k
Cload out 0 5p

.control
op
ac dec 50 1k 1G
meas ac dc_gain_db FIND vdb(out) AT=10k
meas ac f_3db WHEN vdb(out)='dc_gain_db - 3.0'
echo "RESULT_CSV,$&dc_gain_db,$&f_3db" > sim_metric.csv
quit
.endc
.end
```

再使用以下 Python 脚本批量生成不同温度、电源电压与工艺偏差组合，调用 `ngspice -b` 无头模式并行/串行跑完并打印汇总验收表：

```python
import itertools
import pathlib
import re
import subprocess

TEMPLATE = pathlib.Path("rc_stage.sp").read_text(encoding="utf-8")

vdd_corners = [1.62, 1.80, 1.98]
temps_c = [-40, 27, 125]
r_process_scales = [("FAST_RC", 0.80), ("TYP_RC", 1.00), ("SLOW_RC", 1.20)]

print(f"{'Corner':<10} | {'VDD (V)':<7} | {'Temp (C)':<8} | {'Gain (dB)':<10} | {'f_-3dB (MHz)':<12}")
print("-" * 58)

for (proc_name, r_scale), vdd, temp in itertools.product(r_process_scales, vdd_corners, temps_c):
    deck = re.sub(r"\.param VDD_VAL=.*", f".param VDD_VAL={vdd} R_SCALE={r_scale}", TEMPLATE)
    deck = re.sub(r"\.temp .*", f".temp {temp}", deck)
    run_sp = pathlib.Path("run_tmp.sp")
    run_sp.write_text(deck, encoding="utf-8")

    subprocess.run(["ngspice", "-b", str(run_sp)], check=True, capture_output=True)
    _, gain_str, bw_str = pathlib.Path("sim_metric.csv").read_text().strip().split(",")
    print(f"{proc_name:<10} | {vdd:<7.2f} | {temp:<8d} | {float(gain_str):<10.2f} | {float(bw_str)/1e6:<12.2f}")
```

!!! tip "把 `.meas` 变成你的模拟硬件单元测试"
    养成用 SPICE 原生 `.meas`（测量 `GBW`、相位裕度 `PM`、建立时间 `t_settle`、静态功耗 `I(Vdd)*VDD`）配合上述 Python 脚本做阈值断言（如 `assert pm_deg >= 55.0`）的习惯。每次调整晶体管宽长比 $W/L$ 或补偿电容 $C_C$ 后只需跑一次 `python sweep_pvt.py`，30 秒内就能确认全工艺角是否有某一项指标悄悄越界。

---

## 五、 仿真结果可信度自检三问（防止“垃圾进、垃圾出”）

即使 SPICE 顺利跑完且没有报任何收敛错误，优秀的模拟工程师在把仿真曲线写进报告前也必定会做三次物理交叉核验：

1. **能量守恒与静态电流手算对账**：打开 `.op` 日志核对总电源电流 `I(Vdd)` 是否等于各支路尾电流之和，检查是否有某条偏置镜因沟道长度调制效应（$V_{DS}$ 不相等）出现了高达 $30\%$ 的镜像电流偏差。
2. **小信号 `.ac` 与大信号 `.tran` 阶跃响应互验**：在 `.ac` 波特图里测得相位裕度 $\text{PM} = 65^\circ$ 后，务必接成单位增益缓冲或实际闭环反馈系数，在 `.tran` 中输入一个 `10 mV` 小阶跃和一个 `500 mV` 大阶跃——小阶跃过冲百分比应与二阶系统阻尼比公式吻合（$65^\circ$ 对应约 $6\%$ 轻微过冲），而大阶跃则能暴露出 `.ac` 完全看不见的压摆率斜坡与大信号恢复死区。
3. **电源纹波与非理想偏置注入检查**：在收尾阶段把所有理想直流电压源串上 `1~2 nH` 封装键合线电感，并把理想偏置电流源替换为真实的宽摆幅共源共栅电流镜网表，确认电路在电源上电斜坡（Power-Up Ramp）过程中不会锁死在零电流简并态（Startup Lockout）。

---

## 核心参考资料与官方文档

- **ngspice 官方用户手册（含完整 `.control` 与收敛参数详解）**：[ngspice.sourceforge.io/docs.html](https://ngspice.sourceforge.io/docs.html)
- **LTspice 官方下载与快捷键速查**：[analog.com — LTspice Simulator](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html)
- **Sandia Xyce 并行电路仿真器文档**：[xyce.sandia.gov](https://xyce.sandia.gov/)
- **Ken Kundert，《The Designer's Guide to SPICE and Spectre》配套社区**：[designers-guide.org](https://designers-guide.org/)
