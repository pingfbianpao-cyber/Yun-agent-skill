# yun-agent-skill

给 AI Agent 用的嵌入式开发技能（Skill）集合：让 Agent 按纪律生成能编译、能烧录的 MCU 固件，而不是编造 API。

每个技能一个子目录，结构统一：`SKILL.md`（流程与纪律）+ `references/`（芯片规格、外设配方、实测坑）+ `scripts/`（静态检查器）。

## 技能列表

| 技能 | 芯片 | 路线 | 状态 |
|---|---|---|---|
| [mspm0g3507](mspm0g3507/SKILL.md) | TI MSPM0G3507（Cortex-M0+ 80MHz） | Keil MDK + SysConfig + DriverLib 裸机（CCS-Theia 备选，FreeRTOS 可选） | 初版，板级引脚已按官方手册核实、待实机确认 |
| [esp32s3](esp32s3/SKILL.md) | ESP32-S3（双核 Xtensa LX7 240MHz） | ESP-IDF 默认轨（Arduino 备选） | 初版，引脚纪律按乐鑫官方文档核实、待实机确认 |

计划中：ESP32-C3/C6 等其他型号（每个型号单独一个 skill、单独核实引脚，不套表）。esp32s3 一键安装同理：`npx skills add https://github.com/pingfbianpao-cyber/Yun-agent-skill/tree/main/esp32s3`。

## 交付格式示例

下面是**格式示例**（假想需求，未实测）：「立创天猛星，Keil 工程，UART 接收中断回显，板载 LED 心跳」。用本 skill 交付时，一次交付包含这五件套，而不是只有一段代码：

1. **`main.c` 骨架要点**：`#include "ti_msp_dl_config.h"` → `SYSCFG_DL_init()` → 使能 UART 中断（`NVIC_EnableIRQ`）→ 主循环心跳；中断里只搬字节、置标志，回显在主循环做。业务代码只写在自己的文件里，`ti_msp_dl_config.c/h` 不手改，改配置走 `.syscfg` 重新生成。
2. **引脚分配表**（先出表、查冲突，再写代码）：

   | 信号 | 芯片引脚 | 说明 |
   |---|---|---|
   | UART TX/RX | PA10 / PA11（UART0） | 板载 CH340 USB 串口，排针可共用 |
   | 板载 LED | PB22 | 高电平点亮 |
   | SWDIO/SWCLK | PA19 / PA20 | 芯片固定调试脚，占用等于放弃在线调试 |

3. **接线表**：USB-TTL 的 TX 接板子 RX、RX 接板子 TX、共地；调试器接 SWDIO/SWCLK/GND。接线表写到信号级，排针位置以板子丝印为准。
4. **烧录方式**：Keil 里用板载调试器或 XDS110/兼容探针 SWD 下载；**不要用 ST-LINK，有锁芯片风险**。
5. **validate.py 报告**：交付前跑 `python3 mspm0g3507/scripts/validate.py <工程目录>`，报告 ERROR/WARNING 数；有 ERROR 先修再交付。没接过硬件的交付必须明说「未上板验证」。

## 诚实的边界

写在这里，不藏起来：

- **检查器查纪律，不查逻辑。** `validate.py` 能拦缺 `SYSCFG_DL_init()`、错拼/编造的 `DL_` API、HAL 风格残留、引脚重复分配与保留脚占用；协议字段、状态机、控制算法对不对，它不管，靠实测。
- **板级引脚待实机确认。** 天猛星引脚表已按立创官方手册与官方 skill 核实（LED PB22、按键 PB21、CH340 串口 PA10/11、Flash/LCD 占用脚），但未经实机项目验证，板卡版本差异可能对不上；禁止拿 TI LaunchPad 引脚冒充。
- **API 以你本机 SDK 版本为准。** DriverLib 函数名按 TI 官方资料核实过，但 UART 等命名在不同 SDK 版本有差异；skill 要求对照已安装 SDK 的头文件确认，不写死版本号。
- **长代码分模块迭代。** 一次生成上千行，细节纪律会随长度松弛。正确用法：先对齐引脚表与时钟方案，再逐个外设生成、逐个跑检查器，最后拼业务逻辑；每轮在 Keil 编译烧录、反馈实测问题。
- **工程模板按官方工程定版、仍待多版本反馈。** `mspm0g3507/templates/keil-empty/` 的结构与参数按立创官方简易 PID 入门套件工程定版（SDK 2.04.00.06、SysConfig 1.23.0+4000、DFP 1.2.1；官方工程 CC BY-NC-SA 4.0，模板参照参数自行编写）。启动文件需从你 SDK 空工程复制。首次编译请反馈你的 SDK/Keil/SysConfig 版本，尤其与定版版本不同时。


## 使用方式

Agent 不需要「训练」，每次干活前把 skill 读进上下文即可。几种方式任选：

### 0. 一键安装（npx skills）

装了 Node.js 的话，一条命令把 skill 装进 Agent 的 skills 目录（Claude Code / Codex 等）：

```
npx skills add https://github.com/pingfbianpao-cyber/Yun-agent-skill/tree/main/mspm0g3507
```

这是直达子目录的写法；也可以用仓库简写加 `--skill` 指定：`npx skills add pingfbianpao-cyber/Yun-agent-skill --skill mspm0g3507`。加 `-g` 装到用户级（所有工程可用），不加则装到当前工程。更新：`npx skills update mspm0g3507`。


### 1. 提示词指路（最简单）

克隆本仓库到你的工程旁边，开工时把下面这段发给 Agent（Codex / Claude Code 等），改任务部分：

```
先完整读 Yun-agent-skill/mspm0g3507/SKILL.md，
再按需读 references/ 下的文件。
严格遵守里面的纪律：API 不许编造、没核实的标注查 SDK、
引脚先出分配表检查冲突、ti_msp_dl_config 不许手改。
我的环境：MSPM0 SDK 版本 ___，Keil 版本 ___，SysConfig 版本 ___。
软件路径：Keil 安装目录 ___，MSPM0 SDK 目录 ___，SysConfig 目录 ___，
工程目录 ___。
（版本和路径不知道就让 Agent 先在本机查，查到填上再开工；
API 函数名以我这版 SDK 的头文件为准，不要按其他版本写。
写完用 Keil 命令行编译一遍，把报错贴出来改到 0 Error 再交付，
不要只生成代码就说完成。）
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

### 4. 从工程模板起步（省掉建工程）

不想自己从零建 Keil 工程，用 `mspm0g3507/templates/keil-empty/`：
复制出来，改工程文件里的 `<SDK_ROOT>` 占位符为你的 SDK 目录，
按模板 README 的顺序在 SysConfig 生成配置、Keil 编译，即可点灯，
Agent 在此骨架上加外设。模板按立创官方 PID 套件工程定版
（SDK 2.04.00.06 / SysConfig 1.23.0+4000），首次编译请回仓库
反馈你的 SDK/Keil/SysConfig 版本。

### 让 Agent 补 skill 本身

测出新坑或板级引脚后，一句话让 Agent 按格式补进仓库：

```
我实测发现：[现象，如某板卡版本 LED 引脚与手册不符]。
把这条按 references/pitfalls.md 的格式补进去，注明实测来源，
同步更新 validate.py（如涉及），然后提交推送。
```

## 贡献

欢迎 PR，规矩见 [CONTRIBUTING.md](CONTRIBUTING.md)。版本记录见 [CHANGELOG.md](CHANGELOG.md)，后续计划见 [ROADMAP.md](ROADMAP.md)。

## 许可证

MIT

---

## English Quick Overview

A collection of **agent skills for embedded development**: discipline files that make an AI coding agent generate compilable MCU firmware instead of inventing APIs. Each skill lives in its own subdirectory (`SKILL.md` + `references/` + a static checker in `scripts/`).

Currently included:

- **mspm0g3507** — TI MSPM0G3507 (Cortex-M0+, 80 MHz) firmware generation on the Keil MDK + SysConfig + DriverLib bare-metal track (CCS-Theia and FreeRTOS as alternatives). Covers GPIO/UART/PWM/ADC/I2C/SPI/DMA/watchdog/CAN-FD recipes with verified DriverLib API names, pin-conflict checks, silicon errata notes, and `validate.py`, a static discipline checker that must pass before delivery. Board-level pins for the LCEDA Tianmengxing board are verified against the official manual, pending bench confirmation; chip-level pin muxing is verified against the TI datasheet.
- **esp32s3** — ESP32-S3 (dual-core Xtensa LX7, 240 MHz) firmware generation on the ESP-IDF track (Arduino as alternative), locked to this one chip — other ESP32 variants get their own skills, no shared pin tables. Covers GPIO/UART/LEDC/ADC/I2C/SPI plus Wi-Fi (STA/AP) and BLE recipes with API names verified against Espressif's ESP-IDF Programming Guide, and pin discipline for strapping pins (GPIO0/3/45/46), flash/PSRAM pins (GPIO26–32, plus GPIO33–37 on octal-PSRAM modules), and USB/UART0/JTAG pins, enforced by its own `validate.py`. Note the S3 is BLE 5.0 only — no classic Bluetooth. Reference board: ESP32-S3 dev board N16R8 (WROOM-1 module, octal PSRAM, WS2812B RGB LED on GPIO48, CH340C USB-UART plus native USB port), recorded from the seller pinout/hardware notes, pending bench confirmation.

Install with `npx skills add https://github.com/pingfbianpao-cyber/Yun-agent-skill/tree/main/mspm0g3507` (swap `mspm0g3507` for `esp32s3` for the other skill), or clone the repo and point your agent at the skill's `SKILL.md`. MIT licensed; contributions welcome — see CONTRIBUTING.md.
