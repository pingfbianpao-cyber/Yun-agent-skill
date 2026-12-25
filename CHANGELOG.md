# CHANGELOG

本仓库的版本记录。每个 skill 子目录独立演进，这里按仓库整体记。

## v0.1.0 — 2026-12-24

初版发布。

- 建仓：宽泛名 + 子目录结构，首个 skill 为 `mspm0g3507/`（TI MSPM0G3507，Keil MDK + SysConfig + DriverLib 裸机默认路线，CCS-Theia 备选、FreeRTOS 可选），MIT 许可证。
- skill 内容：`SKILL.md` 流程与纪律（不编造 API、不猜宏名、引脚冲突检查、示例值标注）；`references/` 芯片规格与时钟树、SysConfig 工作流、DriverLib 外设配方、坑清单、引脚表模板；`scripts/validate.py` 静态纪律检查器（含自测样例）。
- 同日补全（依据 TI 官方资料包核实）：Datasheet 引脚复用表（PA7–PA9、PB0–PB19 及模拟外设引脚）、CAN-FD 配方（12 个 DL_MCAN API 逐一核实）、Errata SLAZ742H 勘误节（15 条适用条目）、SDK 官方例程清单、ST-LINK 锁芯片警告。
- README 使用方式：提示词指路、工程常驻指令文件、装进 skills 目录三种加载方式与提示词模板。

已知未完：天猛星板级引脚待实测；OPA/COMP/DAC/GPAMP 的 DriverLib 函数名待对照具体 SDK 版本核实。见 ROADMAP.md。
