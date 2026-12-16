# Stanford CS 107E: Computer Systems from the Ground Up

> - **Institution & Instructors**: Stanford University / Pat Hanrahan & Julie Zelenski
> - **Prerequisites**: Introductory programming proficiency; no prior C, assembly, or hardware experience required
> - **Lab & Simulation Stack**: Bare-metal C & RISC-V / ARM assembly, GNU cross-toolchain (`gcc`, `ld`, `objdump`, `gdb`), UART bootloader, Mango Pi MQ-Pro (Allwinner D1 `RV64GC` SoC) or Raspberry Pi bare-metal hardware (core modules simulatable in `QEMU`)
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 90–115 hours (7 cumulative bare-metal system library labs + an ambitious bare-metal hardware/graphics final project)

## Why This Course Destroys "HAL Wrapper" Fragility

Ninety percent of beginner embedded tutorials train developers to click checkboxes in vendor code generators (like STM32CubeMX) and call five-layer bloated `HAL_UART_Transmit()` wrappers without having the slightest idea how the CPU actually boots or talks to silicon peripherals. The moment a linker section overflows, a compiler optimization elides a status poll, or an interrupt corrupts shared memory, they hit a wall.

Created by Turing Award laureate **Pat Hanrahan** and legendary Stanford systems educator **Julie Zelenski**, **CS 107E** takes the exact opposite path: **zero operating system, zero `libc` (not even `printf` or `malloc`!), and zero vendor HAL bloat**. You start with a raw single-board computer (historically ARM Raspberry Pi, recently modernized onto the open-ISA **Allwinner D1 `RV64GC` Mango Pi MQ-Pro**), a USB-serial cable, and the 1,300-page SoC hardware reference manual.

Every single byte of machine code that executes from the reset vector onward is code **you wrote yourself**—and because Week $k$'s module becomes part of your personal `libmymango` library for Week $k+1$, any sloppy corner cut in Week 3's `printf` or Week 4's heap allocator comes back to haunt you in Week 7's HDMI graphics console until you engineer it right.

## Seven Cumulative Layers from Reset Vector to Graphical Shell

1. **Reset Vector, Cross-Compilation & Linker Scripts (`start.s` & `memmap.ld`)**: Inspect how the processor boots at reset, initialize the stack pointer (`sp`), zero out the `.bss` segment before jumping to `_cstart`, and author custom GNU `ld` linker scripts placing `.text`, `.rodata`, `.data`, and heap boundaries at exact physical addresses.
2. **Datasheet-Driven GPIO & Hardware Timers**: Translate raw datasheet register base addresses and bitfield tables into clean C structs, discovering firsthand why omitting `volatile` on a memory-mapped hardware register causes `gcc -O2` to hoist a status-polling loop into an infinite hang.
3. **Hand-Rolled `strings`, `printf`, and Serial Bootloader**: Implement variadic `va_list` integer/hex formatting, safe bounded string primitives, and your own XMODEM UART bootloader capable of receiving and executing fresh bare-metal binaries over serial wires.
4. **Bare-Metal Heap Allocator & Stack Backtracer (`malloc`/`free` & `backtrace`)**: Carve raw physical RAM into an 8-byte-aligned block allocator with coalescing headers, and walk saved RISC-V frame pointers (`fp`/`s0`) up the call stack to symbolize crash backtraces without an OS debugger!
5. **Edge-Triggered Hardware Interrupts & Lock-Free Ring Buffers**: Wire an actual PS/2 keyboard clock/data line to GPIO pins, replace fragile busy-wait polling with **falling-edge hardware interrupts** capturing 11-bit scan-code frames at microsecond precision, and decouple the ISR from foreground code via a single-producer/single-consumer ring queue.
6. **Double-Buffered HDMI Framebuffer & 2D Graphical Console**: Program the display engine directly to render bitmap fonts, geometric primitives, and tear-free page-flipped double buffering—culminating in an interactive bare-metal graphical shell or custom hardware instrument/game!

## Battle-Tested Bare-Metal Survival Rules

!!! warning "Three Non-Negotiable Bare-Metal Engineering Rules"
    - **Surgical Read-Modify-Write on Peripheral Registers**: Never blindly overwrite reserved bits in control registers (`*reg = val`). Always mask and merge (`*reg = (*reg & ~FIELD_MASK) | FIELD_VAL`) or use dedicated atomic set/clear hardware registers.
    - **Keep ISRs Minimal and Non-Blocking**: Calling `printf()` over a 115,200-baud UART *inside* a PS/2 falling-edge GPIO interrupt takes milliseconds—guaranteeing you miss the next ten PS/2 clock edges and corrupt every keystroke. ISRs should capture hardware state, push to a ring buffer, clear the interrupt pending bit, and exit immediately.
    - **Trust `objdump -d` Above All Else**: When bare-metal code faults or silently reboots, reading `riscv64-unknown-elf-objdump -d` alongside the fault PC (`mepc`/`mcause`) pinpoints null-pointer dereferences, misaligned accesses, and stack-smashed `ra` registers in seconds.

## Low-Cost Hardware & QEMU Entry Path

The official **Mango Pi MQ-Pro (Allwinner D1-H RISC-V)** board costs roughly \$15–\$25 USD, plus a \$3 CP2102 USB-TTL serial adapter and a cheap PS/2 keyboard. If you want to start immediately while waiting for hardware shipping, the startup assembly, linker script, string/`printf`, stack backtrace, and heap allocator modules can be practiced directly on `QEMU`'s `virt` RISC-V machine with `gdb-multiarch`.

## Public Resources & Verified Links

- **Official Stanford CS 107E Portal (complete RISC-V lecture notes, lab specs, bare-metal guides & datasheet extracts)**: <https://cs107e.github.io/>
- **RISC-V GNU Cross-Compilation Toolchain**: <https://github.com/riscv-collab/riscv-gnu-toolchain>
- **QEMU Open-Source Machine Emulator**: <https://www.qemu.org/>
