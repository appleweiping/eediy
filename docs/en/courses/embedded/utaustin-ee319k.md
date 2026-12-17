# UT Austin ECE 319K / ECE 445L: Embedded Systems — Shape the World

> - **Institution & Instructors**: University of Texas at Austin / Jonathan Valvano & Ramesh Yerraballi
> - **Prerequisites**: Basic circuit concepts (Ohm's law, voltage dividers, LED current-limiting resistors) and introductory programming
> - **Lab & Simulation Stack**: ARM Cortex-M assembly & embedded C, `arm-none-eabi-gcc` + `OpenOCD` / Keil / Code Composer Studio, `Renode` multi-MCU simulator, TI LaunchPad (`TM4C123` / `MSPM0G3507` Cortex-M) or STM32 / RP2040 + breadboard mixed-signal circuits
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 85–110 hours (10 progressive breadboard-interfacing labs; pairs naturally with Valvano's advanced RTOS course ECE 445M)

## Bridging Microcontroller Registers to Real Breadboard Analog Physics

Where [Stanford CS 107E](stanford-cs107e.md) approaches bare-metal systems from a computer-architecture and systems-software lens on an application processor, **UT Austin's ECE 319K (formerly EE 319K)**—refined over three decades by **Jonathan Valvano** alongside **Ramesh Yerraballi** and its upper-division sequels **ECE 445L / 445M**—is foundational **Electrical & Computer Engineering mixed-signal microcontroller craft**.

Completed by over 200,000 learners worldwide, ECE 319K refuses to let embedded engineering stay trapped inside a terminal window. Every lab requires you to wire real resistors, pushbuttons, potentiometers, audio jacks, and SPI OLED displays onto a solderless breadboard, probe signals with a multimeter, oscilloscope, or logic analyzer, and confront the analog physics sitting right outside the MCU pins: **5–15 ms mechanical switch bounce, CMOS sink/source current limits, R-2R resistor-ladder Digital-to-Analog (DAC) waveform synthesis, Successive-Approximation ADC Nyquist aliasing, and microsecond interrupt jitter budgets**.

---

## Five Steps Across the Hardware / Software Boundary

1. **ARM Cortex-M Memory Map, Clock Gating & Atomic Bit-Specific I/O**: Mastering Thumb-2 assembly, unified memory-mapped spaces (`0x00000000` Flash, `0x20000000` SRAM, `0x40000000` peripherals, `0xE000E000` NVIC/SysTick), peripheral clock-gating turn-on delays, and why hardware bit-specific addressing / atomic set-clear registers prevent read-modify-write race conditions when foreground loops and ISRs share a GPIO port.
2. **Table-Driven Finite State Machines & Switch Conditioning**: Measuring 10 ms mechanical contact bounce on an oscilloscope and structuring clean `const struct` Moore/Mealy state tables in Flash to sequence traffic controllers and bipolar stepper-motor phase windings without brittle nested `if/else` spaghetti.
3. **Periodic `SysTick` Interrupts & R-2R Resistor-Ladder Audio DAC**: Building a **4-bit or 6-bit R-2R 1%-resistor ladder DAC** on your breadboard and driving it from high-priority periodic `SysTick` interrupts to synthesize polyphonic audio waveforms—where even 40 microseconds of interrupt-masking jitter becomes immediately audible as harsh phase distortion!
4. **Data Acquisition Systems (SAR ADC, Nyquist Sampling & Integer Fixed-Point Math)**: Sampling analog slide potentiometers via timer-triggered 12-bit SAR ADCs (`0..4095`), converting raw counts into calibrated 0.01 cm physical displacements using **fast rounded integer fixed-point arithmetic** (avoiding slow software `float` emulation on FPU-less Cortex-M0+ silicon), and measuring quantization noise and SNR.
5. **Dual-MCU UART Communication & Lock-Free Producer-Consumer Ring FIFOs**: Connecting two microcontrollers over hardware UART interrupts decoupled through a single-producer/single-consumer circular FIFO, calculating baud-rate throughput versus RX hardware FIFO watermark margins, and integrating analog ADC inputs, R-2R DAC audio, SPI graphics, and multi-rate interrupts into a complete handheld arcade system.

---

## Code Deep Dive: Deterministic `SysTick` 6-Bit R-2R DAC, Lock-Free ISR FIFO & Fixed-Point ADC

This self-contained embedded C module illustrates ECE 319K's three core real-time patterns—an **$O(1)$ zero-jitter `SysTick_Handler` driving a 6-bit R-2R DAC**, a **power-of-two lock-free UART RX ring queue**, and **half-LSB rounded integer fixed-point ADC calibration**:

```c
// File: cortexm_mixed_signal.c  ---  ECE 319K Core Mixed-Signal Firmware Patterns
#include <stdint.h>

// 1. 6-bit (0..63) 32-sample sine lookup table stored in read-only Flash (.rodata)
static const uint8_t SINE_6BIT[32] = {
    32,38,44,49,54,58,61,62, 63,62,61,58,54,49,44,38,
    32,25,19,14, 9, 5, 2, 1,  0, 1, 2, 5, 9,14,19,25
};
static volatile uint32_t g_phase_idx = 0;

// ARM Cortex-M architectural SysTick registers & bit-specific Port B [5:0] MMIO address
#define SYSTICK_CSR   (*(volatile uint32_t *)0xE000E010UL)
#define SYSTICK_RVR   (*(volatile uint32_t *)0xE000E014UL)
#define SYSTICK_CVR   (*(volatile uint32_t *)0xE000E018UL)
#define DAC_PORT_OUT  (*(volatile uint32_t *)0x400050FCUL)

void dac_systick_init(uint32_t reload_ticks) {
    SYSTICK_CSR = 0;                     // Disable SysTick during setup
    SYSTICK_RVR = reload_ticks - 1u;     // Sample rate = f_cpu / reload_ticks
    SYSTICK_CVR = 0;                     // Clear current counter & COUNTFLAG
    SYSTICK_CSR = 0x07u;                 // Core clock + interrupt enable + enable
}

// High-priority periodic ISR: deterministic O(1) lookup (< 15 cycles, zero jitter!)
void SysTick_Handler(void) {
    DAC_PORT_OUT = SINE_6BIT[g_phase_idx & 0x1Fu];
    g_phase_idx++;
}

// 2. Lock-free Single-Producer (UART RX ISR) / Single-Consumer (Main) Ring FIFO
#define FIFO_SIZE 64u                    // Power-of-2 size allows fast bitmask wrap
static volatile uint8_t  rx_buf[FIFO_SIZE];
static volatile uint32_t rx_head = 0;    // Written exclusively by Producer ISR
static volatile uint32_t rx_tail = 0;    // Written exclusively by Consumer loop

int rx_fifo_put_isr(uint8_t byte) {
    uint32_t next = (rx_head + 1u) & (FIFO_SIZE - 1u);
    if (next == rx_tail) return 0;       // Buffer full -> report overflow telemetry
    rx_buf[rx_head] = byte;
    rx_head = next;
    return 1;
}

int rx_fifo_get_main(uint8_t *out) {
    if (rx_head == rx_tail) return 0;    // Buffer empty
    *out = rx_buf[rx_tail];
    rx_tail = (rx_tail + 1u) & (FIFO_SIZE - 1u);
    return 1;
}

// 3. Fixed-Point Calibration: 12-bit SAR ADC (0..4095) -> 0..2000 (0.01 cm resolution)
//    +2048 adds half-divisor rounding prior to shift; zero FPU instructions required!
uint32_t adc_to_fixed_0p01cm(uint32_t raw_adc_12b) {
    return (2000u * raw_adc_12b + 2048u) >> 12;
}
```

---

## Modern Open-Source Toolchain & Breadboard Protection Rules

!!! tip "Modernizing the Lab Stack with `arm-none-eabi-gcc`, `OpenOCD`, and `Renode`"
    While early edX videos used Windows-only Keil uVision on the TI `TM4C123` (and recent UT Austin semesters use the Cortex-M0+ `MSPM0G3507`), every lab translates cleanly to cross-platform open-source tools and ports effortlessly onto an **STM32 Nucleo** or **Raspberry Pi Pico (`RP2040` Cortex-M0+)**:

    - **SVD-Driven Hardware Debugging**: Compile with `arm-none-eabi-gcc`, flash via `OpenOCD`, and load vendor `.svd` peripheral files in VS Code (`Cortex-Debug`) or `gdb` to inspect live `SysTick`, `ADC`, and `UART` bitfields bit-by-bit.
    - **Boardless Dual-MCU Bus Simulation**: Use the open-source **`Renode`** simulator to run two virtual ARM Cortex-M nodes wired together across a simulated UART bus right on your laptop.

!!! warning "Breadboard Pin Survival Rule: Buffer Every Analog & Inductive Load!"
    Modern 3.3 V Cortex-M GPIO pins safely source/sink only **4–8 mA** and are frequently **not 5 V tolerant**. Never connect a breadboard R-2R resistor ladder directly across an $8\,\Omega$ or $32\,\Omega$ speaker/headphone voice coil (loading ruins R-2R Thevenin linearity *and* overloads pin drivers), and never switch a DC motor or relay coil directly from a GPIO pin (inductive flyback $-L\,\frac{di}{dt}$ instantly destroys internal ESD protection diodes). Always buffer R-2R DAC outputs through a rail-to-rail op-amp unity-gain voltage follower (e.g., MCP6002 / TLV2372) and drive inductive coils through an external MOSFET with a parallel flyback diode!

---

## Public Resources & Free Interactive Textbooks

- **Prof. Jonathan Valvano's Official UT Austin Teaching Portal (complete free online textbooks, schematics, starter C code & advanced RTOS volumes)**: <https://users.ece.utexas.edu/~valvano/>
- **Volume 1 Free Interactive Online Textbook (*Embedded Systems: Introduction to Arm Cortex-M Microcontrollers*)**: <https://users.ece.utexas.edu/~valvano/Volume1/>
- **edX Embedded Systems — Shape the World Series**: <https://www.edx.org/learn/embedded-systems>
- **Renode Open-Source Multi-Node Embedded Simulator**: <https://renode.io/>
