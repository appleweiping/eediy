# Stanford CS 107E: Computer Systems from the Ground Up

> - **Institution & Instructors**: Stanford University / Pat Hanrahan (Turing Award Laureate) & Julie Zelenski
> - **Prerequisites**: Introductory programming proficiency; no prior C, assembly, or hardware background required
> - **Lab & Simulation Stack**: Bare-metal C & RISC-V / ARM assembly, GNU cross-toolchain (`gcc`, `ld`, `objdump`, `gdb`), UART XMODEM bootloader, Mango Pi MQ-Pro (Allwinner D1 `RV64GC` SoC) or Raspberry Pi bare-metal hardware (core modules simulatable in `QEMU`)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 90–115 hours (7 cumulative bare-metal system library labs + an open-ended bare-metal graphics/instrument final project)

## Eliminating "HAL Wrapper" Fragility From Day One

Most beginner embedded tutorials train developers to click checkboxes inside vendor code generators (like STM32CubeMX) and invoke five-layer `HAL_UART_Transmit()` wrappers without understanding how the processor actually boots or talks to memory-mapped silicon. The moment a linker section overflows, `-O2` elides a status-register poll, or an interrupt handler races foreground memory, black-box debugging grinds to a halt.

Created by Turing Award laureate **Pat Hanrahan** and Stanford systems educator **Julie Zelenski**, **CS 107E** takes the exact opposite approach: **zero operating system, zero `libc` (not even `printf`, `strlen`, or `malloc`!), and zero vendor HAL bloat**. You sit down with a raw single-board computer (historically ARM Raspberry Pi, modernized onto the open-ISA **Allwinner D1 `RV64GC` Mango Pi MQ-Pro**), a USB-serial cable, and the 1,300-page SoC hardware user manual.

Every single machine instruction executed from the hardware reset vector onward is code **you authored yourself**. Because Week $k$'s module compiles into your personal static library (`libmymango.a`) for Week $k+1$, any corner cut in Week 3's `printf` formatter or Week 4's heap allocator surfaces immediately in Week 6's HDMI framebuffer console—teaching you how to engineer genuinely dependable low-level firmware.

---

## Six Cumulative Layers From Reset Vector to Bare-Metal Graphical Shell

1. **Reset Vector, Cross-Compilation & Linker Scripts (`start.s` & `memmap.ld`)**: Trace exact reset execution, initialize the stack pointer (`sp`) in assembly, zero out uninitialized globals in `.bss` inside `_cstart`, and author custom GNU `ld` linker scripts placing `.text`, `.rodata`, `.data`, and heap boundaries at deterministic physical addresses.
2. **Datasheet-Driven GPIO & Hardware Timers**: Translate raw SoC datasheet register base addresses and bitfield tables directly into C `volatile` structs, verifying via disassembly why omitting `volatile` causes `gcc -O2` to hoist a hardware status poll into an infinite loop.
3. **Hand-Rolled `strings`, `printf`, and XMODEM Serial Bootloader**: Implement variadic `va_list` integer/hex formatting, bounded string primitives, and your own CRC-checked XMODEM UART bootloader—using your own bootloader to download every subsequent bare-metal binary onto your board!
4. **Bare-Metal Heap Allocator & Crash Stack Backtracer (`malloc`/`free` & `backtrace`)**: Carve raw physical DRAM into an 8-byte-aligned block allocator with boundary-tag coalescing, and walk saved RISC-V frame pointers (`fp`/`s0`) up the call stack to symbolize crash backtraces with function names—without an OS or external debugger!
5. **Edge-Triggered Hardware Interrupts & Lock-Free Ring Buffers**: Wire a physical PS/2 mechanical keyboard clock/data bus to GPIO pins, replace fragile polling loops with **falling-edge hardware interrupts** decoding 11-bit scan-code frames at microsecond precision, and decouple the ISR from foreground code through a single-producer/single-consumer circular queue.
6. **Double-Buffered HDMI Framebuffer & 2D Graphical Console**: Drive the display engine's physical framebuffer directly to render anti-aliased primitives, bitmap fonts, and tear-free page-flipped double buffering—culminating in a standalone bare-metal graphical terminal or hardware instrument.

---

## Code Deep Dive: Linker Script Symbols, `.bss` Zeroing & Surgical `volatile` MMIO

Many developers who have written microcontroller C for years have never read the `.ld` linker script or `_cstart` routine that makes C globals legal. Study this concise CS 107E-style RISC-V startup pair (`memmap.ld` + `cstart.c`) to see exactly how linker section boundaries connect to bare-metal C:

```ld
/* File: memmap.ld  ---  Minimal RISC-V Bare-Metal Linker Script (DRAM @ 0x40000000) */
ENTRY(_start)
SECTIONS {
    . = 0x40000000;
    .text   : { KEEP(*(.text.start)) *(.text*) }
    .rodata : ALIGN(8) { *(.rodata*) }
    .data   : ALIGN(8) { *(.data*) *(.sdata*) }
    .bss    : ALIGN(8) {
        __bss_start = .;
        *(.bss*) *(.sbss*) *(COMMON)
        . = ALIGN(8);
        __bss_end = .;
    }
    __heap_start = .;
}
```

```c
// File: cstart.c  ---  Zeroing .bss & driving memory-mapped GPIO with zero libc
#include <stdint.h>

// Linker symbols exist purely in the symbol table: their ADDRESS is the boundary!
extern uint8_t __bss_start[], __bss_end[];

// Allwinner D1 GPIO Port B MMIO register overlay (Base: 0x02000030)
typedef struct {
    volatile uint32_t cfg[4];   // 0x00..0x0C: 4-bit pin mux select per pin
    volatile uint32_t dat;      // 0x10: Pin logic level register
    volatile uint32_t drv[4];   // 0x14..0x20: Pad drive strength
    volatile uint32_t pull[2];  // 0x24..0x28: Internal pull-up / pull-down
} d1_gpio_port_t;

#define GPIOB ((d1_gpio_port_t *)0x02000030UL)

extern int main(void);

void _cstart(void) {
    // 1. Uninitialized C globals equal 0 ONLY because _cstart clears .bss here!
    for (uint8_t *p = __bss_start; p < __bss_end; p++) {
        *p = 0;
    }

    // 2. Surgical Read-Modify-Write: set PB0 (bits [3:0]) to Output (0x1)
    //    without clobbering PB1..PB7 mux configurations in cfg[0]
    GPIOB->cfg[0] = (GPIOB->cfg[0] & ~0xFu) | 0x1u;
    GPIOB->dat   |= (1u << 0);  // Assert heartbeat LED prior to main()

    main();
    while (1) { __asm__ volatile("wfi"); }
}
```

---

## Battle-Tested Bare-Metal Survival Rules

!!! warning "Three Non-Negotiable Bare-Metal Engineering Rules"
    - **Linker Symbols Carry Addresses, Not Values**: A symbol defined in `memmap.ld` (`__bss_start = .;`) has no allocated storage variable—its *symbol address* is the memory boundary. Always declare linker boundaries as `extern uint8_t __bss_start[];` (or take `&__bss_start`). Reading `uint64_t x = __bss_start;` dereferences uninitialized RAM garbage as an address!
    - **Surgical Read-Modify-Write on Peripheral Control Registers**: Never overwrite reserved bits in shared peripheral registers (`*reg = val`). Always mask and merge (`*reg = (*reg & ~FIELD_MASK) | FIELD_VAL`) or use dedicated atomic set/clear hardware registers.
    - **Keep ISRs Short and Non-Blocking**: Calling a 115,200-baud UART `printf()` inside a falling-edge PS/2 GPIO interrupt stalls for ~1 ms—guaranteeing you miss the next ten microsecond clock edges and corrupt every scan-code frame. Capture the pin bit, enqueue into a lock-free ring buffer, clear the hardware pending flag, and return immediately.

---

## Low-Cost Hardware & Zero-Hardware `QEMU` Entry Path

The official **Mango Pi MQ-Pro (Allwinner D1-H RISC-V)** single-board computer costs roughly USD 18–25, paired with a USD 3 CP2102 USB-TTL serial cable and a basic PS/2 keyboard. While waiting for parts to arrive, you can complete the startup assembly, linker script, string/`printf` formatter, stack backtracer, and heap allocator labs immediately on your laptop using `qemu-system-riscv64 -machine virt -nographic -bios none` attached to `gdb-multiarch`.

---

## Public Resources & Verified Links

- **Official Stanford CS 107E Portal (complete RISC-V lecture notes, lab specs, bare-metal guides & Allwinner D1 datasheet extracts)**: <https://cs107e.github.io/>
- **RISC-V GNU Cross-Compilation Toolchain Repository**: <https://github.com/riscv-collab/riscv-gnu-toolchain>
- **QEMU Open-Source Machine Emulator**: <https://www.qemu.org/>
