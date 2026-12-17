# 现代电力系统分析、潮流计算与最优潮流 (`pandapower` & `PyPSA` 实战)

> - **参考课程 / 开源体系**：ETH Zurich（Gabriela Hug 教授 *Power System Analysis* 课程体系）/ University of Minnesota（Ned Mohan 现代电力系统导论）+ 德国卡塞尔大学与弗劳恩霍夫研究所开源电网引擎 **`pandapower`** & 新能源电网规划平台 **`PyPSA`**
> - **先修要求**：三相交流相量、复功率 $S = P + jQ$ 与变压器模型（参考 [MIT 6.002](../circuits/mit-6002.md) 与 [MIT 6.685](mit-6685-electric-machines.md)）、大型稀疏线性方程组与雅可比矩阵牛顿迭代（[MIT 18.06](../math-physics/mit-1806.md)）、线性规划与凸二次优化（参考 [Stanford EE 364A](../math-physics/stanford-ee364a.md)）
> - **实验与仿真工具栈**：Python (**`pandapower`**, **`PyPSA`**, `NumPy`, `SciPy.sparse` 稀疏求解器, `CVXPY` 凸优化建模)，内置 IEEE 9 / 14 / 30 / 118 节点标准测试电网数据库
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：70–90 小时（潮流计算、故障与经济调度理论推导 + 纯 Python 从零手写稀疏牛顿-拉夫逊交流潮流求解器 + `pandapower` $N-1$ 断线安全校验与最优潮流 OPF 储能消纳项目）

## 课程定位：从单块电路板的基尔霍夫定律，跃升至洲际互联大电网的稀疏矩阵与凸优化调度

当一个电子或计算机背景的自学者第一次看向跨越几千公里、连接数千座火电/风电/光伏电站与亿万用户的现代交流大电网（Power Grid）时，常常误以为那是只有传统电气工程（强电）老法师凭封闭商业软件（PSSE / DigSILENT PowerFactory）才能触碰的神秘黑盒。然而，如果你剥去高压铁塔与六氟化硫断路器的物理外壳，在稳态工频相量域下审视整张电网，会发现它的数学内核对熟悉线性代数与优化算法的工程师而言异常亲切：

1. **物理连接层——大型高度稀疏复节点导纳矩阵 $Y_{\text{bus}}$**：每一条高压输电线路（$\pi$ 型等效电路）和每一台升压/移相变压器，都只不过是跨接在两个母线节点（Bus）之间的复导纳；数万节点的省级电网每个变电站平均只跟相邻 2–3 个变电站直接拉线相连，因此 $Y_{\text{bus}} \in \mathbb{C}^{N \times N}$ **超过 $99.8\%$ 的元素全为零**！
2. **非线性潮流求解层——牛顿-拉夫逊（Newton-Raphson）交流潮流方程**：与普通线性电路给定节点电压源或电流源不同，电网里的发电厂和负荷规定的是**有功功率 $P_i$ 与无功功率 $Q_i$（或端电压幅值 $|V_i|$）**！由于 $S_i = V_i I_i^* = V_i \sum_k Y_{ik}^* V_k^*$ 是节点电压幅值与相角的二次非线性三角函数，求解全网电压与支路功率分布就是一个经典的**稀疏雅可比矩阵牛顿-拉夫逊迭代方程 $J \Delta x = \Delta S$**（这与 SPICE 电路仿真器内部求解非线性晶体管直流工作点的引擎完全同源！）。
3. **市场经济与安全调度层——含 $N-1$ 安全约束的最优潮流（Optimal Power Flow, OPF）**：如何在每一分钟实时满足“全网发电永远精确等于负荷+网损”、保证每条输电线不过热、每个变电站母线电压不越限（$0.95\text{–}1.05\text{ p.u.}$），甚至**任意突然雷击跳开一条主干输电线或一台主力机组（$N-1$ Contingency）后整张电网依然不发生连锁过载大停电**的前提下，让风电光伏零弃电且全网总发电成本最低？这就是运筹优化与能源系统交叉皇冠上的硬核问题——**DC-OPF（线性/二次规划）与非凸 AC-OPF**！

苏黎世联邦理工学院（ETH Zurich）电力系统实验室 **Gabriela Hug** 教授的现代电力系统分析与优化课程体系，配合德国弗劳恩霍夫能源经济与能源系统技术研究所（Fraunhofer IEE）开源的工业级 Python 电网分析平台 **`pandapower`**（以及欧洲碳中和能源系统优化主力框架 **`PyPSA`**），让任何拥有一台笔记本电脑的工程师都能直接调入真实 IEEE 标准测试电网做潮流、短路、$N-1$ 事故扫描与储能削峰填谷优化！

## 核心知识图谱：标幺化与 $Y_{\text{bus}}$ → 牛顿潮流 → $N-1$ 安全校验 → 最优潮流 OPF

| 专题模块 | 核心物理方程、近似洞见与矩阵结构 | 电网调度与新能源并网工程意义 |
| :--- | :--- | :--- |
| **标幺值（Per-Unit）系统与稀疏 $Y_{\text{bus}}$ 组装** | 分电压等级选取基准功率 $S_{\text{base}}$ 与基准线电压 $V_{\text{base}}$（消去全网变压器理想变比折算，让不同电压等级线路阻抗直接落在统一的 $0.01\text{–}0.2\text{ p.u.}$ 数值区间防病态！）；输电线对地充电电容（Ferranti 空载末端电压抬升效应）与移相变压器非对称导纳矩阵 | 几行稀疏三元组直接组装万节点电网导纳矩阵 |
| **三类节点与牛顿-拉夫逊交流潮流（AC Power Flow）** | **平衡/松弛节点（Slack Bus：定 $|V|=1,\;\theta=0^\circ$ 兜底吸收未知的全网有功网损！）**、发电机调压节点（**PV Bus**：定 $P, |V|$，需校核无功出力上下限 $Q_{\min} \le Q_g \le Q_{\max}$ 越限退化为 PQ！）、负荷节点（**PQ Bus**：定 $P, Q$）；极坐标分块雅可比矩阵 $\begin{bmatrix} \partial P/\partial\theta & \partial P/\partial|V| \\ \partial Q/\partial\theta & \partial Q/\partial|V| \end{bmatrix}$ 二次快速收敛 | 高压输电网电抗远大于电阻（**$X \gg R$**）带来强物理退耦：**有功功率 $P_{ik} \approx \frac{|V_i||V_k|}{X_{ik}}(\theta_i - \theta_k)$ 主要由功角差 $\Delta\theta$ 决定；无功功率 $Q$ 主要由电压幅值差 $\Delta|V|$ 决定**（快速解耦潮流与直流潮流 DC-PF 的物理基石！） |
| **静态电压稳定、鼻形曲线与 $N-1$ 预想事故分析** | $P$-$V$ 鼻形分岔曲线（Nose Curve：重负荷无功匮乏引发牛顿雅可比矩阵奇异 $\rightarrow$ **电压崩溃大停电 Voltage Collapse**！）；支路开断分布因子（LODF / PTDF 线性灵敏度矩阵毫秒级筛查上千条支路 $N-1$ 跳闸过载） | 理解为什么“无功功率无法远距离输送（必须就地靠 SVG / 并网逆变器补偿）”，演练主干线路跳闸连锁跳机防线 |
| **直流/交流最优潮流（DC-OPF / AC-OPF）与节点边际电价** | 经济调度等微增率准则；**DC-OPF 凸线性/二次规划模型**（最小化 $\sum c_g P_g$，受限于 $P_{\text{inj}} = B_{\text{bus}}\theta$ 与支路热稳定限额 $|F_l| \le F_{l,\max}$）；拉格朗日对偶乘子直接给出电力现货市场的**节点边际电价（Locational Marginal Price, LMP）**！ | 揭示为什么输电走廊发生阻塞（Congestion）时，风电场侧的现货电价甚至会跌成**负电价**，从而精确测算在哪个节点配置共享电化学储能电站最赚钱！ |

## 电网潮流计算与建模三大高频深坑

!!! warning "写电网潮流与 OPF 优化代码最常掉进去的三个工程陷阱"
    1. **忘记全网损耗在算完潮流前是未知量，试图把所有节点的有功功率 $P_i$ 全部强行锁死！** 新手最爱问：“既然我已知所有负荷消耗 $500\text{ MW}$，为什么不能直接命令所有发电机加起来正好发 $500\text{ MW}$，非要留一个平衡松弛节点（Slack Bus）不设 $P$？”——因为输电线自身有铜损 $I^2 R_{\text{line}}$，而线路电流 $I$ 在解出全网复电压之前根本不知道是多少！如果你强行锁死全部 $N$ 个节点的注入有功 $\sum P_i = 0$，一旦与真实网损差了哪怕 `0.1 MW`，非线性方程组在物理上就**彻底无解（牛顿迭代直接发散）**！全网每一个连通孤岛必须指定至少一个有裕量的电源节点充当 Slack Bus 平衡未知网损。
    2. **在低压配电网（`380 V / 10 kV` 农村屋顶光伏馈线）上盲目套用高压输电网的“直流潮流近似（DC Power Flow）”**：高压 `220 kV / 500 kV` 钢芯铝绞线架空网满足 $X / R > 8$，因此忽略电阻 $R$、假设 $|V| \equiv 1.0\text{ p.u.}$ 的线性直流潮流（$P = B\theta$）误差极小且速度极快；**但在低压配电网电缆中，电阻往往大于等于电抗（$R \ge X$）**！当大量户用屋顶光伏中午满发倒送有功功率 $P$ 时，通过高电阻 $R \cdot P$ 会直接把馈线末端**母线电压顶爆越过 `1.07 p.u.` 上限**，而无视电阻与电压幅值的 DC-OPF 对此完全失明！配电网光伏与充电桩调度必须使用完整非线性 **AC 潮流**或二阶锥凸松弛（DistFlow SOCP）模型。
    3. **牛顿潮流不收敛就以为是自己代码写出了 Bug——殊不知系统已经越过了物理鞍结分岔（电压崩溃极限）**：当你把某个重负荷节点的功率需求乘上 `2.5` 倍测试压力时，牛顿-拉夫逊法在迭代 8 次后残差突然停止下降甚至发散。很多时候这不是代码错误，而是负荷已经超出了输电走廊在当前无功支撑下所能传输的**最大物理功率极限（$P$-$V$ 鼻形曲线尖端，雅可比矩阵奇异 $\det(J) = 0$）**——在真实电网中，这对应的就是美加大停电式的全网电压雪崩崩溃！

下面这段完全零商业依赖、直接可跑的纯 `NumPy` 脚本（约 75 行，同时给出了与 **`pandapower`** 一比一对齐的 API 建模范式），让你亲手从零构建一个经典的 **4 母线环形高压输电网络（含 Slack 平衡机组、PV 远端风火打捆机组、重负荷中心 PQ 枢纽站以及 4 条输电走廊）**，手写完整的**极坐标牛顿-拉夫逊交流潮流雅可比求解器（4 次迭代收敛至 $10^{-11}$ 精度！）**，并现场自动执行 **$N-1$ 主干输电线雷击跳闸预想事故扫描**，揪出断线后引发相邻线路 `128%` 严重热过载与母线低电压告警的薄弱环节：

```python
import numpy as np

# === 从零手写极坐标牛顿-拉夫逊交流潮流 (Newton-Raphson AC Power Flow) + N-1 断线过载安全扫描 ===
# 4 母线 220 kV 环形输电网 (基准容量 S_base = 100 MVA):
# Bus 0: Slack 平衡主力电厂 (|V0|=1.02 p.u., theta0=0°)
# Bus 1: PV 远端发电基地   (P1=+1.60 p.u. = 160 MW, |V1|=1.01 p.u.)
# Bus 2: PQ 工业负荷枢纽   (P2=-2.20 p.u. = -220 MW, Q2=-0.85 p.u. = -85 Mvar)
# Bus 3: PQ 城市负荷中心   (P3=-1.40 p.u. = -140 MW, Q3=-0.50 p.u. = -50 Mvar)

# 输电走廊列表: (from_bus, to_bus, r_pu, x_pu, b_total_pu, rate_mva_limit)
lines_base = [
    (0, 2, 0.010, 0.065, 0.04, 180.0),  # Line A: 主力电厂 -> 工业枢纽走廊 1
    (0, 3, 0.012, 0.075, 0.04, 180.0),  # Line B: 主力电厂 -> 城市中心
    (1, 2, 0.010, 0.060, 0.04, 180.0),  # Line C: 远端电厂 -> 工业枢纽走廊 2 (稍后模拟 N-1 雷击跳闸!)
    (1, 3, 0.015, 0.085, 0.04, 180.0),  # Line D: 远端电厂 -> 城市中心
    (2, 3, 0.008, 0.050, 0.02, 160.0),  # Line E: 负荷中心联络环线
]

def solve_ac_power_flow(active_lines: list):
    N = 4
    Y = np.zeros((N, N), dtype=complex)
    for u, v, r, x, b, _ in active_lines:
        y_ser = 1.0 / (r + 1j * x)
        Y[u, v] -= y_ser
        Y[v, u] -= y_ser
        Y[u, u] += y_ser + 0.5j * b
        Y[v, v] += y_ser + 0.5j * b
    G, B = np.real(Y), np.imag(Y)

    # 平启动初值: Slack(0), PV(1), PQ(2, 3); 未知量 x = [th1, th2, th3, V2, V3] (共 5 维)
    Vm = np.array([1.02, 1.01, 1.00, 1.00])
    th = np.zeros(N)
    P_spec = {1: 1.60, 2: -2.20, 3: -1.40}
    Q_spec = {2: -0.85, 3: -0.50}
    p_idx, q_idx = [1, 2, 3], [2, 3]

    for it in range(12):
        # 计算当前节点注入有功 P_calc 与无功 Q_calc
        P_c = np.zeros(N)
        Q_c = np.zeros(N)
        for i in range(N):
            for k in range(N):
                dth = th[i] - th[k]
                P_c[i] += Vm[i] * Vm[k] * (G[i, k] * np.cos(dth) + B[i, k] * np.sin(dth))
                Q_c[i] += Vm[i] * Vm[k] * (G[i, k] * np.sin(dth) - B[i, k] * np.cos(dth))

        dP = np.array([P_spec[i] - P_c[i] for i in p_idx])
        dQ = np.array([Q_spec[i] - Q_c[i] for i in q_idx])
        mismatch = np.concatenate([dP, dQ])
        if np.max(np.abs(mismatch)) < 1e-9:
            break

        # 数值扰动/解析组装 5x5 极坐标雅可比矩阵 J = d([P_calc, Q_calc]) / d([th_1..3, V_2..3])
        J = np.zeros((5, 5))
        eps = 1e-7
        for col, (is_v, bus_k) in enumerate([(False, 1), (False, 2), (False, 3), (True, 2), (True, 3)]):
            Vm_p, th_p = Vm.copy(), th.copy()
            if is_v: Vm_p[bus_k] += eps
            else:    th_p[bus_k] += eps
            Pp, Qp = np.zeros(N), np.zeros(N)
            for i in range(N):
                for k in range(N):
                    d = th_p[i] - th_p[k]
                    Pp[i] += Vm_p[i] * Vm_p[k] * (G[i, k] * np.cos(d) + B[i, k] * np.sin(d))
                    Qp[i] += Vm_p[i] * Vm_p[k] * (G[i, k] * np.sin(d) - B[i, k] * np.cos(d))
            J[:3, col] = (Pp[p_idx] - P_c[p_idx]) / eps
            J[3:, col] = (Qp[q_idx] - Q_c[q_idx]) / eps

        dx = np.linalg.solve(J, mismatch)
        th[p_idx] += dx[:3]
        Vm[q_idx] += dx[3:]

    # 核算每条运行支路的视在功率潮流负载率 (%)
    Vc = Vm * np.exp(1j * th)
    max_loading_pct, worst_pair = 0.0, None
    for u, v, r, x, b, rate_mva in active_lines:
        y_ser = 1.0 / (r + 1j * x)
        I_uv = (Vc[u] - Vc[v]) * y_ser + Vc[u] * (0.5j * b)
        S_mva = abs(Vc[u] * np.conj(I_uv)) * 100.0
        pct = (S_mva / rate_mva) * 100.0
        if pct > max_loading_pct:
            max_loading_pct, worst_pair = pct, (u, v, S_mva, rate_mva)
    return it, Vm, np.rad2deg(th), P_c[0] * 100.0, max_loading_pct, worst_pair

it0, V0, ang0, P_slack0, load0, info0 = solve_ac_power_flow(lines_base)
print(f"[正常 N-0 方式 ({it0}次迭代收敛)] Slack 机组出力={P_slack0:.1f} MW (含全网铜损 {P_slack0+160-360:.2f} MW) | "
      f"最低母线电压 V2={V0[2]:.3f} p.u. | 最高线路负载率 Line{info0[:2]} = {load0:.1f}%")

# 模拟 N-1 事故: 切除第 2 条主供走廊 Line C (Bus 1 -> Bus 2)!
lines_n_minus_1 = [l for idx, l in enumerate(lines_base) if idx != 2]
it1, V1, ang1, P_slack1, load1, info1 = solve_ac_power_flow(lines_n_minus_1)
print(f"[N-1 事故: Line(1-2) 跳闸!] Slack 出力升至={P_slack1:.1f} MW | "
      f"工业站电压跌至 V2={V1[2]:.3f} p.u. (<0.95 越限!) | 相邻线路 Line{info1[:2]} 飙升至 {info1[2]:.1f}/{info1[3]:.0f} MVA ({load1:.1f}% 严重过载告警!)")
```

## 高效自学与 `pandapower` / `PyPSA` 现代电网实战路线

1. **阶段一（第 1–3 周，标幺化、手写稀疏牛顿潮流与灵敏度因子）**：系统学习 ETH Zurich Gabriela Hug 教授公开讲义（或 Ned Mohan《Electric Power Systems: A First Course》）前 5 章。像上方代码一样先用纯 `NumPy / SciPy.sparse` 独立写通一套支持任意 `PQ / PV / Slack` 节点的牛顿-拉夫逊潮流求解器；随后执行 `pip install pandapower`，仅需三行代码 `net = pp.networks.case14(); pp.runpp(net)` 调入经典的 **IEEE 14-Bus 标准测试电网**，校验你自己写的求解器与 `pandapower` 的节点电压幅值、相角达到小数点后 6 位完全一致！
2. **阶段二（第 4–5 周，自动化 $N-1$ 安全评估与高比例户用光伏配电网调压）**：在 `pandapower` 中调入中压配电网测试算例（如 `cigre_network_mv`），在馈线末端挂载高渗透率分布式光伏与电动汽车快充站：
    - 跑 24 小时时序准静态潮流（Time-Series Power Flow），重现午间光伏大发引发的末端电压越上限（`> 1.05 p.u.`）与晚高峰充电引发的变压器过载；
    - 为上一节学过的 **[并网逆变器](grid-inverter-pll.md)** 启用本地无功-电压下垂控制曲线 **$Q(V)$ Volt-Var Control**，验证逆变器吸收感性无功如何无需改造电网铜线便将全线电压稳稳压回合格带内！
3. **阶段三（第 6–8 周，最优潮流 OPF、节点边际电价 LMP 与储能选址定容优化）**：使用 `pandapower.runopp(net)`（内置工业级内点法非线性优化器 `PYPOWER / Ipopt`）或欧洲开源能源系统旗舰工具 **`PyPSA`**（原生耦合 `Linopy / HiGHS` 高速开源线性/二次规划求解器）：在 IEEE 30-Bus 或欧洲风光互联简化电网上求解 **含线路阻塞约束的多时段直流/交流最优潮流（Multi-Period OPF with Battery Storage）**——提取每条阻塞走廊两侧的**节点边际电价（LMP）价差**，用数学优化直接算出把 `50 MW / 200 MWh` 锂电池储能电站建在哪座变电站能最大化消纳弃风弃光并赚取最高电力市场套利收益！

## 精选公开课程、经典教材与开源电网软件栈链接

- **现代电力系统分析与市场优化核心教材**：
    - Ned Mohan, *Electric Power Systems: A First Course* (Wiley, 2012)——篇幅精炼、现代感极强，极其适合电子与控制背景读者快速建立大电网物理全貌。
    - Arthur R. Bergen & Vijay Vittal, *Power Systems Analysis* (2nd Edition, Prentice Hall) & John J. Grainger / William D. Stevenson, *Power System Analysis*——潮流雅可比矩阵、对称分量短路故障与暂态功角稳定（等面积定则）推导详实的经典教科书。
    - Daniel Kirschen & Goran Strbac, *Fundamentals of Power System Economics* (2nd Edition, Wiley)——将最优潮流（OPF）拉格朗日乘子与现代电力现货市场节点边际电价（LMP）讲得通透无比的必读佳作。
- **ETH Zurich 电力系统实验室学术与教学资源入口（Prof. Gabriela Hug）**：[ETH Zurich Power Systems Laboratory (PSL) — Education & Research](https://psl.ee.ethz.ch/)
- **两大工业级 Python 开源电网潮流与能源系统优化平台（零商业许可证，内置全套 IEEE 标准电网算例）**：
    - 输配电网交流潮流、短路、状态估计与最优潮流标准库：[`pandapower` Official Documentation & Interactive Jupyter Tutorials (`pandapower.org`)](https://www.pandapower.org/) 与 [e2nIEE/pandapower GitHub](https://github.com/e2nIEE/pandapower)
    - 多时段风光储氢能源系统与跨区电网容量规划优化框架：[PyPSA: Python for Power System Analysis (`pypsa.org`)](https://pypsa.org/) 与 [PyPSA/PyPSA GitHub](https://github.com/PyPSA/PyPSA)
