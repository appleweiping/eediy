# 硬件安全与侧信道分析实战：ChipWhisperer 功耗破解与毛刺攻防（Hardware Security & Side-Channel Analysis）

> - **核心开源课程与导师**：NewAE Technology `ChipWhisperer` 开源实验体系（Colin O'Flynn 博士创立） + MIT / Purdue 硬件安全经典课程脉络
> - **先修要求**：CMOS 反相器充放电物理常识、嵌入式 C 与数字 RTL 基础、线性相关系数（Pearson Correlation）统计概念
> - **实验与仿真工具栈**：`Python 3` (`NumPy` / `Jupyter`)、`ChipWhisperer` 开源预采样功耗波形集（无需买板即可直接跑通完整破解算法！进阶可配百元级 `ChipWhisperer-Nano` / `CW-Lite` 实板）、`Verilator`
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：60–80 小时（SCA101 功耗侧信道破解 30 小时 + FAULT101 时钟/电压毛刺故障注入 25 小时 + 抗侧信道掩码 RTL 加固 20 小时）

## 课程定位：为什么暴力穷举要算宇宙年龄的 AES-128，在真实芯片上 50 条电流波形就被秒破？

在纯软件密码学教材里，128 位高级加密标准（AES-128）拥有 $2^{128} \approx 3.4 \times 10^{38}$ 个可能密钥，哪怕动用全人类的超级计算机暴力穷举十亿年也无法撼动分毫。然而，一旦这套数学上无懈可击的算法跑在一颗真实的 CMOS 微控制器、FPGA 或 SoC 安全核上，**芯片并不是一台抽象的图灵机，而是一个每纳秒都在向电源轨和电磁空间广播内部比特翻转的模拟物理器件**！

只要在靶芯片的 $V_{DD}$ 供电引脚串联一颗几欧姆的采样电阻（Shunt Resistor），采集仅仅 **50 到 100 条**加密时的微安级瞬态压降波形，一段不到 40 行的 Python 脚本就能在 **2 秒钟内**把 16 字节（128-bit）AES 完整主密钥逐字节扒得一干二净；甚至无需知道密钥，只需在芯片检验固件 RSA 签名的那一纳秒向电源或时钟线打入一个精确的毛刺脉冲，就能直接诱发触发器建立时间违例，让 CPU 跳过 `if (sig_valid == 0) halt();` 分支指令，大摇大摆进入最高权限调试终端！

由硬件安全专家 **Colin O'Flynn** 开源的 **`ChipWhisperer` Jupyter 交互式课程（SCA101 / SCA201 / FAULT101）**，彻底打破了以往硬件安全实验动辄需要数十万元高速示波器与昂贵探头的门槛。哪怕你手头暂时没有买任何硬件靶板，官方仓库也内置了真实 ARM Cortex-M / AVR / FPGA 采集的预录波形集，让你零成本亲手复现工业级物理侧信道攻击与 RTL 硬件加固。

---

## 四大核心攻防支柱：从 CMOS 电容充放电到掩码硬件加固

### 1. 物理泄漏根源：CMOS 动态翻转功耗与汉明重量/汉明距离模型

回顾 CMOS 反相器的动态功耗物理公式：
$$P_{\text{dyn}} \propto \alpha C_L V_{DD}^2 f$$
当内部一条 8 位数据总线或寄存器从全零 `0x00` 翻转为 `0xFF` 时，8 颗 PMOS 管同时导通从 $V_{DD}$ 抽取电荷给负载电容 $C_L$ 充电；而若只翻转为 `0x01`，则仅有 1 颗负载电容吸取充电电流！

- **微控制器总线泄漏（汉明重量 Hamming Weight, HW）**：许多 MCU 内部预充电数据总线在取数周期从 `0x00` 跳变到目标字节 $v$，瞬态电流峰值与 $v$ 中 `1` 的个数 $\text{HW}(v)$ 呈高度线性正相关！
- **硬件寄存器翻转泄漏（汉明距离 Hamming Distance, HD）**：在 FPGA 或专用 ASIC 硬件 AES 加速器中，寄存器直接在上一拍旧值 $v_{\text{prev}}$ 基础上翻转为新值 $v_{\text{next}}$，此时瞬态功耗与**异或翻转比特数** $\text{HD}(v_{\text{prev}}, v_{\text{next}}) = \text{HW}(v_{\text{prev}} \oplus v_{\text{next}})$ 成正比。

### 2. 分而治之的降维打击：相关性功耗分析（CPA）秒破 AES-128

为什么不用穷举 $2^{128}$？因为 AES 第一轮的 `AddRoundKey` 与 `SubBytes`（非线性 S-Box 查表）是**按单字节独立运算**的！对于第 $j \in \{0,\dots,15\}$ 个密钥字节，在已知第 $i$ 次加密输入明文字节 $P_{i,j}$ 的条件下，中间状态字节为：
$$v_{i,j}(k_g) = \text{SBox}\big(P_{i,j} \oplus k_g\big), \quad k_g \in \{0, 1, \dots, 255\}$$

攻击者只需对这单字节的 **256 种候选猜测 $k_g$** 建立假设功耗向量 $h_i(k_g) = \text{HW}\big(v_{i,j}(k_g)\big)$，计算它与实测波形矩阵在每个采样时刻 $t$ 的**皮尔逊相关系数（Pearson Correlation Coefficient $\rho$）**：

- 错误的密钥猜测经高度非线性的 `SBox` 搅乱后，假设汉明重量与真实电流完全不相关（$\rho \approx 0$）；
- 唯独命中真实密钥字节 $k^*$ 时，在 CPU/硬件恰好执行第 $j$ 字节 `SubBytes` 的那个时钟采样点 $t^*$ 上，相关系数会像针尖一样刺出显著尖峰（$|\rho| > 0.6$）！**$2^{128}$ 的天文复杂度瞬间坍缩为 $16 \times 256 = 4096$ 次毫秒级内积运算！**

### 3. 主动故障注入：时钟毛刺（Clock Glitching）与电压毛刺（Voltage Crowbar）

直接衔接我们在 [UCSD 静态时序分析](ucsd-sta-physical-design.md) 中学到的建立时间不等式 $T_{\text{clk}} \ge t_{\text{cq}} + t_{\text{comb}} + t_{\text{setup}}$：

- **单周期时钟毛刺**：攻击者在正常 100 ns（10 MHz）时钟流中，精确瞄准芯片执行密码比对或循环边界判断的那一拍，突然塞入一个间距仅 8 ns 的双脉冲短周期。此时慢速进位链或跳转译码路径还没来得及传播完就被触发器强行采样，导致指令解码退化为空操作（Instruction Skip）或循环提前退出（把 AES 10 轮加密强行截断在第 9 轮导出差分故障密钥）！
- **Crowbar 电压毛刺**：用一颗高速 MOSFET 在几十纳秒内将芯片 $V_{CC}$ 引脚短暂对地短路（需临时焊掉去耦电容或直连内核供电脚），拉低局部供电电压使门延迟瞬时暴涨，达到与时钟毛刺完全相同的建立时间违例效果。

### 4. 软硬件协同防御：常数时间、布尔掩码（Boolean Masking）与双轨冗余

- **彻底消灭秘密相关分支与查表（Constant-Time Execution）**：严禁出现 `if (secret_bit)`（用 SPA 单条功耗波形就能直接肉眼读出 RSA/ECC 私钥比特！）或依赖秘密下标的缓存查表。
- **一阶及高阶布尔掩码（Masking / DOM）**：每次运算前从硬件真随机数发生器（TRNG）抽取新鲜随机掩码 $m$，将敏感中间值拆分为两个统计独立的份额 $(x_0, x_1) = (m, \; x \oplus m)$。单独观测任何一根总线的汉明重量都是均匀白噪声，一阶 CPA 相关系数严格归零（在非线性与门 S-Box 处需采用 **Domain-Oriented Masking, DOM** 或阈值实现 TI，并插入寄存器级严防组合逻辑毛刺合并掩码份额！）。
- **抗毛刺硬件传感器与控制流完整性**：片上部署故意走长延迟关键路径的金丝雀故障检测器（Glitch Canary Detector）、双核锁步冗余比较以及指令计数校验。

---

## 动手迷你实验：45 行 `NumPy` 向量化 CPA 功耗侧信道攻击引擎

下面这段零外部密码库依赖的 Python 脚本自带合成物理泄漏模拟器（你也可以直接 `np.load()` 替换为 `ChipWhisperer` 官方实测 `.npy` 波形集），直观演示如何仅凭 **60 条带强高斯热噪声的功耗波形**，在 0.1 秒内 100% 恢复整条 128-bit AES 硬件密钥：

```python
#!/usr/bin/env python3
"""Vectorized Correlation Power Analysis (CPA) breaking AES-128 in 60 traces."""
import numpy as np

# Standard Rijndael AES S-Box (first 256-entry lookup table generated algebraically)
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
    # Center & normalize power traces across trace axis: (N_traces, N_samples)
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

        # Correlation matrix across all (256 key guesses x N_samples) at once!
        rho = (h_diff.T @ t_diff) / (h_norm.T @ t_norm)
        best_guess = int(np.unravel_index(np.argmax(np.abs(rho)), rho.shape)[0])
        recovered[b] = best_guess
    return recovered

if __name__ == "__main__":
    rng = np.random.default_rng(42)
    true_key = np.frombuffer(b"EEDIY_SILICON_26", dtype=np.uint8)
    N_TRACES, N_SAMPLES = 60, 120
    pts = rng.integers(0, 256, size=(N_TRACES, 16), dtype=np.uint8)

    # Simulate noisy shunt-resistor traces (SNR < 1: sigma_noise = 2.2)
    traces = rng.normal(0.0, 2.2, size=(N_TRACES, N_SAMPLES))
    for b in range(16):
        traces[:, 20 + 5 * b] += HW[AES_SBOX[pts[:, b] ^ true_key[b]]]

    cracked = cpa_recover_aes128(pts, traces)
    print("True AES-128 Key   :", bytes(true_key).hex())
    print("CPA Cracked Key    :", bytes(cracked).hex())
    assert np.array_equal(true_key, cracked)
```

---

## 硬件安全实战避坑指南

!!! warning "侧信道实验与抗泄漏 RTL 设计中最隐蔽的两个深坑"
    - **异步示波器过采样 vs. `ChipWhisperer` 同源同步采样**：用几万元的普通台式示波器做 CPA 经常需要几千条波形才能对齐，因为示波器晶振与靶芯片内部时钟存在微小频偏与相位抖动，导致第 $i$ 条波形的 `SubBytes` 峰值左右漂移抵消了相关性！`ChipWhisperer` 最精妙的硬件设计是**让采样 ADC 直接锁相倍频自靶芯片的同一根工作时钟（Synchronous Sampling，仅需 4 倍频采样率）**，天然实现亚纳秒级相位锁定。
    - **综合器与 C 编译器优化悄悄剥离掉你的掩码防护！**：如果你在 Verilog 里写 `(secret ^ mask) ^ mask`，或者在 C 代码里写完掩码运算却没加屏障，`Yosys` / `Design Compiler` 或 `gcc -O2` 会自以为聪明地应用布尔结合律，**直接把随机掩码 `mask ^ mask` 化简消掉，让秘密明文重新裸奔在硅片总线上！** 硬件掩码份额之间必须插入 `(* keep = "true" *)` 寄存器边界隔离组合毛刺，软件侧信道防护必须反汇编 `objdump -d` 逐条核验机器指令！
    - **缺少统计泄漏检验（TVLA Welch's $t$-test）闭环验证**：写完抗侧信道掩码模块后，绝不能仅凭“跑了一次标准 CPA 没搜出密钥”就宣称安全——高阶二阶中心矩攻击或局部毛刺泄漏依然可能破防。工业界芯片安全认证统一采用非特定测试向量泄漏评估（TVLA），对比固定明文组与随机明文组的逐点样本均值差，确保全时间轴 $|t\text{-value}| < 4.5$。

---

## 公开资源与官方链接

- **`ChipWhisperer` 官方开源交互式 Jupyter 教程全集（含 SCA101 / SCA201 / FAULT101 及预采样离线波形数据）**：<https://github.com/newaetech/chipwhisperer-jupyter>
- **`ChipWhisperer` 官方技术文档与硬件原理图开源站**：<https://chipwhisperer.readthedocs.io/>
- **Colin O'Flynn 与 Jasper van Woudenberg 配套权威专著主页（*The Hardware Hacking Handbook*）**：<https://nostarch.com/hardwarehacking>
