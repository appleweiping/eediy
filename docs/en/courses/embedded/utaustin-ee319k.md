# UT Austin EE 319K / EE 445L: Embedded Systems — Shape the World

> - **Institution & Instructors**: University of Texas at Austin / Jonathan Valvano & Ramesh Yerraballi
> - **Prerequisites**: Basic circuit concepts (Ohm's law, voltage dividers, LED current-limiting resistors) and introductory programming
> - **Lab & Simulation Stack**: ARM Cortex-M assembly & embedded C, Keil / Code Composer Studio / `arm-none-eabi-gcc` + `OpenOCD` / `Renode` simulator, TI LaunchPad (`TM4C123` / `MSPM0G3507` Cortex-M) + breadboard mixed-signal circuits
> - **Difficulty**: 🌟🌟🌟
> - **Estimated Workload**: 85–110 hours (10 progressive breadboard-interfacing labs; pairs naturally with Valvano's advanced RTOS course EE 445M)

## Why This Course Is an Electrical Engineering Classic

Where Stanford CS 107E approaches bare-metal systems from a computer-architecture and systems-software lens on an application processor, **UT Austin's EE 319K (now ECE 319K)**—refined over three decades by **Jonathan Valvano** alongside **Ramesh Yerraballi** and its upper-division sequels **EE 445L / 445M**—is pure **Electrical & Computer Engineering mixed-signal microcontroller craft**.

Taken by over 200,000 learners worldwide, EE 319K refuses to let embedded programming stay trapped inside a terminal window. Every lab requires you to wire real resistors, switches, potentiometers, audio jacks, and SPI displays onto a solderless breadboard, grab a multimeter or logic analyzer, and confront the analog physics sitting right outside the MCU pins: **5–15 ms mechanical switch bounce, CMOS sink/source current limits, R-2R resistor-ladder Digital-to-Analog (DAC) waveform synthesis, Successive-Approximation ADC Nyquist aliasing, and deterministic interrupt latency budgets**.

## Technical Progression Across the Hardware/Software Boundary

1. **ARM Cortex-M Architecture, Clock Gating & Atomic Bit-Specific I/O**: Understanding Thumb-2 assembly, unified memory-mapped peripherals, peripheral clock-gating startup delays, and why ARM bit-banding / bit-specific addressing prevents read-modify-write race conditions when foreground code and ISRs share the same GPIO port.
2. **Table-Driven Finite State Machines & Switch Conditioning**: Measuring physical contact bounce on real pushbuttons and structuring clean Moore/Mealy C struct state tables to sequence traffic controllers and stepper-motor windings without fragile `delay()` spaghetti.
3. **Periodic `SysTick` Interrupts & R-2R Resistor-Ladder Audio DAC**: Soldering/breadboarding a binary-weighted or **4-bit/6-bit R-2R resistor ladder DAC**, driving it from high-priority periodic `SysTick` interrupts to synthesize multi-voice polyphonic audio envelopes—where even 50 microseconds of interrupt jitter becomes immediately audible as harsh phase distortion!
4. **Data Acquisition Systems (SAR ADC, Nyquist Sampling & Fixed-Point Calibration)**: Sampling analog position potentiometers via timer-triggered 12-bit SAR ADCs, converting raw `0..4095` counts into physical millimeter units using **fast integer fixed-point math** (avoiding slow software floating-point emulation on FPU-less Cortex-M0+ cores), and quantifying signal-to-noise ratio and quantization error.
5. **UART/SPI Inter-Processor Communication & Producer-Consumer FIFOs**: Linking two microcontrollers over hardware UART interrupts buffered through lock-free circular FIFOs, calculating baud-rate bandwidth vs. FIFO watermark overflow margins, and integrating analog joystick ADC, R-2R DAC audio, SPI OLED graphics, and multi-rate interrupts into a complete handheld arcade console!

## Modern Open-Source Toolchain & Breadboard Safety Tips

!!! tip "Modernizing the Lab Stack with `arm-none-eabi-gcc`, `OpenOCD`, and `Renode`"
    While early edX offerings used Windows-only Keil uVision on the TI `TM4C123` (and recent UT Austin semesters use the Cortex-M0+ `MSPM0G3507`), every lab concept translates seamlessly to cross-platform open-source tools—and ports effortlessly onto an **STM32 Nucleo** or **Raspberry Pi Pico (`RP2040` Cortex-M0+)**:
    
    - **Hardware Debugging**: Compile with `arm-none-eabi-gcc`, flash via `OpenOCD`, and load vendor `.svd` peripheral register definitions in VS Code (`Cortex-Debug`) or `gdb` to inspect live SysTick, ADC, and UART bitfields bit-by-bit.
    - **Boardless Multi-MCU Simulation**: Use the open-source **`Renode`** framework to simulate two interconnected ARM Cortex-M nodes communicating across a virtual UART bus right on your laptop.

- **Hardware Pin Protection Rule**: Modern 3.3 V Cortex-M GPIO pins typically source/sink only 4–8 mA and are frequently **not 5 V tolerant**. Never drive an $8\,\Omega$ speaker voice coil or DC motor directly from a GPIO pin—buffer your R-2R DAC through a rail-to-rail op-amp voltage follower and switch inductive loads through a MOSFET/transistor with a flyback diode!
- **Next Step (Write Your Own RTOS)**: Valvano hosts his entire multi-volume textbook suite completely free online. Once you finish EE 319K, jump straight into his **Real-Time Operating Systems (EE 445M)** chapters to write a preemptive Cortex-M `PendSV` context switcher, blocking semaphores, and priority scheduler from scratch in under 300 lines of C and assembly.

## Public Resources & Free Interactive Textbooks

- **Jonathan Valvano's Official UT Austin Portal (complete free online textbooks, schematics, lab starter code & RTOS volumes)**: <https://users.ece.utexas.edu/~valvano/>
- **edX Embedded Systems — Shape the World Series**: <https://www.edx.org/learn/embedded-systems>
- **Renode Open-Source Multi-Node Embedded Simulator**: <https://renode.io/>
