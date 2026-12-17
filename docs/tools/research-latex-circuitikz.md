# EE 顶会顶刊文献检索（`ISSCC/JSSC/DAC/ICCAD/IEDM/TPEL`）与 `LaTeX + CircuiTikZ + WaveDrom` 出版级论文绘图

当你的学习从本科基础课迈向高阶专题、毕业设计或科研投稿时，获取一手知识的渠道就必须从教科书切换到**学术前沿文献（Primary Literature）**；与此同时，你交付技术报告与学术论文的方式，也必须告别“Word 文档贴满黑底绿线的仿真器截图”。

与纯计算机科学（CS，几乎所有成果首发于 arXiv 与顶会）不同，**电子与计算机工程（EE / ECE）有着独特的“旗舰顶会 + IEEE Transactions 权威期刊双轨制”生态**——最硬核的流片芯片、新型宽禁带功率变换器与毫米波天线论文往往**根本不挂 arXiv**，而是沉淀在 **IEEE Xplore** 数据库中。本指南为你梳理了 EE 各二级学科的核心文献版图、硬件论文“真硅片 vs. 纯仿真”鉴真精读法，以及直接可编译的 **`LaTeX` + `CircuiTikZ` + `pgfplots` + `WaveDrom` 纯代码出版级矢量绘图工作流**。

---

## 一、 EE 六大核心方向旗舰顶会与权威期刊版图

做文献调研（Literature Survey）时，千万不要在搜索引擎里漫无目的地乱看低质量水刊——**只盯住各领域公认的旗舰会议与 IEEE Transactions 主刊近五年的论文，就能迅速摸清工业界与顶尖高校的真实技术边界**：

| 专业领域 | 旗舰顶级学术会议（Conference） | 权威归档期刊（Archival Journal） | 文献特色与阅读重点 |
| --- | --- | --- | --- |
| **1. 模拟/射频/混合信号与数字芯片设计** | **`ISSCC`**（每年 2 月旧金山，“芯片奥林匹克”）<br>**`VLSI Symposium`**、**`CICC`**、**`ESSERC`** | **`IEEE JSSC`** (*Journal of Solid-State Circuits*)<br>`IEEE TCAS-I` / `TCAS-II`、`SSC-L` | `ISSCC` 几乎篇篇要求展出**真实流片晶圆显微照片（Die Micrograph）与仪器实测数据**；获邀扩展后的长文发表于 `JSSC`，电路细节与噪声推导最为详尽 |
| **2. 半导体物理、先进制程与硅光/MEMS** | **`IEDM`**（国际电子器件会议，台积电/Intel 首发 2nm/GAA 节点主阵地）<br>**`OFC`** / **`CLEO`**（光通信）、**`MEMS`** | **`IEEE EDL`** (*Electron Device Letters*)<br>**`IEEE TED`**、`JLT`、`Nature Electronics` | 聚焦新材料（GaN/SiC/2D）、新型晶体管结构、非易失存储与片上光互连器件物理表征 |
| **3. 计算机体系结构与 EDA 设计自动化** | **体系结构四大顶会**：**`ISCA`**、**`MICRO`**、**`HPCA`**、**`ASPLOS`**<br>**EDA 顶会**：**`DAC`**、**`ICCAD`**、**`DATE`** | **`IEEE TCAD`** (*CAD of Integrated Circuits and Systems*)、`IEEE TOC` | 最接近 CS 文化，大多开源 C++/RTL 模拟器、综合布局布线算法源码并同步发布于 `arXiv (cs.AR)` |
| **4. 电力电子、电机驱动与现代电力系统** | **`APEC`**（应用电力电子展与会议）、**`ECCE`** | **`IEEE TPEL`** (*Trans. on Power Electronics*)<br>**`IEEE TIE`**、`IEEE JESTPE`、`IEEE TPWRS` | 极其看重千瓦级实体样机效率曲线、开关波形温升、EMI 实测与控制环路动态阶跃响应 |
| **5. 电磁场、微波射频与天线工程** | **`IEEE IMS`**（国际微波研讨会）、**`AP-S`** | **`IEEE TMTT`** (*Microwave Theory and Tech.*)<br>**`IEEE TAP`** (*Antennas and Propagation*) | 要求全波电磁仿真（FDTD/FEM）与微波暗室/矢量网络分析仪（VNA）S 参数及辐射方向图严格吻合 |
| **6. 信号处理、通信信息论与控制机器人** | **`ICASSP`**、**`ISIT`**、**`ICC/GLOBECOM`**<br>**控制与机器人**：**`CDC`**、**`ICRA`**、**`RSS`**、**`IROS`** | **`IEEE TSP`**、**`IEEE TIT`**、**`IEEE TWC`**<br>**`IEEE TAC`**、**`Automatica`**、**`IEEE TRO`** | 强调严格的数学定理收敛性证明（信息论界/李雅普诺夫稳定证明）与公开基准或真机实验复现 |

---

## 二、 硬件论文“三遍鉴真精读法”：一眼看穿纯仿真水分与 FoM 指标

读一篇芯片或硬件系统论文（以一篇 `JSSC` 数据转换器或 `TPEL` 电源论文为例），建议配合 **Zotero + Better BibTeX** 管理参考文献，并严格按以下三遍扫描法拆解：

1. **第一遍（5 分钟定真伪）—— 先翻到最后两页找“晶圆显微照 / 样机实物图”与“测试仪器连接图”！**
   - 在硬件领域，**纯 SPICE 前仿甚至 PEX 后仿结果与真实流片实测之间隔着一条巨大的鸿沟**（真实封装键合线有 `2 nH` 寄生电感、电源轨有衬底耦合噪声、PCB 有焊接漏电）。如果一篇电路论文通篇只有 `Simulated Results` 而没有任何芯片显微照（Die Photo）或台式仪器实测照片，阅读时务必对其宣称的极限指标保留三分警惕。
2. **第二遍（15 分钟抓定位）—— 直接研读末尾的 `Comparison with Prior Art`（前人工作对比大表）与 `FoM`（品质因数）**：
   - 任何单一硬件指标都可以靠牺牲其他维度换来（比如拿 10 倍功耗硬堆带宽）。因此每个硬件子领域都有标准化的**综合品质因数（Figure of Merit, FoM）**——例如在 [Stanford EE 315 ADC 课程](../courses/mixed-signal-ic/stanford-ee315-adc.md) 中衡量中低精度转换器能效的 **Walden FoM**：
     $$\text{FoM}_W = \frac{\text{Power}}{2^{\text{ENOB}} \cdot f_{s,\text{Nyquist}}} \quad (\text{单位：fJ/conversion-step，越小越好})$$
     以及衡量高精度热噪声受限转换器的 **Schreier FoM**：
     $$\text{FoM}_S = \text{SNDR}_{\text{dB}} + 10\log_{10}\!\left(\frac{\text{BW}}{\text{Power}}\right) \quad (\text{单位：dB，越大越好})$$
   - 对比表格能让你在 10 分钟内看懂作者到底是在同样工艺下把功耗砍半了，还是在牺牲面积的前提下换取了线性度突破。
3. **第三遍（60 分钟深抠架构）—— 带着问题重推核心电路拓扑**：遮住正文，看着主架构框图自己问自己：“传统电路卡在哪个寄生电容或压降瓶颈上？作者新加的这组交叉耦合电容或校准环路引入了什么新代价（启动死区、面积还是时钟偏斜敏感度）？我能不能今天晚上在 [`ngspice` + `SKY130`](analog-spice-sky130.md) 里搭一个简化网表复现他的核心曲线？”

---

## 三、 彻底告别模糊位图截图：纯代码出版级矢量图三大神器

!!! warning "学术论文与课程设计报告第一排版铁律：严禁粘贴位图截图！"
    永远不要用截图工具把 `LTspice` 黑底彩线窗口、`xschem` 网格画面或 `GTKWave` 像素波形截成 `.png` / `.jpg` 贴进 `IEEEtran` 双栏 LaTeX 论文里！一旦读者在 PDF 阅读器里放大到 `200%`，发虚的锯齿字号和刺眼的背景色会瞬间拉低整篇工作的专业可信度。**所有原理图、实验曲线与数字时序图必须 100% 采用可无限放大不失真的矢量格式（`.pdf` / `.eps` / 原生 TikZ）！**

### 1. 用 `CircuiTikZ` 纯代码绘制 `JSSC` / Razavi 教材级矢量电路原理图

无需购买 Adobe Illustrator 或 Visio，在 LaTeX（本地 TeX Live 或 Overleaf）中直接宏包引入 **`\usepackage{circuitikz}`**，几十行纯文本代码即可编译出字号与正文数学公式严丝合缝的共源极放大器或带隙基准矢量图：

```latex
\documentclass[border=4pt]{standalone}
\usepackage[siunitx, RPvoltages]{circuitikz}

\begin{document}
\begin{circuitikz}[american, scale=1.0, transform shape]
  % 绘制带源极退化电阻与有源负载的 CMOS 共源极放大级
  \draw (0,0) node[nmos] (M1) {$M_1$};
  \draw (M1.G) to[short, -o] ++(-0.8,0) node[left] {$V_{\mathrm{IN}}$};
  \draw (M1.S) to[R, l=$R_S$] (0,-2.0) node[ground] {};
  \draw (M1.D) to[R, l=$R_D$] (0, 2.2) node[vcc] {$V_{\mathrm{DD}}$};
  \draw (M1.D) to[short, *-o] ++(1.5,0) coordinate (vout) node[right] {$V_{\mathrm{OUT}}$};
  \draw (vout) ++(-0.4,0) to[C, l=$C_L$, *-] ++(0,-1.8) node[ground] {};
\end{circuitikz}
\end{document}
```

### 2. 用 `pgfplots`（或 Python `matplotlib` PDF 导出）直接读取仿真 CSV 绘制实验曲线

把 [`ngspice` `wrdata`](spice-simulation.md) 或示波器导出的纯文本 `.csv` 数据直接喂给 LaTeX **`pgfplots`**，坐标轴刻度的负号、对数网格与数学字体会自动继承论文全局模板：

```latex
\documentclass[border=4pt]{standalone}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}

\begin{document}
\begin{tikzpicture}
  \begin{semilogxaxis}[
      width=8.2cm, height=5.2cm,
      xlabel={Frequency $f$ (Hz)},
      ylabel={Gain $|A_v(j\omega)|$ (dB)},
      xmin=1e2, xmax=1e9, ymin=-20, ymax=70,
      grid=both, major grid style={gray!35}, minor grid style={gray!15},
      legend pos=south west, font=\small
  ]
    % 实际使用时可直接替换为: \addplot table[col sep=comma, x=freq, y=gain_pex] {ota_bode.csv};
    \addplot[thick, blue] coordinates {(1e2,60) (1e5,60) (1e6,40) (1e7,20) (1e8,0) (1e9,-22)};
    \addlegendentry{Pre-Layout (TT)}
    \addplot[thick, red, dashed] coordinates {(1e2,59.8) (1e5,59.5) (1e6,39) (1e7,18) (5e7,0) (1e9,-28)};
    \addlegendentry{Post-Layout PEX}
  \end{semilogxaxis}
\end{tikzpicture}
\end{document}
```

### 3. 用 `WaveDrom` 十秒生成芯片手册级数字总线握手矢量时序图

写处理器微架构报告或 [数字模块与形式化验证文档](digital-verilator-cocotb.md) 时，千万别手画歪歪扭扭的时钟方波。使用开源声明式时序图语言 **[WaveDrom](https://wavedrom.com/)**，一段简洁的 JSON 就能精确表达上升沿采样、总线数据跳变（`=`）、高阻态（`z`）以及下游反压等待周期：

```json
{ "signal": [
  { "name": "clk",     "wave": "p......." },
  { "name": "s_valid", "wave": "01...0.." },
  { "name": "s_ready", "wave": "1.0.1..." },
  { "name": "s_data",  "wave": "x==..=x.", "data": ["D0", "D1 (Stalled)", "D2"] }
],
  "head": { "text": "AXI-Stream Backpressure Handshake Timing", "tick": 0 }
}
```

在命令行通过 `npx wavedrom-cli -i handshake.json > handshake.svg` 配合开源矢量软件 **Inkscape** 的无头转换命令 `inkscape handshake.svg --export-type=pdf -o handshake.pdf`，即可生成一条连进 Git Makefile 自动化构建的矢量 PDF 时序插图！

---

## 四、 学术图表排版与可复现论文工程的四个实战细节

把技术内容磨炼到可发表水准，往往就藏在审稿人第一眼扫过图表时的那几个专业细节里：

1. **双栏 `IEEEtran` 单栏图宽严格锁定 `3.5 inch`（约 `8.8 cm`）以防字号缩放失真**：
   很多同学在 `Matplotlib` 或 `Inkscape` 里随便画了一张 `16 inch` 宽的大图，然后在 LaTeX 里用 `\includegraphics[width=\columnwidth]{fig.pdf}` 强行缩小四倍塞进单栏——结果图里的坐标轴字号缩成了蚂蚁大小（`< 4 pt`），根本无法辨认！**正确习惯**：在生成脚本或 `pgfplots` 初始化时直接把画布宽度设为单栏标准宽 `3.45 in`（跨双栏大图设为 `7.16 in`）、字号设为 `8~9 pt`，插入论文时保持 `1:1` 原尺寸零缩放，全篇所有插图的字号粗细就会像印刷教科书一样整齐划一。
2. **充分照顾黑白打印与色盲审稿人的线条可区分度**：
   不少资深审稿人至今习惯将投稿 PDF 黑白打印在纸上批注。如果你画了五条对比曲线全都是实线，仅靠红、绿、浅黄颜色区分，黑白打印出来就会糊成一团分不清谁是谁！**规范做法**：不同方法或不同工艺角的曲线必须同时绑定**“颜色 + 线型（实线 / 虚线 / 点划线）+ 数据标记符号（圆圈 / 方块 / 三角）”**三重编码。
3. **有效数字与物理量单位的严谨排版（`siunitx` 宏包）**：
   不要把仿真器吐出来的 `12.3456789 MHz` 原封不动抄进正文表格（热噪声和工艺偏差早就让小数点后第三位失去了任何物理意义，通常保留 3 位有效数字即可）；在 LaTeX 中统一使用 `\SI{1.8}{\volt}`、`\SI{45}{\nano\watt}`、`\SI{100}{\femto\farad}`，它会自动在数字与正体单位符号之间留出标准的不可断行窄空格，彻底杜绝把单位写成斜体数学变量的排版硬伤。
4. **把“数据脚本 -> 矢量插图 -> LaTeX 编译”全部写进顶层 `Makefile`**：
   将论文源码、原始实验测量 CSV 数据与绘图脚本放进同一个 Git 仓库，用 `latexmk -pdf main.tex` 一键驱动编译。当审稿人要求补测一组 `-40°C` 低温曲线或修改坐标轴范围时，你只需更新 CSV 并敲一次 `make paper`，十秒钟就能重新生成毫厘不差的修订版 PDF，再也不用满硬盘翻找半年前丢失的作图工程源文件。

---

## 核心参考资料与官方文档

- **IEEE Xplore 数字图书馆（EE 旗舰会议与 Transactions 检索主阵地）**：[ieeexplore.ieee.org](https://ieeexplore.ieee.org/)
- **IEEE Author Center 官方 `IEEEtran` LaTeX 双栏投稿模板**：[template-selector.ieee.org](https://template-selector.ieee.org/)
- **CircuiTikZ 官方宏包手册（含全部晶体管、运放、逻辑门与微波元件符号表）**：[ctan.org/pkg/circuitikz](https://ctan.org/pkg/circuitikz)
- **PGFPlots 科学数据矢量绘图官方手册**：[ctan.org/pkg/pgfplots](https://ctan.org/pkg/pgfplots)
- **WaveDrom 数字硬件时序图在线编辑器与 CLI 工具**：[wavedrom.com](https://wavedrom.com/)
- **Zotero + Better BibTeX 开源文献与 BibTeX 自动同步插件**：[retorque.re/zotero-better-bibtex](https://retorque.re/zotero-better-bibtex/)
