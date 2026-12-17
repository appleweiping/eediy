# Cambridge / MIT 6.050J：信息论、推理与学习算法 (Information Theory, Inference, and Learning Algorithms)

> - **开课院校 / 授课教师**：University of Cambridge（David J. C. MacKay）& MIT 6.050J（Paul Penfield Jr. / Seth Lloyd）
> - **先修要求**：概率论与贝叶斯推断基础（[MIT 6.041](../math-physics/mit-6041.md)）、线性代数（[MIT 18.06](../math-physics/mit-1806.md)）、Python 科学编程
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy`), Jupyter Notebook（自编算术编码、Blahut-Arimoto 容量求解器与 LDPC 对数域置信传播译码器）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：75–100 小时（MacKay 剑桥 16 讲长视频 + 专著核心 25 章精读 + 4 个无损压缩、现代纠错码与贝叶斯推理编程项目）

## 课程定位：打通香农极限、5G/SSD 现代纠错码与贝叶斯推断的跨界经典

在现代工程科学史上，克劳德·香农（Claude E. Shannon）于 1948 年发表的《通信的数学理论》以罕见的预见性直接划定了整门学科不可逾越的物理与数学边界：无损数据压缩的平均码长下界严格受限于**信源熵 $H(X)$**，而有噪信道实现任意低误码率可靠传输的最高速率严格受限于**信道容量 $C = \max_{p(x)} I(X; Y)$**。更令人赞叹的是，半个世纪后人们发现，现代逼近香农极限纠错码赖以运转的**相对熵（KL 散度）**、**二分因子图置信传播（Belief Propagation / Sum-Product Algorithm）**以及**统计物理变分自由能**，恰恰也是现代统计推理与概率机器学习的共同数学骨架。

剑桥大学已故物理学家与信息论学者 **David J. C. MacKay** 撰写的开源著作《Information Theory, Inference, and Learning Algorithms》（简称 **ITILA**）及其亲自讲授的 16 讲剑桥大学课堂录像，把这三座看似分属通信系、统计系与计算机系的大山彻底贯通（全书完整高清 PDF 由作者生前永久免费开放托管于剑桥官网）。相比停留在 20 世纪 60 年代循环码多项式代数的传统信息论课本，MacKay 亲自参与了 **低密度奇偶校验码（LDPC Codes）** 的现代复兴——跟着他学习，你能亲手写出今天每一部 5G 手机、Wi-Fi 路由器与 NVMe 固态硬盘主控芯片内部正在高速运转的因子图消息传递译码器。若希望先建立比特、布尔逻辑门与热力学物理熵的入门直觉，也可先用 **MIT 6.050J（Information and Entropy）** 做一周轻量热身，随后全面切入 MacKay 主干章节。

## 核心知识版图：从香农两大定理到稀疏图码与统计推理

| 核心板块 | 关键定理与算法结构 | 现代工业界真实落点 |
| :--- | :--- | :--- |
| **信源编码与无损压缩** | 香农信息量、典型集（Typical Set）与渐近等分性（AEP）；Kraft 不等式、Huffman 最优前缀树、结合自适应概率模型的**算术编码（Arithmetic Coding）** | Zstandard / Brotli / H.265 CABAC 视频熵编码器、基因组与大模型权重无损压缩 |
| **有噪信道容量与几何直观** | 条件熵与互信息 $I(X;Y)$、BSC / BEC 容量、AWGN 信道 $C = B\log_2(1 + \text{SNR})$ 高维球堆积几何证明、**Blahut-Arimoto** 通用数值容量迭代 | 通信物理层调制编码方案（MCS）链路自适应表设计、光通信整形增益评估 |
| **稀疏因子图与现代纠错码** | 线性分组码奇偶校验矩阵 $\mathbf{H}$、二分 Tanner 图、**和积置信传播（Sum-Product / Belief Propagation）**与对数似然比（LLR）域消息传递 | 5G NR 数据信道 LDPC 译码、Wi-Fi 6/7、3D TLC/QLC NAND 闪存软判决纠错引擎 |
| **贝叶斯推理、MCMC 与变分法** | 边缘似然与贝叶斯奥卡姆剃刀、Metropolis-Hastings / Gibbs / 哈密顿蒙特卡洛（HMC）采样、平均场变分自由能最小化 | 高维传感器参数反演、概率图模型推断、神经网络正则化与不确定性量化 |

## 现代纠错码工程避坑与 Python 核心验证

!!! warning "写 LDPC 置信传播（Sum-Product）译码器必踩的两大陷阱：概率下溢与短环自激"
    1. **严禁在线性概率域连乘消息，且必须对 `tanh` 输入做饱和钳位**：课本推导因子图变量节点更新时常写成概率连乘，但在码长 $N \ge 512$ 的真实码字迭代中，概率连乘不到 5 轮就会在 IEEE-754 双精度下溢成 `0.0`！工业界基带 ASIC 与仿真代码一律工作在**对数似然比（$\text{LLR} = \ln\frac{P(x=0)}{P(x=1)}$）**域：变量节点汇聚直接变成**纯加法**；校验节点外信息更新通过双曲正切规则 $2\operatorname{atanh}\!\left(\prod_{j} \tanh(L_j / 2)\right)$（或硬件友好的偏移修正 **Offset Min-Sum**）完成。实现时**必须先把 $|L_j|$ 钳位在 `[-36.0, +36.0]` 以内**，否则一旦 $\tanh(L_j/2)$ 浮点舍入为 $\pm 1.0$，$\operatorname{atanh}(\pm 1.0) = \pm\infty$ 会在下一拍生成 `0 * inf = NaN` 瞬间污染整张因子图！
    2. **校验矩阵 $\mathbf{H}$ 含长度 4 的短环（4-Cycles）会摧毁置信传播独立性假设**：和积算法在无环树图上等价于精确最大后验（MAP）推断；若随机生成的稀疏校验矩阵存在两个变量节点同时连接相同的两个校验节点（周长 Girth = 4），消息会在两拍内形成正反馈回声自激，导致高信噪比下出现顽固的错误平层（Error Floor）。构造或选用准循环 QC-LDPC 矩阵时务必检验无四环（$\mathbf{H}\mathbf{H}^T$ 非对角元全 $\le 1$）。

下面的完整可运行 Python 脚本包含两大硬核验证：（1）12 行 **Blahut-Arimoto 通用离散信道容量求解器**；（2）无四环正则 LDPC 奇偶校验图上的 **LLR 域和积置信传播（Sum-Product BP）软判决译码器**，直观展示在强高斯白噪声下多轮消息迭代如何把满是误码的硬判决字彻底纠回全零校验合法码字（$\mathbf{H}\hat{\mathbf{c}} \equiv \mathbf{0} \pmod 2$）：

```python
import numpy as np

# === 1. Blahut-Arimoto 任意离散无记忆信道容量与最优输入先验求解器 ===
def blahut_arimoto(p_y_given_x: np.ndarray, iters: int = 200) -> tuple[float, np.ndarray]:
    r = np.full(p_y_given_x.shape[0], 1.0 / p_y_given_x.shape[0])
    for _ in range(iters):
        p_y = r @ p_y_given_x
        ratio = np.divide(p_y_given_x, p_y[None, :], out=np.ones_like(p_y_given_x), where=p_y_given_x > 0)
        c = np.exp(np.sum(p_y_given_x * np.log(np.maximum(ratio, 1e-300)), axis=1))
        r = (r * c) / np.sum(r * c)
    return float(np.sum(r * np.log2(c))), r

cap_z, px_z = blahut_arimoto(np.array([[1.0, 0.0], [0.2, 0.8]]))
print(f"[Blahut-Arimoto] 非对称 Z 信道容量: {cap_z:.4f} bits/use | 最优输入分布 P(X): {np.round(px_z, 4)}")

# === 2. 构造素数循环移位无四环 (Girth >= 6) 准循环稀疏校验矩阵 H (码长 N=42, 校验数 M=21, 码率 1/2) 并运行 LLR 域 LDPC BP 译码 ===
P = 7
I_p = np.eye(P, dtype=int)
shifts = [[(r * c) % P for c in range(6)] for r in range(3)]
H = np.block([[np.roll(I_p, s, axis=1) for s in row] for row in shifts])
assert np.max(H @ H.T - np.diag(np.diag(H @ H.T))) <= 1, "发现四环!"

rng = np.random.default_rng(2026)
# 全零合法码字 c = 0 -> BPSK 映射 x = +1.0, 注入低信噪比 AWGN (sigma = 0.85 => 初始硬判决出现多比特翻转)
sigma = 0.85
y_rx = 1.0 + sigma * rng.standard_normal(H.shape[1])
llr_ch = 2.0 * y_rx / (sigma**2)  # AWGN 信道初始对数似然比 LLR = ln(P(c=0|y)/P(c=1|y))
raw_errs = int(np.sum(llr_ch < 0))

# 初始化变量到校验消息矩阵 M_v2c 与校验到变量外信息矩阵 M_c2v (仅在 H[m, n] == 1 的边上传播)
M, N = H.shape
v2c = np.where(H == 1, llr_ch[None, :], 0.0)
c2v = np.zeros((M, N), dtype=np.float64)

for it in range(1, 21):
    # Check-to-Variable 更新: LLR 双曲正切乘积规则 (严格钳位防止 atanh(+-1) = +-inf!)
    t_msg = np.tanh(np.clip(v2c, -36.0, 36.0) / 2.0)
    for m in range(M):
        nbrs = np.flatnonzero(H[m])
        for n in nbrs:
            prod_others = np.prod([t_msg[m, k] for k in nbrs if k != n])
            c2v[m, n] = 2.0 * np.arctanh(np.clip(prod_others, -1.0 + 1e-15, 1.0 - 1e-15))
    # Variable-to-Check 与后验总 LLR 更新: 对数域纯加法
    post_llr = llr_ch + np.sum(c2v, axis=0)
    c_hat = (post_llr < 0).astype(int)
    if np.all((H @ c_hat) % 2 == 0):
        print(f"[LDPC LLR Sum-Product] 译码前信道原始错比特: {raw_errs} 个 -> 第 {it} 轮迭代校验全部归零，残余错比特: {int(np.sum(c_hat))} 个!")
        break
    v2c = np.where(H == 1, post_llr[None, :] - c2v, 0.0)
```

## MacKay 640 页巨著的双主线高效阅读导航

MacKay 在书首绘制了一张极其贴心的章节依赖有向图，自学者无需从第 1 页机械啃到第 640 页，建议按工程方向选走两条主干线：

1. **无线通信、光通信与存储主控芯片主线**：精读第 1、2、4、5、6 章（熵、AEP、Huffman 与算术编码代码复现）→ 第 8、9、10、11 章（有噪信道编码定理与高斯信道容量）→ 第 13、26、47、48 章（二分因子图、和积消息传递算法与 LDPC / MacKay-Neal 稀疏图码译码实战）。
2. **统计信号推断与概率机器学习主线**：精读第 2、3、20、21、22、28 章（贝叶斯推理、高斯混合聚类与模型证据自动奥卡姆剃刀）→ 第 29、30、33 章（马尔可夫链蒙特卡洛采样 MCMC、哈密顿动力学采样 HMC 与变分自由能近似）。

## 结课通关自检清单

- **功率受限 vs. 带宽受限香农极限**：当带宽 $B \to \infty$ 无限放宽而总发射信号功率 $P$ 固定、背景单边热噪声功率谱密度为 $N_0$ 时，为什么香农容量不会趋于无穷大，而是收敛于极限 $C_\infty = \frac{P}{N_0 \ln 2}$——由此导出深空通信与任何物理系统每可靠传输 1 比特信息所需的**绝对最低能量极限 $E_b / N_0 = \ln 2 \approx -1.59\text{ dB}$**？
- **算术编码突破整比特瓶颈**：当一个极度偏斜的二元信源以 $99\%$ 概率输出 `0`、仅以 $1\%$ 概率输出 `1` 时，逐符号独立编码的 Huffman 树平均每符号至少要消耗 1 比特，而区间递归缩小的**算术编码器**是如何做到平均每百个符号仅输出约 $8.1$ 比特（逼近真实信源熵 $H \approx 0.0808\text{ bits}$）的？
- **因子图外信息（Extrinsic Information）原则**：在编写和积（Sum-Product）LDPC 译码器时，为什么校验节点回传给变量节点 $n$ 的消息绝对不能把变量节点 $n$ 上一拍刚发过来的消息再乘回去（必须严格剔除自身分支求外信息乘积）？如果漏掉了“剔除自身”这一步，因子图会在两轮迭代内发生什么灾难？

## 精选教材与开源参考资源

- **剑桥大学官方免费电子书与勘误门户**：[David MacKay — Information Theory, Inference, and Learning Algorithms (Cambridge)](https://www.inference.org.uk/itila/)（作者生前永久合法开放的完整高清 PDF 与排版源码）
- **David MacKay 亲自授课的 16 讲完整剑桥录像**：[Cambridge Information Theory, Pattern Recognition, and Neural Networks (YouTube Playlist)](https://www.youtube.com/playlist?list=PLruBu5BI5n4aFpG32iMbdWoRVAA-Vcso6)
- **MIT 6.050J 轻量导论公开课**：[MIT OCW 6.050J Information and Entropy (Spring 2008)](https://ocw.mit.edu/courses/6-050j-information-and-entropy-spring-2008/)
- **配套开源学习笔记与完整算法仓库**：
    - MacKay《ITILA》核心章节推导、算术编码、LDPC 置信传播与 MCMC Python 实现：[appleweiping/info-theory-mackay](https://github.com/appleweiping/info-theory-mackay)
    - MIT 6.050J 信息与熵习题解析与读书笔记：[appleweiping/mit-6050j-info-theory](https://github.com/appleweiping/mit-6050j-info-theory)
- **互补数学与现代编码权威专著**：
    - Thomas M. Cover & Joy A. Thomas, *Elements of Information Theory* (2nd Edition, Wiley)——查阅多用户网络信息论（多址接入 MAC、广播信道容量域、率失真理论）严格逆定理证明的标准参照。
    - Tom Richardson & Rüdiger Urbanke, *Modern Coding Theory* (Cambridge University Press)——深入研究 LDPC 密度进化（Density Evolution）阈值分析的进阶专著。
