# UIUC / CMU VLSI CAD: Logic to Layout (Rob A. Rutenbar)

> - **Institution & Instructor**: University of Illinois Urbana-Champaign (UIUC) & Carnegie Mellon University (CMU) / Rob A. Rutenbar (ACM/IEEE Fellow)
> - **Prerequisites**: Digital logic design, core data structures & algorithms (hash tables, DAG traversal, Dijkstra/A* search), and introductory linear algebra (solving sparse linear systems $A\mathbf{x}=\mathbf{b}$)
> - **Lab & Simulation Stack**: `Python 3` or `C++` (from-scratch ROBDD engine, quadratic analytical placer & grid maze router), `Berkeley ABC`, `Yosys`
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 75–95 hours (Part I: Computational Boolean Algebra & Synthesis ~40 hours; Part II: Placement & Maze Routing ~45 hours)

## Why Every Chip Engineer Should Look Under the EDA Hood

When beginners run their first open-source RTL-to-GDSII flow (`Yosys` $\rightarrow$ `ABC` $\rightarrow$ `OpenROAD`), the console output often feels like dark magic. In seconds, `Yosys` and `ABC` transform thousands of lines of behavioral SystemVerilog into an area-minimal network of `AOI21`, `OAI22`, and `NAND` standard cells. Minutes later, `OpenROAD` spreads hundreds of thousands of instances evenly across silicon rows and routes millions of multi-layer metal segments around macro blockages without a single short circuit.

Many graduate VLSI CAD textbooks bury these ideas beneath dense NP-completeness proofs without ever showing how working CAD software is actually engineered. **Rob A. Rutenbar's *VLSI CAD: Logic to Layout***—honed over two decades at CMU and published openly as a two-part UIUC/Coursera sequence—is a rare engineering gem: **every major algorithm in logic synthesis, equivalence checking, analytical placement, and detailed routing is derived from clean geometric and algebraic intuition down to concrete, implementable data structures**.

Once you code a canonical BDD package, a sparse Conjugate-Gradient quadratic placer, and a multi-layer Lee/A* maze router with rip-up-and-reroute yourself, tools like `Yosys`, `ABC`, and `OpenROAD` cease to be mysterious black boxes—you immediately understand *why* a synthesis script blew up runtime or *why* a congested pin ring failed detailed routing.

---

## Four Core Algorithmic Pillars: From Boolean DAGs to Metal Grids

### 1. Computational Boolean Algebra: ROBDDs, Shannon Cofactoring & CDCL SAT

A 64-input combinational logic block has $2^{64}$ truth-table rows—impossible to enumerate explicitly. How do synthesis and formal tools represent, complement, intersect, and compare massive Boolean functions in milliseconds?

- **Shannon Expansion & Cofactors**: Any Boolean function $f(x_1, x_2, \dots, x_n)$ decomposes recursively around variable $x_1$ into its positive cofactor $f_{x_1} = f(1, x_2, \dots, x_n)$ and negative cofactor $f_{\bar{x}_1} = f(0, x_2, \dots, x_n)$:
  $$f = x_1 \cdot f_{x_1} + \bar{x}_1 \cdot f_{\bar{x}_1}$$
- **Reduced Ordered Binary Decision Diagrams (ROBDDs)**: By fixing a strict global variable ordering, merging isomorphic subgraphs via a global hash **Unique Table**, and bypassing redundant decision nodes whose `high` and `low` edges point to the same child, every Boolean function collapses into a **unique canonical DAG**. Remarkably, once two structurally different circuits are built inside the same ROBDD manager, **Combinational Equivalence Checking (CEC) reduces to a single $O(1)$ integer/pointer equality test!** Rutenbar walks step-by-step through the industrial **If-Then-Else (`ITE`)** recursive operator $\text{ITE}(F, G, H) = F \cdot G + \bar{F} \cdot H$ paired with a memoized **Computed Table** to implement `AND`, `OR`, `XOR`, and quantification uniformly.
- **CDCL SAT Solvers & Miter Circuits**: When structures like integer multipliers trigger exponential BDD memory blowup, modern CAD pivots to **Conflict-Driven Clause Learning (CDCL)** Boolean Satisfiability solvers. You study Conjunctive Normal Form (CNF) Tseitin gate encoding, Boolean Constraint Propagation (BCP / unit clause cascades), conflict implication graphs, learned-clause backtracking, and how XORing corresponding outputs of pre- and post-synthesis netlists builds a **Miter circuit** (proven equivalent iff the SAT solver proves `UNSAT`).

### 2. Two-Level & Multi-Level Logic Synthesis (`Espresso`, `ABC` & Technology Mapping)

- **Heuristic Two-Level Minimization (`Espresso`)**: Operating directly on positional cube notation rather than minterm Karnaugh maps, `Espresso` iterates `EXPAND`, `IRREDUNDANT_COVER`, and `REDUCE` passes to find near-minimal Sum-of-Products covers on industrial control logic.
- **Multi-Level Factoring & And-Inverter Graphs (AIGs)**: Real CMOS gates cascade across multiple levels to share sub-expressions. Rutenbar explains algebraic division (kernel/co-kernel extraction) and connects directly to UC Berkeley's **`ABC`** engine, which normalizes arbitrary logic into compact **And-Inverter Graphs** (2-input `AND` vertices with complement bubbles on edges) and applies fast $k$-feasible cut DAG rewriting to shave gate count and logic depth.
- **Tree-Covering Technology Mapping**: Partitioning a subject NAND/INV DAG into trees and solving minimum-area or minimum-delay cell selection against a foundry standard-cell library (`.lib`) via bottom-up **Dynamic Programming**.

### 3. Analytical Quadratic Placement ($Q\mathbf{x} = \mathbf{b}$ & Density Spreading)

Moving from a gate-level netlist to silicon coordinates begins with **Global Placement**—assigning $(x_i, y_i)$ positions to hundreds of thousands of movable cells to minimize wirelength while respecting row capacity:

- **Quadratic Wirelength Relaxation**: While early placers used Simulated Annealing (`TimberWolf`), modern analytical placers relax non-differentiable Half-Perimeter Wirelength (HPWL) into a smooth squared Euclidean objective $\Phi(\mathbf{x}, \mathbf{y}) = \frac{1}{2}\sum_{i,j} w_{ij}\big((x_i - x_j)^2 + (y_i - y_j)^2\big)$ using weighted clique or star net models.
- **Sparse SPD Linear Solve**: Setting $\partial \Phi / \partial x_i = 0$ moves fixed perimeter I/O pads to the right-hand anchor vector $\mathbf{b}$, yielding decoupled sparse Symmetric Positive-Definite (SPD) linear systems $Q\mathbf{x} = \mathbf{b}$ and $Q\mathbf{y} = \mathbf{d}$ solvable in seconds via the **Conjugate Gradient (CG)** method.
- **Recursive Partitioning & Cell Spreading**: Pure wirelength minimization pulls internal cells into an overlapping clump near the center of gravity. Rutenbar demonstrates how recursive cut partitioning with pseudo-pin containment (and modern electrostatic density spreading as used in `OpenROAD`'s `RePlAce`) spreads cells smoothly across the die before row legalization.

### 4. Grid Maze Routing, A* Search & Negotiated Rip-Up and Reroute

- **Multi-Layer Lee Maze Routing**: Modeling metal layers as a 3D weighted grid with orthogonal preferred directions (e.g., Metal 1 horizontal, Metal 2 vertical, penalizing wrong-way jogs and interlayer vias) and propagating Dijkstra/Lee wavefronts around macro obstacles.
- **A* Directed Search & Rip-Up/Reroute**: Accelerating point-to-point routing via admissible Manhattan distance lower bounds, and resolving multi-net congestion conflicts by iteratively ripping up offending nets and inflating historical congestion costs until every net routes cleanly with zero shorts.

---

## Hands-On Mini-Lab: Canonical ROBDD & Equivalence Checker in 60 Lines of Python

Run this zero-dependency `Python 3` script locally to watch **Shannon cofactoring + `ITE` memoization + a global Unique Table** collapse two structurally distinct carry-out RTL implementations into the exact same canonical root ID in $O(1)$ comparison time:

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
            return hi  # Reduction rule: bypass redundant decision node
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

Try extending `var_order` to an 8-bit equality comparator $(a_0 \equiv b_0) \land \dots \land (a_7 \equiv b_7)$ under interleaved ordering `["a0", "b0", "a1", "b1", ...]` versus split ordering `["a0".."a7", "b0".."b7"]`: you will watch the graph jump from $3n+2 = 26$ nodes to $3 \cdot 2^8 - 1 = 767$ nodes, demonstrating firsthand why variable ordering heuristics (`sifting`) make or break BDD solvers!

---

## Practical CAD Engineering Pitfalls

!!! warning "Three Classic Algorithmic Traps in Synthesis & Physical Placement"
    - **Multiplier ROBDD Explosion vs. SAT**: While adders, decoders, and control FSMs yield compact ROBDDs under interleaved variable orders, Bryant proved that **integer array multipliers require $O(2^n)$ ROBDD nodes under *every* possible variable ordering**. Industrial equivalence checkers therefore switch to CDCL SAT / word-level SMT miter Decomposition on arithmetic datapaths.
    - **Floating Components Making $Q\mathbf{x} = \mathbf{b}$ Singular**: In analytical quadratic placement, the Laplacian matrix $Q$ is strictly positive-definite *only* if every connected component of movable cells shares at least one net path to a fixed anchor pad. Any unanchored island produces a zero eigenvalue and causes Conjugate Gradient to diverge unless pre-filtered or lightly regularized.
    - **Unscaled High-Fanout Clique Nets**: Converting a $k=500$ pin reset or clock-enable net into an unweighted clique injects $k(k-1)/2 \approx 125{,}000$ dense non-zeros into $Q$ and crushes all 500 flip-flops onto a single coordinate. Always weight $k$-pin cliques by $1/(k-1)$ (or $2/k$), and switch nets with $k > 10$ to a **Star net model** introducing one auxiliary virtual node with only $k$ sparse edges.

---

## Public Resources & Verified Links

- **VLSI CAD Part I: Logic on Coursera (Free Audit — Rob A. Rutenbar video lectures & slides)**: <https://www.coursera.org/learn/vlsi-cad-logic>
- **VLSI CAD Part II: Layout on Coursera (Free Audit — Placement, floorplanning & maze routing)**: <https://www.coursera.org/learn/vlsi-cad-layout>
- **UC Berkeley `ABC` System for Sequential Logic Synthesis and Formal Verification**: <https://github.com/berkeley-abc/abc>
- **Yosys Open Synthesis Suite (integrates `ABC` for AIG optimization and `.lib` technology mapping)**: <https://github.com/YosysHQ/yosys>
