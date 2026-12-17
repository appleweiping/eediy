# Verilog Verification & OpenROAD ASIC Flow

Many university digital-logic labs still force students to install a 40 GB vendor FPGA IDE just to simulate a 25-line counter—waiting 90 seconds per GUI click to view a waveform. Sluggish feedback loops kill the joy of debugging a pipelined processor.

Modern hardware verification teams and open-source silicon builders use a **command-line compiled RTL simulator + Python coroutine testbenches + automated open-source RTL-to-GDSII physical implementation**.

---

## 1. Sub-Second Frontend RTL Verification: `Verilator` + `CocoTB` + `Surfer`/`GTKWave`

### Why `Verilator` + `CocoTB`?

- **[Verilator](https://www.veripool.org/verilator/)**: Compiles synthesizable Verilog/SystemVerilog directly into **optimized, multithreaded C++ cycle-accurate models**, simulating millions of RISC-V clock cycles in seconds. Running `verilator --lint-only -Wall` catches accidental latches, implicit width truncations, and combinational loops immediately.
- **[CocoTB](https://www.cocotb.org/)**: Lets you write **Python `async/await` testbenches** instead of verbose Verilog stimulus blocks—feeding randomized transactions into your RTL while checking cycle-by-cycle outputs directly against a 15-line NumPy/Python golden reference model under `pytest`.
- **[Surfer](https://surfer-project.org/) & [GTKWave](https://gtkwave.sourceforge.net/)**: Fast `.fst` / `.vcd` waveform viewers (`Surfer` is a snappy Rust-based viewer that runs natively and in the browser).

```bash
# Ubuntu / WSL2 one-line digital verification install
sudo apt update && sudo apt install -y verilator iverilog gtkwave
pip install cocotb pytest
```

### Three Non-Negotiable Synthesizable RTL Rules

1. **Separate Combinational and Sequential Blocks**: Always write combinational logic in `always_comb` using blocking assignments (`=`) with complete default assignments so zero unintended latches are inferred; write edge-triggered registers in `always_ff @(posedge clk)` using non-blocking assignments (`<=`). Never mix `=` and `<=` in the same block.
2. **Never Cross Clock Domains Bare**: Synchronize single-bit control flags across asynchronous clocks with a 2-FF synchronizer, and pass multi-bit buses strictly through Gray-coded asynchronous FIFOs or full handshake synchronizers.
3. **Inspect Your Synthesized Netlist Early**: Run `yosys -p "read_verilog top.sv; proc; opt; show"` to see the actual muxes, adders, and flip-flops your code implies before moving to FPGA or ASIC PnR.

---

## 2. From RTL to Real Silicon: `Yosys` + `OpenROAD` (`LibreLane`) + `TinyTapeout`

Turning RTL into fabricated silicon used to require multi-hundred-thousand-dollar university MPW seats. Today, **[The OpenROAD Project](https://theopenroadproject.org/)** and **`LibreLane` (OpenLane 2)** run a complete industrial ASIC physical-design flow on a laptop:

1. **Logic Synthesis (`Yosys` + `ABC`)**: Maps behavioral SystemVerilog onto standard cells (`sky130_fd_sc_hd` on SkyWater 130 nm or `sg13g2_stdcell` on IHP 130 nm).
2. **Floorplanning & Power Delivery Network (`OpenROAD`)**: Defines die/core utilization, pin placement, tap/decap cells, and multi-layer VDD/VSS power straps.
3. **Global/Detailed Placement & Clock-Tree Synthesis (`RePlAce` / `TritonCTS`)**: Places thousands of standard cells and inserts clock buffers to balance skew across all sequential sinks.
4. **Global & Detailed Routing (`FastRoute` / `TritonRoute`)**: Connects all signal nets across metal layers with zero DRC shorts.
5. **Static Timing, Parasitic Extraction & Physical Signoff (`OpenSTA` + `Magic` / `KLayout`)**: Extracts parasitic RC networks, verifies positive setup and hold slack (`WNS >= 0`) across process-voltage-temperature corners, runs DRC and LVS signoff, and streams out a manufacturing-ready **`GDSII` layout**.

!!! success "Fabricate Real Silicon: TinyTapeout"
    After completing [ETHZ DDCA](../courses/digital-arch/ethz-ddca.md) and [TinyTapeout & OpenLane](../courses/vlsi-fpga/tinytapeout-openlane.md), you can submit a $160 \times 100\,\mu\text{m}$ digital or mixed-signal tile on **[tinytapeout.com](https://tinytapeout.com/)**—GitHub Actions builds your GDSII in the cloud, renders an interactive 3D silicon viewer, and ships you a mounted carrier board carrying your fabricated die.

---

## Primary References

- **Verilator Docs**: [veripool.org/verilator](https://www.veripool.org/verilator/)
- **CocoTB Python Verification**: [docs.cocotb.org](https://docs.cocotb.org/)
- **Surfer Waveform Viewer**: [surfer-project.org](https://surfer-project.org/)
- **Yosys Open Synthesis Suite**: [yosyshq.net/yosys](https://yosyshq.net/yosys/)
- **The OpenROAD Project**: [theopenroadproject.org](https://theopenroadproject.org/)
- **TinyTapeout**: [tinytapeout.com](https://tinytapeout.com/)
