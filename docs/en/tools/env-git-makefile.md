# WSL2, Containers (`IIC-OSIC-TOOLS`) & Reproducible Git/Makefile Hardware Workflows

Walk past a typical undergraduate hardware lab and you will see desktops littered with archives named `riscv_cpu_final_v3_working_REAL.zip` or `ota_sim_backup_Tuesday.rar`. Whenever a minor resistor tweak or FSM state change breaks a working waveform, the student is forced to undo edits from memory. In software engineering, Linux shells, container images, Git version control, and automated build scripts are day-one fundamentals. In modern IC design, FPGA prototyping, and PCB engineering, **building a plain-text, version-controlled, single-command reproducible workspace is equally the dividing line between fragile lab demos and dependable hardware engineering**.

---

## 1. Operating System Base: Ubuntu Linux & Windows WSL2 (WSLg)

While `LTspice`, `KiCad`, and vendor MCU IDEs run smoothly natively on Windows and macOS, **nearly the entire open-source silicon and robotics ecosystem (`xschem`, `ngspice`, `Magic`, `netgen`, `Yosys`, `SymbiYosys`, `OpenROAD`, `Verilator`, `openEMS`, and `ROS 2`) targets Linux as its primary platform**.

If your primary machine runs Windows 11, you do not need a dual-boot partition or a sluggish virtual machine. Enable **WSL2 (Windows Subsystem for Linux 2)**, which ships with native Wayland/X11 GUI window forwarding (**WSLg**) out of the box:

```powershell
# Run in an elevated Windows PowerShell terminal to install Ubuntu 24.04 LTS
wsl --install -d Ubuntu-24.04
```

Once inside your Ubuntu shell, bootstrap core build utilities and `uv` (a fast, deterministic Python environment manager):

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y build-essential git make cmake curl wget \
    python3-dev python3-venv gtkwave x11-apps

# Install uv for zero-friction Python virtual environments
curl -LsSf https://astral.sh/uv/install.sh | sh
```

!!! warning "Critical WSL2 Filesystem Performance Trap"
    Whenever you compile C++ models with `Verilator`, run `OpenROAD` place-and-route, or execute Git status checks across thousands of files in WSL2, **always store your repositories inside the native Linux ext4 filesystem (e.g., `~/projects/riscv-core`)**—never under mounted Windows paths such as `/mnt/c/Users/...` or `/mnt/e/...`! Cross-OS file I/O over the 9P protocol degrades EDA compilation and simulation throughput by `5x` to `10x`. Install the official `WSL` extension in VS Code on Windows to edit `~/projects/` files directly with zero friction.

---

## 2. Escaping Dependency Hell with `IIC-OSIC-TOOLS`

Compiling `Magic`, `OpenROAD`, `Xyce`, and `ngspice` from source alongside tens of gigabytes of open-source foundry Process Design Kits (PDKs) often burns an entire weekend on Boost library mismatches or broken `$PDK_ROOT` environment variables.

Maintained by Prof. Harald Pretl's Institute for Integrated Circuits at Johannes Kepler University Linz, **[IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS)** packages the three leading manufacturable open-source PDKs together with a complete analog, digital, and RF EDA software suite into a single tested container image:

- **Pre-installed Open Foundry PDKs**: `SkyWater SKY130` (130 nm CMOS), `GlobalFoundries GF180MCU` (180 nm 3.3 V / 5 V MCU & power node), and `IHP SG13G2` (130 nm SiGe BiCMOS featuring heterojunction bipolar transistors with $f_{\max} > 300\,\text{GHz}$ for RF/mmWave ICs).
- **Pre-configured Open EDA Tools**: `xschem`, `ngspice`, `Xyce`, `Magic`, `KLayout`, `netgen`, `Yosys`, `SymbiYosys`, `OpenROAD` / `LibreLane`, `Verilator`, `Cocotb`, `Surfer`, `openEMS`, and `scikit-rf`.

### Launching the Container with Persistent Workspace Mounts

Install Docker Desktop (with WSL2 backend enabled) or native Linux Docker, mount a persistent local workspace directory `~/eda-workspace`, and connect either via native X11 forwarding or the built-in browser-accessible XFCE desktop:

```bash
# Pull the latest validated open-silicon container image
docker pull hpretl/iic-osic-tools:latest

# Launch a persistent browser-accessible desktop on http://localhost:8080 (works identically on Windows, macOS, and Linux)
mkdir -p ~/eda-workspace
docker run -d --name osic-desk \
    -p 8080:80 \
    -e VNC_PW=eediy2026 \
    -e PDK=sky130A \
    -v ~/eda-workspace:/foss/designs \
    hpretl/iic-osic-tools:latest
# Open http://localhost:8080 in your host browser to launch xschem, KLayout, and OpenROAD immediately
```

Switching active foundry PDKs inside the container takes a single helper command—running `iic-pdk ihp-sg13g2` rebinds `$PDK_ROOT`, `xschemrc`, and `KLayout` technology files automatically.

---

## 3. Git Discipline for Hardware Repositories & Production `.gitignore`

Hardware repositories rot much faster than software repos when undisciplined, because EDA tools dump hundreds of megabytes of binary `.raw` / `.vcd` waveform dumps, temporary extraction databases, and timestamped log files right beside your design sources on every run.

**Golden Rule of Hardware Version Control: Commit only human-authored plain-text design sources, physical/timing constraints, and automation scripts—never commit generated binaries, waveform dumps, or scratch build directories.**

- **Files That Belong in Git**:
    - *Digital & Verification*: `rtl/*.sv`, `Cocotb` Python testbenches `tests/*.py`, formal configs `formal/*.sby`, timing and pin constraints (`*.sdc`, `*.xdc`, `*.pcf`, `*.lpf`), and Non-Project Vivado `*.tcl` scripts.
    - *Analog & ASIC Backend*: `xschem` text schematics/symbols (`*.sch`, `*.sym`), simulation decks (`*.spice`), `Magic` layouts (`*.mag`), leaf cell layouts (use Git LFS or CI artifacts for multi-hundred-MB top-level `GDSII`), and `LibreLane` `config.json`.
    - *Board-Level PCB*: `KiCad 8/9` `*.kicad_pro`, `*.kicad_sch`, `*.kicad_pcb`, custom footprints `*.kicad_mod`, and symbol libraries `*.kicad_sym` (all clean S-expression text formats that produce readable `git diff` patches).

### Battle-Tested Hardware `.gitignore` Template

Drop this `.gitignore` into the root of every hardware repository on day one:

```gitignore
# ===== SPICE & Analog IC Simulation Artifacts =====
*.raw
*.log
*.out
*.ac0
*.tr0
*.sw0
*.ext
*.sim
comp.out

# ===== Digital RTL Simulation & Formal (Verilator / Icarus / Cocotb / SymbiYosys) =====
obj_dir/
sim_build/
results.xml
*.vcd
*.fst
*.ghw
*.vvp
__pycache__/
.pytest_cache/
*/engine_*/
*/logfile.txt

# ===== OpenROAD / LibreLane ASIC Run Directories =====
runs/
*.def.gz
*.spef

# ===== Xilinx Vivado / Intel Quartus Project Bloat =====
*.jou
*.str
*.Xil/
.cache/
*.hw/
*.ip_user_files/
*.runs/
*.sim/
*.gen/
*.bit
*.bin
db/
incremental_db/
output_files/

# ===== KiCad Backups, Locks & Generated Fab Exports =====
*-backups/
*.lck
~*
fp-info-cache
gerbers/
fab_output/
```

---

## 4. Single-Command Reproducibility with `GNU Make`

Never rely on memorizing 14-flag CLI invocations or copying commands from old notes. A concise `Makefile` acts simultaneously as your build engine and as executable documentation for anyone cloning your project (including yourself six months later).

Below is a clean, extensible `Makefile` template integrating **zero-warning static RTL linting, `Cocotb` Python regression testing, fast `.fst` waveform viewing, and formal verification** (remember that `Makefile` recipe lines require literal `Tab` indentation):

```makefile
# Reproducible Hardware Verification & Build Makefile Template
TOP_MODULE := axis_fir_filter
RTL_SRCS   := $(wildcard rtl/*.sv)
WAVE_FILE  := dump.fst

.PHONY: all lint sim wave formal clean

all: lint sim

# 1. Sub-second zero-warning static syntax, width, and latch check
lint:
	verilator --lint-only -Wall -Wextra --top-module $(TOP_MODULE) $(RTL_SRCS)

# 2. Run Cocotb + Verilator randomized Python testbench and emit compressed FST waveforms
sim:
	SIM=verilator EXTRA_ARGS="--trace-fst --trace-structs" \
	TOPLEVEL=$(TOP_MODULE) VERILOG_SOURCES="$(RTL_SRCS)" \
	MODULE=tests.test_$(TOP_MODULE) pytest -v

# 3. Inspect waveforms immediately in Surfer
wave:
	surfer $(WAVE_FILE) &

# 4. Run unbounded formal proof via SymbiYosys
formal:
	sby -f formal/$(TOP_MODULE).sby

# 5. Restore a pristine working tree
clean:
	rm -rf obj_dir sim_build results.xml $(WAVE_FILE) __pycache__ .pytest_cache
```

!!! tip "Continuous Integration (CI) Gates for Hardware on GitHub Actions"
    Because `verilator`, `yosys`, `sby`, `ngspice -b`, and `kicad-cli` all run headlessly from the command line, adding a 25-line `.github/workflows/hw-ci.yml` file lets GitHub Actions run `make lint && make sim` or `kicad-cli pcb drc --exit-code-violations board.kicad_pcb` automatically on every push. Keeping a green CI badge guarantees your RTL compiles cleanly and your PCB passes DRC before you ever order silicon or boards.

---

## Official Documentation & Primary References

- **IIC-OSIC-TOOLS Open-Source Silicon Container**: [github.com/iic-jku/IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS)
- **MIT Missing Semester of Your CS Education**: [missing.csail.mit.edu](https://missing.csail.mit.edu/)
- **Microsoft WSL2 & WSLg Setup Guide**: [learn.microsoft.com/en-us/windows/wsl](https://learn.microsoft.com/en-us/windows/wsl/)
- **GNU Make Manual**: [gnu.org/software/make/manual](https://www.gnu.org/software/make/manual/)
- **uv Fast Python Package & Project Manager**: [docs.astral.sh/uv](https://docs.astral.sh/uv/)
