# keil-empty：最小 Keil 工程模板（天猛星 MSPM0G3507 点灯）

> **结构与参数按立创官方简易 PID 入门套件工程定版**
> （examples/Keil/01_template_project；SDK 2.04.00.06、
> SysConfig 1.23.0+4000、DFP 1.2.1、Arm Clang V6.21）。
> 官方工程为 CC BY-NC-SA 4.0，本模板参照其参数自行编写，未复制其代码。
> 仍建议**首次编译后回仓库反馈你的 SDK/Keil/SysConfig 版本**
> （尤其版本与上述不同时），帮后来者确认兼容范围。

目标：克隆后改路径即可编译点灯（板载 LED PB22 约 0.5s 翻转），
Agent 在此骨架上加外设，不用每次从零建工程。

## 模板里有什么

| 文件 | 作用 |
|---|---|
| `keil-empty.uvprojx` | Keil 工程文件（器件/PackID/内存映射按官方工程定版，含 `<SDK_ROOT>` 占位符待替换） |
| `empty.syscfg` | SysConfig 配置：40MHz HFXT+SYSPLL=80MHz、GPIO DEBUG_LED PB22、UART_DEBUG UART0 PA10/PA11 默认 9600 RX 中断 |
| `mspm0g3507.sct` | 链接脚本（区域按官方工程核实，自行编写） |
| `main.c` | 点灯主程序，只用已核实 DriverLib API |
| `README.md` | 本说明 |

没有的东西：启动文件 `startup_mspm0g350x_uvision.s`（TI SDK 文件，
从你 SDK 空工程 keil 目录复制，见下）、调试器驱动配置、
`ti_msp_dl_config.c/h`（由 SysConfig 生成，不预置假文件）。

## 环境要求

- **Keil MDK-Arm uVision v5.38a 或更高 + Arm Clang v6.16 或更高；不能用 V5.41 及以上**
  （立创官方手册实测钉子，旧版走手册提供的网盘）
- **SysConfig**：官方手册写 1.21.x，但官方 PID 工程实际用
  **1.23.0+4000**（成品工程甚至 1.23.1+4034）——以工程实测为准，
  1.23.x 可用；手册的 1.21.x 是旧钉子，不必降级去凑。
- **MSPM0 SDK 2.04.00.06**（官方工程定版版本；你本机版本不同时
  API/路径以本机为准，编译后请反馈版本）
- **MSPM0G 系列芯片包 DFP 1.2.1**（官方工程 PackID
  `TexasInstruments.MSPM0G_DFP.1.2.1`；版本不同 Keil 会提示迁移）
- 调试器：**外接 J-LINK**（或 DAPLink/XDS110），接 SWD（PA19=SWDIO、PA20=SWCLK）。
  **禁用 ST-LINK，会锁芯片（下载显示 PDSC）。**
- 工程与 SDK 路径不要带中文/空格。

## 使用顺序

### 1. 复制模板并改三处路径

把本目录复制到你的工作区（纯英文短路径）。然后改三处路径：

1. **包含路径**：`keil-empty.uvprojx` 里全文搜索 `<SDK_ROOT>`，
   替换为你的 SDK 安装目录（如 `C:\ti\mspm0_sdk_2_04_00_06`）。
   共三处：C 编译包含路径两条、链接器 Misc 里的 DriverLib 库路径。
   子路径（`source\third_party\CMSIS\Core\Include`、`source`、
   `source/ti/driverlib/lib/keil/m0p/mspm0g1x0x_g3x0x/driverlib.a`）
   已按官方工程核实；SDK 版本不同时去目录里确认文件真实存在。
2. **启动文件**：从 SDK 空工程
   `examples/nortos/LP_MSPM0G3507/driverlib/empty/keil/` 复制
   `startup_mspm0g350x_uvision.s` 到本目录（官方工程同名、同在
   keil 目录；本模板扁平布局放工程根目录，工程文件已按此引用）。
3. **SysConfig 生成命令**（可选集成）：官方工程在 BeforeMake 里跑
   `cmd.exe /C "$P../../syscfg.bat '$P' empty.syscfg"`，其中
   `syscfg.bat` 是 SDK 的 `tools/keil/syscfg.bat`，靠向上搜索
   `.metadata/product.json` 定位 SDK 根——**工程不在 SDK 目录树内时
   这个搜索会失败**。本模板默认不启用 BeforeMake：独立打开
   SysConfig GUI 处理 `.syscfg` 即可。要集成，先改 syscfg.bat 里
   `SYSCFG_PATH` 指向你的 SysConfig 安装（官方包里是作者个人路径，
   必须改），并确认工程位置能被搜索到 SDK 根。

> 官方工程用内嵌 `source/` + 相对路径，工程拷走不缺库；本模板用
> `<SDK_ROOT>` 占位引用你本机 SDK，工程可放任意位置，代价是换机器
> 重改占位符。两种方式选一，不要混。

### 2. 先在 Keil 里打开工程，再处理 .syscfg

顺序不要反（手册强调）：

1. Keil 打开 `keil-empty.uvprojx`。器件 MSPM0G3507 / DFP 1.2.1
   已按官方工程定版；你装的 DFP 版本不同时按迁移提示确认并保存。
2. 在 Keil 工程里打开 `empty.syscfg` 并保持为主窗口，
   再从 Tools 菜单唤起 SysConfig GUI（没打开工程/`.syscfg` 直接点会报错）；
   或独立启动 SysConfig GUI 打开本目录的 `empty.syscfg`。
3. `empty.syscfg` 属性写法已按官方工程定版（GPIO assignedPort/Pin、
   UART peripheral tx/rxPin $assign、clockTree 时钟树等），
   GUI 打开应无报错；有 warning 先看内容再决定，不要无视。
4. 确认生成输出目录指向本工程目录，保存生成
   `ti_msp_dl_config.c` / `ti_msp_dl_config.h`。
5. 回 Keil 确认这两个文件已在工程里、时间戳已更新。
   **没自动更新就手动把 SysConfig 生成的 .c/.h 内容复制过来**
   （手册 §3.5.5 的办法）。生成文件不要手改，改配置永远改 `.syscfg`。
6. 打开生成的 `ti_msp_dl_config.h`，核对宏名与 `main.c` 一致：
   `DEBUG_LED_PORT` / `DEBUG_LED_PIN_22_PIN`、`CPUCLK_FREQ` 应为
   80000000（40MHz HFXT+SYSPLL）、`UART_DEBUG_BAUD_RATE` 应为 9600。
   不一致说明你在 GUI 里改了实例名/时钟，改 `main.c` 对齐，
   不要改生成文件。

### 3. 编译

Keil 里 Build，或命令行（路径换成你的 Keil 安装目录）：

```
"<Keil安装目录>\UV4\UV4.exe" -b keil-empty.uvprojx -t keil-empty -o build.log
```

`-b` 构建、`-t` 指定 target 名、`-o` 把日志写到文件。看 `build.log`
确认 `0 Error(s)` 再交付/烧录，不要只生成代码就说完成。

### 4. 烧录验证

J-LINK 接 5V/CLK(SWCLK)/DIO(SWDIO)/GND，在 Keil
Options for Target → Debug 里选你的调试器，Download 后复位。
预期：板载 LED 约 0.5s 翻转一次。串口预置 UART0 9600 RX 中断
（PA10/PA11，板载 CH340，Type-C 直连；官方工程即 9600，
要 115200 在 SysConfig GUI 改波特率重新生成），本模板不收发，
加回显功能时在此基础上写（ISR 名用生成宏
`UART_DEBUG_INST_IRQHandler`）。

烧录后 LED 不闪的排查顺序：先确认 PA18（BSL 脚）上电为低电平
（被拉高会进 Bootloader 不跑用户程序）；再确认生成文件时间戳与宏名；
再看时钟：翻转间隔约 1.25s 而非 0.5s，说明实际约 32MHz、
80MHz 没升上去，查 HFXT 配置并按复位键再测。

## 与官方工程的差异（有意为之）

- **扁平布局**：官方工程是 `keil/` 子目录放 .uvprojx/启动文件/scatter，
  源码在上级，另有 hardware/middle/app 分层分组；本模板全部放
  工程根目录、只留 Source 组。加外设时可按官方分层建组。
- **引用本机 SDK**：官方内嵌 `source/`（DriverLib+CMSIS 源码）用相对
  路径；本模板用 `<SDK_ROOT>` 占位引用你安装的 SDK，不分发 TI 源码。
- **不启用 BeforeMake 自动生成**：原因见上 syscfg.bat 搜索限制；
  手动在 GUI 生成，或自行集成。
- **启动文件不分发**：TI SDK 文件，从你 SDK 空工程复制（见上）。
- 调试器配置未预置（官方工程亦然）：Options → Debug 选 J-LINK 保存。

## 引脚分配表

| 引脚 | 功能 | 说明 |
|---|---|---|
| PB22 | 板载 LED 输出 | 高电平点亮，官方手册+官方工程核实 |
| PA5/PA6 | 40MHz HFXT 晶振 | 时钟树已配置，勿分配给外设 |
| PA10 | UART0 TX | 板载 CH340，排针可共用 |
| PA11 | UART0 RX | 板载 CH340，排针可共用 |
| PA19 | SWDIO 调试保留 | 勿分配给外设 |
| PA20 | SWCLK 调试保留 | 勿分配给外设 |
| PA18 | BSL 进入脚保留 | 上电须低电平，勿拉高 |

## 在此模板上加外设（给 Agent）

先读 `../../SKILL.md` 与 `../../references/` 的纪律再动手：
引脚先出分配表查冲突（板级占用见 `references/pitfalls.md`），
配置改 `empty.syscfg` 重新生成，运行时代码写自己的文件，
写完跑 `python3 ../../scripts/validate.py .` 并 Keil 命令行编译到
0 Error 再交付。报环境版本与软件路径，API 以本机 SDK 头文件为准。
