# Real-Time Operating Systems Engineering: FreeRTOS & Zephyr Kernel Internals

> - **Core References & Open Communities**: Richard Barry (*Mastering the FreeRTOS Real Time Kernel*, official free textbook) & Linux Foundation **`Zephyr` RTOS Project Architecture Documentation**
> - **Prerequisites**: Solid embedded C pointers/structs and ARM Cortex-M or RISC-V interrupt mechanics (complete [UT Austin ECE 319K](utaustin-ee319k.md) or [Miro Samek Modern Embedded](quantumleaps-modern-embedded.md) first)
> - **Lab & Simulation Stack**: **Zero-hardware `QEMU` (`qemu-system-arm -machine mps2-an385` Cortex-M3)**, `FreeRTOS-Kernel`, `Zephyr SDK` (`west` + Kconfig + Devicetree `.dts`), or any STM32 / ESP32 / nRF52 dev board
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 70–90 hours (reading `tasks.c`/`port.c` & the FreeRTOS kernel book ~40 hours + `Zephyr` Devicetree driver model, priority-inversion & stack-watermark debugging labs ~40 hours)

## Going Beyond `xTaskCreate`: Reading the 30 Assembly Lines That Switch Tasks

Nearly every commercial IoT, motor-control, wearables, and robotics firmware team runs **`FreeRTOS`** or **`Zephyr RTOS`**. Yet most beginners treat an RTOS as a black-box API wrapper—splitting a monolithic loop into three `while(1) { vTaskDelay(10); }` functions without understanding how task stacks live in SRAM, why calling a blocking primitive inside an ISR corrupts kernel lists, or why a high-priority control loop suddenly stalls for 90 milliseconds under bus contention.

This module pairs the two defining open-source real-time kernels in industry today:

1. **`FreeRTOS`**—the minimalist micro-kernel standard (~10 KB footprint, just three core `.c` files plus a 400-line architecture `port.c` file you can read cover-to-cover in one afternoon); and
2. **`Zephyr RTOS`**—the Linux Foundation's batteries-included modern RTOS bringing mainline Linux's **`Kconfig` build system, Flattened Devicetree (`.dts`) hardware bindings, and hardware MPU stack-isolation domains** down to resource-constrained microcontrollers (serving as the ideal stepping stone toward [Bootlin Embedded Linux](bootlin-embedded-linux.md)).

Best of all, **both FreeRTOS and Zephyr ship official targets for `QEMU`'s `mps2-an385` (ARM Cortex-M3) virtual board—letting you single-step `PendSV` hardware exception frames inside `gdb` tonight with zero hardware purchase!**

---

## Four Core Real-Time Kernel Internals

### 1. ARM Cortex-M `PendSV` Dual-Stack Context Switching Mechanics

Why did ARM architect Cortex-M silicon specifically with *two* stack pointers (`MSP` Main Stack Pointer for kernel/ISRs, `PSP` Process Stack Pointer for user threads) alongside a software-pendable **`PendSV`** exception?

1. **Hardware Auto-Stacking Half the Context**: On any interrupt edge, Cortex-M hardware automatically pushes the caller-saved frame **`{R0–R3, R12, LR, PC, xPSR}`** directly onto the interrupted task's `PSP` in 12 clock cycles while fetching the ISR vector in parallel.
2. **Deferred Switching at Lowest Priority (`PendSV`)**: Switching task stacks directly inside `SysTick_Handler` while a nested high-priority motor-current IRQ is still active on `MSP` would corrupt interrupt preemption (triggering a Cortex-M `UsageFault`). Instead, the scheduler simply sets the `PENDSVSET` bit (`SCB->ICSR`) and assigns `PendSV` the **lowest possible hardware priority (`0xFF`)**. Only after *every* nested hardware ISR completes does `PendSV_Handler` fire: executing `STMDB` to push callee-saved `{R4–R11}` onto the outgoing `PSP`, advancing `pxCurrentTCB` to the highest-priority ready TCB (found in $O(1)$ constant cycles using the ARM `CLZ` count-leading-zeros bitmap instruction!), popping `{R4–R11}` from the incoming `PSP`, and executing `BX LR` (`EXC_RETURN = 0xFFFFFFFD`) so hardware pops `{R0–R3, R12, LR, PC, xPSR}` and resumes the new thread!

### 2. Mars Pathfinder Priority Inversion & Priority-Inheritance Mutexes

- **Never Confuse a Binary Semaphore With a True Mutex**: Guarding a shared SPI/I2C peripheral with a plain binary semaphore invites **unbounded priority inversion**—the exact bug that caused repeated watchdog resets on NASA's 1997 **Mars Pathfinder** rover. If low-priority task $T_L$ holds the semaphore when high-priority task $T_H$ blocks waiting for it, any unrelated medium-priority CPU-bound task $T_M$ can preempt $T_L$ indefinitely—starving $T_H$!
- **Priority Inheritance Protocol (`xSemaphoreCreateMutex` / Zephyr `k_mutex`)**: A true RTOS mutex tracks its owning TCB. The instant $T_H$ blocks on a mutex held by $T_L$, the kernel **temporarily elevates $T_L$'s active priority to match $T_H$**, preventing $T_M$ from preempting $T_L$ until $T_L$ exits the critical section, releases the mutex, drops back to its base priority, and immediately hands the CPU to $T_H$.

### 3. Zero-Latency ISR-to-Task Signaling: `FromISR` Queues & Task Notifications

- **Why `FromISR` APIs Exist**: Hardware ISRs do not possess a Task Control Block (TCB) and can *never* block or sleep. Calling `xQueueSendFromISR(q, &item, &xHigherPriorityTaskWoken)` performs a bounded non-blocking enqueue and sets `xHigherPriorityTaskWoken = pdTRUE` if unblocking the consumer task preempts the currently interrupted thread—so `portYIELD_FROM_ISR()` pends `PendSV` immediately on ISR exit rather than waiting up to 1 ms for the next `SysTick` tick!
- **Direct-to-Task Notifications & Stack Watermark Auditing**: Signaling a 32-bit notification word directly inside the target TCB runs ~45% faster than a binary semaphore with zero extra RAM overhead, while `uxTaskGetStackHighWaterMark()` (paired with hardware `MPU` guard regions in Zephyr / FreeRTOS-MPU) catches stack overflows deterministically during stress tests.

### 4. Scaling Up to `Zephyr RTOS` Devicetree & Subsystem Portability

Once you understand micro-kernel primitives in FreeRTOS, **`Zephyr`** demonstrates how large commercial firmware teams maintain one codebase across ten SoC vendors: decoupling board pinouts and bus addresses into declarative **`Devicetree` (`.dts` / `.overlay`)** files resolved completely at compile time into zero-overhead C macros, backed by unified `sensor`, `regulator`, BLE, CAN, and MCUboot OTA subsystems.

---

## Hands-On Lab: Zero-Latency `FromISR` Handoff & Priority-Inheritance Mutex (Runs on `QEMU`!)

Study this production-grade FreeRTOS real-time pattern pairing an `ADC0_IRQHandler` `FromISR` immediate yield with a priority-inheritance mutex and live stack watermark assertion:

```c
// File: rtos_realtime_pipeline.c  ---  Canonical FreeRTOS Hard-Real-Time Pattern
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"
#include <stdint.h>

typedef struct {
    uint32_t tick_isr;
    int16_t  current_ma;
} AdcSample;

static QueueHandle_t     g_adc_queue = NULL;
static SemaphoreHandle_t g_bus_mutex = NULL; // True Mutex WITH Priority Inheritance!

// Hardware ADC ISR (NVIC numerical priority MUST be >= configMAX_SYSCALL_INTERRUPT_PRIORITY!)
void ADC0_IRQHandler(void) {
    BaseType_t higher_prio_woken = pdFALSE;
    AdcSample s = { .tick_isr = xTaskGetTickCountFromISR(), .current_ma = 1420 };

    // Non-blocking ISR enqueue; flags if woken consumer outranks interrupted task
    xQueueSendFromISR(g_adc_queue, &s, &higher_prio_woken);

    // Pend PendSV immediately on ISR tail-chain so control task runs within microseconds!
    portYIELD_FROM_ISR(higher_prio_woken);
}

// Highest-priority deterministic closed-loop control task
static void vControlTask(void *pvParams) {
    (void)pvParams;
    AdcSample sample;
    for (;;) {
        // Consumes 0% CPU while blocked waiting for next hardware ADC sample
        if (xQueueReceive(g_adc_queue, &sample, portMAX_DELAY) == pdTRUE) {
            // Priority-inheritance mutex protects shared SPI actuator/telemetry bus
            if (xSemaphoreTake(g_bus_mutex, pdMS_TO_TICKS(2)) == pdTRUE) {
                /* Run deterministic fixed-point current-loop controller */
                xSemaphoreGive(g_bus_mutex);
            }
        }
        // Audit private task stack margin (>= 64 words spare required)
        UBaseType_t spare_words = uxTaskGetStackHighWaterMark(NULL);
        configASSERT(spare_words > 64u);
    }
}

void app_rtos_start(void) {
    g_adc_queue = xQueueCreate(16, sizeof(AdcSample));
    g_bus_mutex = xSemaphoreCreateMutex(); // Activates Priority Inheritance automatically!
    configASSERT(g_adc_queue != NULL && g_bus_mutex != NULL);

    xTaskCreate(vControlTask, "FOC_Ctrl", 256, NULL, configMAX_PRIORITIES - 1, NULL);
    vTaskStartScheduler();
}
```

**Zero-Hardware `QEMU` Launch Commands**:

- **FreeRTOS Cortex-M3 Official Demo**: Inside `FreeRTOS/Demo/CORTEX_MPS2_QEMU_IAR_GCC/build/gcc`, run `make && qemu-system-arm -machine mps2-an385 -monitor null -semihosting -nographic -kernel output/RTOSDemo.axf`.
- **Zephyr RTOS Cortex-M3 Official Demo**: With `Zephyr SDK` installed, run `west build -b mps2/an385 samples/synchronization -t run` to boot and trace preemptive threads directly in your terminal!

---

## The #1 ARM Cortex-M RTOS Production Pitfall

!!! warning "Inverted `NVIC` Interrupt Priorities & `configMAX_SYSCALL_INTERRUPT_PRIORITY` Corruption"
    In FreeRTOS task APIs, **larger numbers mean higher task priority**. Inside ARM Cortex-M hardware **`NVIC` interrupt registers, smaller numbers (`0` is highest!) mean higher hardware interrupt urgency!**

    FreeRTOS critical sections mask interrupts via the Cortex-M `BASEPRI` register only for numeric NVIC priorities `>= configMAX_SYSCALL_INTERRUPT_PRIORITY` (leaving ultra-low-jitter priority `0..4` motor fault ISRs unmasked). If a peripheral IRQ left at default hardware priority `0` illegally calls `xQueueSendFromISR()`, it can preempt FreeRTOS *mid-critical-section* while kernel doubly-linked ready lists are half-updated—causing sporadic `HardFault` crashes hours later! **Always enable `configASSERT(x)` during development so `portASSERT_IF_INTERRUPT_PRIORITY_INVALID()` traps misconfigured NVIC priorities on the very first interrupt.**

---

## Public Resources & Verified Links

- **Official Free Textbook (*Mastering the FreeRTOS Real Time Kernel* by Richard Barry)**: <https://www.freertos.org/Documentation/02-Kernel/07-Books-and-manual/01-RTOS_book>
- **`FreeRTOS-Kernel` Official Open-Source Repository (`tasks.c`, `queue.c` & `portable/GCC/ARM_CM4F/port.c`)**: <https://github.com/FreeRTOS/FreeRTOS-Kernel>
- **Linux Foundation `Zephyr RTOS` Official Getting Started & Devicetree Guide**: <https://docs.zephyrproject.org/latest/develop/getting_started/index.html>
