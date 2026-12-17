# UIUC / CMU VLSI CAD：从逻辑综合到布局布线（VLSI CAD: Logic to Layout）

> - **开课院校 / 授课教师**：伊利诺伊大学厄巴纳-香槟分校（UIUC） & 卡内基梅隆大学（CMU） / Rob A. Rutenbar（EDA 领域经典名师、ACM/IEEE Fellow）
> - **先修要求**：数字逻辑基础、基本数据结构与算法（图遍历 BFS/Dijkstra、哈希表、递归分治）以及基础线性代数（稀疏矩阵求解 $A\mathbf{x}=\mathbf{b}$）
> - **实验与仿真工具栈**：`Python 3`（手写 BDD 布尔引擎、解析二次布局器与迷宫布线器）、`Berkeley ABC`（工业界与开源界通用的逻辑综合与等价性验证内核）、`Yosys`
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：75–95 小时（Part I 布尔计算与逻辑综合 40 小时 + Part II 布局规划、解析布局与网格迷宫布线 45 小时）

## 课程定位：掀开 `Yosys` 与 `OpenROAD` 黑盒的 EDA 算法第一课

几乎所有数字芯片初学者在跑通第一次 RTL-to-GDSII 流程时，都会对屏幕上一闪而过的日志感到震撼又困惑：为什么几千行 `always_ff` 和 `case` 状态机喂给 `Yosys` 和 `ABC`，几秒钟就能变成由与非门、复合门（AOI21 / OAI22）组成的最小面积标准单元网表？为什么十万个标准单元丢进 `OpenROAD`，几分钟就能自动散开摆匀，并在七层金属走线网格上绕开所有障碍物完成几百万根线网互连？

市面上许多 VLSI CAD 研究生教材一上来就堆砌晦涩的 NP-Hard 组合优化定理，却不告诉你工业级代码究竟怎么落地。**Rob A. Rutenbar** 教授在 CMU 执教二十余年、后于 UIUC 录制成著名公开课的 ***VLSI CAD: Part I (Logic) & Part II (Layout)***，是全球范围内罕见的**把“计算布尔代数、逻辑综合、组合等价性验证、全局解析布局与多层迷宫布线”讲得既有几何直觉、又能直接写成几百行干净代码**的标杆课程。

只要把这门课的四个编程实验亲手用 Python 或 C++ 写通一遍，你再看 `Yosys`、`Berkeley ABC` 和 `OpenROAD` 的源码与报错日志时，眼里看到的将不再是神秘咒语，而是清晰的数据结构与稀疏矩阵方程。

---

## 核心算法脉络：从布尔函数规范图到硅片几何网格

### 1. 计算布尔代数：ROBDD、香农余因子与 CDCL SAT 求解器

一个含 64 个输入变量的布尔函数，其真值表有 $2^{64}$ 行——哪怕把全地球的内存加起来也存不下。EDA 工具究竟如何在内存中表示、求反、求交并比较两个超大组合逻辑电路是否完全等价？

- **香农展开与余因子（Shannon Expansion & Cofactors）**：任何布尔函数 $f(x_1, x_2, \dots, x_n)$ 都可以围绕变量 $x_1$ 递归拆分为正余因子 $f_{x_1} = f(1, x_2, \dots, x_n)$ 与负余因子 $f_{\bar{x}_1} = f(0, x_2, \dots, x_n)$，即：
  $$f = x_1 \cdot f_{x_1} + \bar{x}_1 \cdot f_{\bar{x}_1}$$
- **约简有序二叉决策图（ROBDD）**：固定全局输入变量顺序后，通过合并同构子图（Unique Table 唯一哈希表）并消除冗余测试节点（若左右分支指向同一子节点则直接跨过），任意布尔函数都会坍缩为**唯一规范形式（Canonical Form）**！这意味着：**判断两个结构天差地别的电路逻辑是否等价，在建好 ROBDD 后仅仅是一次 $O(1)$ 的根节点指针相等比较！** Rutenbar 教授极其清晰地推导了基于三元算子 $\text{ITE}(F, G, H) = F \cdot G + \bar{F} \cdot H$ 配合记忆化缓存（Computed Table）实现所有布尔运算的工业级递归范式。
- **现代 CDCL SAT 求解器与 Miter 等价性验证**：当乘法器等电路导致 BDD 节点指数爆炸时，现代 EDA 全面转向布尔可满足性（SAT）。课程拆解了 DPLL 演进到现代 **CDCL（冲突驱动子句学习）**的核心机制：单元传播（Unit Propagation / BCP）、蕴含图冲突回溯与学习子句剪枝，以及如何把新旧两个网表异或拼成 **Miter 电路**——只要 SAT 求解器返回 `UNSAT`，就从数学上 100% 证明了优化前后的电路在所有输入下输出严格一致。

### 2. 两级与多级逻辑综合（`Espresso`、AIG 与工艺映射）

- **两级逻辑最小化（`Espresso` 启发式框架）**：在积之和（SOP）立方体空间中，通过 `EXPAND`（扩张蕴含项覆盖更多最小项）、`IRREDUNDANT`（剔除冗余覆盖）与 `REDUCE`（收缩跳出局部极小值）三步迭代逼近最小质蕴含覆盖。
- **多级逻辑优化与 `ABC` 与非反相图（And-Inverter Graph, AIG）**：真实芯片不是巨大的两级 PLA，而是多级门网络。课程讲解代数除法提取公共子表达式（Kernel / Co-kernel Extraction），以及现代综合引擎 `Berkeley ABC` 如何将任意逻辑统一化归为仅含两输入与门和边反相标记的 **AIG 有向无环图**，通过局部 k-cut 子图重写（DAG-aware Rewriting）压缩逻辑深度与面积。
- **工艺映射（Technology Mapping）**：将与工艺无关的布尔 DAG 切分为树，利用**动态规划（Dynamic Programming）**在给定标准单元库（`.lib` 中每个门的面积与延迟代价）上寻找面积最小或关键路径延迟最短的门级覆盖。

### 3. 解析法二次规划布局（Analytical Quadratic Placement）

从逻辑网表迈入物理版图的第一步是把成千上万个标准单元放到芯片核心区（Core）内，使总互连线长最短且单元互不重叠：

- **从模拟退火到二次线长松弛**：早期 `TimberWolf` 采用模拟退火随机交换单元，面对百万门级芯片早已力不从心。现代布局器将不可微的半周长线长（HPWL）松弛为**平方欧氏线长** $\Phi(\mathbf{x}, \mathbf{y}) = \frac{1}{2}\sum_{i,j} w_{ij}\big((x_i - x_j)^2 + (y_i - y_j)^2\big)$，对多引脚线网采用 clique（完全图）或 star（星型虚拟节点）模型建模。
- **稀疏对称正定方程组 $Q\mathbf{x} = \mathbf{b}$**：令偏导 $\nabla \Phi = 0$，芯片外围已固定的 I/O Pad 坐标自然移到等式右端成为锚点拉力向量 $\mathbf{b}$，内部可移动单元的连接关系构成稀疏拉普拉斯刚度矩阵 $Q$（严格对称正定 SPD！），调用**共轭梯度法（Conjugate Gradient, CG）**瞬间就能求出全局最优无约束中心位置！
- **递归划分与密度扩散（Recursive Partitioning / Spreading）**：单纯求二次线长最小会把大量内部单元挤成一团重叠在芯片正中央；课程详细展示了如何结合递归二分切分（结合虚拟中心引脚修正）或静电力场密度扩散（如现代 `RePlAce` / `ePlace`），再交由详细布局合法化（Legalization）对齐到标准单元行（Site Rows）。

### 4. 全局与详细迷宫布线（Lee Maze Routing & A* Rip-up and Reroute）

- **Lee 网格宽度优先迷宫算法**：在带障碍物与拥塞代价的三维金属网格（M1 水平 / M2 垂直交替偏置偏好方向，过孔 Via 赋予额外层间切换代价）上，从源引脚发射波前扩散（Wave Propagation）直至命中汇引脚并回溯最短路径。
- **A* 启发式加速与拆线重布（Rip-up and Reroute）**：引入曼哈顿距离下界启发函数将盲目圆周扩散压缩为朝向目标的定向搜索锥；当多条线网争抢有限布线通道发生短路或溢出时，通过历史拥塞惩罚因子（Negotiated Congestion）迭代拆线重布直至 DRC 归零。

---

## 动手迷你实验：60 行 Python 手写规范 ROBDD 与等价性检验引擎

无需安装任何庞大商业套件，直接运行下面这段零第三方依赖的 `Python 3` 脚本，你就能亲眼看到 **ITE 三元算子 + 唯一哈希表（Unique Table） + 记忆化缓存（Computed Table）** 如何在毫秒级时间内将德摩根定律与复杂多级异或门坍缩为同一个规范节点 ID，完成真正的数学级组合等价性验证（CEC）：

```python
#!/usr/bin/env python3
"""Minimal Canonical ROBDD Engine via Shannon Cofactoring & ITE Memoization."""
from functools import lru_cache

class ROBDD:
    def __init__(self, var_order: list[str]):
        self.order = {v: idx for idx, v in enumerate(var_order)}
        # Terminal nodes: 0 -> False, 1 -> True
        self.nodes: list[tuple[int, int, int] | bool] = [False, True]
        self.unique: dict[tuple[int, int, int], int] = {}

    def _mk(self, var_idx: int, hi: int, lo: int) -> int:
        if hi == lo:
            return hi  # Reduction rule: eliminate redundant decision node
        key = (var_idx, hi, lo)
        if key not in self.unique:
            self.unique[key] = len(self.nodes)
            self.nodes.append(key)
        return self.unique[key]

    def var(self, name: str) -> int:
        return self._mk(self.order[name], 1, 0)

    def _cofactor(self, u: int, top_var: int, val: int) -> int:
        if u in (0, 1):
            return u
        v_idx, hi, lo = self.nodes[u]
        if v_idx != top_var:
            return u
        return hi if val == 1 else lo

    @lru_cache(maxsize=None)
    def ite(self, f: int, g: int, h: int) -> int:
        """Compute ITE(f, g, h) = f*g + (~f)*h recursively."""
        if f == 1: return g
        if f == 0: return h
        if g == 1 and h == 0: return f
        if g == h: return g

        top = min(self.nodes[u][0] for u in (f, g, h) if u not in (0, 1))
        hi = self.ite(
            self._cofactor(f, top, 1),
            self._cofactor(g, top, 1),
            self._cofactor(h, top, 1),
        )
        lo = self.ite(
            self._cofactor(f, top, 0),
            self._cofactor(g, top, 0),
            self._cofactor(h, top, 0),
        )
        return self._mk(top, hi, lo)

    def NOT(self, f: int) -> int: return self.ite(f, 0, 1)
    def AND(self, f: int, g: int) -> int: return self.ite(f, g, 0)
    def OR(self, f: int, g: int) -> int:  return self.ite(f, 1, g)
    def XOR(self, f: int, g: int) -> int: return self.ite(f, self.NOT(g), g)

if __name__ == "__main__":
    bdd = ROBDD(["a", "b", "c", "cin"])
    a, b, c, cin = map(bdd.var, ["a", "b", "c", "cin"])

    # Carry-out written two structurally different ways:
    # RTL 1: Majority voting (a&b) | (a&cin) | (b&cin)
    cout_maj = bdd.OR(bdd.OR(bdd.AND(a, b), bdd.AND(a, cin)), bdd.AND(b, cin))
    # RTL 2: Propagate/Generate (a&b) | (cin & (a^b))
    cout_pg = bdd.OR(bdd.AND(a, b), bdd.AND(cin, bdd.XOR(a, b)))

    print(f"Majority ROBDD root ID : {cout_maj}")
    print(f"Prop/Gen ROBDD root ID : {cout_pg}")
    assert cout_maj == cout_pg, "Combinational equivalence check FAILED!"
    print(f"CEC PASSED in O(1) pointer check! Total unique BDD nodes: {len(bdd.nodes)}")
```

你可以进一步把变量顺序从 `["a1", "b1", "a2", "b2", ...]` 改成 `["a1", "a2", ..., "b1", "b2", ...]` 测试 $n$ 位比较器 $(a_1 \equiv b_1) \land \dots \land (a_n \equiv b_n)$，直观验证为什么**交错变量序只有 $3n+2$ 个线性节点，而分离变量序会瞬间指数爆炸到 $O(2^n)$ 个节点**！

---

## 工程实战避坑指南

!!! warning "初学 EDA 算法与逻辑综合最易踩的三个深坑"
    - **混淆 ROBDD 的变量序敏感性与乘法器边界**：加减法器、控制状态机与多路选择器在合理变量序下 BDD 极小，但**整数阵列乘法器（$A \times B$ 的中间输出位）已被数学证明在任何变量顺序下 ROBDD 节点数都是指数级爆炸**。这就是工业界等价性检查对乘法数据通路必须配合字级（Word-Level）SMT 或结构相似点切分（Cut-point Decomposition）的根本原因。
    - **二次布局器中把无锚点连通分量直接丢进 CG 求解器**：在构造解析布局矩阵 $Q\mathbf{x} = \mathbf{b}$ 时，如果网表里存在某个与任何固定 I/O Pad 都没有路径相连的悬空模块子图，矩阵 $Q$ 会退化为半正定奇异矩阵导致共轭梯度法发散！工程代码中必须先做连通分量扫描或对未绑定节点施加微弱正则化阻尼项。
    - **多引脚大扇出线网（如复位/时钟网络）的 Clique 权重失真**：如果一个包含 $k=500$ 个引脚的全局复位网直接连成完全图（Clique），会产生 $k(k-1)/2 \approx 12.5$ 万条稠密边，不仅摧毁矩阵稀疏性，还会把所有触发器死死拉向芯片中心。务必为 $k$ 引脚线网乘上 $1/(k-1)$ 或 $2/k$ 边权缩放因子，或对 $k > 10$ 的线网改用引入一个辅助变量的 **Star 星型模型**（仅增加 $k$ 条稀疏边！）。

---

## 公开资源与官方链接

- **Coursera 官方免费旁听入口（*VLSI CAD Part I: Logic*，Rob A. Rutenbar 完整视频与编程作业说明）**：<https://www.coursera.org/learn/vlsi-cad-logic>
- **Coursera 官方免费旁听入口（*VLSI CAD Part II: Layout*，布局规划、解析布局与迷宫布线）**：<https://www.coursera.org/learn/vlsi-cad-layout>
- **Berkeley ABC 工业级开源逻辑综合与形式化等价性验证引擎源码仓库**：<https://github.com/berkeley-abc/abc>
- **Yosys 开源 Verilog RTL 综合套件（底层直接集成 `ABC` 完成 AIG 优化与 `.lib` 工艺映射）**：<https://github.com/YosysHQ/yosys>
