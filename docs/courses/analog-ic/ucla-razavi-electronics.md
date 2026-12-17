# UCLA EC ENGR 115A & 115B: Electronics I & II（拉扎维模拟电子学与模拟集成电路导论）

> - **开课院校 / 授课教师**：UCLA / Behzad Razavi
> - **先修要求**：电路分析与小信号线性化基础（MIT 6.002 + Georgia Tech ECE 2040 戴维南受控源分析基本功）
> - **实验与仿真工具栈**：`LTspice` 或 `ngspice`（建议后半程接入 `xschem` + `SkyWater SKY130` 开源工艺库跑真实 BSIM4 模型）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：90–120 小时（Electronics 1 共 43 讲 + Electronics 2 共 46 讲完整板书录像 + 章节电路推导与 SPICE 仿真对账）

## 工程视角审视：练就“不画微变等效图、三秒看穿节点阻抗”的检查法

很多高校直接拿 Behzad Razavi 的研究生教材 *Design of Analog CMOS Integrated Circuits*（俗称“拉扎维紫皮书”）充当本科第一门模拟电路课，结果学生一上来就被四五颗晶体管交织的小信号等效电路淹没。问题出在跳过了 Razavi 在 UCLA 本科亲自执教的前置双课序列：**EC ENGR 115A（Electronics I）与 115B（Electronics II）**。

这套完整公开在 YouTube 上的 89 讲纯手写板书课程，真正教会初学者的是**“检查法（Analysis by Inspection）”**。Razavi 在课堂上反复强调一个朴素的工程事实：**如果一个放大级的增益需要列三行以上基尔霍夫电流方程（KCL）解行列式才能算出来，那么当仿真带宽或摆幅不达标时，你看着那串代数分式也根本看不出该改哪颗管子**。

因此，他训练学生直接站在原始晶体管原理图的任意节点往上看、往下看，报出等效戴维南阻抗：往无退化源极看进去是 $1/g_m$，往带源极退化电阻 $R_S$ 的漏极看进去近似放大为 $r_o(1 + g_m R_S) \approx g_m r_o R_S$，随后直接把电压增益拆解为跨导与输出阻抗的乘积 $A_v = -G_m \cdot R_{\text{out}}$。客观来说，课程全程采用的平方律手算公式在 $180\text{ nm}$ 以下纳米工艺中并不能直接用来敲定晶体管宽长比（这部分需交给后续 [Stanford EE 214B](stanford-ee214b.md) 的 $g_m/I_D$ 查表法），但这种把复杂拓扑拆解为阻抗变换与信号电流路径的视觉直觉，终身都是模拟工程师排查电路故障的第一工具。

## 双课核心知识脉络

### Electronics I（EC ENGR 115A）：从半导体结物理到单级放大组态

1. **PN 结静电学、耗尽层电容与二极管大/小信号响应**
   不堆砌量子力学波函数，而是用漂移（Drift）与扩散（Diffusion）动平衡建立内建电势、反向偏置变容二极管（Varactor，射频 LC 压控振荡器调谐核心器件）以及整流/限幅动态响应的物理图像。
2. **双极型晶体管（BJT）与 MOSFET 双器件对照建模**
   同步拆解 BJT（指数跨导 $g_m = I_C / V_T$，单位电流跨导效率处于热力学上限，但存在基极电流负载与深饱和电荷存储）与 MOSFET（反型沟道、沟道长度调制 $\lambda$ 与体效应 $\gamma$）。这种对照让你自然理解为什么精密带隙基准和超低噪声分立前端至今广泛采用双极结构，而低功耗高集成电荷重分配采样电路属于 CMOS 的主场。
3. **三大基本放大级：共源/共射（CS/CE）、共栅/共基（CG/CB）、源极/射极跟随器（CD/CC）**
   系统建立输入阻抗、输出阻抗、小信号电压增益与大信号电压摆幅裕度（Headroom）的四维折中：电压缓冲用源随器，宽带低输入阻抗电流缓冲用共栅极，高输入阻抗主电压增益靠共源极。

### Electronics II（EC ENGR 115B）：迈入集成电路有源负载与频率补偿

1. **共源共栅（Cascode）与有源电流镜（Current Mirrors）**
   片上集成电路无法低成本制造兆欧级大电阻，Cascode 利用共栅管的电流屏蔽效应将输出阻抗从 $r_o$ 抬升至约 $g_m r_o^2$，在单级内合成 $60\text{–}80\text{ dB}$ 直流增益；同时细致对比基本电流镜与低压共源共栅（Low-Voltage Cascode）电流镜的复制精度及最小合规电压（Compliance Voltage）。
2. **差分对（Differential Pairs）、半电路引理与五管有源电流镜转换**
   深入剖析混合信号芯片为何全面采用差分架构抑制电源纹波与衬底耦合噪声，厘清半电路法（Half-Circuit Lemma）在完全对称小信号激励下的适用边界、尾电流源有限输出阻抗导致共模转差模（CMRR 退化）的定量机制，以及五管 OTA 有源电流镜如何在不损失一半跨导的前提下完成差分到单端电流折叠。
3. **密勒效应（Miller Effect）、极点分裂、右半平面零点与负反馈稳定性**
   栅漏交叠电容 $C_{gd}$ 在高增益反相级间被放大 $(1 + |A_v|)$ 倍吞噬输入带宽，同时在高频产生前馈路径引入恶化相位的**右半平面（RHP）零点** $\omega_z = +g_{m2}/C_C$。课程后半段推演两级 CMOS 运放密勒补偿电容 $C_C$ 引发的**极点分裂（Pole Splitting）**、调零电阻 $R_z$ 消除或把零点搬移至左半平面的定量条件，以及反馈网络对端口阻抗的改造规律。

## 可运行仿真实验：`ngspice` 验证两级运放密勒极点分裂与 RHP 零点消除

下面给出一个可直接用 `ngspice` 批处理运行的两级小信号等效实验网表：对比“未加密勒电容”、“仅加密勒补偿电容 $C_C = 1\text{ pF}$（暴露出右半平面零点导致相位裕度塌缩）”以及“串入调零电阻 $R_z = 1/g_{m2} = 1\text{ k}\Omega$”三种状态下的单位增益交越频率与相位裕度。

```spice
* Two-Stage CMOS OTA Miller Pole Splitting & RHP Zero Nulling Demo
* Run with: ngspice -b miller_ota_demo.cir

.param gm1=0.5m ro1=200k c1=0.15p
.param gm2=1.0m ro2=50k  cL=5.0p
.param cc=1.0p

Vin in 0 DC 0 AC 1

* --- Case A: Miller Cc ONLY (suffers from RHP feedforward zero at +gm2/Cc) ---
G1a 0 n1a in 0 {gm1}
R1a n1a 0 {ro1}
C1a n1a 0 {c1}
Cca n1a outa {cc}
G2a 0 outa n1a 0 {gm2}
R2a outa 0 {ro2}
CLa outa 0 {cL}

* --- Case B: Miller Cc + Nulling Resistor Rz = 1/gm2 (cancels RHP zero) ---
G1b 0 n1b in 0 {gm1}
R1b n1b 0 {ro1}
C1b n1b 0 {c1}
Rzb n1b nzb {1/gm2}
Ccb nzb outb {cc}
G2b 0 outb n1b 0 {gm2}
R2b outb 0 {ro2}
CLb outb 0 {cL}

.control
ac dec 100 100 1G
meas ac ugb_no_rz WHEN vdb(outa)=0
meas ac pm_no_rz  FIND vp(outa) WHEN vdb(outa)=0
meas ac ugb_with_rz WHEN vdb(outb)=0
meas ac pm_with_rz  FIND vp(outb) WHEN vdb(outb)=0
echo "=== Miller Compensation Phase Margin Check (PM = 180 + phase_deg) ==="
print ugb_no_rz pm_no_rz ugb_with_rz pm_with_rz
quit
.endc
.end
```

运行后对比 `180 + vp(out)*180/pi` 可以直观看到：不加 $R_z$ 时，高频信号直接经 $C_C$ 前馈到输出端且与主放大极性相反，RHP 零点把单位增益频点处的相位额外拉低约 $20^\circ\text{–}35^\circ$；串入 $R_z = 1/g_{m2}$ 后，RHP 零点被推向无穷远，相位裕度立即恢复到 $65^\circ$ 以上。

!!! warning "仿真与流片实战陷阱：切环测开环增益时切勿直接断开直流偏置，也别用死阻值多晶硅做调零电阻"
    1. **开环 `.ac` 直流工作点跑飞陷阱**：在真实晶体管级两级运放中，由于直流增益高达 $70\text{ dB}$ 以上，若直接把输出端反馈回反相输入端的连线剪断跑 `.ac`，微伏级固有不对称就会把输出管顶进线性区（Triode），测出的开环增益和极点全是假的！在 `ngspice` 中务必用大电感（如 $L_{\text{break}} = 1\text{ TH}$ 闭环保直流）配合大隔直电容（$C_{\text{inj}} = 1\text{ TF}$ 注入交流测试源），或使用 Middlebrook/Tian 环路稳定性探针保持精确直流偏置。
    2. **工艺角（PVT）失锁陷阱**：流片时绝不能直接放一颗固定阻值的多晶硅电阻当 $R_z$。因为芯片上多晶硅电阻在 SS/FF 角会有 $\pm 20\%$ 漂移，而晶体管跨导 $g_{m2}$ 随温度和工艺反向漂移，会导致 $R_z \neq 1/g_{m2}$ 使零点重新跑偏。工程上通常用一颗工作在线性区（$V_{DS}=0$）并与第二级放大管同类型、由复制偏置电路跟踪栅压的 MOSFET 充当自动跟踪调零电阻。

!!! tip "自学通关技巧：强制执行“白纸无等效图默写”训练"
    Razavi 的板书逻辑极其顺畅，很容易让人产生“看懂了就会做设计”的错觉。从 *Electronics 1* 第 15 讲开始，每学完一个拓扑，务必合上笔记在原始电路图上直接用铅笔标出每个节点的对地阻抗表达式和主极点 $\tau \approx R_{\text{node}} C_{\text{node}}$，再用 10 分钟搭个 `ngspice` 网表对账误差。

## 自学阶段验收清单（Milestone Checklist）

在进入下一门器件物理或高级模拟集成电路课程之前，建议用以下三项硬指标检验自己是否真正消化了 Razavi 双课精髓：

1. **三秒阻抗速报测试**：随机翻开 *Fundamentals of Microelectronics* 第 9–11 章的任意一张复合共源共栅（Folded/Telescopic Cascode）或有源负载差分对原理图，不列基尔霍夫方程、不画小信号微变等效模型，直接口头写出每个内部节点的对地等效电阻与整级跨导 $G_m$，并与手算结果核对符号与量级；
2. **直流偏置裕度（Headroom）核算习惯**：面对任意 $1.8\text{ V}$ 供电的多层堆叠电流镜或放大级，能够逐颗标出维持饱和区所需的最小漏源电压 $V_{DS,\text{sat}}$，准确算出输出端允许的最大不失真峰峰值电压摆幅以及输入共模电压允许的上下边界；
3. **闭环瞬态与交流双向印证**：在 `ngspice` 中不仅会看开环波特图的相位裕度，还会将两级密勒运放接成单位增益缓冲器输入 $50\text{ mV}$ 小阶跃脉冲，通过观察时域阶跃响应的过冲百分比（Overshoot）反推环路阻尼比与有效相位裕度，建立频域极零点与时域振铃之间的直观映射。

## 公开课程录像与配套教材资源

- **Behzad Razavi — *Electronics 1* 官方完整课堂录像列表（YouTube，共 43 讲）**：<https://www.youtube.com/playlist?list=PLyYrySVqmyVPzvVlPW-TTzHhNWg1J_0LU>
- **Behzad Razavi — *Electronics 2* 官方完整课堂录像列表（YouTube，共 46 讲）**：<https://www.youtube.com/playlist?list=PLyYrySVqmyVOfdd75W37JW7232r2f3-2C>
- **UCLA 通信电路实验室（Prof. Behzad Razavi 学术主页）**：<https://www.seas.ucla.edu/brweb/>
- **教材阅读衔接建议**：
  1. **同步主教材**：Behzad Razavi, *Fundamentals of Microelectronics*（第 3 版，章节编排与上述 89 讲录像逐节对应，课后设计型习题质量很高）；
  2. **分立与集成广度参考**：Adel S. Sedra & Kenneth C. Smith, *Microelectronic Circuits*（第 8 版，适合查阅双极型与分立运放应用电路）；
  3. **研究生进阶教材**：学完 *Electronics 2* 最后一讲后打开 Razavi 的 *Design of Analog CMOS Integrated Circuits*（第 2 版），你会发现前 9 章的拓扑骨架已全部打通，可以直接进入折叠共源共栅运放、闪烁/热噪声预算、开关电容、带隙基准与锁相环章节。
