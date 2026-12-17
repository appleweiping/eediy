# UCLA EC ENGR 115A & 115B: Electronics I & II（拉扎维模拟电子学与模拟集成电路导论）

> - **开课院校 / 授课教师**：UCLA / Behzad Razavi
> - **先修要求**：电路分析与小信号线性化基础（MIT 6.002 + Georgia Tech ECE 2040 戴维南受控源分析基本功）
> - **实验与仿真工具栈**：`LTspice` 或 `ngspice`（建议后期无缝切入 `xschem` + `SkyWater SKY130` 开源工艺库跑真实 BSIM4 晶体管）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：90–120 小时（Electronics 1 共 43 讲 + Electronics 2 共 46 讲完整板书录像 + 章节电路推导与 SPICE 仿真）

## 全球模拟 IC 工程师共同的“启蒙祖师爷”：一眼看穿电路阻抗的艺术

在模拟集成电路界，**Behzad Razavi（拉扎维）** 的名字几乎无需多言。但国内许多高校拿他那本著名的紫色精装书 *Design of Analog CMOS Integrated Circuits* 当本科第一门模电课讲，往往让初学者直接被乱如麻的小信号微变等效电路淹没——因为缺少了他在 UCLA 本科亲自执教的前置双部曲 **EC ENGR 115A（Electronics I）与 115B（Electronics II）** 的思维锻造！

这套完整公开在 YouTube 上的近 90 讲纯手写板书录像，是全世界模拟电路教学无可争议的巅峰之作。Razavi 最令人叹服的绝活，不是把晶体管替换成 `g_m v_gs` 和 `r_o` 后去硬解四阶基尔霍夫方程组（他在课堂上反复告诫：**凡是超过三行 KCL 才能算出来的增益，你在设计时也根本没法洞察该调哪颗管子！**），而是教你练就**“检查法（Analysis by Inspection）”**——站在电路的任意一个节点往上看、往下看，三秒钟内报出等效戴维南阻抗（源极看进去是 `1/g_m`，带源极退化电阻漏极看出去翻倍为 `≈ g_m r_o R_S`），然后直接用 `A_v = -G_m · R_out` 一眼写出整级电压增益！

## 双部曲核心知识脉络

### Electronics I（EC ENGR 115A）：从半导体物理直觉到单级放大器基石

1. **PN 结物理、耗尽层电容与二极管大/小信号电路**
   不堆砌晦涩量子力学，而是用漂移（Drift）与扩散（Diffusion）动平衡讲透内建电势、反向偏置变容二极管（Varactor，射频压控振荡器 VCO 调谐核心元件）以及整流/稳压动态响应。
2. **双极型晶体管（BJT）与 MOSFET 器件级对偶建模**
   同时精讲 BJT（指数跨导 `g_m = I_C / V_T`，跨导效率极高但存在基极电流与饱和深存储）与 MOSFET（平方律近似、沟道长度调制 `λ` 与体效应 `γ`）。这种双器件对照视角让你立刻明白为什么精密带隙基准和极低噪声前端偏爱双极结构，而低功耗高集成轨到轨开关与混合信号芯片属于 CMOS 的天下。
3. **三大基本放大组态：共源/共射（CS/CE）、共栅/共基（CG/CB）、源极/射极跟随器（CD/CC）**
   彻底建立输入阻抗、输出阻抗、电压增益与摆幅裕度（Headroom）的四维折中直觉：为什么电压缓冲要用源随器，电流缓冲与宽带低输入阻抗匹配要用共栅极，而高增益主放大要靠共源极。

### Electronics II（EC ENGR 115B）：真正迈进现代模拟集成电路（IC）大门

1. **共源共栅（Cascode）结构与有源电流镜（Current Mirrors）**
   揭开片上集成电路没法做大电阻时如何凭空造出 `60–80 dB` 高增益的秘密：利用 Cascode 电流屏蔽效应将输出阻抗从 `r_o` 暴力抬升至 `g_m r_o²`，同时对比基本电流镜与低压共源共栅电流镜的复制精度与最小合规电压（Compliance Voltage）。
2. **差分对（Differential Pairs）与有源负载单端转换**
   为什么现代芯片里几乎所有放大器都是差分的？深入分析电源纹波与衬底共模噪声抑制、半电路法（Half-Circuit Lemma）适用边界、尾电流源有限阻抗引起的共模转差模误差（CMRR 恶化机制）以及有源电流镜将双端差分电流无损折叠为单端高增益电压输出的精妙对称性。
3. **密勒效应（Miller Effect）、高频零极点分裂与负反馈稳定性**
   栅漏交叠电容 `C_gd` 被跨级负增益放大 `(1 + |A_v|)` 倍吞噬输入带宽，同时前馈路径产生讨厌的**右半平面（RHP）零点**拖垮相位裕度！课程后半段系统拆解两级放大器密勒补偿引发的**极点分裂（Pole Splitting）**、调零电阻消除右半平面零点的技巧，以及四大反馈拓扑对输入/输出阻抗的改造法则。

## 公开资源与三大经典教材黄金组合

- **Behzad Razavi — *Electronics 1* 官方完整高清课堂录像列表（YouTube，共 43 讲）**：<https://www.youtube.com/playlist?list=PLyYrySVqmyVPzvVlPW-TTzHhNWg1J_0LU>
- **Behzad Razavi — *Electronics 2* 官方完整高清课堂录像列表（YouTube，共 46 讲）**：<https://www.youtube.com/playlist?list=PLyYrySVqmyVOfdd75W37JW7232r2f3-2C>
- **UCLA 通信电路实验室（Prof. Behzad Razavi 主页）**：<https://www.seas.ucla.edu/brweb/>
- **教材进阶三连跳**：
  1. **同步主教材**：Behzad Razavi, *Fundamentals of Microelectronics*（第 3 版，与上述 89 讲视频逐节完全对应，例题密度与可读性极佳）；
  2. **广度查漏参考**：Adel S. Sedra & Kenneth C. Smith, *Microelectronic Circuits*（第 8 版，分立运放与双极/MOS 混合习题库极为庞大）；
  3. **无缝晋级模拟 CMOS IC 圣经**：刷完 Electronics 2 最后一讲，直接打开 Razavi 的 *Design of Analog CMOS Integrated Circuits*（第 2 版，即名震江湖的“拉扎维紫皮书”）——你会惊喜地发现前 10 章几乎已经全在你的掌控之中，可以直接向折叠共源共栅运放、噪声预算、带隙基准和锁相环发起冲锋！

## 自学实战建议

- **合上视频默画小信号路径**：Razavi 板书推导极其丝滑，最容易给人一种“模拟电路真简单”的错觉。每看完 3 讲，务必拿出一张白纸，不画小信号等效图，直接在原始晶体管原理图上用箭头标出交流信号电流流向、各节点对地阻抗和主极点 `R_node · C_node` 估算式。
- **在 `ngspice` / `LTspice` 里验证极点分裂**：亲手搭一个五管有源负载差分对 + 共源输出级的两级 CMOS 运放，在未加密勒补偿电容 `C_C` 前跑环路稳定性看振荡，逐步增大 `C_C` 观察第一极点向低频移动而输出第二极点被推向高频 `g_m2 / C_L` 的全过程，再串入 `R_z = 1 / g_m2` 亲眼见证右半平面零点消失、相位裕度跃升至 `60°` 以上！
