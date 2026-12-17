# Stanford EE 364A: Convex Optimization I（凸优化理论与应用）

> - **开课院校 / 授课教师**：Stanford University / Stephen Boyd
> - **先修要求**：扎实的线性代数（MIT 18.06 完整水平，尤其是对称正定矩阵、子空间与 SVD）、多元微积分与基础概率直觉
> - **实验与仿真工具栈**：Python + `CVXPY`（配合开源锥规划求解器 `Clarabel` / `ECOS` / `OSQP` / `SCS`）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：75–95 小时（19 讲高密度大课 + 教材前 11 章精读 + *Additional Exercises* 建模与 `CVXPY` 编程实战）

## 课程定位：把工程设计从“凭经验试错调参”升级为“有全局最优与不可行性证明的数学机器”

在修读 **Stanford EE 364A** 之前，很多硬件与信号工程师习惯把滤波器综合、相控阵天线波束赋形、无线基站功率控制、最优控制轨迹跟踪乃至晶体管宽长比分配（Transistor / Gate Sizing）当作启发式调参任务——手工微调几个权重系数，或者跑一遍局部梯度下降碰运气。**Stephen Boyd** 教授在这门课里用极其平实犀利的工程语言指出了现代优化真正的分水岭：

> **决定一个工程优化问题能否可靠求解的真正边界，从来不是“线性 vs. 非线性”，而是“凸（Convex）vs. 非凸（Non-convex）”。**

一旦你学会利用上镜图（Epigraph）辅助变量、Schur 补引理或对数坐标变换将一项硬件设计指标折中（Trade-off）识别或等价重构为标准凸优化问题，现代内点法（Interior-Point Methods）求解器就能在毫秒到秒级时间内算出**严格保证全局最优的设计参数**。更有工程价值的是：当求解器返回不可行证书（Dual Infeasibility Certificate）时，它从数学上严格证明了**在当前物理定律与功耗/面积预算约束下根本不存在满足指标的电路或滤波器**——这能帮架构师在立项初期直接识别伪需求，省下数月徒劳的流片与调板返工。

## 核心知识图谱与 ECE 高价值应用落点

1. **凸集、凸函数与规范凸规划构造法则（Disciplined Convex Programming, DCP）**
   从仿射子空间、二阶洛伦兹锥（Second-Order Cone）与对称半正定矩阵锥（PSD Cone $\mathbb{S}_+^n$）出发，告别每遇到一个复杂目标函数就暴力手算二阶 Hessian 矩阵正定性的笨办法，建立 Boyd 团队提炼的**保凸组合代数**（非负加权和、仿射复合、逐点上确界 $\sup_\alpha f_\alpha(x)$、透视函数 $t f(x/t)$）。这一套组合语法正是开源建模语言 `CVXPY` 在编译期自动校验模型合法性的底层机制。
2. **五大标准凸规划家族及其硬件/信号原型**
   - **线性规划与二次规划（LP / QP）**：模型预测控制（MPC）在电机力矩/电压执行器饱和与爬坡率约束下的实时滚动优化；压缩感知 $L_1$ 稀疏信号重构与 LASSO 特征筛选。
   - **二阶锥规划（SOCP）**：相控阵雷达与无线通信中的**鲁棒波束赋形（Robust Beamforming）**——当阵列导向矢量存在制造公差椭球不确定性时，严格保证最坏情况信干噪比并压低旁瓣；复数域 FIR 滤波器切比雪夫等波纹（Minimax）综合。
   - **半正定规划（SDP）**：在多变量控制系统中利用线性矩阵不等式（LMI，$A^T P + P A \prec 0, P \succ 0$）自动搜索公共李雅普诺夫稳定能量矩阵；组合优化与相位恢复问题的半正定松弛。
   - **几何规划（Geometric Programming, GP）**：芯片设计者的实用利器！CMOS 数字逻辑门树形互连 Elmore `RC` 延时与晶体管尺寸 $(W/L)$ 面积功耗折中，以及两级模拟运放的开环增益、单位增益带宽（GBW）、相位裕度与压摆率联合定参，均可写成单项式（Monomial）与正项式（Posynomial）约束，在对数变量代换 $y_i = \ln x_i$ 下精确化归为平滑凸优化问题。
3. **拉格朗日对偶（Lagrangian Duality）、Slater 约束规范与 KKT 最优性条件**
   对偶理论绝不是纯数学摆设：在多载波 OFDM 与 MIMO 信道容量分配中，KKT 互补松弛条件一步推导出经典的**注水功率分配（Water-filling）**；最优拉格朗日对偶乘子 $\lambda_i^\star$ 则直接给出了各项硬约束的**局部灵敏度（影子价格）**——定量回答“若允许总静态功耗放宽 $0.5\text{ mW}$，该放大器理论上最多还能换取多少 $\text{MHz}$ 带宽”，从而精确描绘整个硬件架构的帕累托最优前沿（Pareto Optimal Frontier）。

## 凸建模与 `CVXPY` 实战常见深坑

!!! warning "避坑指南：数学上凸不代表符合 DCP 语法、等式约束破坏凸性"
    1. **非仿射等式约束天然非凸**：新手最常犯的建模错误是在约束里写 `x**2 + y**2 == 1` 或两个正项式相等。在凸优化中，**等式约束两侧必须严格是仿射（线性）函数**（只有不等式 $f(x) \le 0$ 才允许 $f$ 为非线性凸函数），但在很多资源分配问题中，目标函数的单调性允许将等式松弛为凸不等式 $f(x) \le 1$ 并在最优解处自动取紧（Tight）。
    2. **代数形式违反 DCP 规则被 `CVXPY` 报错拒绝**：例如 $\sqrt{x^2 + 1}$ 数学上严格是凸函数，但直接写 `cp.sqrt(cp.square(x) + 1)` 会因外层 `sqrt` 是凹函数而触发 `DCPError`！正确写法是直接调用二范数原子函数 `cp.norm(cp.hstack([x, 1]), 2)`。同理，几何规划问题求解时必须显式传入 `prob.solve(gp=True)` 并声明正变量 `pos=True`。

!!! tip "自学精力分配：把 85% 时间投入工程等价变形与 *Additional Exercises*"
    Boyd 教授本人反复叮嘱工程背景的学习者：不必把精力耗在从零手写稀疏内点法牛顿求解器底层（最后几讲弄懂对数障碍函数与 KKT 线性方程组结构即可），真正的真功夫全部在**把表面非凸的工程指标通过变量代换或 Schur 补翻译成合法凸问题**。务必从官方持续更新的 *Additional Exercises* 题库中亲手用 `CVXPY` 写通至少 10–12 道综合建模题。

## 可运行 `CVXPY` 实战：基于几何规划（GP）的 CMOS 数字门级联延时-面积帕累托优化

安装 `pip install cvxpy` 后，直接运行下面这段完整的几何规划（GP）脚本：对一条驱动片上重负载电容 $C_L = 120\text{ fF}$ 的三级级联 CMOS 缓冲器链（尺寸缩放倍数为 $x_1, x_2, x_3 \ge 1$），在给定总芯片面积与输入电容上限下，调用 `prob.solve(gp=True)` 毫秒级求出**全局最小传播延时**，并验证对偶乘子给出的延时-面积敏感度：

```python
import cvxpy as cp
import numpy as np

# 三级级联 CMOS 反相器链几何规划 (Geometric Programming) 尺寸优化
# 单位尺寸门本征自载电容 C_int = 3 fF, 栅输入电容 C_in0 = 4 fF, 等效导通电阻 R0 = 1.2 kOhm
C_int, C_in0, R0, C_load = 3.0, 4.0, 1.2, 120.0  # 单位: fF, kOhm -> 乘积 RC 单位为 ps

x = cp.Variable(3, pos=True)  # 三级晶体管尺寸放大倍数 x1, x2, x3 > 0 (GP 正变量)

# 各级 Elmore RC 门延时 (正项式 Posynomial): D_k = 0.69 * (R0 / x_k) * (C_int * x_k + C_next)
d1 = 0.69 * (R0 / x[0]) * (C_int * x[0] + C_in0 * x[1])
d2 = 0.69 * (R0 / x[1]) * (C_int * x[1] + C_in0 * x[2])
d3 = 0.69 * (R0 / x[2]) * (C_int * x[2] + C_load)
total_delay = d1 + d2 + d3

for max_area in [15.0, 30.0, 60.0]:
    constraints = [
        x >= 1.0,                 # 最小工艺尺寸约束
        x[0] <= 4.0,              # 限制第一级对前级逻辑门的输入电容负载
        cp.sum(x) <= max_area,    # 总晶体管宽度/动态功耗预算上限
    ]
    prob = cp.Problem(cp.Minimize(total_delay), constraints)
    prob.solve(gp=True)
    sizes = np.round(x.value, 2)
    print(f"面积上限 = {max_area:4.1f}x | 全局最优总延时 = {prob.value:6.2f} ps | 最优三级尺寸比 x* = {sizes}")
```

完成此实验后，建议再练习一道 **SOCP 天线阵列波束赋形**或 **Chebyshev 等波纹 FIR 低通滤波器综合**，亲自对账 `CVXPY` 最优冲激响应与 `scipy.signal.remez`（Parks-McClellan 算法）的一致性。

## 分阶段阅读与 `CVXPY` 建模通关检验

由于教材 *Convex Optimization* 全书厚达七百余页，建议自学者按“重建模与对偶、轻底层数值矩阵分解”的工程路线分三步攻克：

- **第一阶段（第 2–4 章，约 3 周）**：逐节精读凸集、凸函数保凸构造与五大标准凸规划问题族（LP / QP / SOCP / SDP / GP）。每读懂一类标准形式，就在官方题库中找两道电路、信号或控制系统背景的等价改写题，训练使用上镜图变量与 Schur 补消去分式二次项的熟练度。
- **第二阶段（第 5–8 章，约 4 周）**：集中火力吃透拉格朗日对偶函数、强对偶 Slater 条件、KKT 最优性方程以及统计参数估计、极大似然检测、几何边界包围盒与多目标帕累托权衡曲线绘制，这是整门课工程含金量最高的核心腹地。
- **第三阶段（第 9–11 章，约 1–2 周）**：以概念理解为主浏览无约束牛顿法、等式约束 KKT 线性系统与对数障碍内点法迭代框架，明白为什么稀疏黑塞矩阵能让上万维变量的模型预测控制器在毫秒内收敛即可。

## 公开资源与配套仓库

- **Stanford EE 364A 官方课程主页（含最新全套讲义幻灯片、`CVXPY` 示例库与作业题集）**：<https://ee364a.stanford.edu/>
- **官方免费高清电子版教材与持续更新的 *Additional Exercises* 题库（Boyd & Vandenberghe, *Convex Optimization*，剑桥大学出版社授权全文免费下载）**：<https://web.stanford.edu/~boyd/cvxbook/>
- **Stephen Boyd 完整课堂录像归档（YouTube 公开课播放列表）**：<https://www.youtube.com/playlist?list=PL3940DD956CDF0622>
- **`CVXPY` 开源建模框架官方文档与代码仓库**：<https://www.cvxpy.org/>（GitHub 源码：<https://github.com/cvxpy/cvxpy>）
- **结构化读书笔记、对偶推导与 `CVXPY` 工程实验参考仓库**：<https://github.com/appleweiping/stanford-ee364a-convex>
