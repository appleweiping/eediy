# KiCad PCB 设计与百元桌面硬件实验室

很多软件背景的同学觉得做实体硬件动辄要花几万块置办仪器。实际上，得益于珠三角强大的 PCB 快板生态与开源测量硬件，**一套不超过 500–800 元人民币的书桌工具箱，就已经足够支撑完本科阶段 90% 的模电、嵌入式、传感器与射频接收实验**。

---

## 一、 开源硬件工业标准：`KiCad 8 / 9` 从原理图到四层板投产

告别到处找盗版破解补丁的商业 PCB 软件吧——由欧洲核子研究中心（CERN）等机构深度资助的 **[KiCad](https://www.kicad.org/)** 如今已经具备完整的差分对等长布线、交互式推挤布线器、3D 光线追踪预览、内置 `ngspice` 混合仿真以及一键导出打样制造文件的工业级能力。

### 第一次画四层板投产的四个黄金习惯

1. **直接上四层板（`Signal - GND - Power/GND - Signal`）**：如今国内快板厂（如嘉立创 JLCPCB）5cm×5cm 或 10cm×10cm 的四层样板与两层板几乎同价。拥有一整层完整不割裂的第二层地平面（Solid Ground Plane），能瞬间解决新手 80% 的信号串扰、运放自激振荡与开关电源 EMI 辐射问题！
2. **先导入板厂制程约束（DFM Rules）再拉线**：画线前先在 `Board Setup -> Constraints` 填好板厂免费工艺底线（例如最小线宽/线距 `0.127 mm / 5 mil`，最小过孔内径/外径 `0.3 mm / 0.6 mm`），绝不要等画完几百根线才跑 DRC 发现全板过孔超标。
3. **去耦电容贴死芯片电源脚，大电流功率环路面积最小化**：每个 IC 的 VDD 引脚旁必须紧贴一颗 `100 nF` 陶瓷电容（先经过电容焊盘再打过孔下地平面）；在画 [CU Boulder 电力电子](../courses/em-rf-power/cuboulder-power-electronics.md) 的 Buck 降压板时，输入电容—上管—续流下管构成的高频开关热回路（Hot Loop）面积必须压到最小。
4. **预留测试环与丝印标注**：把关键电源轨（`3V3`, `5V`, `GND`）、串口（`TX`, `RX`）和运放关键节点引出测试焊盘并在丝印层标清极性与电压，调板效率翻倍。

---

## 二、 高性价比书桌硬件工具箱清单

不需要一步到位全买，按你当前所学的课程阶段按需添置即可：

| 工具类别 | 推荐入门配置（参考价位） | 对应解决的实验痛点 |
| --- | --- | --- |
| **数字协议抓包** | 基于 Cypress FX2 的 **24MHz 8 通道 USB 逻辑分析仪**（¥30–¥50）+ 开源 **[PulseView (sigrok)](https://sigrok.org/)** | 调试 [Stanford CS 107E](../courses/embedded/stanford-cs107e.md) 与 [UT EE 319K](../courses/embedded/utaustin-ee319k.md) 时，直接解码 UART、SPI、I2C、PWM 时序波形，比串口 `printf` 盲猜快十倍 |
| **模拟波形与信号源** | **ADI ADALM2000 (M2K)** 或入门级双通道桌面/USB 示波器 + 带限流保护的可调直流稳压电源 | 完成 [MIT 6.101](../courses/circuits/mit-6101.md) 分立放大器频响测量、观察振铃与削顶；**可调电源限流（Current Limit）是防止接错线炸芯片的第一救命符** |
| **射频与无线电** | **RTL-SDR Blog V3/V4 接收棒**（¥180）+ **NanoVNA-H 矢量网络分析仪**（¥250） | 支撑 [UCB EE 123](../courses/signals-comms/mit-res6008-ee123.md) 与 [Razavi RF & PySDR](../courses/em-rf-power/razavi-rf-pysdr.md)：实测天线 $S_{11}$ 史密斯圆图驻波比、实时采集空中 FM / ADS-B 航空信标 IQ 信号 |
| **微控制器与 FPGA 开发板** | **STM32Nucleo / Raspberry Pi Zero**（裸机与嵌入式）、**Digilent Basys 3 / Tang Primer / PYNQ-Z2**（FPGA 与软硬协同） | 从裸机寄存器驱动一路做到 [MIT 6.111](../courses/vlsi-fpga/mit-6111.md) / [Cornell ECE 5760](../courses/vlsi-fpga/cornell-ece5760.md) 的实时软硬件片上系统 |

---

## 三、 家庭/宿舍桌面低压实验安全铁律

!!! danger "严守低压隔离红线"
    1. **绝不在家庭书桌上直接触碰 220V / 110V 交流市电、非隔离高压开关电源、大容量高压储能电容或无保护大倍率锂电池组**。涉及高压电力电子（如 PFC、逆变器）的自学实验**一律在 `LTspice` 仿真中完成**，实体焊接仅限 $\le 12\text{–}24\,\text{V}$ 的隔离限流直流低压电路。
    2. 首次给新焊好的 PCB 上电前，先用万用表蜂鸣档测所有电源轨对 `GND` 是否短路；随后将稳压电源调至目标电压并把**限流阈值拧到 `30–50 mA`** 再通电观察。
    3. 焊接必须在通风处或开启小型活性炭排烟扇，佩戴护目镜防剪脚飞溅。

---

## 核心参考链接

- **KiCad 官方网站与文档**：[kicad.org](https://www.kicad.org/)
- **sigrok / PulseView 开源逻辑分析仪软件**：[sigrok.org](https://sigrok.org/wiki/PulseView)
- **ADI Scopy & ADALM2000 实验教程**：[wiki.analog.com — ADALM2000](https://wiki.analog.com/university/tools/m2k)
