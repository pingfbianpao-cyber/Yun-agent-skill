# CHANGELOG

本仓库的版本记录。每个 skill 子目录独立演进，这里按仓库整体记。

## v0.3.3 — 2026-12-26

- `references/sdk-examples.md` 改为版本无关参考口径：不钉某个 IDF 版本，明说例程目录随版本增删改名（附 ADC/I2C 例程改名实例），给出先在已安装 IDF 的 `$IDF_PATH/examples` 按关键词找、找不到查该版本编程指南 Application Example、冲突以头文件为准的查找纪律；补 get-started/blink、BLE 例程（NimBLE `bleprph`、Bluedroid `gatt_server_service_table`）、Wi-Fi 配网与共存、省电例程，路径逐条按编程指南与官方仓库核实。
- `references/driver-recipes.md` 三处版本相关表述与上述口径对齐（AP 事件名、软件共存开关、NimBLE 服务初始化签名均改为以已安装头文件/menuconfig 为准的参考式表述）。

已知未完：沿用此前口径——板级引脚与 idf-empty 模板待实机确认；硅片 Errata 未逐条核实；完整 IO MUX 复用表未逐脚核实。见 ROADMAP.md。

## v0.3.2 — 2026-12-26

- 更正参考板记录：板载 WS2812B RGB LED 在 GPIO48（此前误记 GPIO38）；补 CH340C 串口桥、双 Type-C 口分工（串口烧录口 / 原生 USB-OTG 口，OTG 对外供 5V 需短接 IN-OUT 焊盘）。商家文案中与数据手册不符的说法（GPIO47/48 为原生 USB、ADC1 范围）已注明不采信。

## v0.3.1 — 2026-12-26

- esp32s3 配方补 Wi-Fi 与 BLE 两节（`references/driver-recipes.md`）：Wi-Fi STA/AP 初始化顺序、事件处理（GOT_IP 才算联网）、国家码、省电模式、ADC2 冲突与 Wi-Fi/BLE 共存；BLE 明说 S3 仅 BLE 5.0 无经典蓝牙，NimBLE 默认轨初始化与广播、Bluedroid 只给入口。API 名按乐鑫 ESP-IDF 编程指南 ESP32-S3 页逐一核实，来源附在文件末尾。
- README 英文简介更新为同时介绍 mspm0g3507 与 esp32s3（含 esp32s3 安装命令）。

已知未完：沿用 v0.3.0 口径——板级引脚与 idf-empty 模板待实机确认；硅片 Errata 未逐条核实；完整 IO MUX 复用表未逐脚核实。见 ROADMAP.md。

## v0.3.0 — 2026-12-26

- 新增第二个 skill `esp32s3/`：ESP32-S3（首版只锁这一款芯片，其他型号禁止套表），ESP-IDF 默认轨、Arduino 备选轨；SKILL.md + references 六件 + `scripts/validate.py` 检查器（含自测）+ `templates/idf-empty/` 最小工程模板（未编译验证，README 内已明说）。
- 引脚纪律按乐鑫官方数据手册与 ESP-IDF 编程指南核实：strapping GPIO0/3/45/46（GPIO45 定 VDD_SPI 电压）、flash/PSRAM 脚 GPIO26–32（八线模组再加 33–37）、USB GPIO19/20、UART0 GPIO43/44、JTAG GPIO39–42、ADC2 与 Wi-Fi 共用（检查器定 WARN 并要求查返回值）。
- 参考板：ESP32-S3 开发板 N16R8（DevKitC-1 形制，16MB flash + 8MB 八线 PSRAM，板载 WS2812B RGB LED 在 GPIO48，CH340C 串口桥 + 原生 USB 双口，按商家引脚图与硬件说明记录，待实机点亮确认）。
- 已知未完：板级引脚与模板待实机确认；硅片 Errata 未逐条核实；完整 IO MUX 复用表未逐脚核实。见 ROADMAP.md。

## v0.2.0 — 2026-12-25

- 板级引脚核实：立创天猛星完整引脚表（LED PB22、按键 PB21、CH340 串口 PA10/11、Flash/LCD 占用脚、40MHz 晶振）按官方手册与官方 skill 仓库核实，待实机确认。
- 新增 Keil 最小工程模板 `mspm0g3507/templates/keil-empty/`，结构与参数按立创官方简易 PID 入门套件工程定版（SDK 2.04.00.06、SysConfig 1.23.0+4000、DFP 1.2.1；官方工程 CC BY-NC-SA 4.0，模板参照参数自行编写）。
- README：一键安装命令、提示词模板增加环境版本与软件路径填写、编译验证要求、交付格式示例、英文简介、诚实边界更新。
- 配方与检查器：官方 API 核实顺序、运行时纪律、DL_Delay_ms/us 黑名单、UART 两套命名并存修正。

已知未完：模板与板级引脚待真机编译烧录确认；OPA/COMP/DAC/GPAMP 函数名待对照具体 SDK 版本核实；CCS 无模板。见 ROADMAP.md。

## v0.1.0 — 2026-12-24

初版发布。

- 建仓：宽泛名 + 子目录结构，首个 skill 为 `mspm0g3507/`（TI MSPM0G3507，Keil MDK + SysConfig + DriverLib 裸机默认路线，CCS-Theia 备选、FreeRTOS 可选），MIT 许可证。
- skill 内容：`SKILL.md` 流程与纪律（不编造 API、不猜宏名、引脚冲突检查、示例值标注）；`references/` 芯片规格与时钟树、SysConfig 工作流、DriverLib 外设配方、坑清单、引脚表模板；`scripts/validate.py` 静态纪律检查器（含自测样例）。
- 同日补全（依据 TI 官方资料包核实）：Datasheet 引脚复用表（PA7–PA9、PB0–PB19 及模拟外设引脚）、CAN-FD 配方（12 个 DL_MCAN API 逐一核实）、Errata SLAZ742H 勘误节（15 条适用条目）、SDK 官方例程清单、ST-LINK 锁芯片警告。
- README 使用方式：提示词指路、工程常驻指令文件、装进 skills 目录三种加载方式与提示词模板。

已知未完：天猛星板级引脚待实测；OPA/COMP/DAC/GPAMP 的 DriverLib 函数名待对照具体 SDK 版本核实。见 ROADMAP.md。
