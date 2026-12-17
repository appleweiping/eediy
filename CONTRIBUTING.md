# Contributing to EEDIY (参与共建指南)

感谢你关注并参与 **EEDIY（电子与计算机工程自学指南 / ECE Self-Learning Guide）** 的建设。本指南的目标是维护一份真正能靠个人电脑、开源芯片工具链与百元级桌面仪器跑通实验的高质量 EE/ECE 自学路线图。

Thank you for contributing to **EEDIY**. Our goal is to maintain a rigorous, lab-executable bilingual self-learning guide for Electrical & Computer Engineering.

---

## 1. 什么内容适合提交 PR 或 Issue？ (What to Contribute)

1. **你的开源课程实验与笔记仓库 (Open-Source Lab Repositories)**：
   - 如果你完整做完了书中某门课的 SPICE / Verilog / Chisel / KiCad / SDR / ROS 2 / Python 实验，并将代码与波形/报告整理到了公开 GitHub 仓库，非常欢迎在对应课程页底部的「课程资源与开源实现汇总」区域通过 PR 添加你的仓库链接。
2. **链接失效修复与版本备份 (Broken Links & Archive Mirrors)**：
   - 高校课程网站常在学期更替时迁移域名或锁进校内 Canvas。一旦发现死链，欢迎提交 Issue 或直接替换为最新的公开链接 / Wayback Machine 归档快照。
3. **新增严选公开课 (New Vetted Courses)**：
   - 推荐新课程必须满足三条铁律：① 公开完整的讲义或授课视频；② 公开可独立完成的作业 / 仿真 / 实验说明；③ 能在开源软件或低成本桌面硬件上闭环复现（不依赖高价商业闭源软件授权或校内专有机房）。
4. **实验踩坑补充与技术勘误 (Bench Pitfalls & Technical Errata)**：
   - 工具版本变更导致的仿真报错（如 `ngspice` / `OpenROAD` / `Verilator` / `KiCad`）、电路参数推导笔误等。

---

## 2. 双语与构建校验要求 (Bilingual Parity & Local Verification)

EEDIY 采用**中英物理隔离双构建架构**：
- 中文文档位于 `docs/`（对应 `mkdocs.yml`）
- 英文镜像文档位于 `docs/en/`（对应 `mkdocs.en.yml`，相对路径与中文 1:1 严格对齐）

修改或新增任何页面时，请同步更新中英文两个版本，并在本地运行校验：

```bash
python -m pip install --require-hashes -r requirements.lock
python -m mkdocs build --config-file mkdocs.yml --strict --site-dir site
python -m mkdocs build --config-file mkdocs.en.yml --strict --site-dir site/en
python -m pytest -q
```

写作风格请保持平实、具体、有工程根据，避免空洞的形容词拔高（如“神课”“最具统治力”“第一圣经”等），直接说明课程讲了什么、实验怎么做、容易在哪里踩坑。
