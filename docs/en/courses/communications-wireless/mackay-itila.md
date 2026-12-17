# Cambridge / MIT 6.050J: Information Theory, Inference, and Learning Algorithms

> - **Institution & Instructors**: University of Cambridge (David J. C. MacKay) & MIT 6.050J (Paul Penfield Jr. / Seth Lloyd)
> - **Prerequisites**: Probability & Bayesian Fundamentals ([MIT 6.041](../math-physics/mit-6041.md)), Linear Algebra ([MIT 18.06](../math-physics/mit-1806.md)), Scientific Python
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy`), Jupyter Notebook (Arithmetic Coding, Blahut-Arimoto, & LLR-Domain LDPC Belief-Propagation Decoders)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 75–100 hours (MacKay's 16 Cambridge video lectures + ~25 core textbook chapters + 4 coding & Bayesian inference projects)

## Course Positioning: Uniting Shannon Capacity, Modern 5G/SSD LDPC Codes, and Bayesian Inference

Claude Shannon's 1948 monograph *A Mathematical Theory of Communication* achieved a rare feat in engineering science: decades before practical silicon could approach them, Shannon established exact, unbreakable fundamental limits for lossless data compression (**source entropy $H(X)$**) and reliable transmission across noisy channels (**channel capacity $C = \max_{p(x)} I(X; Y)$**). Half a century later, researchers realized that the mathematical machinery powering modern capacity-approaching error-correcting codes—**KL divergence, bipartite factor graphs, message-passing belief propagation, and variational free energy**—is simultaneously the engine of statistical inference and probabilistic machine learning.

The late Cambridge physicist and information theorist **David J. C. MacKay** authored *Information Theory, Inference, and Learning Algorithms* (**ITILA**), freely hosted online in full PDF alongside his 16 recorded Cambridge lectures. Unlike traditional coding textbooks that stop at 1960s cyclic polynomial algebra, MacKay played a central role in the modern revival of **Low-Density Parity-Check (LDPC)** codes. Studying ITILA teaches you how the sparse-graph message-passing decoders running inside every 5G NR modem, Wi-Fi 7 router, and NVMe flash SSD controller actually operate near the Shannon limit—and demonstrates why decoding a noisy codeword is mathematically identical to Bayesian inference on a graphical model. Learners seeking a brief conceptual warmup on bits, Boolean gates, and physical thermodynamic entropy can optionally skim **MIT 6.050J** for a week before diving into MacKay.

## Core Syllabus & Cross-Disciplinary Architecture

| Pillar | Core Theorems & Algorithmic Machinery | Production Industry Applications |
| :--- | :--- | :--- |
| **Source Coding & Compression** | Shannon information content, Typical Sets & AEP; Kraft inequality, Huffman trees, and **Arithmetic Coding** driven by adaptive probabilistic models | Zstandard / Brotli / H.265 CABAC entropy coders, lossless genomics & neural-weight compression |
| **Noisy-Channel Capacity** | Conditional entropy & mutual information $I(X;Y)$, BSC / BEC capacity, sphere-packing geometry of Gaussian $C = B\log_2(1 + \text{SNR})$, **Blahut-Arimoto** solver | Wireless Modulation and Coding Scheme (MCS) link-adaptation tables, optical constellation shaping |
| **Sparse-Graph Error Correction** | Parity-check matrices $\mathbf{H}$, bipartite Tanner factor graphs, **Sum-Product (Belief Propagation)** & Log-Likelihood Ratio (LLR) message passing | 5G NR data-channel LDPC ASICs, Wi-Fi 6/7, 3D TLC/QLC NAND SSD soft-decision ECC engines |
| **Bayesian Inference & MCMC** | Marginal likelihood & Bayesian Occam's razor, Metropolis-Hastings / Gibbs / **Hamiltonian Monte Carlo (HMC)**, mean-field variational free energy | High-dimensional physical parameter inversion, graphical models, neural regularization |

## LDPC Implementation Pitfalls & Python Reference Benchmark

!!! warning "Two Classic Bugs When Implementing LDPC Sum-Product Decoders: Probability Underflow & 4-Cycles"
    1. **Never multiply raw probabilities, and always clamp `tanh` inputs in the LLR domain**: Textbook factor-graph equations often write variable-node updates as products of probabilities. On realistic blocklengths ($N \ge 512$), raw probability products underflow IEEE-754 `float64` to `0.0` within five iterations! Production firmware and ASIC decoders operate strictly in **Log-Likelihood Ratios ($\text{LLR} = \ln\frac{P(c=0)}{P(c=1)}$)**: variable-node updates reduce to **pure additions**, while check-node extrinsic updates evaluate $2\operatorname{atanh}\!\left(\prod_j \tanh(L_j / 2)\right)$ (or hardware-friendly **Offset Min-Sum**). Always clamp incoming magnitudes $|L_j| \le 36.0$ (or clip the product strictly inside $(-1 + 10^{-15}, 1 - 10^{-15})$) so $\operatorname{atanh}(\pm 1.0) = \pm\infty$ never injects `NaN` across your Tanner graph!
    2. **Eliminate length-4 cycles (Girth = 4) in parity-check matrix $\mathbf{H}$**: Belief propagation is exact on trees but relies on local message independence on loopy graphs. If two variable nodes share two check nodes simultaneously (creating a 4-cycle, detectable whenever an off-diagonal entry of $\mathbf{H}\mathbf{H}^T$ exceeds $1$), messages echo back and forth in positive feedback within two iterations, causing a severe high-SNR error floor.

The standalone Python script below verifies both (1) a 12-line **Blahut-Arimoto solver** for arbitrary asymmetric discrete channels and (2) an **LLR-domain Sum-Product LDPC Belief-Propagation decoder** over a 4-cycle-free quasi-cyclic parity-check matrix ($N = 36, R_c = 1/2$), correcting multiple raw channel bit flips back to an exact zero-syndrome codeword ($\mathbf{H}\hat{\mathbf{c}} \equiv \mathbf{0} \pmod 2$):

```python
import numpy as np

# === 1. Blahut-Arimoto Numerical Capacity Solver for Arbitrary Discrete Memoryless Channels ===
def blahut_arimoto(p_y_given_x: np.ndarray, iters: int = 200) -> tuple[float, np.ndarray]:
    r = np.full(p_y_given_x.shape[0], 1.0 / p_y_given_x.shape[0])
    for _ in range(iters):
        p_y = r @ p_y_given_x
        ratio = np.divide(p_y_given_x, p_y[None, :], out=np.ones_like(p_y_given_x), where=p_y_given_x > 0)
        c = np.exp(np.sum(p_y_given_x * np.log(np.maximum(ratio, 1e-300)), axis=1))
        r = (r * c) / np.sum(r * c)
    return float(np.sum(r * np.log2(c))), r

cap_z, opt_r = blahut_arimoto(np.array([[1.0, 0.0], [0.2, 0.8]]))
print(f"[Blahut-Arimoto] Asymmetric Z-Channel Capacity: {cap_z:.4f} bits/use | Optimal P(X): {np.round(opt_r, 4)}")

# === 2. Girth-6 Prime Quasi-Cyclic LDPC Matrix (N=42, M=21, Rate 1/2) & LLR Sum-Product Belief Propagation ===
P = 7
I_p = np.eye(P, dtype=int)
shifts = [[(r * c) % P for c in range(6)] for r in range(3)]
H = np.block([[np.roll(I_p, s, axis=1) for s in row] for row in shifts])
assert np.max(H @ H.T - np.diag(np.diag(H @ H.T))) <= 1, "4-cycle detected in H!"

rng = np.random.default_rng(2026)
# All-zero valid codeword c = 0 mapped to BPSK +1.0 across noisy AWGN (sigma = 0.85 causes raw bit flips)
sigma = 0.85
y_rx = 1.0 + sigma * rng.standard_normal(H.shape[1])
llr_ch = 2.0 * y_rx / (sigma**2)
raw_errors = int(np.sum(llr_ch < 0))

M, N = H.shape
v2c = np.where(H == 1, llr_ch[None, :], 0.0)
c2v = np.zeros((M, N), dtype=np.float64)

for it in range(1, 21):
    # Check-to-Variable hyperbolic-tangent product rule (clamped strictly away from +-1.0)
    t_msg = np.tanh(np.clip(v2c, -36.0, 36.0) / 2.0)
    for m in range(M):
        nbrs = np.flatnonzero(H[m])
        for n in nbrs:
            prod_ext = np.prod([t_msg[m, k] for k in nbrs if k != n])
            c2v[m, n] = 2.0 * np.arctanh(np.clip(prod_ext, -1.0 + 1e-15, 1.0 - 1e-15))
    # Variable-to-Check & posterior LLR summation
    post_llr = llr_ch + np.sum(c2v, axis=0)
    c_hat = (post_llr < 0).astype(int)
    if np.all((H @ c_hat) % 2 == 0):
        print(f"[LDPC LLR Sum-Product] Raw hard errors: {raw_errors} -> Zero syndrome reached at iter {it}, residual bit errors: {int(np.sum(c_hat))}!")
        break
    v2c = np.where(H == 1, post_llr[None, :] - c2v, 0.0)
```

## Two Focused Reading Tracks Through MacKay's 640-Page Book

MacKay includes a chapter-dependency graph right at the front of ITILA so you do not have to read all 640 pages linearly:

1. **Wireless PHY, Optical & Storage Silicon Track**: Chapters 1, 2, 4, 5, 6 (Entropy, AEP, Huffman, & Arithmetic Coding) → Chapters 8, 9, 10, 11 (Noisy-Channel Coding Theorem & Gaussian Capacity) → Chapters 13, 26, 47, 48 (Factor Graphs, Sum-Product Message Passing, & LDPC / MacKay-Neal Codes).
2. **Statistical Signal Processing & Probabilistic ML Track**: Chapters 2, 3, 20, 21, 22, 28 (Bayesian Inference, Clustering, & Marginal-Likelihood Occam's Razor) → Chapters 29, 30, 33 (MCMC, Hamiltonian Monte Carlo, & Variational Free Energy).

## Curated Textbooks & Reference Repositories

- **Official Free Book & Cambridge Archive**: [David MacKay — Information Theory, Inference, and Learning Algorithms](https://www.inference.org.uk/itila/) (complete legal PDF, errata, and code archives)
- **David MacKay's 16 Full Cambridge Video Lectures**: [Information Theory, Pattern Recognition, and Neural Networks (YouTube Playlist)](https://www.youtube.com/playlist?list=PLruBu5BI5n4aFpG32iMbdWoRVAA-Vcso6)
- **MIT Introductory Companion Course**: [MIT OCW 6.050J Information and Entropy (Spring 2008)](https://ocw.mit.edu/courses/6-050j-information-and-entropy-spring-2008/)
- **Companion Open-Source Study & Implementation Repositories**:
    - MacKay ITILA chapter derivations, Arithmetic Coding, LDPC belief propagation & MCMC in Python: [appleweiping/info-theory-mackay](https://github.com/appleweiping/info-theory-mackay)
    - MIT 6.050J Information & Entropy notes and worked exercises: [appleweiping/mit-6050j-info-theory](https://github.com/appleweiping/mit-6050j-info-theory)
- **Complementary Graduate References**:
    - Thomas M. Cover & Joy A. Thomas, *Elements of Information Theory* (2nd Edition, Wiley)—standard mathematical reference for multi-user network information theory (MAC, broadcast, and rate-distortion converse proofs).
    - Tom Richardson & Rüdiger Urbanke, *Modern Coding Theory* (Cambridge University Press)—definitive graduate treatment of LDPC density evolution and threshold optimization.
