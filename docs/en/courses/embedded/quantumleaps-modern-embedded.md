# Miro Samek: Modern Embedded Systems Programming (Active Objects & HSMs)

> - **Author & Open Curriculum**: Dr. Miro Samek (Founder of `Quantum Leaps`, author of *Practical UML Statecharts in C/C++*, former lead software architect for safety-critical GE Medical X-ray diagnostics)
> - **Prerequisites**: Basic C syntax and binary numbers (Lesson 1 opens a live register/memory debugger view and builds upward from the very first ARM Cortex-M machine instruction)
> - **Lab & Simulation Stack**: ARM Cortex-M (TI Tiva-C LaunchPad or any STM32 Nucleo board), `arm-none-eabi-gcc` / free IAR kickstart, open-source **`QP/C` (`qpc`) Active Object & Hierarchical State Machine framework**
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 65–85 hours (48+ tightly edited 20-minute hands-on video lessons + companion GitHub lesson repositories + free 700-page textbook PDF)

## The Architectural Antidote to `while(1)` + `delay()` Spaghetti Firmware

Ninety percent of junior firmware developers hit an architectural wall right after their third microcontroller project. When firmware only blinks an LED and polls one temperature sensor, a `while(1)` superloop sprinkled with blocking `HAL_Delay(100)` calls appears to work fine. The moment real product requirements arrive—**scanning a quadrature encoder every 2 ms, rendering responsive multi-screen OLED menus with long-press gestures, parsing variable-length UART OTA packets in the background, and tripping safe hardware shutdowns under overcurrent faults**—that superloop mutates into an unmaintainable tangle of twenty global boolean flags (`g_is_ota`, `g_btn_held`, `mode == 6`) and deeply nested `if-else` race conditions.

Created over more than a decade by embedded software architect **Dr. Miro Samek**, the open ***Modern Embedded Systems Programming*** curriculum is widely regarded by practicing firmware leads as one of the sharpest embedded engineering series ever recorded. Every single lesson teaches **inside a live hardware debugger showing side-by-side C source, Thumb-2 disassembly, CPU registers, and raw hexadecimal SRAM**—first demystifying `volatile` MMIO, `.ld` linker scripts, `.data`/`.bss` C startup, stack corruption, and preemptive RTOS context switching, before elevating your architecture to **non-blocking Event-Driven Active Objects and Hierarchical State Machines (HSMs)**.

---

## Three Progressive Architectural Phases

### Phase 1 (Lessons 1–18): Bare-Metal C Under the Disassembly Microscope

Instead of asking you to memorize language rules, Samek modifies one C construct at a time and steps instruction-by-instruction through physical memory `0x20000000`:

- **From Raw Pointer Casts to Zero-Overhead CMSIS Register Structs**: Watching `*(uint32_t volatile *)0x400253FCU` compile down to single-instruction load/store offsets while understanding exactly what `volatile` permits and forbids under `-O2`;
- **Custom GNU `.ld` Linker Scripts & `Reset_Handler` `.data`/`.bss` Relocation**: Understanding why initialized globals (`int gain = 42;`) possess *two* distinct physical addresses—a read-only Flash **Load Memory Address (LMA, `AT> FLASH`)** preserving initial constants across power cycles, and an SRAM **Virtual/Execution Memory Address (VMA)** copied word-by-word inside `Reset_Handler` before `main()` ever executes;
- **Hardware Stack Overflow Forensics**: Watching a downward-growing Cortex-M stack collide silently into `.bss` globals inside the hex memory pane, and structuring linker sections so stack overflow triggers an immediate deterministic `MemManage` / `HardFault` exception instead of silent data corruption!

### Phase 2 (Lessons 19–27): ISR Race Conditions & Building `MiROS` From Scratch

Before using any third-party RTOS, Lessons 21–26 walk you through **writing a complete preemptive ARM Cortex-M RTOS scheduler (`MiROS`) from scratch in under 200 lines of C and inline assembly**:

- **Fabricating Initial Exception Stack Frames**: Pre-populating each thread's private stack buffer with a synthetic Cortex-M hardware exception frame (`{xPSR, PC, LR, R12, R3..R0}`) plus callee-saved `{R11..R4}` so `PendSV_Handler` launches brand-new threads simply by swapping `PSP` and executing `BX LR`!
- **Exposing the Hidden Cost of Sequential Blocking Threads**: Having demystified RTOS internals, Samek demonstrates *why* conventional sequential threads that block mid-function (`delay()`, `semaphore_take()`) force every thread to hoard large private stacks and litter shared state with deadlock-prone mutexes.

### Phase 3 (Lessons 28–48+): Event-Driven Active Objects & Hierarchical State Machines

The crown architectural lesson of the curriculum is simple: **responsive real-time code must never block waiting for future events**:

- **Active Objects (The Actor Model on Bare Silicon)**: Partitioning firmware into autonomous **Active Objects**, each encapsulating **strictly private state variables** (zero shared globals, zero mutexes!) behind an asynchronous **Event Queue**. ISRs and hardware timers merely post lightweight immutable `Event` structs (`{signal, payload}`) into queues; a tiny cooperative or preemptive Run-to-Completion (RTC) kernel dispatches events deterministically.
- **Hierarchical State Machines (HSMs) Defeating State Explosion**: Flat Finite State Machines suffer combinatorial **state/transition explosion** whenever multiple operational sub-modes share common fault or cancel behavior (duplicating identical emergency-shutdown transitions out of 15 leaf states). **HSMs introduce state nesting and behavioral inheritance**: leaf substates handle only their specialized events and delegate unhandled events upward to their enclosing superstate—while guaranteed `ENTRY` and `EXIT` actions keep hardware peripherals in a provably consistent state across arbitrary multi-level transitions!

---

## Code Deep Dive: Non-Blocking C Hierarchical State Machine (HSM) With Behavioral Inheritance

Compile and run `gcc -O2 hsm_demo.c -o hsm && ./hsm` on any machine to see how 60 lines of clean ANSI C capture Miro Samek's core `QP/C` HSM pattern—**encapsulated private context, automatic `ENTRY`/`EXIT` peripheral lifecycle hooks, and parent-superstate fault inheritance with zero blocking delays or global flags**:

```c
// File: hsm_demo.c  ---  Compile & Run: gcc -O2 hsm_demo.c -o hsm && ./hsm
#include <stdint.h>
#include <stdio.h>

typedef enum {
    SIG_ENTRY, SIG_EXIT,
    SIG_ARM_BTN, SIG_TICK_100MS, SIG_FAULT_OVERCURRENT
} Signal;

typedef struct { Signal sig; uint16_t param; } Event;
struct MotorAO;
typedef void (*StateHandler)(struct MotorAO *me, const Event *e);

typedef struct MotorAO {
    StateHandler state;     // Active leaf state handler
    uint16_t     pwm_duty;  // Strictly PRIVATE encapsulated state (zero shared globals!)
} MotorAO;

static void state_safe_idle(MotorAO *me, const Event *e);
static void state_active_super(MotorAO *me, const Event *e);
static void state_soft_ramp(MotorAO *me, const Event *e);
static void state_closed_loop(MotorAO *me, const Event *e);

static inline void tran(MotorAO *me, StateHandler target) {
    static const Event exit_evt  = { SIG_EXIT,  0 };
    static const Event entry_evt = { SIG_ENTRY, 0 };
    me->state(me, &exit_evt);
    me->state = target;
    me->state(me, &entry_evt);
}

// Safe idle leaf state
static void state_safe_idle(MotorAO *me, const Event *e) {
    switch (e->sig) {
        case SIG_ENTRY:
            me->pwm_duty = 0;
            printf("[IDLE] Gate drivers disabled, PWM = 0%%\n");
            break;
        case SIG_ARM_BTN:
            tran(me, state_soft_ramp);
            break;
        default: break;
    }
}

// ENCLOSING SUPERSTATE: handles emergency overcurrent ONCE for ALL active substates!
static void state_active_super(MotorAO *me, const Event *e) {
    if (e->sig == SIG_FAULT_OVERCURRENT) {
        printf("[SUPER-ACTIVE] Overcurrent %u mA! Emergency trip -> IDLE\n", e->param);
        tran(me, state_safe_idle);
    }
}

// SUBSTATE 1: Soft-start ramp inherits overcurrent trip from state_active_super
static void state_soft_ramp(MotorAO *me, const Event *e) {
    switch (e->sig) {
        case SIG_ENTRY: printf("[RAMP] Starting non-blocking 100ms soft ramp\n"); break;
        case SIG_TICK_100MS:
            me->pwm_duty += 25;
            printf("[RAMP] Duty stepped to %u%%\n", me->pwm_duty);
            if (me->pwm_duty >= 50) tran(me, state_closed_loop);
            break;
        default: state_active_super(me, e); break; // Behavioral inheritance!
    }
}

// SUBSTATE 2: Closed-loop run ALSO inherits fault trip without duplicating transitions!
static void state_closed_loop(MotorAO *me, const Event *e) {
    switch (e->sig) {
        case SIG_ENTRY: printf("[RUN ] Entered closed-loop FOC tracking\n"); break;
        case SIG_EXIT:  printf("[RUN ] Cleanly disabling FOC integrators\n"); break;
        default: state_active_super(me, e); break; // Delegate unhandled events upward!
    }
}

int main(void) {
    MotorAO motor = { .state = state_safe_idle, .pwm_duty = 0 };
    const Event init_e = { SIG_ENTRY, 0 };
    motor.state(&motor, &init_e);

    const Event stream[] = {
        { SIG_ARM_BTN, 0 }, { SIG_TICK_100MS, 0 },
        { SIG_TICK_100MS, 0 }, { SIG_FAULT_OVERCURRENT, 8500 }
    };
    for (unsigned i = 0; i < sizeof(stream)/sizeof(stream[0]); ++i) {
        motor.state(&motor, &stream[i]);
    }
    return 0;
}
```

---

## Production Firmware Pitfalls

!!! warning "Deadliest Embedded Myth: Thinking `volatile` Makes Shared Variables Thread/ISR-Safe!"
    In Lessons 19–20, Samek proves via disassembly why confusing `volatile` with **atomicity** causes catastrophic field failures. **`volatile` only prevents the compiler from caching a variable in a CPU register—it provides ZERO hardware mutual exclusion or multi-instruction atomicity!**

    On a 32-bit ARM Cortex-M MCU, reading a shared `volatile uint64_t microsecond_ticks;` (or a multi-field IMU struct `{int16_t roll, pitch;}`) compiles into **two separate 32-bit `LDR` instructions**. If `main()` loads the lower word `0xFFFFFFFF`, gets preempted mid-read by the timer ISR incrementing the counter to `0x00000001_00000000`, and then resumes to load the new upper word `0x00000001`, `main()` sees the torn value `0x00000001_FFFFFFFF`—**jumping 4,295 seconds into the future!** Always guard multi-word shared accesses inside brief interrupt-masked critical sections, or pass immutable event payloads via queues so tasks never share mutable globals at all.

---

## Public Resources & Free Reference Book

- **Official Modern Embedded Systems Programming Course Index & Lesson Code Repositories**: <https://github.com/QuantumLeaps/modern-embedded-programming-course>
- **Free Official PDF Textbook (*Practical UML Statecharts in C/C++, 2nd Edition: Event-Driven Programming for Embedded Systems* by Miro Samek)**: <https://www.state-machine.com/psicc2>
- **`QP/C` (`qpc`) Open-Source Real-Time Active Object & HSM Framework**: <https://github.com/QuantumLeaps/qpc>
