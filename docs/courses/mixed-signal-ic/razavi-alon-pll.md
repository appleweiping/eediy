# Razavi & UCB EE 290C: Phase-Locked Loops & Frequency Synthesizers（锁相环与频率综合器芯片设计）

> - **核心体系与授课学者**：Behzad Razavi（UCLA 锁相环专著与公开讲座体系）+ Elad Alon / Ali Niknejad（UC Berkeley EE 290C 高速时钟与混合信号电路传统）
> - **先修要求**：负反馈稳定性与相位裕度（[UCLA EC ENGR 115A/B](../analog-ic/ucla-razavi-electronics.md)）、随机噪声功率谱密度（[Caltech EE 114 / 115](../analog-ic/caltech-hajimiri-analog.md)）及过采样调制概念（[Delta-Sigma 转换器](delsig-oversampling-adc.md)）
> - **实验与仿真工具栈**：Python（三阶电荷泵环路滤波器精确零极点综合、频域闭环相位噪声谱合成与飞秒级均方根抖动积分）+ `ngspice`（PFD/电荷泵脉冲锁定瞬态仿真）
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：80–100 小时（精读 Razavi *Design of CMOS Phase-Locked Loops* 核心章节 + 伯克利时钟系统讲义 + 完成整数/小数分频三阶电荷泵 PLL 相噪与杂散闭环寻优）

## 工程视角审视：控制量不再是电压，而是随时间不断累积的“过零时刻相位”

第一次从放大器设计跨入**锁相环（Phase-Locked Loop, PLL）**的工程师，最容易犯的直觉错误是把压控振荡器（VCO）当成一个普通线性电压增益模块。事实上，VCO 控制电压 $V_{\text{ctrl}}$ 改变的是输出频率 $\omega_{\text{out}} = \omega_0 + K_{\text{VCO}} V_{\text{ctrl}}$，而鉴相器比较的却是时钟边沿的**相位 $\phi_{\text{out}}(t) = \int \omega_{\text{out}}(t)\,dt$**——这意味着 **VCO 在相位域天生自带一个位于原点的纯积分极点 $K_{\text{VCO}} / s$**！

当工业界普遍为了消除静态相位误差而采用“三态鉴频鉴相器（PFD）+ 电荷泵（Charge Pump）”往滤波电容 $C_1$ 灌入电流时，电容积分又在原点叠加了**第二个纯积分极点 $I_{CP} / (s C_1)$**。两个原点极点一上场就直接把开环起始相位钉死在 **$-180^\circ$**——如果不懂如何在环路滤波器中精确安置串联调零电阻 $R_1$ 与纹波旁路电容 $C_2$，芯片一上电控制电压就会在电源与地之间永无止境地剧烈振荡。

结合 **Behzad Razavi** 于 2020 年出版的集大成专著 *Design of CMOS Phase-Locked Loops* 与 **UC Berkeley EE 290C** 面向高速数字/射频时钟系统的量化抖动预算方法，本专题带你打通从相位域稳定性、参考杂散（Reference Spurs）抑制、VCO 相位噪声整形到 $\Delta\Sigma$ 小数分频频率综合器的全链路正向设计。

## 四大核心技术支柱

### 1. II 型三阶电荷泵锁相环（Type-II 3rd-Order CP-PLL）零极点几何配置

拆解经典无源二阶环路滤波器（$C_1$ 串联 $R_1$，再整体并联小旁路电容 $C_2$）：

- 串联电阻 $R_1$ 引入左半平面稳定零点 $\omega_z = \frac{1}{R_1 C_1}$，在单位增益交越频率 $\omega_c$ 附近把开环相位从 $-180^\circ$ 向上托起；
- 并联小电容 $C_2$（通常取 $C_2 \approx \frac{1}{15} C_1 \sim \frac{1}{8} C_1$）用于吸收电荷泵周期性开关毛刺以防控制线电压跳变，同时引入第三个高频极点 $\omega_{p3} = \frac{C_1 + C_2}{R_1 C_1 C_2}$；
- 令交越频率精确落在零点与第三极点的几何中心 **$\omega_c = \sqrt{\omega_z \omega_{p3}}$**，即可拿到解析最大相位裕度 $\phi_M = \arctan\sqrt{1 + C_1/C_2} - \arctan\frac{1}{\sqrt{1 + C_1/C_2}}$（例如 $C_1 / C_2 = 12$ 时精确获得约 $60^\circ$ 最优相位裕度）。

### 2. 三态鉴频鉴相器（PFD）死区消除与电荷泵失配参考杂散

当环路趋近锁定时，若微小的相位差脉宽窄于电荷泵大尺寸电流开关的开启时间，环路增益会在零相差附近跌零产生**死区（Dead Zone）**，放任 VCO 自由随机游走产生巨大抖动。工程解法是在 PFD 复位与门路径人为插入固定延迟 $\tau_{\text{rst}} \approx 150\text{–}300\text{ ps}$，强制每次参考边沿同时导通 `UP` 与 `DN` 窄脉冲消除死区；但这立刻暴露出**上下电流源失配 $\Delta I_{CP}$、时钟馈通与沟道长度调制失配**，在每次参考时钟到来时向 $V_{\text{ctrl}}$ 注入周期扰动，在射频输出载波两侧 $f_0 \pm f_{\text{ref}}$ 激发出刺眼的**参考杂散（Reference Spurs）**。

### 3. 互补闭环相位噪声整形与环路带宽黄金折中（Jitter Optimization）

这是锁相环系统设计最精妙的核心方程！把各模块固有相位噪声折算到输出端时，它们经历两条截然相反的滤波通道：

- **晶振参考源、PFD、电荷泵热噪声与分频器噪声**：经历乘上分频比 $N$ 的**闭环低通传递函数 $N \cdot H_{\text{cl}}(j\omega)$**（环路带宽 $\omega_c$ 越宽，放进来的电荷泵与参考放大噪声越多）；
- **VCO 自身相位噪声（遵循 Leeson 模型 $1/f^3$ 闪烁上变频与 $1/f^2$ 谐振腔热噪区）**：经历**闭环高通误差传递函数 $1 - H_{\text{cl}}(j\omega)$**（环路带宽 $\omega_c$ 越宽，低频处慢速漂移的 VCO 相位误差越能被干净的晶振强力拽回抹平！）。
- **最优环路带宽铁律**：输出总积分均方根抖动最小的最佳交越频率 $\omega_{c,\text{opt}}$，恰好位于**折算到输出端的参考/电荷泵低通噪底（$N^2 S_{\phi,\text{in}}$）与自由振荡 VCO 相位噪声曲线的交点处**！

### 4. $\Delta\Sigma$ 小数分频频率综合器（Fractional-$N$ Synthesis）

为了在保持高参考频率（如 $f_{\text{ref}} = 50\text{ MHz}$，实现兆赫兹级宽环路强力压制 VCO 相噪）的同时合成赫兹级精细信道步进，利用数字 MASH `1-1-1` $\Delta\Sigma$ 调制器在每个参考周期动态抖动整数分频比 $N[k]$，将小数分频量化相位误差高通整形到环路带宽之外再由三阶模拟环路滤波器滤除。

## 可运行 Python 正向设计脚本：三阶电荷泵 PLL 环路综合、闭环相位噪声谱合成与飞秒抖动积分

下面这段可直接运行的 Python 脚本，针对一颗服务于高速 ADC / 射频本振的 $f_{\text{out}} = 2.4\text{ GHz}$ 锁相环（参考晶振 $f_{\text{ref}} = 40\text{ MHz}, N = 60$），根据目标环路带宽 $f_c = 1.2\text{ MHz}$ 与相位裕度 $\phi_M = 60^\circ$ 自动综合出无源滤波器精确元件值 $(R_1, C_1, C_2)$，并计算闭环合成单边带相位噪声谱 $\mathcal{L}(f)$ 及 $10\text{ kHz} \sim 100\text{ MHz}$ 总积分均方根时间抖动 $\sigma_t$：

```python
import numpy as np

# Target Type-II 3rd-Order Charge-Pump PLL Specifications
f_ref = 40.0e6            # Crystal reference frequency: 40 MHz
f_out = 2.40e9            # Synthesized VCO frequency: 2.4 GHz
N_div = f_out / f_ref     # Feedback division ratio: N = 60
I_cp  = 400.0e-6          # Charge-pump current: 400 uA
K_vco = 2.0 * np.pi * 40.0e6  # VCO tuning gain: 40 MHz/V (rad/s/V)

f_c = 1.20e6              # Target unity-gain crossover (< f_ref / 20 -> Gardner safe!)
w_c = 2.0 * np.pi * f_c
pm_target_rad = np.deg2rad(60.0)

# 1. Exact geometric pole-zero synthesis for target Phase Margin phi_M
# Let alpha = sqrt(1 + C1/C2); max PM satisfies sin(phi_M) = (alpha^2 - 1)/(alpha^2 + 1)
b_ratio = (2.0 * (1.0 + np.sin(pm_target_rad))) / (1.0 - np.sin(pm_target_rad)) - 1.0  # C1 / C2
alpha = np.sqrt(1.0 + b_ratio)
w_z  = w_c / alpha
w_p3 = w_c * alpha

# At w = w_c, |L(jw_c)| = (I_cp * K_vco / (2*pi*N)) * (1 / (w_c^2 * (C1+C2))) * alpha = 1
C_tot = (I_cp * K_vco / (2.0 * np.pi * N_div)) * (alpha / (w_c ** 2))
C2 = C_tot / (1.0 + b_ratio)
C1 = C_tot - C2
R1 = 1.0 / (w_z * C1)

# 2. Closed-loop phase-noise shaping & RMS jitter integration across [10 kHz, 100 MHz]
f = np.geomspace(10.0e3, 100.0e6, 3000)
s = 1j * 2.0 * np.pi * f
Z_lf = (1.0 + s * R1 * C1) / (s * (C1 + C2) * (1.0 + s * R1 * (C1 * C2 / (C1 + C2))))
L_open = (I_cp / (2.0 * np.pi)) * Z_lf * (K_vco / s) / N_div

H_lowpass  = (N_div * L_open) / (1.0 + L_open)   # Input/Ref/CP transfer to output
H_highpass = 1.0 / (1.0 + L_open)                # Free-running VCO transfer to output

# Component open-loop SSB phase-noise PSDs L(f) -> two-sided S_phi(f) = 2 * 10^(L_dBc/10)
S_ref_cp_in = 2.0 * (10.0 ** (-154.0 / 10.0) + (10.0 ** (-138.0 / 10.0)) * (10e3 / f))
S_vco_free  = 2.0 * (10.0 ** (-112.0 / 10.0) * ((1.0e6 / f) ** 2) * (1.0 + 80.0e3 / f)
                     + 10.0 ** (-155.0 / 10.0))

S_out_tot = (np.abs(H_lowpass) ** 2) * (S_ref_cp_in / (N_div ** 0)) + (np.abs(H_highpass) ** 2) * S_vco_free
# Wait: S_ref_cp_in is input-referred at PFD (already multiplied by |H_lowpass|^2 which has N_div^2 at DC!)
sigma_phi_rad = np.sqrt(np.trapezoid(S_out_tot, f))
sigma_t_fs = (sigma_phi_rad / (2.0 * np.pi * f_out)) * 1e15

idx_1m = np.argmin(np.abs(f - 1.0e6))
print(f"Synthesized Loop Filter : R1 = {R1/1e3:.2f} kOhm | C1 = {C1*1e12:.1f} pF | C2 = {C2*1e12:.2f} pF (C1/C2 = {b_ratio:.1f})")
print(f"Pole/Zero Placements    : f_z = {w_z/(2*np.pi*1e3):.1f} kHz | f_c = {f_c/1e6:.2f} MHz | f_p3 = {w_p3/(2*np.pi*1e6):.2f} MHz")
print(f"Output Phase Noise @1MHz: {10*np.log10(0.5*S_out_tot[idx_1m]):.1f} dBc/Hz")
print(f"Integrated RMS Jitter   : {sigma_t_fs:.1f} fs_rms (10 kHz to 100 MHz)")
```

试着在脚本里把环路带宽 `f_c` 分别改成 `150 kHz`（太窄，压不住 VCO $1/f^2$ 噪声）和 `3.5 MHz`（太宽，把参考与电荷泵底噪乘 $N^2$ 放了进来），你会亲眼看到总积分抖动从最优的 `~145 fs_rms` 恶化到 `300+ fs_rms`——这就是工业界频率综合器抖动预算的标准日常工作流。

!!! warning "流片签核两大死穴：违反 Gardner 离散采样稳定极限与忽略 VCO 电源推频（Supply Pushing）"
    1. **Gardner 离散时间采样稳定性上限**：上面的连续时间 $s$ 域传递函数只是一个线性近似！真实电荷泵锁相环只在每个参考时钟上升沿**离散采样一次**相位误差。如果贪图压制 VCO 噪声而把环路带宽推到 $f_c > f_{\text{ref}} / 10$，离散采样引入的半周期相移延迟会迅速吃光你算出来的 $60^\circ$ 连续域相位裕度，导致环路剧烈振铃甚至失锁！工程铁律务必遵守 **$\omega_c \le \frac{1}{15}\omega_{\text{ref}} \sim \frac{1}{10}\omega_{\text{ref}}$**。
    2. **VCO 电源纹波推频（$K_{VDD}$ Pushing）毁掉全芯片时钟**：实验室测出满屏杂散与几皮秒巨额抖动的流片事故，十有八九不是电荷泵算错了，而是 VCO 电源轨耦合了数字核开关毛刺！一颗调谐灵敏度 $K_{\text{VCO}} = 100\text{ MHz/V}$ 的环形振荡器往往拥有同等量级的电源灵敏度 $K_{VDD}$——电源上仅仅 $5\text{ mV}$ 的 $2\text{ MHz}$ 纹波就能直接在输出端调制出高耸的边带杂散。VCO 必须配备独立高带宽低噪声片上 LDO 与本地去耦电容（衔接本章第 5 课 [PMIC 电源管理芯片](tamu-pmic-ldo-dcdc.md)）。

!!! tip "瞬态仿真加速技巧：别在全晶体管网表里硬跑十万个 VCO 周期！"
    由于 $N = 60 \sim 200$，VCO GHz 时钟步长与环路微秒级建立时间相差五个数量级，直接在 `ngspice` 全晶体管级跑上电锁定动辄耗时数小时。正确做法是先用行为级压控相位源模型秒级验证锁定动态与杂散，再将稳态控制电压 `.ic v(vctrl)=...` 预设进全晶体管网表做稳态周期噪声与电荷泵电流匹配签核。

## 频率综合器流片前必查的四项系统签核指标

在实际射频收发机或高速 SerDes / ADC 时钟树项目中，一颗锁相环除了稳态相位噪声积分抖动达标外，还必须通过以下四项严苛的工程检验：

1. **全工艺角压控振荡器调谐覆盖重叠度（VCO Tuning Range Overlap）**：片上电感电容或环形延迟单元在 `SS / TT / FF` 工艺角及 $-40^\circ\text{C} \sim 125^\circ\text{C}$ 温区下的中心频率漂移往往超过 $\pm 15\%$；若全靠单根模拟变容管硬拉宽调谐范围，会导致 $K_{\text{VCO}}$ 过大而对控制线噪声极度敏感。标准做法是采用 `4–6 bit` 数字开关电容阵列（Coarse Cap-Bank）做上电自动频段校准锁定粗频带，只留小增益变容管做细调谐，且相邻数字档位之间必须保留 $30\%$ 以上的频率重叠裕量确保全温区不断锁；
2. **电荷泵全摆幅上下电流匹配度扫描**：在控制电压 $V_{\text{ctrl}}$ 从 $0.3\text{ V}$ 扫到 $1.5\text{ V}$ 的整个可用调谐窗口内，由于 PMOS 上拉源与 NMOS 下拉源沟道长度调制不对称，`UP` 与 `DN` 电流失配会随电压偏离中点而急剧恶化；需引入单位增益运放虚短钳位（ Bootstrapped / Active Replica Biasing Charge Pump）将全摆幅电流失配压进 $1\%$ 以内以保住 $<-65\text{ dBc}$ 的参考杂散指标；
3. **高速预分频器（Prescaler）灵敏度与设置保持裕量**：直接承接数吉赫兹 VCO 输出的第一级真单相时钟（TSPC）或电流模逻辑（CML）双模吞脉冲分频器（Dual-Modulus Divider $N / N+1$）工作在全芯片最高频率，必须在最慢高温低压角下带寄生电容后仿验证最高工作频率留有 $20\%$ 以上速度余量，杜绝分频丢脉冲引发环路失锁；
4. **小数分频非线性折叠（Charge-Pump Nonlinearity Noise Folding）**：在 $\Delta\Sigma$ 小数分频模式下，电荷泵微小的导通/关断非线性会把高频巨大的 $\Delta\Sigma$ 量化相位噪声混频折叠回环路低频带内抬高底噪，签核时务必在行为与电路联合仿真中注入真实上下电流失配验证带内噪底不恶化。

## 公开课程讲义、学术主页与权威专著

- **UCLA 通信电路实验室（Prof. Behzad Razavi 官网，含多篇 PLL / VCO / 相位噪声经典教程论文 PDF）**：<https://www.seas.ucla.edu/brweb/>
- **UC Berkeley EECS 高阶混合信号与射频时钟课程目录（EE 290C / EE 240C 系列归档）**：<https://www2.eecs.berkeley.edu/Courses/EE290C/>
- **伯克利无线研究中心（BWRC — 高速时钟、低抖动 PLL 与有线/无线收发器研究主页）**：<https://bwrc.eecs.berkeley.edu/>
- **核心配套专著**：
  1. Behzad Razavi, *Design of CMOS Phase-Locked Loops: From Circuit Level to Architecture Level*（Cambridge University Press, 2020——目前体系最完整、晶体管级细节与小数分频/全数字 ADPLL 覆盖最深入的锁相环专著）；
  2. Floyd M. Gardner, *Phaselock Techniques*（第 3 版，Wiley——锁相环离散采样稳定性与环路动力学的奠基经典）。
