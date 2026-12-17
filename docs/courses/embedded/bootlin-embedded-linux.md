# Bootlin：嵌入式 Linux 系统构建与内核设备驱动开发（Embedded Linux & Kernel Device Drivers）

> - **课程研发机构**：法国 **Bootlin**（原 Free Electrons，全球主线 Linux 内核、Buildroot 与嵌入式开源社区核心贡献团队，全套商业级培训教材 **100% 以 CC-BY-SA 协议永久免费开源**！）
> - **先修要求**：熟练掌握 C 语言指针与位操作、基本 Linux 命令行使用，并强烈建议先修完前一章的 **[MIT 6.1810 (`xv6-riscv`)](../hw-sw-codesign/mit-61810-xv6.md)** 建立硬件页表、内核态陷入与 DMA 概念
> - **实验与仿真工具栈**：**`QEMU` (`qemu-system-arm -M vexpress-a9` 零硬件完整跑通 U-Boot + 内核 + NFS 根文件系统！)**，或 BeagleBone Black / STM32MP157 实板、`crosstool-NG`、`U-Boot`、主线 `Linux Kernel 6.x`、`Buildroot`、设备树编译器 `dtc`
> - **课程难度**：🌟🌟🌟🌟🌟
> - **预计学时**：100–130 小时（Part I *Embedded Linux System Development* 50 小时 + Part II *Linux Kernel Driver Development* 65 小时）

## 课程定位：彻底撕碎“在树莓派桌面版上写应用 = 懂嵌入式 Linux”的业余幻觉

国内市面上充斥着大量极其陈旧甚至误人子弟的所谓“嵌入式 Linux 驱动教程”：还在教早已在主线内核淘汰十年的板级硬编码 `board-xxx.c`、手动凑 `register_chrdev` 主次设备号，甚至把在现成树莓派 Ubuntu 镜像里调 `fopen("/dev/ttyUSB0")` 的应用层代码包装成底层开发。等到读者真正进了芯片原厂（SoC Vendor）或工业硬件团队，拿到一块刚从嘉立创 SMT 贴片回来的空片 ARM Cortex-A / RISC-V 四层板，面对黑漆漆的串口终端，连 DDR 初始化谁来做、网卡引脚复用写在哪份 `.dts`、根文件系统怎么压进 16 MB SPI NOR Flash 都一问三不知。

法国 **Bootlin** 团队本身就是主线 Linux 内核（长期维护 ARM SoC、I2C、SPI、MTD、IIO 等核心子系统）与 **`Buildroot`** 构建系统的核心维护者。他们令人钦佩地将旗下最核心的两门企业内训旗舰课——***Embedded Linux System Development（系统构建 BSP 篇）*** 与 ***Linux Kernel Driver Development（现代内核设备驱动篇）*** 的全套数百页精致架构图幻灯片、逐步实操实验手册（Lab Book）以及实验数据包全部实时同步开源在 GitHub 上！跟着这两门课从零敲通一遍，你写出的每一行内核驱动都将天然符合现代主线 Linux 内核（Linux 6.x）的工业规范。

---

## 上半场：嵌入式 Linux 系统构建（BSP 从上电空片到 8 MB 定制固件）

1. **从零构建交叉编译工具链（`crosstool-NG` & C 库选型）**：彻底搞懂目标三元组（如 `arm-linux-gnueabihf` 硬浮点 ABI）、内核头文件（Kernel Headers）与系统调用接口的绑定关系，定量对比全功能 `glibc` 与专为几兆 Flash 小系统打造的轻量级 **`musl` / `uClibc-ng`** C 标准库。
2. **多级硬件启动链解剖（ROM Code $\rightarrow$ SPL / TF-A $\rightarrow$ `U-Boot` $\rightarrow$ Linux）**：上电瞬间片外 DDR DRAM 控制器尚未初始化，芯片只能靠片内固化的 Mask ROM 把极小的二级引导加载器（**SPL** 或 ARM Trusted Firmware）搬进几十 KB 的片内 SRAM 运行，由 SPL 配好 PMIC 电源轨与 DDR 时序参数后，再把主力 **`U-Boot`** 加载进大容量 DRAM！你将亲手配置 `U-Boot` 环境变量，通过 **TFTP 网络秒级拉取新内核 + NFS 网络挂载宿主机根文件系统**，搭建起改一行内核代码无需反复插拔烧写 SD 卡的高效开发闭环。
3. **扁平设备树（Flattened Device Tree, `.dts` / `.dtb`）硬件描述**：现代 Linux 内核严禁把板级外设物理基地址硬编码进 C 源码！课程带你读懂芯片原厂级 `.dtsi` 与单板级 `.dts` 的继承覆盖机制：如何声明 MMIO 寄存器区间 `reg = <0x48024000 0x1000>;`、中断号 `interrupts`、引脚复用控制器 `pinctrl-0`，以及决定内核驱动能否与硬件自动配对成功的灵魂属性 **`compatible = "vendor,device"`**。
4. **轻量根文件系统与 `Buildroot` 可复现固件流水线**：先亲手用静态编译的 **`BusyBox`** 从零捏出一个挂载 `proc`/`sysfs`/`devtmpfs` 即可跑起交互 Shell 的极简 `initramfs`（彻底破除对庞大发行版的神秘感），再掌握 **`Buildroot`** 如何通过一份干净的 `defconfig` 一键自动化拉取源码、交叉编译工具链、内核、设备树与第三方守护进程，直接打包出可量产烧录的 Flash 分区镜像。

---

## 下半场：现代主线 Linux 内核设备驱动工程（Linux 6.x 现代范式）

1. **设备模型、设备树匹配与 `devm_*` 资源托管（Managed Resources）**：彻底告别上古时代的手动 `goto err_free_irq_3` 面条式错误处理！现代驱动通过 `of_match_table` 匹配 `.dts` 里的 `compatible` 字符串自动触发 `probe()` 函数，并统一使用 **`devm_kzalloc()`、`devm_ioremap_resource()`、`devm_gpiod_get()`**——一旦驱动卸载或 `probe` 中途失败，内核设备框架按逆序自动释放所有内存、虚拟映射与中断，从根源杜绝内核内存泄漏！
2. **统一寄存器抽象 `regmap` 与标准内核子系统（`IIO` / `Input` / `Misc`）**：同一颗加速度计芯片既支持接在 I2C 总线上，又支持接在高速 SPI 总线上，难道要写两套重复驱动？Bootlin 直接教你工业界最优雅的 **`regmap`（Register Map）子系统**与工业 I/O（**`IIO`**）框架：底层总线读写与寄存器位域缓存由 `regmap_read` / `regmap_update_bits` 统一接管，上层直接向用户态暴露标准 `/sys/bus/iio/devices/iio:device0/` 通道接口，无需乱造私有 `ioctl` 魔数！
3. **内核内存、零拷贝 `DMA` 一致性与顶半部/线程化中断（Threaded IRQs）**：
   - **流式 DMA vs. 一致性 DMA**：当外设通过 `dmaengine` 或总线主控直接读写物理 DRAM 时，CPU 的 L1/L2 数据缓存对这次物理内存篡改毫不知情！课程深入剖析 `dma_alloc_coherent()` 与 `dma_map_single()` 如何在恰当时机自动刷写或作废 CPU Cache Line 防止脏数据惨案。
   - **硬中断顶半部（Top Half）与线程化底半部（`devm_request_threaded_irq`）**：当一颗挂在慢速 400 kHz I2C 总线上的外部环境传感器拉低 `INT` 引脚报警时，**你绝对不能在关中断的硬 IRQ 顶半部里直接调 `i2c_transfer()` 去读传感器数据（I2C 传输需要毫秒级休眠等待总线应答，在原子上下文休眠会瞬间触发内核崩溃 Panic！）**。现代主线驱动标准解法是一行 `devm_request_threaded_irq()`：极速硬中断关闭电平触发源后返回 `IRQ_WAKE_THREAD`，由内核唤醒专属的高优先级内核线程在可休眠上下文中从容读完 I2C 寄存器！

---

## 动手代码剖析：符合 Linux 6.x 主线规范的 `.dts` 设备树绑定 + `regmap` + 线程化中断 I2C 传感器驱动

对比网上过时的二十年前老代码，仔细品味下面这套地道的现代主线 Linux 驱动范式（设备树节点声明 + `devm_regmap_init_i2c` + `devm_request_threaded_irq`）：

```dts
/* 1. Board Device Tree Overlay (.dts): Zero hardcoded C addresses or IRQ numbers! */
&i2c1 {
    status = "okay";
    clock-frequency = <400000>;

    temp_sensor@48 {
        compatible = "eediy,tmp108-demo";
        reg = <0x48>;
        interrupt-parent = <&gpio0>;
        interrupts = <14 IRQ_TYPE_EDGE_FALLING>;
    };
};
```

```c
// 2. File: tmp108_demo.c  ---  Modern Linux 6.x I2C Driver (devm + regmap + threaded IRQ)
#include <linux/i2c.h>
#include <linux/interrupt.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/regmap.h>

#define TMP108_REG_TEMP   0x00
#define TMP108_REG_CONF   0x01

struct tmp108_priv {
    struct regmap *regmap;
    struct mutex   lock;
    int            last_mc; // Millidegrees Celsius
};

static const struct regmap_config tmp108_regmap_cfg = {
    .reg_bits = 8,
    .val_bits = 16,
    .max_register = TMP108_REG_CONF,
};

// Runs in dedicated kernel THREAD context -> safely allowed to sleep on slow I2C bus!
static irqreturn_t tmp108_alert_thread_fn(int irq, void *data) {
    struct tmp108_priv *priv = data;
    unsigned int raw = 0;

    if (regmap_read(priv->regmap, TMP108_REG_TEMP, &raw) == 0) {
        mutex_lock(&priv->lock);
        priv->last_mc = ((int16_t)raw >> 4) * 625 / 10;
        mutex_unlock(&priv->lock);
    }
    return IRQ_HANDLED;
}

static int tmp108_probe(struct i2c_client *client) {
    struct device *dev = &client->dev;
    struct tmp108_priv *priv;

    // Managed allocation: auto-freed on driver detach or probe failure!
    priv = devm_kzalloc(dev, sizeof(*priv), GFP_KERNEL);
    if (!priv)
        return -ENOMEM;

    mutex_init(&priv->lock);
    priv->regmap = devm_regmap_init_i2c(client, &tmp108_regmap_cfg);
    if (IS_ERR(priv->regmap))
        return PTR_ERR(priv->regmap);

    if (client->irq > 0) {
        // NULL hard top-half + sleep-safe threaded bottom-half handler (IRQF_ONESHOT)
        int ret = devm_request_threaded_irq(dev, client->irq, NULL,
                                            tmp108_alert_thread_fn,
                                            IRQF_ONESHOT, "tmp108_alert", priv);
        if (ret)
            return dev_err_probe(dev, ret, "Failed to request threaded IRQ\n");
    }
    dev_info(dev, "TMP108 sensor probed cleanly via Device Tree + regmap\n");
    return 0;
}

static const struct of_device_id tmp108_of_match[] = {
    { .compatible = "eediy,tmp108-demo" },
    { /* sentinel */ }
};
MODULE_DEVICE_TABLE(of, tmp108_of_match);

static struct i2c_driver tmp108_driver = {
    .driver = { .name = "tmp108_demo", .of_match_table = tmp108_of_match },
    .probe  = tmp108_probe,
};
module_i2c_driver(tmp108_driver);
MODULE_LICENSE("GPL");
```

---

## Linux 内核驱动三大铁律（违者必 `Kernel Oops / Panic`）

!!! warning "刚从裸机单片机转入 Linux 内核态最容易引爆系统的三个错误"
    - **直接拿芯片手册上的物理寄存器地址强转指针解引用**：在开启了硬件 MMU 的 Linux 内核里，连内核态自己运行的都是**虚拟地址**！直接写 `*(volatile u32 *)0x48024000 = 1;` 会当场触发 MMU 页表异常（`Unable to handle kernel paging request`）！所有外设物理地址区间必须先通过 `devm_platform_ioremap_resource()` 建立非缓存设备页表映射，并严格使用包含内存序屏障的 `readl()` / `writel()` 宏读写。
    - **在原子上下文（硬中断顶半部或持有 `spin_lock` 期间）调用可能休眠的函数**：在硬中断或自旋锁内绝对禁止调用 `mutex_lock()`、`msleep()`、`GFP_KERNEL` 内存分配、`copy_to_user()`（可能触发用户态缺页异常休眠调页！）或慢速 `i2c_transfer()`——否则内核立刻打出经典的 **`BUG: scheduling while atomic`**！开发调试阶段务必在内核 `menuconfig` 中打开 `CONFIG_PROVE_LOCKING`（`lockdep` 死锁检测器）与 `CONFIG_DEBUG_ATOMIC_SLEEP`。
    - **直接解引用用户态传进来的缓冲区指针**：绝不能在 `read()` / `write()` / `ioctl()` 驱动回调里直接 `memcpy(kbuf, user_ptr, len)`！这既会因缺少跨特权级硬件权限开关（ARM PAN / RISC-V `sstatus.SUM`）直接崩溃，更是严重的安全提权漏洞——一切跨界数据交换必须通过 `copy_from_user()` 与 `copy_to_user()` 严格校验返回值。
    - **遇到硬件外设无响应时只会瞎改驱动代码，不会查内核原生调试文件系统（`debugfs`）**：在现代 Linux 驱动排障中，动手改 C 代码重编之前，先去目标板终端查看 `/sys/kernel/debug/pinctrl/`（核对引脚复用到底有没有被别的节点抢占冲突）、`/sys/kernel/debug/clk/clk_summary`（核对外设总线门控时钟频率是否使能）、`/sys/kernel/debug/regmap/`（直接在线导出芯片全部寄存器实时快照）以及 `/proc/interrupts`（核对中断触发计数是否递增），九成以上的板级硬件与设备树配置问题在三分钟内就能水落石出！

---

## 公开资源与官方免费讲义实验站

- **Bootlin *Embedded Linux System Development* 官方公开课主页（免费下载 500+ 页高清架构幻灯片、QEMU / BeagleBone / STM32MP1 全套实验手册与实验源码包）**：<https://bootlin.com/training/embedded-linux/>
- **Bootlin *Linux Kernel Driver Development* 官方公开课主页（免费下载完整内核驱动讲义 PDF 与实验手册）**：<https://bootlin.com/training/kernel/>
- **Bootlin 全系列培训讲义 LaTeX 源码仓库（持续紧跟最新 Linux 6.x 主线更新）**：<https://github.com/bootlin/training-materials>
- **`Buildroot` 嵌入式 Linux 极简自动化固件构建系统官网与手册**：<https://buildroot.org/>
- **Elixir Bootlin 在线 Linux 主线内核全版本源码交叉索引搜索器（读内核驱动必备神器！）**：<https://elixir.bootlin.com/>
