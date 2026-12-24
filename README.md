# yun-agent-skill

给 AI Agent 用的嵌入式开发技能（Skill）集合：让 Agent 按纪律生成能编译、能烧录的 MCU 固件，而不是编造 API。

每个技能一个子目录，结构统一：`SKILL.md`（流程与纪律）+ `references/`（芯片规格、外设配方、实测坑）+ `scripts/`（静态检查器）。

## 技能列表

| 技能 | 芯片 | 路线 | 状态 |
|---|---|---|---|
| [mspm0g3507](mspm0g3507/SKILL.md) | TI MSPM0G3507（Cortex-M0+ 80MHz） | Keil MDK + SysConfig + DriverLib 裸机（CCS-Theia 备选，FreeRTOS 可选） | 初版，板级引脚待实测补充 |

计划中：ESP32。

## 使用方式

Agent 不需要「训练」，每次干活前把 skill 读进上下文即可。三种方式任选：

### 1. 提示词指路（最简单）

克隆本仓库到你的工程旁边，开工时把下面这段发给 Agent（Codex / Claude Code 等），改任务部分：

```
先完整读 Yun-agent-skill/mspm0g3507/SKILL.md，
再按需读 references/ 下的文件。
严格遵守里面的纪律：API 不许编造、没核实的标注查 SDK、
引脚先出分配表检查冲突、ti_msp_dl_config 不许手改。
任务：天猛星板，Keil 工程，写 UART0 115200 接收中断回显。
写完运行 scripts/validate.py 检查，报错改到通过为止，
最后告诉我改了哪些文件、还有什么需要我实测确认。
```

### 2. 写进工程常驻指令文件（推荐）

Codex 读工程根目录的 `AGENTS.md`，Claude Code 读 `CLAUDE.md`。写入一行，之后每个会话自动先学 skill：

```
MSPM0G3507 开发：先读 ../Yun-agent-skill/mspm0g3507/SKILL.md 并遵守其纪律，
代码写完跑该目录 scripts/validate.py 检查通过后再交付。
```

### 3. 装进 Agent 的 skills 目录（最正规）

把 `mspm0g3507/` 整个文件夹复制进 Agent 的 skills 目录，`SKILL.md` 头部的触发描述会让 Agent 在聊到 MSPM0 时自动加载。

### 让 Agent 补 skill 本身

测出新坑或板级引脚后，一句话让 Agent 按格式补进仓库：

```
我实测发现：[现象，如天猛星 LED 接 PA14 低电平亮]。
把这条按 references/pitfalls.md 的格式补进去，注明实测来源，
同步更新 validate.py（如涉及），然后提交推送。
```

## 贡献

欢迎 PR：实测坑、板级引脚（注明板子型号与测量方法）、外设配方补充。纪律：API 名必须能在官方资料核实，不编造；示例值标注为示例。

## 许可证

MIT
