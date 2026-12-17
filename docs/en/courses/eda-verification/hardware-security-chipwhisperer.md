# Hardware Security & Side-Channel Analysis (`ChipWhisperer`)

> - **Open Curriculum & Creators**: NewAE Technology `ChipWhisperer` Open Training Suite (created by Dr. Colin O'Flynn) + MIT / Purdue Hardware Security Foundations
> - **Prerequisites**: CMOS inverter switching physics, embedded C & digital RTL fundamentals, and basic linear statistics (Pearson correlation coefficient)
> - **Lab & Simulation Stack**: `Python 3` (`NumPy`, `Jupyter`), `ChipWhisperer` open pre-captured power trace datasets (zero hardware needed to code all attacks; optional sub-USD 60 `ChipWhisperer-Nano` or `CW-Lite` board for live silicon glitching), `Verilator`
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 60–80 hours (SCA101/201 power analysis ~35 hours + FAULT101 clock/voltage fault injection ~25 hours + masked RTL countermeasures ~20 hours)

## Why Mathematically Unbreakable AES-128 Leaks Its Key in 50 Power Traces

In an abstract cryptography lecture, 128-bit AES has $2^{128} \approx 3.4 \times 10^{38}$ keys—utterly immune to brute-force search across cosmological timescales. Yet the moment that algorithm executes on a physical CMOS microcontroller, FPGA, or SoC security enclave, **silicon is not an abstract Turing machine; it is an analog circuit broadcasting internal register bit transitions onto its power rails and near-field electromagnetic spectrum every nanosecond.**

By placing a tiny shunt resistor in series with a target chip's $V_{DD}$ pin and recording just **50 to 100 microampere power traces** during encryption, a 45-line Python script recovers all 16 secret key bytes in under two seconds. Worse yet, without knowing any key at all, injecting a single nanosecond clock or voltage glitch during a secure-boot RSA signature check deliberately violates flip-flop setup timing—causing the CPU to skip the branch guarding privileged firmware execution!

Created by hardware-security researcher **Colin O'Flynn**, the open-source **`ChipWhisperer` Jupyter curriculum (`SCA101`, `SCA201`, `FAULT101`)** democratized physical silicon security—replacing USD 50,000 high-bandwidth oscilloscope racks with open synchronous-sampling hardware and bundling real pre-captured target traces right inside GitHub so anyone can write and verify production side-channel attacks and RTL defenses on a laptop today.

---

## Four Core Pillars of Physical Silicon Attacks & Defenses

### 1. CMOS Dynamic Switching Physics: Hamming Weight & Hamming Distance Leakage

Every CMOS logic gate charges and discharges parasitic nodal capacitances according to:
$$P_{\text{dyn}} \propto \alpha C_L V_{DD}^2 f$$
When an 8-bit pre-charged microcontroller data bus transitions from `0x00` to `0xFF`, eight PMOS pull-up networks draw current simultaneously from $V_{DD}$ to charge eight bus lines; transitioning to `0x01` charges only one.

- **Microcontroller Bus Leakage (Hamming Weight, HW)**: On common embedded MCUs whose internal read buses pre-charge or clear between cycles, instantaneous supply current scales linearly with the **Hamming Weight** $\text{HW}(v)$ (the count of `1` bits in the byte $v$ traversing the bus).
- **Hardware Register Leakage (Hamming Distance, HD)**: Inside pipelined FPGA or ASIC AES accelerators where a state register updates directly from $v_{\text{prev}}$ to $v_{\text{next}}$ on a clock edge, instantaneous current draw correlates with the **Hamming Distance** $\text{HD}(v_{\text{prev}}, v_{\text{next}}) = \text{HW}(v_{\text{prev}} \oplus v_{\text{next}})$.

### 2. Divide-and-Conquer Key Recovery: Correlation Power Analysis (CPA)

CPA avoids searching $2^{128}$ keys simultaneously because Round 1 of AES applies `AddRoundKey` followed by the non-linear `SubBytes` S-Box **independently on each of the 16 state bytes**. For byte position $j \in \{0,\dots,15\}$ and known plaintext byte $P_{i,j}$ on trace $i$, there are only **256 possible subkey hypotheses** $k_g \in \{0,\dots,255\}$:
$$v_{i,j}(k_g) = \text{SBox}\big(P_{i,j} \oplus k_g\big)$$

Computing the **Pearson Correlation Coefficient ($\rho$)** between the hypothesized Hamming-weight vector $h_i(k_g) = \text{HW}(v_{i,j}(k_g))$ and the measured power trace matrix across every time sample $t$:

- All 255 wrong key guesses map through the highly non-linear Rijndael S-Box to uncorrelated pseudo-random bit counts ($\rho \approx 0$ everywhere);
- Only the true subkey $k^*$ produces a sharp correlation spike ($|\rho| > 0.6$) at the exact clock sample $t^*$ where hardware evaluates byte $j$! **An impossible $2^{128}$ search collapses into $16 \times 256 = 4{,}096$ vector dot products.**

### 3. Active Fault Injection: Clock Glitching & Crowbar Voltage Brownouts

Connecting directly back to our setup-slack equation $T_{\text{clk}} \ge t_{\text{cq}} + t_{\text{comb}} + t_{\text{setup}}$ from [UCSD CSE 241A & OpenSTA](ucsd-sta-physical-design.md):

- **Single-Cycle Clock Glitching**: Splicing an extra rising clock edge just 7 ns after a normal edge momentarily shrinks $T_{\text{clk}}$ below critical-path propagation delay—latching corrupted instruction-decode bits (turning a conditional branch into an **instruction skip**) or corrupting loop counters to dump raw SRAM over UART.
- **Crowbar Voltage Glitching**: Firing a low-$R_{\text{DS(on)}}$ MOSFET across $V_{CC}$ to ground for tens of nanoseconds starves local standard cells of supply voltage, stretching gate propagation delays past $T_{\text{clk}}$ without touching the clock pin—and enabling differential fault attacks (such as Bellcore CRT-RSA single-fault private-key extraction).

### 4. Hardware & Firmware Countermeasures: Constant-Time, Masking & Canaries

- **Constant-Time, Branchless Execution**: Eliminating secret-dependent branches (which leak RSA/ECC bits visually in a single **Simple Power Analysis** trace) and secret-indexed cache table lookups.
- **Boolean Masking & Domain-Oriented Masking (DOM)**: Splitting every sensitive variable $x$ using fresh True Random Number Generator (TRNG) randomness $m$ into statistically independent shares $(x_0, x_1) = (m, \; x \oplus m)$. Observing either share individually reveals pure uniform noise ($\rho = 0$ against first-order CPA), provided pipelined register barriers prevent combinational logic glitches from momentarily recombining shares inside non-linear S-Box AND gates!
- **Dual-Rail Glitch Sensors & Redundant Control Flow**: Embedding delay-chain timing canaries, dual-core lockstep comparators, and hardened multi-bit hamming-distance security flags (`0x5A3C` vs. `0xA5C3` rather than `0` vs. `1`).

---

## Hands-On Mini-Lab: Vectorized AES-128 CPA Key Recovery in 45 Lines of Python

Run this self-contained `NumPy` script (swap the synthetic noisy trace generator directly with any `ChipWhisperer` `.npy` trace array!) to watch CPA recover all 16 bytes of an AES-128 key from **60 noisy traces** in under 100 milliseconds:

```python
#!/usr/bin/env python3
"""Vectorized Correlation Power Analysis (CPA) breaking AES-128 in 60 traces."""
import numpy as np

AES_SBOX = np.array([
    0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
    0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
    0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
    0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
    0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
    0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
    0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
    0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
    0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
    0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
    0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
    0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
    0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
    0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
    0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
    0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,
], dtype=np.uint8)
HW = np.array([bin(x).count("1") for x in range(256)], dtype=np.float64)

def cpa_recover_aes128(plaintexts: np.ndarray, traces: np.ndarray) -> np.ndarray:
    """Recover all 16 AES-128 key bytes via vectorized Pearson correlation."""
    t_diff = traces - traces.mean(axis=0, keepdims=True)
    t_norm = np.linalg.norm(t_diff, axis=0, keepdims=True) + 1e-12
    recovered = np.zeros(16, dtype=np.uint8)

    guesses = np.arange(256, dtype=np.uint8)[None, :]  # (1, 256)
    for b in range(16):
        # Hypothesized Round-1 SBox Hamming Weight matrix: (N_traces, 256)
        sbox_out = AES_SBOX[plaintexts[:, b:b+1] ^ guesses]
        h_mat = HW[sbox_out]
        h_diff = h_mat - h_mat.mean(axis=0, keepdims=True)
        h_norm = np.linalg.norm(h_diff, axis=0, keepdims=True) + 1e-12

        # Compute (256 guesses x N_samples) Pearson correlations in one GEMM
        rho = (h_diff.T @ t_diff) / (h_norm.T @ t_norm)
        best_guess = int(np.unravel_index(np.argmax(np.abs(rho)), rho.shape)[0])
        recovered[b] = best_guess
    return recovered

if __name__ == "__main__":
    rng = np.random.default_rng(42)
    true_key = np.frombuffer(b"EEDIY_SILICON_26", dtype=np.uint8)
    N_TRACES, N_SAMPLES = 60, 120
    pts = rng.integers(0, 256, size=(N_TRACES, 16), dtype=np.uint8)

    # Simulate noisy shunt-resistor power traces (high thermal noise sigma = 2.2)
    traces = rng.normal(0.0, 2.2, size=(N_TRACES, N_SAMPLES))
    for b in range(16):
        traces[:, 20 + 5 * b] += HW[AES_SBOX[pts[:, b] ^ true_key[b]]]

    cracked = cpa_recover_aes128(pts, traces)
    print("True AES-128 Key   :", bytes(true_key).hex())
    print("CPA Cracked Key    :", bytes(cracked).hex())
    assert np.array_equal(true_key, cracked)
```

---

## Hardware Security Engineering Pitfalls

!!! warning "Two Subtle Traps in Side-Channel Measurement & Countermeasure Design"
    - **Asynchronous Oscilloscope Drift vs. Synchronous Clock Locking**: Standard bench oscilloscopes sample on an independent crystal clock, causing subtle phase drift across traces that smears correlation peaks and demands thousands of traces or dynamic time-warping alignment. `ChipWhisperer` multiplies its ADC sampling clock *phase-locked directly to the target MCU's system clock* ($4\times f_{\text{target}}$), achieving sub-nanosecond sample alignment with an inexpensive low-MSPS ADC!
    - **Synthesis & Compiler Optimizers Silently Deleting Your Masking**: Writing `(secret ^ mask) ^ mask` in naive RTL or C invites `Yosys`/`ABC` or `gcc -O2` to simplify `mask ^ mask` to zero—exposing raw unmasked secrets on silicon! Masked hardware shares require explicit `(* keep = "true" *)` flip-flop pipeline boundaries to block combinational glitch recombination, and hardened firmware must always be verified via `objdump -d` and empirical Test Vector Leakage Assessment (`TVLA` Welch's $t$-test).

---

## Public Resources & Verified Links

- **`ChipWhisperer` Official Interactive Jupyter Courses (`SCA101`, `SCA201`, `FAULT101` + bundled pre-recorded traces)**: <https://github.com/newaetech/chipwhisperer-jupyter>
- **`ChipWhisperer` Open-Source Hardware & Python API Documentation**: <https://chipwhisperer.readthedocs.io/>
- **Companion Reference Book (*The Hardware Hacking Handbook* by Colin O'Flynn & Jasper van Woudenberg)**: <https://nostarch.com/hardwarehacking>
