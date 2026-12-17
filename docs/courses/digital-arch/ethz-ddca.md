# ETHZ DDCA：数字设计与计算机体系结构

> - **开课院校 / 授课教师**：苏黎世联邦理工学院（ETH Zürich） / Onur Mutlu & Frank K. Gürkaynak
> - **先修要求**：无需硬件先修基础；具备基础二进制运算与任意一门高级语言编程经验即可起步
> - **实验与仿真工具栈**：Verilog HDL、Vivado / `Verilator` + `GTKWave` / `Surfer`（FPGA 板卡可选 Digilent Basys 3，纯开源仿真可完整通关核心实验）
> - **课程难度**：🌟🌟🌟
> - **预计学时**：90–120 小时（26 讲完整高清课堂视频 + 9–10 个递进式 Verilog 与汇编实验）

## 课程定位与核心价值

如果要在全球公开课中挑选一门把**底层晶体管开关、CMOS 组合/时序逻辑、可综合 Verilog 硬件描述语言、五级流水线处理器微架构，一直到现代分支预测、高速缓存（Cache）与物理 DRAM 内存子系统**无缝串联起来的体系化入门主干课，苏黎世联邦理工学院的 **Digital Design and Computer Architecture（DDCA）** 是公认的标杆之选。

这门课之所以在电子工程与计算机体系结构社区长期保持极高口碑，源于两位授课教授高度互补的学术与工业流片背景：

- **Onur Mutlu** 是现代内存系统（DRAM RowHammer 漏洞共同发现者、内存控制器调度与近存计算 PIM 领军学者）与高性能微架构领域的知名研究者。他坚持从第一性原理出发，把冯·诺依曼模型、指令集契约与微架构实现的边界（ISA vs. Microarchitecture）、乱序执行（Out-of-Order Execution，Tomasulo 算法与重排序缓冲区）、SIMD/GPU 向量并行机制讲得条理分明，并且每一章都自然延伸到真实商用芯片的瓶颈与硬件安全攻击面。
- **Frank K. Gürkaynak**（绰号 *KGF*，ETHZ 微电子设计中心指导过数十颗教学与科研 ASIC 真实流片的资深芯片架构师）主讲了 Verilog RTL 编码规范与数字时序工程章节。他讲 Verilog 时绝不允许学生把它当成“长得像 C 语言的脚本”，而是反复追问：你写下的每一行 `always @(*)` 或 `always @(posedge clk)` 经过逻辑综合器（Synthesizer）映射后，究竟生成了几选一多路器（MUX）、带使能触发器（Flip-Flop），还是会毁掉静态时序分析的意外锁存器（Inferred Latch）？

## 核心技术脉络与工程看点

1. **从 CMOS 互补网络到静态时序分析（STA）直觉**：从 PMOS 拉高网络与 NMOS 拉低网络的开关导电结构出发，清晰界定逻辑门传播延迟（Propagation Delay, $t_{\text{pd}}$）与污染延迟（Contamination Delay, $t_{\text{cd}}$），推导 D 触发器建立时间（Setup Time, $t_{\text{su}}$）与保持时间（Hold Time, $t_{\text{h}}$）决定的最高工作时钟周期不等式 $T_{\text{clk}} \ge t_{\text{pcq}} + t_{\text{pd}} + t_{\text{su}}$，并直面外部异步按键输入引发的**亚稳态（Metastability）**指数衰减规律与双触发器同步器电路。
2. **严格的可综合 Verilog RTL 编码纪律**：明确切割行为级测试激励语法与可综合硬件子集，拆解阻塞赋值（`=`）与非阻塞赋值（`<=`）在硬件建模上的本质分工，养成时序状态存储与组合下一状态逻辑彻底解耦的工程习惯。
3. **单周期 → 多周期 → 五级流水线（MIPS / RISC-V 对照）**：循序渐进地暴露单周期数据通路被最长 `lw` 访存路径拖慢全局主频、多周期状态机控制复杂度膨胀的矛盾，从而自然导出五级流水线的数据冒险（Data Hazard，通过 `EX/MEM` 与 `MEM/WB` 两级旁路转发网络 Forwarding 配合单拍 Load-Use Stall 硬件互锁解决）与控制冒险（Control Hazard，从静态预测一路演进至 BTB、两比特饱和计数器与两级全局/局部历史分支预测器）。
4. **现代存储层次与真实 DRAM 物理剖析**：绝大多数本科计组课讲完 SRAM Cache 的组相联映射公式便草草收尾，而 Mutlu 用极高信息密度的篇幅打开了 DRAM 芯片黑盒：拆解 Channel → Rank → Bank → Subarray 层级、行缓冲器（Row Buffer / Sense Amplifiers）破坏性电荷共享读出与回写预充电时序（`tRCD`、`tRAS`、`tRP`）、周期刷新（Refresh）带宽损耗，以及反复激活相邻字线诱发电容漏电翻转的 **RowHammer** 物理机制。

## 综合器视角下的 RTL 铁律：消灭隐式锁存器与旁路毛刺

在 KGF 的实验讲义中，初学者最常栽跟头的地方就是在写流水线旁路控制或有限状态机（FSM）时漏写默认分支。下面这段经典的五级流水线 ALU 源操作数旁路与两段式控制 Verilog 范式，值得在第一个实验就刻入本能：

```verilog
// ETHZ DDCA 推荐范式：无锁存器隐患的组合译码 + 严格非阻塞时序寄存器分离
module hazard_forward_unit (
    input  wire [4:0] rs1_ex,
    input  wire [4:0] rd_mem,
    input  wire       regwrite_mem,
    input  wire [4:0] rd_wb,
    input  wire       regwrite_wb,
    output reg  [1:0] forward_a_sel
);
    // 黄金铁律：进入 always @(*) 第一行先赋确定默认值，100% 杜绝综合出电平锁存器 (Latch)！
    always @(*) begin
        forward_a_sel = 2'b00; // 默认直接读取 ID/EX 流水线寄存器原值

        // 注意优先级：EX/MEM 级结果比 MEM/WB 级更新（年轻指令优先转发），且必须排除恒零寄存器 x0
        if (regwrite_mem && (rd_mem != 5'd0) && (rd_mem == rs1_ex)) begin
            forward_a_sel = 2'b10; // 从 EX/MEM 旁路最新 ALU 结果
        end else if (regwrite_wb && (rd_wb != 5'd0) && (rd_wb == rs1_ex)) begin
            forward_a_sel = 2'b01; // 从 MEM/WB 旁路写回总线结果
        end
    end
endmodule
```

## 实验设计与本地无板卡开源通关指南

官方实验原版使用 Xilinx Vivado 搭配 Digilent Basys 3（Artix-7 FPGA）开发板，从门级组合译码、七段数码管动态扫描、算术逻辑单元（ALU）、尾灯控制状态机、MIPS/RISC-V 汇编算法编写，直至完整组装并验证一颗流水线微处理器。

!!! tip "自学者本地秒级仿真替代方案（无需购买 FPGA 开发板或安装 60 GB Vivado）"
    对于纯自学者，除涉及 Xilinx 板级时钟锁相环原语与管脚约束（`.xdc`）的极薄顶层外壳外，**95% 以上的核心 RTL 实验都可以直接用轻量级开源 `Verilator` + `GTKWave` / `Surfer` 在毫秒级编译速度下完成**：

    1. **先过严苛静态 Lint 关**：每次写完模块先跑 `verilator --lint-only -Wall top.v`，把位宽隐式截断（`WIDTHTRUNC`）、多驱动冲突和锁存器告警（`LATCH`）在看波形前彻底清零；
    2. **编写自校验 C++ / `cocotb` 测试平台**：用脚本自动灌入边界激励（如连续 `add` 紧跟 `lw` 触发 Load-Use 停顿 + 旁路叠加场景），导出 `.fst` 高压缩波形在 `Surfer` 中逐拍核对时钟上升沿采样点；
    3. **先仿真 100% 全绿，最后才考虑综合上板**：若手头有百元级国产或主流 Artix-7 开发板，仅在仿真断言全部通过后再映射综合，彻底告别“改一行代码苦等五分钟 Vivado 编译看 LED 盲猜 Bug”的低效循环。

## 常见踩坑与配套教材建议

- **教材搭配方案**：前半程（数字逻辑至流水线微架构）紧扣 Sarah L. Harris 与 David Money Harris 所著的 *Digital Design and Computer Architecture*（强烈推荐直接对照阅读 **RISC-V Edition**，与课堂早期 MIPS 示例对比阅读毫无障碍，反而能一眼看透 RISC-V 砍掉分支延迟槽与规整化立即数符号位固定在 `inst[31]` 对简化硬件译码扇出的工程巧思）；汇编与底层状态机建立过渡期也可辅以 Yale Patt 的 *Introduction to Computing Systems (ICS)*。
- **高频新手陷阱**：把复位信号、使能信号和分频计数器的输出直接连到另一组寄存器的 `clk` 引脚上（Gated/Divided Clock），导致多时钟域建立保持时间彻底失控。牢记全局共享单一主时钟 `clk`，低速翻转一律采用单周期高电平使能脉冲 `if (tick_en)`。
- **进度节奏控制**：Mutlu 的课堂视野极广，常会在每章结尾附上他课题组近十年的 ISCA / MICRO / HPCA 前沿论文链接。第一遍自学请牢牢抓稳主干原理与 9 个 RTL/汇编实验落地，把前沿文献留作进入 **[ETHZ 高级计算机体系结构](ethz-ca-mutlu.md)** 时的专题索引，切忌在第一遍就陷入几十篇论文细节而中断动手写 CPU 的主线。

### 通关自检标尺（完成本课后你应当具备的硬核能力）

- 给定任意两级寄存器之间的组合门电路网络及其各自传播延迟 $t_{\text{pd}}$ 与污染延迟 $t_{\text{cd}}$，能够不查资料独立列式算出最高安全工作主频，并判断在给定正负时钟偏斜下是否存在保持时间违例；
- 在关闭一切综合器警告容忍（`verilator --lint-only -Wall` 零报错）的严苛约束下，独立手写出包含 `EX/MEM`、`MEM/WB` 双级转发多路器以及单拍 `Load-Use` 阻塞气泡插入机制的五级流水线处理器；
- 看懂一段含有连续分支与数组遍历的汇编循环在两比特饱和计数器分支预测器与直接映射/二路组相联高速缓存上的稳态命中率，并能清晰解释 DRAM 行缓冲器命中（Row Buffer Hit）与行冲突（Row Conflict）在物理电荷层面的延迟差距。

## 公开资源与参考仓库

- **ETHZ SAFARI 官方课程门户（含历年春季学期全部高清讲义 PDF、实验指导手册与阅读清单）**：<https://safari.ethz.ch/ddca/>（可直接进入近年完整归档如 <https://safari.ethz.ch/ddca/spring2025/>）
- **Onur Mutlu 官方讲座视频频道（按学期完整收录高清课堂录像）**：<https://www.youtube.com/@OnurMutluLectures>
- **课程详细笔记与实验 Verilog 参考实现仓库**：<https://github.com/appleweiping/ethz-ddca>
- **开源高速仿真与波形调试工具链**：Verilator (<https://www.veripool.org/verilator/>) · Surfer 波形查看器 (<https://surfer-project.org/>) · GTKWave (<https://gtkwave.sourceforge.net/>)
