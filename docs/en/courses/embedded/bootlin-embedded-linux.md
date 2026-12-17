# Bootlin: Embedded Linux System Development & Kernel Device Drivers

> - **Curriculum Creators**: **Bootlin** (formerly Free Electrons—veteran mainline Linux kernel, `Buildroot`, and U-Boot maintainers who publish **100% of their commercial training slide decks and lab manuals freely under CC-BY-SA**!)
> - **Prerequisites**: Solid C pointers & bit manipulation, basic Linux CLI familiarity, and ideally **[MIT 6.1810 (`xv6-riscv`)](../hw-sw-codesign/mit-61810-xv6.md)** so virtual-memory MMUs, kernel traps, and DMA rings already feel natural
> - **Lab & Simulation Stack**: **Zero-hardware `QEMU` (`qemu-system-arm -M vexpress-a9` running full U-Boot + Linux + NFS rootfs!)**, or BeagleBone Black / STM32MP157 hardware, `crosstool-NG`, `U-Boot`, mainline `Linux Kernel 6.x`, `Buildroot`, Device Tree Compiler `dtc`
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 100–130 hours (Part I: *Embedded Linux System Development* ~50 hours + Part II: *Linux Kernel Driver Development* ~65 hours)

## Why Running Python Scripts on Desktop Raspberry Pi OS Is Not Embedded Linux

Much of what passes online for "Embedded Linux tutorials" is either dangerously obsolete—teaching pre-2011 board files (`board-xxx.c`) and manual `register_chrdev()` boilerplate rejected by mainline maintainers over a decade ago—or purely user-space application scripting atop a bloated 8 GB pre-built desktop image. That illusion evaporates the day a fresh custom 4-layer ARM Cortex-A or `RV64GC` PCB arrives from SMT assembly with blank SPI/eMMC flash, a custom I2C/SPI sensor array, and a silent UART console.

Maintained continuously by **Bootlin**—core upstream contributors to the mainline Linux kernel (ARM SoCs, I2C, SPI, MTD, IIO, audio) and **`Buildroot`**—their two flagship courses, ***Embedded Linux System Development*** and ***Linux Kernel Driver Development***, are the gold-standard industrial onboarding path worldwide. Every slide deck, step-by-step lab book (including a **100% boardless `QEMU` ARM `vexpress-a9` track**!), and lab tarball is published openly on GitHub and updated continuously for **Linux 6.x**.

---

## Part 1: Embedded Linux System Development (Blank Silicon to an 8 MB Flash Image)

1. **Cross-Compilation Toolchains (`crosstool-NG` & C Library Trade-Offs)**: Demystifying target triplets (`arm-linux-gnueabihf`), kernel header ABI contracts, and choosing between full `glibc` versus ultra-compact **`musl` / `uClibc-ng`** standard libraries for megabyte-constrained flash budgets.
2. **The Multi-Stage Silicon Boot Chain (ROM Code $\rightarrow$ SPL / TF-A $\rightarrow$ `U-Boot` $\rightarrow$ Kernel)**: At power-on reset, external DDR DRAM is uninitialized—so on-chip Mask ROM loads a tiny Secondary Program Loader (**SPL** / TF-A) into internal SRAM to configure PMIC rails and DDR timing controllers before loading **`U-Boot`** into DRAM! You configure `U-Boot` to pull fresh `zImage`/`Image` + `.dtb` binaries over **TFTP** and mount your workstation's root filesystem live over **NFS**, reducing kernel edit-compile-boot cycles to 5 seconds without ever touching an SD card.
3. **Flattened Device Tree (`.dts` / `.dtsi` $\rightarrow$ `.dtb`)**: Mainline Linux forbids hardcoding board physical MMIO addresses or pinouts inside C files. You master SoC `.dtsi` inclusion hierarchies, `reg` address/length tuples, interrupt specifiers, `pinctrl` pad multiplexing, and the **`compatible = "vendor,chip"`** string that binds hardware nodes to kernel drivers.
4. **Root Filesystems from Scratch (`BusyBox` & `Buildroot`)**: First building a tiny bootable rootfs manually using **`BusyBox`** (`proc`, `sysfs`, `devtmpfs`) so nothing feels magical, then automating reproducible cross-compiled firmware images—toolchain, bootloader, kernel, `.dtb`, and user-space daemons—from a single version-controlled **`Buildroot`** `defconfig`.

---

## Part 2: Modern Mainline Linux Kernel Device Drivers (Linux 6.x Idioms)

1. **The Device Model, `of_match_table`, and Managed Resources (`devm_*`)**: Replacing leak-prone `goto err_unwind_4` cleanup ladders with **Device-Managed allocations (`devm_kzalloc`, `devm_platform_ioremap_resource`, `devm_gpiod_get`)** inside `probe()`—automatically unwound in exact reverse order whenever a device unbinds or `probe()` aborts early.
2. **Unified `regmap` Bus Abstraction & Standard Kernel Subsystems (`IIO` / `Input`)**: Rather than inventing fragile custom `ioctl()` character devices for an I2C/SPI ADC or IMU, Bootlin teaches **`regmap`** (`devm_regmap_init_i2c` / `devm_regmap_init_spi`, providing free register caching, debugfs inspection, and atomic bit updates via `regmap_update_bits()`) paired with the **Industrial I/O (`IIO`)** subsystem exposing standardized `/sys/bus/iio/devices/` channels and high-rate ring buffers.
3. **DMA Cache Coherency & Top-Half vs. Threaded Interrupts (`devm_request_threaded_irq`)**:
   - **Coherent vs. Streaming DMA**: Understanding why bus-mastering DMA engines writing directly to physical DRAM bypass CPU L1/L2 caches—and how `dma_alloc_coherent()` and `dma_map_single()` manage cache flushes, invalidations, and bounce buffers cleanly.
   - **Hard-IRQ Top Halves vs. Threaded IRQ Bottom Halves**: When an external sensor connected over a 400 kHz I2C bus asserts an active-low `ALERT#` GPIO interrupt, **you cannot call `i2c_transfer()` inside an atomic hard-IRQ handler** (I2C transfers sleep waiting for bus ACKs, immediately crashing the kernel!). Using `devm_request_threaded_irq(..., IRQF_ONESHOT)` masks the interrupt line in microseconds and wakes a dedicated high-priority kernel thread where sleeping bus transactions and mutexes execute safely.

---

## Code Deep Dive: Mainline Linux 6.x `.dts` Binding + `regmap` + Threaded-IRQ I2C Driver

Compare outdated kernel boilerplate against this clean, idiomatic Linux 6.x sensor driver uniting a declarative **Device Tree node**, **`devm_regmap_init_i2c()`**, and **`devm_request_threaded_irq()`**:

```dts
/* 1. Board Device Tree Overlay (.dts): Zero hardcoded C addresses or GPIO numbers! */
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

// Executes in dedicated kernel THREAD context -> sleeping I2C transfers & mutexes are legal!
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

    // Device-managed allocation: freed automatically on unbind or failed probe
    priv = devm_kzalloc(dev, sizeof(*priv), GFP_KERNEL);
    if (!priv)
        return -ENOMEM;

    mutex_init(&priv->lock);
    priv->regmap = devm_regmap_init_i2c(client, &tmp108_regmap_cfg);
    if (IS_ERR(priv->regmap))
        return PTR_ERR(priv->regmap);

    if (client->irq > 0) {
        // NULL hard top-half + sleep-capable threaded bottom-half with IRQF_ONESHOT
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

## Three Non-Negotiable Linux Kernel Survival Rules

!!! warning "Three Bare-Metal Habits That Trigger Instant `Kernel Oops` Under Linux"
    - **Dereferencing Raw Datasheet Physical MMIO Addresses**: With the hardware MMU enabled, even kernel code executes entirely in **virtual address space**! Writing `*(volatile u32 *)0x48024000 = 1;` triggers an instant MMU translation fault (`Unable to handle kernel paging request`). Always map physical `reg` resources via `devm_platform_ioremap_resource()` and access registers strictly through barrier-enforced `readl()` / `writel()` accessors.
    - **Sleeping Inside Atomic Context (`BUG: scheduling while atomic`)**: Never invoke `mutex_lock()`, `msleep()`, `GFP_KERNEL` allocations, `copy_to_user()` (which may sleep handling user page faults!), or `i2c_transfer()` inside a hard-IRQ top half or while holding a `spin_lock`. Enable `CONFIG_PROVE_LOCKING` (`lockdep`) and `CONFIG_DEBUG_ATOMIC_SLEEP` in your debug kernel `menuconfig` to catch violations immediately.
    - **Dereferencing User-Space Pointers Directly**: Never pass a `__user` buffer pointer into `memcpy()`! Hardware privilege protections (ARM `PAN` / RISC-V `sstatus.SUM`) will fault immediately, and bypassing checks creates severe privilege-escalation vulnerabilities. Always transfer bytes across `copy_from_user()` and `copy_to_user()` and verify zero uncopied bytes returned.

---

## Public Resources & Official Free Courseware

- **Bootlin *Embedded Linux System Development* Free Slides, QEMU / BeagleBone / STM32MP1 Lab Books & Data**: <https://bootlin.com/training/embedded-linux/>
- **Bootlin *Linux Kernel Driver Development* Free Slides & Practical Driver Lab Manual**: <https://bootlin.com/training/kernel/>
- **Bootlin Open-Source Training Materials Repository (CC-BY-SA LaTeX sources updated for Linux 6.x)**: <https://github.com/bootlin/training-materials>
- **`Buildroot` Official Embedded Linux Build System Documentation**: <https://buildroot.org/>
- **Elixir Bootlin Online Linux Kernel Source Cross-Referencer**: <https://elixir.bootlin.com/>
