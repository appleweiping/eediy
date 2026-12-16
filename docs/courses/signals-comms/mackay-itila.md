# Cambridge / MIT 6.050J：信息论、推理与学习算法 (Information Theory, Inference, and Learning Algorithms)

> - **开课院校 / 授课教师**：University of Cambridge（David J. C. MacKay）& MIT 6.050J（Paul Penfield Jr. / Seth Lloyd）
> - **先修要求**：概率论与贝叶斯推断基础（MIT 6.041）、线性代数、Python 科学编程
> - **实验与仿真工具栈**：Python (`NumPy`, `SciPy`), Jupyter Notebook（自编算术编码、Blahut-Arimoto 与 LDPC 置信传播译码器）
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：75–100 小时（MacKay 剑桥 16 讲长视频 + 专著核心 25 章精读 + 4 个编码与贝叶斯推理编程实验）

## 课程定位：打通香农极限、5G/SSD 现代纠错码与贝叶斯机器学习的奇书神课

在整个人类现代科技史上，克劳德·香农（Claude E. Shannon）1948 年发表的《通信的数学理论》是为数不多“一出手就终结了问题理论边界”的巅峰杰作：它严格划定了无损数据压缩的极限是**信源熵 `H(X)`**，有噪信道可靠传输的极限速率是**信道容量 `C = max I(X; Y)`**。更奇妙的是，半个世纪后人们发现，香农信息论中的**相对熵（KL 散度）**、**因子图置信传播（Belief Propagation / Sum-Product Algorithm）**以及**统计物理自由能**，恰恰也是现代机器学习、变分推断与神经网络的共同数学底座！

剑桥大学已故物理学家与信息论大师 **David J. C. MacKay** 撰写的开源名著《Information Theory, Inference, and Learning Algorithms》（简称 **ITILA**）及其配套的 16 讲剑桥公开课录像，是全球公认最具洞察力与跨学科穿透力的信息论教材（全书 PDF 由作者生前永久免费开放，唯一条件是不可在屏幕上边看边毁视力或滥印浪费纸张的幽默环保提示）。对于零基础入门者，还可以先用 **MIT 6.050J（Information and Entropy）** 建立从比特、布尔门到热力学物理熵的轻量直觉，随后全面切入 MacKay 的主干章节。

## 核心知识版图：从香农两大定理到现代稀疏图码与统计推理

1. **信源编码与数据压缩实战**：香农熵、典型集（Typical Set）与渐近等分性（AEP）；前缀码 Kraft 不等式、Huffman 最优前缀树，以及突破整比特颗粒度限制、逼近真实概率模型的**算术编码（Arithmetic Coding）**与 Lempel-Ziv 字典压缩。
2. **有噪信道容量与几何直观**：条件熵、互信息 `I(X; Y)`、二进制对称信道（BSC）与二进制擦除信道（BEC）容量、加性高斯白噪声信道著名的 `C = B log2(1 + S/N)` 球堆积几何证明，以及数值求解任意离散无记忆信道容量的 **Blahut-Arimoto 迭代算法**。
3. **现代逼近香农限纠错码（5G / Wi-Fi / NVMe SSD 工业核心）**：从经典的 `(7, 4)` 汉明码出发，理解为什么代数最小距离编码遇到了瓶颈，进而亲手在二分因子图（Tanner Graph）上实现 MacKay 参与复兴的**低密度奇偶校验码（LDPC Codes）和积置信传播译码（Sum-Product Message Passing）**。
4. **信息论与统计推理/机器学习的大一统**：最大似然与贝叶斯奥卡姆剃刀（证据积分自动惩罚过复杂模型）、马尔可夫链蒙特卡洛采样（Metropolis-Hastings、Gibbs 采样与哈密顿蒙特卡洛 HMC）、变分自由能最小化以及 Hopfield 联想记忆网络。

## 工程实现避坑与核心算法代码验证

!!! tip "写 LDPC 置信传播（Sum-Product）译码器时的数值下溢救命技巧"
    教科书推导因子图消息传递时往往直接乘概率，但在百比特以上码长的真实码字迭代中，连乘概率在 5 轮之内就会浮点下溢归零！工业界 ASIC（如固态硬盘主控与 5G 基带）与软件仿真一律工作在**对数似然比（Log-Likelihood Ratio, LLR = `ln(P(x=0) / P(x=1))`）**域：变量节点更新简化为**纯加法**，校验节点更新则通过双曲正切恒等式 `2 * atanh(prod(tanh(LLR / 2)))`（或硬件友好的 Min-Sum 近似 + 偏移修正）实现，必须对 `tanh` 参数做 `±19.0` 饱和截断以杜绝 `atanh(±1.0) = ±inf` 炸毁整张因子图！

在学完信道容量一章后，不要只满足于背诵对称信道公式——用 15 行 Python 写出通用的 **Blahut-Arimoto 信道容量求解器**，任意给一个非对称畸变转移矩阵 `P(Y | X)` 都能在毫秒级算出精确香农容量与最优输入分布：

```python
import numpy as np

def blahut_arimoto_capacity(p_y_given_x: np.ndarray, iters: int = 200) -> tuple[float, np.ndarray]:
    """给定转移矩阵 P(Y|X) [shape: (|X|, |Y|)]，返回信道容量 (bits/use) 与最优输入分布 r(x)。"""
    n_x, _ = p_y_given_x.shape
    r = np.full(n_x, 1.0 / n_x)
    for _ in range(iters):
        p_y = r @ p_y_given_x
        # 计算每个输入符号的指数互信息权重 c_x = exp(sum_y P(y|x) ln(P(y|x) / P(y)))
        ratio = np.divide(p_y_given_x, p_y[None, :], out=np.ones_like(p_y_given_x), where=p_y_given_x > 0)
        c = np.exp(np.sum(p_y_given_x * np.log(np.maximum(ratio, 1e-300)), axis=1))
        r = r * c
        r /= np.sum(r)
    cap_bits = float(np.sum(r * np.log2(c)))
    return cap_bits, r

# 验证非对称 Z-Channel (0->0 概率 1; 1->0 概率 0.2, 1->1 概率 0.8)
cap, opt_px = blahut_arimoto_capacity(np.array([[1.0, 0.0], [0.2, 0.8]]))
print(f"Z-Channel 容量: {cap:.4f} bits/channel use, 最优输入先验 P(X): {np.round(opt_px, 4)}")
```

## 自学路线与阅读导航

MacKay 在书首贴心地画了一张依赖有向图，你完全不必按页码硬啃 640 页：

- **通信与存储芯片方向主线**：阅读第 1、2、4、5、6 章（熵与无损压缩 + 算术编码实现）→ 第 8、9、10、11 章（有噪信道编码定理与高斯信道）→ 第 13、26、47、48 章（稀疏图、和积算法与 LDPC / MacKay-Neal 码译码实战）。
- **统计信号处理与机器学习方向主线**：阅读第 2、3、20、21、22、28 章（贝叶斯推理、聚类与模型证据比较）→ 第 29、30、33 章（蒙特卡洛采样 MCMC 与变分推断 Variational Free Energy）。

## 精选教材与开源参考资源

- **剑桥官方教材与课程主页（免费合法完整版 PDF）**：[David MacKay — Information Theory, Inference, and Learning Algorithms (Cambridge)](https://www.inference.org.uk/itila/)
- **David MacKay 亲自授课的 16 讲完整录像**：[Cambridge Information Theory, Pattern Recognition, and Neural Networks (YouTube Playlist)](https://www.youtube.com/playlist?list=PLruBu5BI5n4aFpG32iMbdWoRVAA-Vcso6)
- **MIT 6.050J 轻量导论公开课**：[MIT OCW 6.050J Information and Entropy](https://ocw.mit.edu/courses/6-050j-information-and-entropy-spring-2008/)
- **配套开源笔记与算法实现仓库**：
    - MacKay《ITILA》核心章节推导与编码/MCMC/LDPC Python 实现：[appleweiping/info-theory-mackay](https://github.com/appleweiping/info-theory-mackay)
    - MIT 6.050J 信息与熵习题解析及实验笔记：[appleweiping/mit-6050j-info-theory](https://github.com/appleweiping/mit-6050j-info-theory)
- **互补数学经典**：Thomas M. Cover & Joy A. Thomas, *Elements of Information Theory* (2nd Edition, Wiley)——如果你需要查阅多用户网络信息论（广播信道、多址接入 MAC 容量域、率失真定理）的严格不等式证明，用 Cover & Thomas 与 MacKay 互相对照堪称绝配。
