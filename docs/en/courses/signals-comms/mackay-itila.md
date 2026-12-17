# Cambridge / MIT 6.050J: Information Theory, Inference, and Learning Algorithms

> - **Institution & Instructors**: University of Cambridge (David J. C. MacKay) & MIT 6.050J (Paul Penfield Jr. / Seth Lloyd)
> - **Prerequisites**: Probability & Bayesian Fundamentals (MIT 6.041), Linear Algebra, Scientific Python
> - **Lab & Simulation Stack**: Python (`NumPy`, `SciPy`), Jupyter Notebook (Arithmetic Coding, Blahut-Arimoto, & LDPC Sum-Product Decoders)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 75–100 hours (MacKay's 16 Cambridge lectures + ~25 core textbook chapters + 4 coding & inference projects)

## Course Positioning: Unifying Shannon Capacity, Modern LDPC Codes, and Bayesian Machine Learning

Claude Shannon's 1948 monograph *A Mathematical Theory of Communication* did something almost unprecedented in engineering history: before practical hardware existed to approach them, Shannon proved exact, unbreakable fundamental limits for lossless data compression (**entropy `H(X)`**) and reliable transmission over noisy channels (**channel capacity `C = max I(X; Y)`**). Half a century later, engineers discovered that the exact mathematical machinery powering capacity-approaching codes—**KL divergence, factor graphs, message-passing belief propagation, and variational free energy**—is simultaneously the backbone of statistical inference and modern machine learning.

The late Cambridge physicist and information theorist **David J. C. MacKay** authored one of the greatest technical books of our era, *Information Theory, Inference, and Learning Algorithms* (**ITILA**), freely hosted online alongside his 16 recorded Cambridge lectures. Unlike dry theorem-proof textbooks that stop at 1960s algebraic block codes, MacKay teaches you how modern **Low-Density Parity-Check (LDPC)** codes inside 5G modems, Wi-Fi transceivers, and NVMe SSD controllers actually decode near the Shannon limit—and shows how decoding a noisy codeword is mathematically identical to Bayesian inference on a graphical model. Beginners seeking a gentler conceptual ramp into bits, logic gates, and physical thermodynamic entropy can optionally skim **MIT 6.050J** first before diving into MacKay.

## Core Syllabus & Cross-Disciplinary Highlights

1. **Source Coding & Practical Compression**: Shannon information content, Typical Sets & Asymptotic Equipartition Property (AEP); Kraft inequality, optimal Huffman symbol codes, and **Arithmetic Coding** coupled with predictive probabilistic models that shatter the 1-bit-per-symbol floor.
2. **Noisy-Channel Coding Theorem & Capacity**: Conditional entropy, mutual information `I(X; Y)`, Binary Symmetric / Erasure Channels (BSC / BEC), sphere-packing geometry of the Gaussian `C = B log2(1 + S/N)` limit, and numerical **Blahut-Arimoto** capacity computation for arbitrary discrete memoryless channels.
3. **Sparse-Graph Error-Correcting Codes (LDPC & Factor Graphs)**: From `(7, 4)` Hamming codes to bipartite Tanner graphs, deriving the **Sum-Product (Belief Propagation)** message-passing algorithm that revived Gallager's LDPC codes.
4. **Bayesian Inference, MCMC & Variational Learning**: Marginal likelihood & Bayesian Occam's razor, Metropolis-Hastings, Gibbs & Hamiltonian Monte Carlo (HMC) sampling, variational free-energy minimization, and Hopfield associative networks.

## Implementation Pitfalls & Python Reference Verification

!!! tip "Numerical Stability in LDPC Belief-Propagation Decoders: Always Work in LLR Domain"
    Textbook factor-graph equations often multiply raw probabilities across variable nodes. On realistic blocklengths (`N >= 512`), raw probability products underflow IEEE-754 float64 within a handful of iterations! Production firmware and ASIC decoders operate strictly in **Log-Likelihood Ratios (`LLR = ln(P(x=0) / P(x=1))`)**: variable-node updates become **pure additions**, while check-node updates use `2 * atanh(prod(tanh(LLR / 2)))` (or hardware-friendly offset Min-Sum). Always clip `LLR` magnitudes (e.g., `±38.0`, keeping `|LLR/2| <= 19.0`) before `tanh` so `atanh(±1.0)` never injects `±inf` NaNs into your graph!

Don't limit channel capacity study to closed-form symmetric channels—implement the **Blahut-Arimoto algorithm** in 15 lines of `NumPy` to compute exact capacity and optimal input priors for any asymmetric discrete channel:

```python
import numpy as np

def blahut_arimoto_capacity(p_y_given_x: np.ndarray, iters: int = 200) -> tuple[float, np.ndarray]:
    """Compute Shannon capacity (bits/use) and optimal input distribution r(x) for transition matrix P(Y|X)."""
    n_x, _ = p_y_given_x.shape
    r = np.full(n_x, 1.0 / n_x)
    for _ in range(iters):
        p_y = r @ p_y_given_x
        ratio = np.divide(p_y_given_x, p_y[None, :], out=np.ones_like(p_y_given_x), where=p_y_given_x > 0)
        c = np.exp(np.sum(p_y_given_x * np.log(np.maximum(ratio, 1e-300)), axis=1))
        r = (r * c) / np.sum(r * c)
    return float(np.sum(r * np.log2(c))), r

# Asymmetric Z-Channel (0 -> 0 cleanly; 1 flips to 0 with probability 0.2)
cap, opt_r = blahut_arimoto_capacity(np.array([[1.0, 0.0], [0.2, 0.8]]))
print(f"Z-Channel Capacity: {cap:.4f} bits/use | Optimal prior P(X): {np.round(opt_r, 4)}")
```

## Two Focused Reading Tracks Through MacKay's 640-Page Book

- **Communications, Storage & Coding Track**: Chapters 1, 2, 4, 5, 6 (Entropy, Huffman, & Arithmetic Coding) → Chapters 8, 9, 10, 11 (Channel Coding Theorem & Gaussian Capacity) → Chapters 13, 26, 47, 48 (Factor Graphs, Sum-Product Algorithm, & LDPC Codes).
- **Statistical Signal Processing & Machine Learning Track**: Chapters 2, 3, 20, 21, 22, 28 (Bayesian Inference, Model Comparison & Occam's Razor) → Chapters 29, 30, 33 (Markov Chain Monte Carlo, Hamiltonian MC, & Variational Free Energy).

## Curated Textbooks & Reference Repositories

- **Official Free Book & Cambridge Course Archive**: [David MacKay — Information Theory, Inference, and Learning Algorithms](https://www.inference.org.uk/itila/) (complete legal PDF, errata, and software archives)
- **David MacKay's 16 Full Cambridge Video Lectures**: [Information Theory, Pattern Recognition, and Neural Networks (YouTube Playlist)](https://www.youtube.com/playlist?list=PLruBu5BI5n4aFpG32iMbdWoRVAA-Vcso6)
- **MIT Introductory Companion Course**: [MIT OCW 6.050J Information and Entropy](https://ocw.mit.edu/courses/6-050j-information-and-entropy-spring-2008/)
- **Companion Open-Source Study & Implementation Repositories**:
    - MacKay ITILA chapter notes, Arithmetic Coding, LDPC belief propagation & MCMC implementations: [appleweiping/info-theory-mackay](https://github.com/appleweiping/info-theory-mackay)
    - MIT 6.050J Information & Entropy notes and exercises: [appleweiping/mit-6050j-info-theory](https://github.com/appleweiping/mit-6050j-info-theory)
- **Complementary Mathematical Reference**: Thomas M. Cover & Joy A. Thomas, *Elements of Information Theory* (2nd Edition, Wiley)—pair with MacKay whenever you need rigorous converse proofs for network information theory (multiple-access, broadcast, and rate-distortion regions).
