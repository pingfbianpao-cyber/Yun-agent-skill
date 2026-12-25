# keil-empty：最小 Keil 工程模板（天猛星 MSPM0G3507 点灯）

> ⚠️ **未经实机编译验证。** 本模板按立创官方入门手册与 skill 已核实资料整理，
> 尚未在真机 Keil 里编译/烧录跑通。**编译通过（或踩坑）后请回仓库反馈：
> 你的 MSPM0 SDK 版本、Keil 版本、SysConfig 版本、改了哪几处才通。**
> 这是把模板从「占位」变成「可用」的唯一途径。

目标：克隆后改路径即可编译点灯（板载 LED PB22 约 0.5s 翻转），
Agent 在此骨架上加外设，不用每次从零建工程。

## 模板里有什么

| 文件 | 作用 |
|---|---|
| `keil-empty.uvprojx` | Keil 工程文件（最小结构，含 `<SDK_ROOT>` 占位符待替换） |
| `empty.syscfg` | SysConfig 配置示例：默认时钟、GPIO LED PB22 输出、UART0 PA10/PA11 115200 |
| `main.c` | 点灯主程序，只用已核实 DriverLib API |
| `README.md` | 本说明 |

没有的东西（故意缺省，见下「工程文件缺省项」）：启动文件、链接脚本、
调试器驱动配置、`ti_msp_dl_config.c/h`（由 SysConfig 生成，不预置假文件）。

## 环境要求

- **Keil MDK-Arm uVision v5.38a 或更高 + Arm Clang v6.16 或更高；不能用 V5.41 及以上**
  （立创官方手册实测钉子，旧版走手册提供的网盘）
- **SysConfig 1.21.x**（独立版）
- **MSPM0 SDK**（版本以你本机为准，API/路径都按这版核对）
- **MSPM0G 系列芯片包**（Keil Device Family Pack）
- 调试器：**外接 J-LINK**（或 DAPLink/XDS110），接 SWD（PA19=SWDIO、PA20=SWCLK）。
  **禁用 ST-LINK，会锁芯片（下载显示 PDSC）。**
- 工程与 SDK 路径不要带中文/空格。

## 使用顺序

### 1. 复制模板并改三处路径

把本目录复制到你的工作区（纯英文短路径）。然后改三处路径：

1. **包含路径**：`keil-empty.uvprojx` 里全文搜索 `<SDK_ROOT>`，
   替换为你的 SDK 安装目录（如 `C:\ti\mspm0_sdk_2_xx_xx_xx`）。
   共两处：C 编译包含路径、DriverLib 库文件路径。
   CMSIS 包含子路径（`source\third_party\CMSIS\Core\Include`）对照你的
   SDK 实际目录核对，不对就改。
2. **DriverLib 库路径**：替换后应指向
   `<SDK_ROOT>\source\ti\driverlib\lib\keil\m0p\mspm0g1x0x_g3x0x\driverlib.a`
   （形态按官方手册）。去 SDK 目录里确认这个文件真实存在，
   子目录名/文件名以你这版 SDK 为准。
3. **SysConfig 生成命令**（可选集成）：若要从 Keil 菜单唤起 SysConfig，
   按官方手册改 SDK 的 `tools/keil/syscfg.bat` 里 `SYSCFG_PATH` 指向你的
   SysConfig 安装目录，并导入 `MSPM0_SDK_syscfg_menu_import.cfg`；
   生成命令形态为 `cmd.exe /C "$P../../tools/keil/syscfg.bat '$P' empty.syscfg"`
   （相对层级按你的工程与 SDK 的实际位置调整）。不集成也可以，
   独立打开 SysConfig GUI 处理 `.syscfg`，效果一样。

> 官方手册的原始流程是把 SDK 自带空工程复制到 SDK 根目录再改相对路径；
> 本模板用绝对路径占位符替代，工程可以放在任意位置，代价是换机器要重改
> `<SDK_ROOT>`。两种方式选一，不要混。

### 2. 先在 Keil 里打开工程，再处理 .syscfg

顺序不要反（手册强调）：

1. Keil 打开 `keil-empty.uvprojx`。若提示补全工程格式/选择器件，
   选 **MSPM0G3507** 并保存（模板的器件名/PackID 是占位，以你装的芯片包为准）。
2. 在 Keil 工程里打开 `empty.syscfg` 并保持为主窗口，
   再从 Tools 菜单唤起 SysConfig GUI（没打开工程/`.syscfg` 直接点会报错）；
   或独立启动 SysConfig GUI 打开本目录的 `empty.syscfg`。
3. 在 GUI 里逐项核对 `empty.syscfg` 中标 `TODO` 的属性
   （GPIO 引脚指派、UART 外设指派、枚举值等），不对就在 GUI 里改，
   保存后文件会被工具重写，属正常。
4. 确认生成输出目录指向本工程目录，保存生成
   `ti_msp_dl_config.c` / `ti_msp_dl_config.h`。
5. 回 Keil 确认这两个文件已在工程里、时间戳已更新。
   **没自动更新就手动把 SysConfig 生成的 .c/.h 内容复制过来**
   （手册 §3.5.5 的办法）。生成文件不要手改，改配置永远改 `.syscfg`。
6. 打开生成的 `ti_msp_dl_config.h`，核对 LED 宏名与 `main.c` 里的
   `LED1_PORT` / `LED1_PIN_22_PIN` 是否一致；不一致改 `main.c` 的宏名，
   不要改生成文件。顺带确认 `CPUCLK_FREQ`（默认时钟应为 32000000）。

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
预期：板载 LED 约 0.5s 翻转一次。串口预置了 UART0 115200
（PA10/PA11，板载 CH340，Type-C 直连），本模板不收发，
加回显功能时在此基础上写。

烧录后 LED 不闪的排查顺序：先确认 PA18（BSL 脚）上电为低电平
（被拉高会进 Bootloader 不跑用户程序）；再确认生成文件时间戳与宏名；
再看时钟（`delay_cycles(CPUCLK_FREQ)` 若约 2.5s 而非 1s，
说明实际跑在约 32MHz，时钟没升上去——本模板默认就是 32MHz，
翻转间隔约 0.5s 即正常）。

## 工程文件缺省项（拿不准没编，编译不过时按此补）

`keil-empty.uvprojx` 是最小结构手写版，不是 Keil 导出的。以下缺省项
对照 SDK 自带空工程
`examples/nortos/LP_MSPM0G3507/driverlib/empty/keil/` 的 `.uvprojx` 补：

- **启动文件**：模板未包含。若链接报缺复位入口/向量表符号，
  从 SDK 空工程的 keil 目录找到启动汇编文件（如 `startup_*.s`，
  以你这版 SDK 实际文件名为准）加入工程 Source 组。
- **链接脚本/scatter**：模板未设置。若链接报缺 scatter 或地址错误，
  对照 SDK 空工程 Options → Linker 的设置抄过来。
- **内存映射**：工程文件里 IRAM/IROM 起始与大小是占位值，
  在 Options for Target 里与 DFP 器件描述核对后保存。
- **调试器配置**：未预置。在 Options → Debug 里选 J-LINK 并保存，
  Keil 会把配置回写进工程文件。
- **器件/PackID**：占位写法。Keil 提示选器件时选 MSPM0G3507 保存即可。

## 引脚分配表

| 引脚 | 功能 | 说明 |
|---|---|---|
| PB22 | 板载 LED 输出 | 高电平点亮，官方手册核实、待实机确认 |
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
