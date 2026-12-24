# yun-agent-skill

给 AI Agent 用的嵌入式开发技能（Skill）集合：让 Agent 按纪律生成能编译、能烧录的 MCU 固件，而不是编造 API。

每个技能一个子目录，结构统一：`SKILL.md`（流程与纪律）+ `references/`（芯片规格、外设配方、实测坑）+ `scripts/`（静态检查器）。

## 技能列表

| 技能 | 芯片 | 路线 | 状态 |
|---|---|---|---|
| [mspm0g3507](mspm0g3507/SKILL.md) | TI MSPM0G3507（Cortex-M0+ 80MHz） | Keil MDK + SysConfig + DriverLib 裸机（CCS-Theia 备选，FreeRTOS 可选） | 初版，板级引脚待实测补充 |

计划中：ESP32。

## 使用方式

把对应子目录放进你的 Agent 的 skills 目录（如 Claude Code / Codex 的 skills 路径），或直接让 Agent 先读该目录下的 `SKILL.md` 再干活。生成代码后跑一遍 `scripts/validate.py` 做静态检查。

## 贡献

欢迎 PR：实测坑、板级引脚（注明板子型号与测量方法）、外设配方补充。纪律：API 名必须能在官方资料核实，不编造；示例值标注为示例。

## 许可证

MIT
