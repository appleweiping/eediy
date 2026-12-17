# Stanford EE 364A: Convex Optimization I（凸优化）

> - **开课院校 / 授课教师**：Stanford University / Stephen Boyd
> - **先修要求**：扎实的线性代数（MIT 18.06 满血水平，尤其是对称正定矩阵与 SVD）、多变量微积分与基础概率思维
> - **实验与仿真工具栈**：Python + `CVXPY`（配合开源求解器 `Clarabel` / `ECOS` / `OSQP` / `SCS`）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：75–95 小时（19 讲高密度大课 + 教材精读 + *Additional Exercises* 建模与 `CVXPY` 编程实战）

## 把工程设计从“凭经验调参”升维成“有全局最优保证的数学机器”

正如岩石力学在 19 世纪以前靠工匠经验试错，当代仍有大量工程师把滤波器综合、天线方向图赋形、蜂窝基站功率控制、最优控制轨迹规划乃至模拟/数字晶体管尺寸分配（Circuit Sizing）当成盲目的启发式凑参数。**Stephen Boyd** 在斯坦福开设的传奇名课 **EE 364A** 彻底重塑了现代电子工程、控制、信号处理与机器学习的方法论边界：

> **真正的分水岭不是“线性 vs. 非线性”，而是“凸（Convex）vs. 非凸（Non-convex）”。**

一旦你学会将一项看似棘手的硬件或算法指标折中（Trade-off）识别、等价变换（如几何规划对数换元、Schur 补引理、上镜图 Epigraph 松弛）为标准凸优化问题，现代内点法（Interior-Point Methods）就能在毫秒到秒级时间内给出**无可争议的全局最优解**；更震撼的是，当求解器报告无解（Infeasible）时，对偶证书（Dual Certificate）能从数学上证明：**不是你参数没调好，而是物理定律和给定的功耗/带宽约束下根本造不出这样的电路或滤波器**——直接为你省下几个月徒劳的流片与调板试错。

## 核心知识图谱与 ECE 杀手级应用

1. **凸集、凸函数与保凸运算（Disciplined Convex Programming, DCP）**
   从仿射集、半空间、二阶锥（Second-Order Cone）与半正定矩阵锥（PSD Cone `S₊ⁿ`）出发，告别逐题求二阶 Hessian 矩阵的笨办法，掌握 Boyd 首创的**保凸构造法则**（逐点上确界、仿射复合、透视函数 `t f(x/t)`）。这一套组合语法正是 `CVXPY` 编译器自动校验问题凸性的底层逻辑。
2. **标准凸优化家族：LP / QP / QCQP / SOCP / SDP / GP**
   - **线性规划与二次规划（LP / QP）**：模型预测控制（MPC）执行器饱和约束下的最优跟踪、L1 稀疏压缩感知信号重构。
   - **二阶锥规划（SOCP）**：鲁棒波束赋形（Robust Beamforming，当天线阵列导向矢量存在误差球不确定性时保证最坏情况信干噪比）、FIR 复域滤波器最大纹波（Minimax Chebyshev）逼近设计。
   - **半正定规划（SDP）**：利用线性矩阵不等式（LMI）自动寻找多变量控制系统的公共李雅普诺夫稳定矩阵 `P ≻ 0`，以及相位恢复与组合优化的半正定松弛。
   - **几何规划（Geometric Programming, GP）**：电子工程师的私藏利器！数字逻辑门 `RC` 树形互连延迟与晶体管宽长比 `(W/L)` 功耗面积折中、CMOS 两级运放的带宽-增益-面积联合优化，在对数坐标变换 `y_i = log(x_i)` 下天然化归为凸问题。
3. **拉格朗日对偶（Lagrangian Duality）、Slater 条件与 KKT 最优性条件**
   对偶绝不只是代数游戏：在多载波 OFDM / MIMO 无线通信功率分配中，KKT 条件直接长出了鼎鼎大名的**注水算法（Water-filling）**；拉格朗日乘子 `λ*` 精确给出了**影子价格（Shadow Price）**——例如“若允许功耗预算放宽 1 mW，放大器单位增益带宽理论上最多能提升多少 MHz”，一步画出整个硬件架构的帕累托最优前沿（Pareto Frontier）。

## 公开资源与配套仓库

- **Stanford EE 364A 官方主页（含最新讲义 Slides、`CVXPY` 入门笔记本与最新作业集）**：<https://ee364a.stanford.edu/>
- **官方免费电子版教材与持续更新的 *Additional Exercises* 题库（Boyd & Vandenberghe, *Convex Optimization*）**：<https://web.stanford.edu/~boyd/cvxbook/>
- **Stephen Boyd 完整课堂录像（YouTube 官方公开列表）**：<https://www.youtube.com/playlist?list=PL3940DD956CDF0622>
- **CVXPY 官方文档与工程示例库**：<https://www.cvxpy.org/>
- **结构化读书笔记、推导与 `CVXPY` 工程建模实验参考仓库**：<https://github.com/appleweiping/stanford-ee364a-convex>

## 自学实战建议：重建模、轻自写求解器

Boyd 在第一堂课就挑明立场：除非你专门研究数值优化底层算法，否则**90% 的精力应当花在“如何把真实工程问题翻译并等价变形为 DCP 合法的凸问题”**，至于最后十讲的内点法牛顿步实现，懂清楚障碍函数（Barrier Method）与 KKT 矩阵求逆规模即可。

建议自学者从官方 *Additional Exercises* 中挑选至少 **12 道带代码数据的工程综合题**，全部用 Python `CVXPY` 打通：

1. **FIR 低通/带通滤波器最优等波纹综合**：在给定时域冲激响应阶数 `N` 与通带纹波上限下，用 `CVXPY` 最小化阻带峰值衰减，并对比传统窗函数法与 Parks-McClellan 算法。
2. **多用户无线链路功率控制或电路Elmore延迟门尺寸优化（GP 模式 `problem.solve(gp=True)`）**：扫描不同总功耗预算约束，绘制“最小最坏路径延迟 vs. 总动态功耗”的精确帕累托折中曲线。
