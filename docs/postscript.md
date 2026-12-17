# 后记与共建指南

把 `EEDIY` 从最初零散的几门课笔记扩充为覆盖 **17 个专业章节、95 门公开课与 14 篇开源工具链指南**的完整体系，最大的感受是：**我们正处在一个硬件与芯片学习门槛被开源运动迅速拉平的黄金窗口期。**

十年前，一个普通本科生想在宿舍里跑一次真实 CMOS 工艺库下的 45-corner 运放蒙特卡洛失配仿真，或者把自己写的 Verilog 处理器走完静态时序分析（STA）并流片拿回真芯片，几乎是天方夜谭；而今天，借助 `SkyWater SKY130`、`IHP SG13G2`、`ngspice`、`Verilator`、`Cocotb`、`SymbiYosys`、`Yosys`、`OpenROAD`、`TinyTapeout`、`KiCad`、`openEMS`、`GNU Radio` 与 `Drake`，你只需要一台笔记本电脑和一点死磕到底的耐心。

---

## 致谢

本书的体例与精神直接受惠于北大 [@PKUFlyingPig](https://github.com/PKUFlyingPig) 发起的 [CS自学指南 (`csdiy.wiki`)](https://csdiy.wiki/)——它证明了一本说人话、重实验、有温度的自学指南能够帮成千上万迷茫的工科学生少走多少弯路。

同时，本书所收录的一切课程与工具，都建立在无数无私公开教学心血与开源代码的学者、工程师之上：无论是常年开放全套讲义与实验的 MIT OpenCourseWare、UC Berkeley EECS、Stanford、ETH Zurich（Onur Mutlu 团队）、Cornell（Christopher Batten 与 Bruce Land）、CU Boulder CoPEC（Robert Erickson 团队），还是在国内推动开源 RISC-V 造芯教学的「一生一芯」（包云岗、余子濠团队）与南京大学计算机系，以及推动开源芯片 PDK 与工具链落地的 Tim Edwards、Matt Venn、Boris Murmann、Harald Pretl（`IIC-OSIC-TOOLS`）等先驱者。谨向他们致以最诚挚的敬意。

---

## 邀请你一起共建 EEDIY

EE 的分支太广，一个人的精力与视野终归有限。无论你是正在刷课的本科生、刚打通某套仿真流程的研究生，还是在一线画板流片的硬件/芯片工程师，都非常欢迎加入共建：

1. **挂载你的课程实验与笔记仓库**：如果你认真做完了书中某门课的 Lab / Project（比如 `CS 61C`、`EE 214B`、`ECE 4750`、`一生一芯`、`ECEN 5797`、`PySDR` 等），并把代码、网表或波形分析整理到了公开 GitHub 仓库，欢迎直接提 PR 加到对应课程底部的「课程资源与开源实现汇总」中，给后来者多一份参考。
2. **报修失效链接与补充归档快照**：高校课程主页每隔一两年常会更换域名或关闭旧学期页面。一旦遇到 `404` 或权限锁死，请随时提交 [死链报修 Issue](https://github.com/appleweiping/eediy/issues/new/choose) 或附上 Wayback Machine 备份链接。
3. **分享实战踩坑与勘误**：工具链升级导致的命令变动、电路推导笔误、更好的低成本实验平替方案，欢迎提 PR 或在 [GitHub Discussions](https://github.com/appleweiping/eediy/discussions) 中直接讨论。

愿你在每一次调通收敛的 SPICE 波形、每一条绿色的形式化验证断言、每一块一次点亮的 PCB 板与回片硅晶里，找到属于电子与计算机工程师最纯粹的快乐。

<p align="right">
  Weiping Yan<br/>
  University of Minnesota, Twin Cities
</p>
