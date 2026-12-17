# Linux/WSL2、`IIC-OSIC-TOOLS` 容器与 Git + Makefile 硬件可复现工程管理

许多电子工程初学者的电脑桌面常常散落着名为 `cpu_final_v2_改_真正最终版.zip` 或 `ota_sim_backup_0512.rar` 的文件夹——一旦修改了某个电阻值或状态机跳转条件导致原本能跑通的波形崩溃，就只能靠记忆手工回退。在软件工程里，Linux 命令行、容器镜像、Git 版本控制与构建脚本早已是基本常识；而在现代芯片设计、FPGA 开发与板级硬件工程中，**建立一套纯文本、可版本追踪、一键自动化回归的工程底座，同样是从“做课设”迈向“做可靠硬件”的第一步**。

---

## 一、 操作系统底座：Ubuntu Linux / Windows WSL2 (WSLg)

虽然 `LTspice`、`KiCad` 以及部分单片机 IDE 在 Windows 与 macOS 原生界面下运行体验很好，但**几乎所有芯片级开源 EDA 工具链（`xschem`、`ngspice`、`Magic`、`netgen`、`Yosys`、`SymbiYosys`、`OpenROAD`、`Verilator`）以及机器人中间件（`ROS 2`）都是以 Linux 为第一原生平台开发的**。

对于主力机是 Windows 11 的同学，完全不需要折腾双系统分区或性能损耗严重的传统虚拟机，直接开启官方内置的 **WSL2（Windows Subsystem for Linux 2）** 即可获得完整的 Linux 内核与原生 Wayland/X11 图形界面转发（**WSLg**）：

```powershell
# 在管理员权限的 Windows PowerShell 中执行一条命令即可安装 Ubuntu 24.04
wsl --install -d Ubuntu-24.04
```

重启进入 Ubuntu 终端后，首先配置基础编译工具链与现代 Python 环境管理器 `uv`：

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y build-essential git make cmake curl wget \
    python3-dev python3-venv gtkwave x11-apps

# 安装极速 Python 包与虚拟环境管理器 uv
curl -LsSf https://astral.sh/uv/install.sh | sh
```

!!! warning "WSL2 文件系统跨界性能陷阱"
    在 WSL2 中跑 `Verilator` 多线程编译、`OpenROAD` 物理布线或大量小文件 Git 操作时，**务必将你的工程代码存放在 Linux 原生文件系统内（如 `~/projects/riscv-core`）**，绝不要放在挂载的 Windows 盘符路径（如 `/mnt/c/Users/...` 或 `/mnt/e/...`）下！跨 9P 文件协议读写上万个编译中间文件会导致构建速度慢 `5~10` 倍。在 Windows 端只需用 VS Code 安装 `WSL` 扩展，即可无缝直接打开并编辑 `~/projects/` 下的文件。

---

## 二、 零编译依赖地狱：`IIC-OSIC-TOOLS` 开源芯片全栈容器

如果你自己从源码编译过 `Magic`、`OpenROAD`、`Xyce` 再加上几套数十 GB 的开源晶圆厂工艺设计套件（PDK），很容易在 C++ Boost 版本冲突或环境变量 `$PDK_ROOT` 路径配置上浪费整整两天。

奥地利林茨大学集成电路研究所（IIC @ JKU Linz，Harald Pretl 教授团队）长期维护的开源容器镜像 **[IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS)**，将当前主流的三大可流片开源工艺库与全套模拟/数字/射频开源 EDA 软件打包成了一个开箱即用的标准化环境：

- **预装三大开源 PDK**：`SkyWater SKY130`（130 nm CMOS）、`GlobalFoundries GF180MCU`（180 nm 3.3V/5V MCU 与电源工艺）、`IHP SG13G2`（130 nm SiGe BiCMOS，含截止频率 $f_{\max} > 300\,\text{GHz}$ 的异质结双极晶体管，支持射频毫米波芯片设计）。
- **预装全栈开源工具**：`xschem`、`ngspice`、`Xyce`、`Magic`、`KLayout`、`netgen`、`Yosys`、`SymbiYosys`、`OpenROAD` / `LibreLane`、`Verilator`、`Cocotb`、`Surfer`、`openEMS`、`scikit-rf` 等一应俱全。

### 容器挂载本地目录与图形转发启动方式

安装好 Docker Desktop（开启 WSL2 后端集成）或原生 `docker.io` 后，将本地工作目录 `~/eda-workspace` 挂载进容器并支持本地直接弹出 X11 图形窗口（或通过浏览器访问容器内置的 `http://localhost:80` Web VNC 桌面）：

```bash
# 拉取最新稳定版开源芯片工具栈镜像
docker pull hpretl/iic-osic-tools:latest

# 方式 A：通过浏览器无痛访问完整 XFCE 图形桌面（跨 Windows / macOS / Linux 通用）
mkdir -p ~/eda-workspace
docker run -d --name osic-desk \
    -p 8080:80 \
    -e VNC_PW=eediy2026 \
    -e PDK=sky130A \
    -v ~/eda-workspace:/foss/designs \
    hpretl/iic-osic-tools:latest
# 随后在宿主机浏览器打开 http://localhost:8080 即可使用全套配置好的 xschem / KLayout / OpenROAD！
```

当你要切换默认工艺库（例如从 `sky130A` 切换到 `ihp-sg13g2`）时，只需在容器终端内执行预置辅助命令 `iic-pdk ihp-sg13g2`，所有的 `$PDK_ROOT`、`xschemrc` 和 `klayoutrc` 搜索路径都会自动完成映射。

---

## 三、 硬件工程的 Git 版本控制规范与专用 `.gitignore`

硬件项目比纯软件项目更容易把 Git 仓库搞崩——原因在于 EDA 工具在每次运行仿真或综合时，都会在原地倾泻数以百计的临时日志、几百 MB 的 `.raw` / `.vcd` 波形文件、或是包含绝对时间戳的二进制缓存。

**核心原则：只把“人类编写的纯文本设计源文件、约束文件与构建脚本”放进 Git，绝不提交任何可以由脚本重新生成的中间产物与大型二进制波形！**

- **应该纳入 Git 追踪的资产**：
    - 数字与验证：`rtl/*.sv`、`tb/*.py`（Cocotb）、`formal/*.sby`、时序与引脚约束（`*.sdc`, `*.xdc`, `*.pcf`, `*.lpf`）、Vivado 重建脚本 `*.tcl`。
    - 模拟与芯片后端：`xschem` 纯文本原理图 `*.sch`、`*.sym`、手写仿真激励 `*.spice`、版图源文件 `*.mag` / 紧凑模块 `*.gds`（大顶层 GDS 建议用 Git LFS 或 CI 产物归档）、`LibreLane` 的 `config.json`。
    - 板级 PCB：`KiCad 8/9` 的 `*.kicad_pro`、`*.kicad_sch`、`*.kicad_pcb`、自定义封装库 `*.kicad_mod` 与符号库 `*.kicad_sym`（全部为人类可读的 S-Expression 文本格式，非常适合 `git diff` 审查修改！）。

### 硬件全栈工程通用 `.gitignore` 模板

在每个硬件仓库初始化时直接放入以下 `.gitignore` 文件，彻底杜绝垃圾文件污染提交历史：

```gitignore
# ===== SPICE & 模拟 IC 仿真产物 =====
*.raw
*.log
*.out
*.ac0
*.tr0
*.sw0
*.ext
*.sim
comp.out

# ===== 数字 RTL 仿真与形式化验证 (Verilator / Icarus / Cocotb / SymbiYosys) =====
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

# ===== OpenROAD / LibreLane 数字后端中间运行目录 =====
runs/
*.def.gz
*.spef

# ===== Xilinx Vivado / Intel Quartus 庞大工程垃圾 =====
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

# ===== KiCad 自动备份、锁文件与导出制造缓存 =====
*-backups/
*.lck
~*
fp-info-cache
gerbers/
fab_output/
```

---

## 四、 用 `Makefile` 实现一键可复现硬件工作流

不要把冗长的命令行参数记在脑子里或贴在微信聊天记录里。一个干净的 `Makefile` 既是自动化执行引擎，也是别人（以及三个月后的你自己）打开仓库时最清晰的“可执行说明书”。

下面是一个同时包含 **RTL 静态语法门禁、Cocotb 回归测试、波形查看与一键清理** 的标准硬件工程 `Makefile` 范例（注意 Makefile 缩进必须使用真实的 `Tab` 字符）：

```makefile
# 硬件模块一键验证与构建 Makefile 模板
TOP_MODULE := axis_fir_filter
RTL_SRCS   := $(wildcard rtl/*.sv)
WAVE_FILE  := dump.fst

.PHONY: all lint sim wave formal clean

all: lint sim

# 1. 零容忍静态语法与位宽/锁存器检查（耗时 < 0.2 秒）
lint:
	verilator --lint-only -Wall -Wextra --top-module $(TOP_MODULE) $(RTL_SRCS)

# 2. 调用 Cocotb + Verilator 执行 Python 随机激励与黄金模型比对并导出压缩 FST 波形
sim:
	SIM=verilator EXTRA_ARGS="--trace-fst --trace-structs" \
	TOPLEVEL=$(TOP_MODULE) VERILOG_SOURCES="$(RTL_SRCS)" \
	MODULE=tests.test_$(TOP_MODULE) pytest -v

# 3. 用 Surfer 现代波形查看器秒开刚刚生成的波形
wave:
	surfer $(WAVE_FILE) &

# 4. 运行 SymbiYosys 形式化数学证明
formal:
	sby -f formal/$(TOP_MODULE).sby

# 5. 一键恢复完全干净的代码树
clean:
	rm -rf obj_dir sim_build results.xml $(WAVE_FILE) __pycache__ .pytest_cache
```

!!! tip "进阶一步：在 GitHub Actions 中免费跑硬件 CI 门禁"
    由于 `verilator`、`iverilog`、`yosys`、`ngspice` 与 `kicad-cli` 全部支持无头（Headless CLI）命令行批处理运行，你可以在仓库下新建 `.github/workflows/hw-ci.yml`，在每次 `git push` 时让云端 Ubuntu Runner 自动执行 `make lint && make sim` 或 `kicad-cli pcb drc --exit-code-violations board.kicad_pcb`。只要亮起绿色的 `CI Passing` 徽章，就证明你的硬件设计随时处于可编译、零语法隐患、零 DRC 违例的健康状态。

---

## 五、 常见环境踩坑排障与自学验收清单

在实际搭建跨平台开源芯片与嵌入式开发环境时，以下几个高频细节问题往往会卡住初学者半天时间，提前留心可以一步到位：

1. **Windows 与 Linux 换行符冲突（`CRLF` vs `LF`）导致脚本神秘报错**：
   如果你在 Windows 宿主机用编辑器保存了 `.sh` 启动脚本、`.spice` 网表或 `SymbiYosys` 的 `.sby` 配置文件，随后切进 WSL2 或 Docker 容器运行，经常会看到莫名其妙的 `/bin/bash^M: bad interpreter` 或 `ngspice` 找不到 `.end` 报错。原因是 Windows 默认行尾多了回车符 `\r`。**根治方法**：在全局配置 `git config --global core.autocrlf input`，并在仓库根目录放置一个四行的 `.gitattributes` 文件强制指定 `* text=auto eol=lf`，确保所有脚本、网表、Tcl 与 RTL 源码在任何操作系统下检出时永远保持纯净的 Unix `LF` 换行符。
2. **Docker 容器内生成的文件在宿主机变成 `root` 权限无法编辑**：
   默认以容器内部 `root` 身份挂载宿主机目录写入构建产物时，回到 Ubuntu 宿主机用普通用户删除 `runs/` 目录会报 `Permission denied`。在启动 `IIC-OSIC-TOOLS` 容器时加上 `-e DESKTOP_USER_UID=$(id -u) -e DESKTOP_USER_GID=$(id -g)`（或 `--user $(id -u):$(id -g)`），即可让容器内外的文件所有者 UID 完全一致。
3. **环境变量污染与多工具链共存**：
   不要把五六套不同版本的交叉编译器（如裸机 `riscv64-unknown-elf-gcc`、嵌入式 Linux `arm-none-linux-gnueabihf-gcc`）、`oss-cad-suite` 和商业 Vivado 全部死写进 `~/.bashrc` 的全局 `PATH` 里——它们自带的同名 `python3`、`tclsh` 或动态链接库 `LD_LIBRARY_PATH` 极易互相覆盖导致工具闪退。最佳实践是在每个项目目录下放一个十行的 `env.sh`（按需执行 `source env.sh`）或使用 `direnv` 在进入目录时自动切换局部工具路径。

### 本节动手验收里程碑

完成本篇配置后，建议花二十分钟做一次端到端的冒烟自检：在 WSL2 原生目录 `~/eda-workspace` 下新建一个 Git 仓库，放入上面的通用 `.gitignore` 与 `Makefile`，启动 `IIC-OSIC-TOOLS` 容器打开一次 `xschem` 和 `KLayout` 窗口，确认图形渲染流畅、关闭容器后宿主机文件正常保留，且执行 `git status` 时没有任何仿真临时日志混入待提交列表。

与此同时，建议为你的个人学习建立统一的仓库目录结构规范（例如每个实验模块固定包含 `rtl/` 或 `schem/`、`tests/`、`constraints/`、`docs/` 与顶层 `Makefile` + `README.md`），每次完成一门核心公开课的阶段实验就打一个语义化版本标签（如 `git tag v0.1-5stage-riscv-pass`）。打通这套干净利落的工程底座后，后面无论是跑百次 SPICE 蒙特卡洛回归、验证复杂状态机的形式化断言，还是编译千万门级处理器仿真，你都能始终保持井然有序、随时可回溯的工业级研发节奏，把宝贵的精力真正聚焦在电路架构与算法创新本身。

---

## 核心参考资料与官方文档

- **IIC-OSIC-TOOLS 开源芯片容器仓库**：[github.com/iic-jku/IIC-OSIC-TOOLS](https://github.com/iic-jku/IIC-OSIC-TOOLS)
- **MIT Missing Semester（Shell / Git / Make 基础必修）**：[missing.csail.mit.edu](https://missing.csail.mit.edu/)
- **Microsoft WSL2 与 WSLg 官方配置文档**：[learn.microsoft.com/windows/wsl](https://learn.microsoft.com/en-us/windows/wsl/)
- **GNU Make 官方手册**：[gnu.org/software/make/manual](https://www.gnu.org/software/make/manual/)
- **uv 高性能 Python 环境管理工具**：[docs.astral.sh/uv](https://docs.astral.sh/uv/)
