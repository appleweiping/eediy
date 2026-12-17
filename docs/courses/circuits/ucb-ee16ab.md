# UCB EECS 16A & 16B: Designing Information Devices and Systems I & II（信息设备与系统设计）

> - **开课院校 / 授课教师**：UC Berkeley / Vladimir Stojanovic、Ali Niknejad、Miki Lustig、Anant Sahai、Claire Tomlin、Sayeef Salahuddin 等
> - **先修要求**：单变量微积分（MIT 18.01）与基础 Python 编程（课内自底向上构建应用线性代数与状态空间微分方程，与 MIT 18.06 / 18.03 高度互补）
> - **实验与仿真工具栈**：Python（`Jupyter` / `NumPy` / `SciPy`）+ `ngspice` / `LTspice`（可选配低成本 STM32/ESP32 + 编码器双轮底盘与麦克风模块）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：120–160 小时（16A + 16B 双学期完整序列；若已修完 18.06 与 6.002，抽取系统实验精华仅需 25–35 小时）

## 课程定位：把线性代数、模拟传感前端、信号处理与状态空间控制焊死在同一套真实系统上

在传统本科培养方案里，数学课、电路课、信号处理课和控制课被关在四个互不通气的房间里：大一上学期机械地化简增广矩阵，大二上学期孤立地列基尔霍夫电压方程，直到大三下学期做毕业课题或竞赛时，才第一次发现微弱的传感器电容变化必须先靠开关电容运放电路转化成电压，经模拟抗混叠滤波送进 ADC，最后再喂给最小二乘估计器或状态空间反馈控制器。

加州大学伯克利分校 EECS 系重构的低年级双学期旗舰核心课 **EECS 16A + 16B** 彻底打破了学科藩篱：**绝不为推数学而讲数学，也不为解孤立电阻网而讲电路；每一周引入的新线性代数定理或电路拓扑，都是为了在当周的实验里亲手跑通一台完整的信息物理设备（Information Device）**。客观评价其优缺点：因为一门课同时扛起了线代、电路、信号与控制导论四副担子，部分纯电路技巧（如交流复功率与复杂晶体管多级偏置）不如专修课深，官方每学期逾 20 章的长篇撰写式讲义（Course Notes）阅读量也颇大；但它在**“物理传感器前端 $\leftrightarrow$ 矩阵/状态空间算法联合设计”**上的系统穿透力，在公开课中独树一帜。

## 核心知识图谱与六大端到端系统工程模块

### 第一学期（EECS 16A）：线性代数 × 模拟传感读出电路 × 逆问题信号恢复

1. **计算单像素断层成像（Computational Imaging & Mask Conditioning）**
   从投影照明掩模矩阵 $H$ 与单颗光电二极管读数 $\mathbf{y} = H\mathbf{x} + \mathbf{w}$ 切入高斯消元、列空间张成、满秩可逆性与矩阵条件数——让你亲眼看到：逐像素打光扫描虽然对应单位阵 $I$，但在固定读出热噪声下信噪比极差；换用正交哈达玛（Hadamard）多像素编码掩模求逆后，重构图像噪点立刻大幅消退！
2. **电阻与电容式多点触控屏前端（Touchscreen Charge-Sharing Readout）**
   运用节点电压法、戴维南等效与**开关电容电荷守恒重分配（Switched-Capacitor Charge Sharing）**及运放跨阻/电荷积分拓扑，把手指靠近屏幕引起的飞法（$\text{fF}$）级互电容微变精确转化为高信噪比模拟电压——直接为日后学习 SAR ADC 电荷再分配 DAC 与 MEMS 电容读出打下扎实物理直觉。
3. **声学 / GPS 伪随机码室内定位（Gold-Code Matched Filtering & Least Squares）**
   引入向量内积、循环互相关匹配滤波（伪随机正交 Gold 码抗多用户干扰）与超定最小二乘投影 $\hat{\mathbf{x}} = (A^T A)^{-1} A^T \mathbf{b}$ 及正交匹配追踪（OMP），在强环境噪声下从多信标到达时间差（TDOA）精确解算接收端空间三维坐标。

### 第二学期（EECS 16B）：微分方程 × CMOS 动态与滤波 × SVD 降维 × 状态空间反馈控制

16B 引入时间演化与闭环反馈，所有模块最终汇聚为一辆**能听懂实时语音指令并闭环直线/弯道巡航的轮式机器人（SIXTRAC）**：

1. **CMOS 逻辑门 `RC` 开关瞬态、相量频响与模拟有源前端滤波**
   从一阶/二阶常微分方程推导 CMOS 反相器驱动长互连线的延迟与动态功耗，衔接复指数相量（Phasors）、Bode 幅相图与驻极体麦克风多级运放带通抗混叠滤波器设计。
2. **数据驱动系统辨识（System ID）、可控性、雅可比线性化与 LQR 最优状态反馈**
   真实双轮小车左右电机存在摩擦与死区不对称，开环给相同占空比必然跑成歪弧线。课程带你采集光电编码器实测数据，用最小二乘法辨识离散状态方程 $\mathbf{x}[k+1] = A\mathbf{x}[k] + B\mathbf{u}[k]$，检验可控性矩阵 $\mathcal{C} = [B, AB, \dots, A^{n-1}B]$ 满秩条件，并通过极点配置与线性二次型调节器（LQR）将跑偏误差牢牢锁死。
3. **奇异值分解（SVD）、主成分分析（PCA）与嵌入式实时语音指令分类**
   对麦克风模拟链路采集的语音帧做 DFT 频谱变换后，利用 **SVD / PCA** 将上千维声谱向量投影到前 2–3 个主奇异向量构成的低维特征子空间，在资源受限微控制器上实现稳健的语音导航指令识别。

## 模拟前端与系统控制常见深坑

!!! warning "避坑指南：开关电容绝不能按串联电压平均硬算、不可控模态强行配极点导致驱动饱和"
    1. **开关电容闭合瞬间的“电荷守恒 vs. 能量丢失”陷阱**：两颗初始电压不同的电容 $C_1(V_1)$ 与 $C_2(V_2)$ 通过模拟开关直接并联达到稳态时，**守恒的是孤立节点总电荷 $Q_{\text{tot}} = C_1 V_1 + C_2 V_2 = (C_1 + C_2) V_{\text{final}}$，而不是电容总储能**！损失掉的能量 $\Delta E = \frac{1}{2}\frac{C_1 C_2}{C_1 + C_2}(V_1 - V_2)^2$ 无论导通电阻 $R_{\text{on}}$ 多小，都会 100% 在开关沟道电阻上以焦耳热耗散掉；若节点同时还挂着运放虚地，则电荷会全部被抽吸转移进反馈积分电容 $C_F$（$\Delta V_{\text{out}} = -\frac{C_{\text{sense}}}{C_F} V_{\text{drive}}$），从而完全免疫输入端对地寄生电容的衰减！
    2. **系统辨识激励不足或近似不可控时暴力极点配置引发 PWM 满幅振荡**：在 16B 小车控制实验中，如果把闭环特征值硬推到离原点过近（企图一拍消除全部偏差），计算出的反馈增益矩阵 $K$ 会巨大无比，轻微的编码器量化抖动就会让电机 PWM 瞬间在 `0%` 与 `100%` 之间剧烈打满饱和（Actuator Saturation），反而破坏线性化假设导致小车蛇行失控。

!!! tip "自学者无伯克利实验箱的零门槛复现方案"
    16A 的压缩成像、GPS 伪随机码定位以及 16B 的 SVD 语音分类与小车离散状态空间仿真器，在官方 Jupyter Notebook 包里全部支持 **100% 纯 Python 本地运行**（语音实验直接调笔记本自带麦克风录音即可）！触控开关电容读出与麦克风有源滤波器直接用 `ngspice` / `LTspice` 验证；若手头有一台百元级 ESP32/STM32 编码器两轮小车，把你在 Python 里辨识并算出的状态反馈增益 $K$ 写进 10 行定时器中断 C 代码就能在地板上实测跑直线。

## Python 跨界联合实验：开关电容电荷积分器寄生免疫验证与 16B 双轮小车状态反馈闭环纠偏

运行下面这段约 35 行的 Python 脚本，前半段定量验证为什么**运放电荷积分读出拓扑**相比普通无源电容分压能在存在 $20\text{ pF}$ 走线杂散电容时依然无衰减读出 $50\text{ fF}$ 触控电容变化；后半段复现 16B 双轮差速小车存在左右轮工艺失配时的开环跑偏与闭环极点配置纠偏全过程：

```python
import numpy as np
from scipy import signal

# 1. EECS 16A 电容触控读出对比: 无源电荷共享分压 vs 运放虚地电荷积分器 (存在 C_par = 20 pF 焊盘走线寄生电容)
V_dd = 3.3
C_s0, dC_touch = 1.0e-12, -50.0e-15   # 基准互电容 1.0 pF, 手指触摸引起 50 fF 电容减小
C_ref, C_f, C_par = 1.0e-12, 0.5e-12, 20.0e-12

# 无源电荷共享被 C_par 严重吞噬; 而运放虚地 (v_- = 0V) 让 C_par 两端始终为 0V 不吸取任何信号电荷!
dv_passive = V_dd * ((C_s0 + dC_touch) / (C_s0 + dC_touch + C_ref + C_par) - C_s0 / (C_s0 + C_ref + C_par))
dv_charge_amp = -(dC_touch / C_f) * V_dd
print(f"50 fF 触控微变 -> 无源分压输出变化: {dv_passive*1e3:+.2f} mV | 运放虚地电荷放大器输出变化: {dv_charge_amp*1e3:+.1f} mV")

# 2. EECS 16B 双轮小车 (SIXTRAC) 状态空间闭环纠偏: 状态 x = [左右轮累计里程差 delta_s, 偏航角速度近似差 v_diff]^T
# 左右电机存在 12% 增益不对称导致开环跑偏; 设计离散极点配置 u[k] = u_nom - K * x[k] 锁死直线轨迹
A = np.array([[1.0, 0.05], [0.0, 0.78]])
B = np.array([[0.002], [0.12]])
ctrb_rank = np.linalg.matrix_rank(np.hstack([B, A @ B]))
res_place = signal.place_poles(A, B, np.array([0.65, 0.70]))
K = res_place.gain_matrix

x_open, x_closed = np.array([0.02, 0.0]), np.array([0.02, 0.0])  # 初始存在 2 cm 轨迹偏差 + 持续电机失配扰动 d
mismatch_disturb = np.array([0.0, 0.015])
for _ in range(40):
    x_open = A @ x_open + mismatch_disturb
    u_fb = -K @ x_closed
    x_closed = A @ x_closed + B @ u_fb + mismatch_disturb

print(f"可控性矩阵秩 = {ctrb_rank} | 状态反馈增益 K = {np.round(K, 3)}")
print(f"巡航 2 秒后横向跑偏误差 -> 开环失配发散: {x_open[0]*100:6.2f} cm | 闭环状态反馈锁死: {x_closed[0]*100:5.2f} cm")
```

## 公开资源与配套参考仓库

- **UC Berkeley EECS 16A 官方课程主页（公开全套 20+ 章教科书级 Course Notes PDF、讨论课练习、历年真题与 Jupyter 实验包）**：<https://eecs16a.org/>
- **UC Berkeley EECS 16B 官方课程主页（公开全套状态空间、电路频响与 SVD/PCA 讲义、考卷与 SIXTRAC 实验代码）**：<https://eecs16b.org/>
- **双学期结构化学习笔记、推导解析与 Python/SPICE 实验代码参考仓库**：<https://github.com/appleweiping/ucb-ee16ab>
- **开源科学计算与仿真工具**：Python `SciPy` / `Jupyter` 生态（<https://scipy.org/>）与 `ngspice`（<https://ngspice.sourceforge.io/>）。
