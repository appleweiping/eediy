# UCB CS 250 / UCSC CSE 228A: Agile Hardware Design with Chisel & Chipyard

> - **Institutions & Instructors**: University of California, Berkeley & UC Santa Cruz / Jonathan Bachrach, Krste Asanović, Borivoje Nikolić & Scott Beamer
> - **Prerequisites**: Solid command of synchronous RTL timing, 5-stage RISC-V pipelines, and caches, plus comfort with any object-oriented or functional programming language (no prior Scala mastery required)
> - **Lab & Simulation Stack**: Scala & `Chisel` (Constructing Hardware in a Scala Embedded Language), `FIRRTL` / MLIR `CIRCT` (`firtool`), `ChiselSim` / `Verilator`, UC Berkeley `Chipyard` SoC framework
> - **Difficulty**: 🌟🌟🌟🌟🌟
> - **Estimated Workload**: 100–140 hours (interactive Chisel Bootcamp + Scott Beamer's open UCSC CSE 228A lectures & generator labs + custom `RoCC` accelerator integration inside `Chipyard`)

## Why Hardware Generators Replaced Copy-Paste Verilog in Modern RISC-V Silicon

Anyone who has maintained a medium-to-large SystemVerilog SoC knows how quickly legacy parameterization breaks down: the moment an architect asks to scale an on-chip crossbar from 4×4 to 6×8 masters/slaves with optional QoS arbitration, or reconfigure an $8 \times 8$ INT8 systolic matrix engine into a $16 \times 16$ BF16 accumulator array, Verilog's weak preprocessor macros (`` `ifdef ``) and verbose `generate` blocks degenerate into thousands of lines of brittle copy-pasted port wiring.

UC Berkeley's Architecture Research group (BAR) solved this scaling bottleneck by creating **Chisel** and **Chipyard**. Today, many of the world's most influential open-source silicon projects—including Berkeley's in-order **Rocket** core, superscalar out-of-order **SonicBOOM**, systolic DNN accelerator **Gemmini**, and the high-performance out-of-order **XiangShan** processor—are built entirely as parameterized **Chisel hardware generators**.

This guide unites UC Berkeley's VLSI Systems Design lineage (**CS 250 / EECS 151-251A**), the interactive **Chisel Bootcamp**, and **Professor Scott Beamer's completely open UCSC graduate course CSE 228A (*Agile Hardware Design*)** into one cohesive self-learning roadmap.

## Core Technical Pillars

### 1. Chisel Is Not Black-Box HLS—It Is Zero-Overhead Hardware Metaprogramming

A common misconception is confusing Chisel with C-to-gates High-Level Synthesis (HLS), where an opaque scheduler guesses how to turn C loops into state machines. **Chisel is strictly cycle-accurate, structural/RTL hardware design**: every `RegInit`, `RegEnable`, `Wire`, and `Mux` you instantiate corresponds directly to physical flip-flops and multiplexers. The paradigm shift is that **your Chisel source file is a Scala program executing on the JVM at *elaboration time***—using higher-order functions, generic type polymorphism, and graph negotiation algorithms to programmatically construct and type-check a rock-solid SystemVerilog netlist.

### 2. `DecoupledIO` Handshakes, Functional Datapaths & the `FIRRTL / CIRCT` Compiler

- **First-Class Ready/Valid Streams (`DecoupledIO`)**: Writing `val in = Flipped(Decoupled(new PacketBundle(w)))` wraps `ready`, `valid`, and arbitrarily nested typed `bits` payloads into one composable port. Combined with standard-library `Queue(in, entries = 4, pipe = true)` and `RRArbiter`, three lines of Chisel replace 150 lines of error-prone Verilog handshake boilerplate;
- **Functional Reduction Trees**: Using Scala collection combinators (`products.reduceBalancedTree(_ +& _)`), you elaborate a balanced $\lceil \log_2 N \rceil$-depth adder tree automatically for any tap count $N$ without manual index arithmetic;
- **MLIR-Based `CIRCT` (`firtool`) Lowering**: Chisel elaborates into **FIRRTL** (Flexible Intermediate Representation for RTL), which the LLVM/MLIR-powered `firtool` compiler lowers into clean, human-readable SystemVerilog—statically catching width mismatches, combinational loops, and uninitialized wires while automatically extracting `SyncReadMem` arrays into physical foundry SRAM macro wrappers for ASIC backend flows.

Below is an idiomatic **Chisel parameterized streaming FIR filter generator** that elaborates an arbitrary-length backpressured shift-register and MAC tree straight to synthesizable SystemVerilog:

```scala
// Chisel hardware generator: elaborates an N-tap backpressured streaming FIR filter
import chisel3._
import chisel3.util._

class StreamingFIRGenerator(bitWidth: Int, coeffs: Seq[Int]) extends Module {
  require(coeffs.nonEmpty, "FIR generator requires at least one coefficient")
  val io = IO(new Bundle {
    val in  = Flipped(Decoupled(SInt(bitWidth.W)))
    val out = Decoupled(SInt((bitWidth + 16).W))
  })

  // Advance pipeline whenever output register is empty OR downstream consumes current beat
  val outValid   = RegInit(false.B)
  val canAdvance = !outValid || io.out.ready
  io.in.ready   := canAdvance

  // Scala elaboration-time metaprogramming: scanLeft builds a clock-enabled tap delay line
  val taps: Seq[SInt] = coeffs.indices.drop(1).scanLeft(io.in.bits) { (prevSample, _) =>
    RegEnable(prevSample, 0.S(bitWidth.W), io.in.fire)
  }

  // Elaborate parallel multipliers and fold with width-expanding addition (+&)
  val products = taps.zip(coeffs).map { case (sample, c) => sample * c.S }
  val macSum   = products.reduce(_ +& _)

  val outReg = Reg(SInt((bitWidth + 16).W))
  when(io.in.fire) {
    outReg   := macSum
    outValid := true.B
  }.elsewhen(io.out.fire) {
    outValid := false.B
  }

  io.out.valid := outValid
  io.out.bits  := outReg
}
```

### 3. Full-Stack SoC Integration in `Chipyard` (`Diplomacy` & Custom `RoCC` Accelerators)

Once comfortable writing standalone Chisel generators, you graduate into UC Berkeley's **`Chipyard`** framework:

- **`Diplomacy` Parameter Negotiation**: When masters (cores, DMA engines) and slaves (L2 cache banks, AXI4 peripherals) connect across a **TileLink** interconnect graph, `Diplomacy` runs a two-phase graph negotiation at elaboration time—automatically sizing source/sink transaction ID widths, verifying cache-coherence capabilities, and generating deadlock-free address routing tables;
- **Custom `LazyRoCC` Coprocessor Integration**: Beyond standard MMIO bus peripherals, Chipyard lets you attach custom Chisel accelerators directly to the **Rocket** or **SonicBOOM** pipeline via the **Rocket Custom Coprocessor (`RoCC`)** interface—receiving custom RISC-V instructions decoded by the CPU, sharing hardware virtual-memory page-table walks (PTW), and streaming data directly into the coherent L1 data cache!

## Two Classic Traps Every New Chisel Engineer Hits

!!! danger "Never Confuse Scala Elaboration-Time `if` with Hardware Multiplexer `when`!"
    Every Verilog designer learning Chisel trips over two distinct execution phases:

    - **`if (cfgFlag) { ... } else { ... }` (Scala keyword)**: Executes **once on your workstation CPU during circuit elaboration**. `cfgFlag` is a plain Scala `Boolean` parameter deciding *whether a piece of hardware exists in the generated netlist at all*.
    - **`when (hwCond) { ... } .elsewhen (...) .otherwise { ... }` (Chisel construct)**: `hwCond` is a dynamic hardware wire (`chisel3.Bool`). It synthesizes into **physical silicon multiplexers and flip-flop write-enables evaluated on every clock cycle**. Passing a hardware `Bool` into a Scala `if (...)` triggers an immediate compile error; conversely, wrapping static configuration options in `when (...)` wastes silicon area instantiating dead hardware branches.

!!! tip "Workstation Sizing & Lightweight Ramp-Up Strategy Before Cloning `Chipyard`"
    A full `Chipyard` workspace (cross-compilers, Conda environment, Rocket/BOOM/Gemmini submodules, and `FireSim`) consumes **35–50 GB of disk space**, and compiling a multi-core SoC into C++ via `Verilator` requires **16–32 GB of RAM**.

    **Smart Pacing**: Do **not** clone `Chipyard` on day one! Spend your first two weeks inside a lightweight standalone `chisel-template` project (requiring only `sbt`/`mill` + `Verilator`, compiling and dumping `.fst` waveforms in 4 seconds) while working through **Chisel Bootcamp** and **Scott Beamer's UCSC CSE 228A** lectures. Move into `Chipyard` only when you are ready to wire your verified generator onto TileLink or `RoCC`.

## Public Resources & Open-Silicon Ecosystem Links

- **UCSC CSE 228A (*Agile Hardware Design* by Prof. Scott Beamer — full open lecture slides, Chisel code notebooks & reading schedule)**: <https://classes.soe.ucsc.edu/cse228a/> · Open lecture source repository (<https://github.com/sbeamer/agile-hw-lectures>)
- **Official Chisel Language Portal, API Docs & Starter Template**: <https://www.chisel-lang.org/> · <https://github.com/chipsalliance/chisel>
- **Chisel Bootcamp (interactive browser/Jupyter notebooks from zero to generators)**: <https://github.com/freechipsproject/chisel-bootcamp>
- **UC Berkeley `Chipyard` SoC Framework Documentation & Repository**: <https://chipyard.readthedocs.io/> · <https://github.com/ucb-bar/chipyard>
- **Free Companion Open Textbook**: Martin Schoeberl, *Digital Design with Chisel* (<https://github.com/schoeberl/chisel-book>)
