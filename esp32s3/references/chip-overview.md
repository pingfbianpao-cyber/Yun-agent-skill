# ESP32-S3 芯片概览（官方文档核实）

本文件只写 ESP32-S3。经典 ESP32 / S2 / C3 / C6 的引脚与 strapping 完全不同，禁止套用。

## 规格要点

- 双核 Xtensa 32 位 LX7，最高 240MHz，单精度 FPU，128 位 SIMD 向量指令；ULP 协处理器（RISC-V + FSM）。
- SRAM 512KB，ROM 384KB，RTC SRAM 16KB；外接 flash/PSRAM（部分型号封装内集成）。
- 2.4GHz Wi-Fi IEEE 802.11b/g/n（20/40MHz 带宽，1T1R 最高 150Mbps）；Bluetooth 5 (LE) 与 Bluetooth Mesh，**无经典蓝牙**（没有 SPP/A2DP）。
- 45 个物理 GPIO：GPIO0–21 与 GPIO26–48（没有 GPIO22–25）。外设信号经 GPIO matrix / IO MUX 路由，多数外设可映射到任意空闲 GPIO。
- USB：全速 USB OTG + USB Serial/JTAG，共用 GPIO19（D−）/GPIO20（D+）。
- 供电 3.3V，**GPIO 不耐 5V**；5V 供电模块的信号线进芯片前确认电平兼容。

## 启动模式与 strapping 脚

复位时芯片采样 4 个 strapping 脚（保持时间 tH 最小 3ms，之后恢复普通 IO）：

| 引脚 | 决定什么 | 复位默认 | 电平含义 |
|---|---|---|---|
| GPIO0 | 启动模式（与 GPIO46 配合） | 弱上拉，读 1 | 1 = SPI boot（跑 flash 程序）；0 且 GPIO46=0 = 联合下载模式（USB/UART 下载） |
| GPIO46 | 启动模式 + ROM 日志打印 | 弱下拉，读 0 | SPI boot 时任意；下载模式必须为 0 |
| GPIO45 | VDD_SPI 电压（flash/PSRAM 供电） | 弱下拉，读 0 | eFuse 未烧时：0 = 3.3V，1 = 1.8V。**被外围拉高会让 3.3V flash 板子起不来** |
| GPIO3 | JTAG 信号来源 | 悬空，无内部上下拉 | 仅当 eFuse EFUSE_STRAP_JTAG_SEL 烧过才生效；默认忽略，JTAG 走 USB Serial/JTAG |

纪律：GPIO45 默认不分配；GPIO0/46 分配给外设时必须在引脚表里交代复位电平，且不能破坏下载模式（GPIO0 被强拉高 = 无法进下载，GPIO46 被拉高 = 下载模式进不去）；GPIO3 无内部上下拉，外围不能让它在复位时处于高阻态（数据手册要求由外部电路给确定电平）。

手动进下载模式：按住 BOOT（GPIO0 拉低）→ 按 EN 复位 → 松开 EN。GPIO0 内部上拉约 45kΩ，按钮下拉要用强下拉（如 10kΩ 到 GND，示例值）。

## 特殊脚分组（分配引脚逐组过）

| 分组 | 引脚 | 说明 |
|---|---|---|
| strapping | GPIO0/3/45/46 | 见上表 |
| flash/PSRAM | GPIO26–32 | SPI0/1，通常连 flash 与 PSRAM，**禁用**。八线（Octal）flash/PSRAM 模组（如 S3R8/S3R8V 芯片的板子）再加 GPIO33–37（SPIIO4–7 + SPIDQS），同样禁用；四线模组 GPIO33–37 可用 |
| USB | GPIO19/20 | USB Serial/JTAG 与 USB OTG 的 D−/D+。改成普通 GPIO 即失去 USB 调试/下载/OTG |
| UART0 | GPIO43（U0TXD）/44（U0RXD） | ROM 日志与默认控制台、串口下载口。占用前确认控制台已改走 USB 或不需要 |
| pad JTAG | GPIO39（MTCK）/40（MTDO）/41（MTDI）/42（MTMS） | 占用等于放弃 pad JTAG；默认 JTAG 走 USB Serial/JTAG，不受影响 |
| 32.768kHz 晶振 | GPIO15（XTAL_32K_P）/16（XTAL_32K_N） | 接外部 32k 晶振时占用；不用外部晶振时可作普通 IO（同时是 ADC2_CH4/CH5） |
| RTC GPIO | GPIO0–21（RTC_GPIO0–21） | 深睡唤醒、ULP、模拟功能只能用这组；GPIO26 以上无 RTC 功能 |
| ADC1 | GPIO1–10（CH0–CH9） | Wi-Fi 工程模拟量优先放这里 |
| ADC2 | GPIO11–20（CH0–CH9） | 与 Wi-Fi 共用，读取可能超时（见 pitfalls） |
| Touch | GPIO1–14（TOUCH1–14） | 电容触摸通道（与 ADC 通道重叠，同一脚二选一） |

注：Touch 通道映射按 DevKitC-1 用户指南的引脚功能表（GPIO1=TOUCH1 … GPIO14=TOUCH14）；完整 IO MUX 复用表未在本 skill 逐脚核实，以数据手册 Pin Description 为准。

## 时钟要点

- 主晶振 40MHz（模组标配）；CPU 最高 240MHz，由 PLL 升频，ESP-IDF 在 menuconfig 里配（`CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ`），不要手写时钟寄存器序列。
- RTC 慢时钟可选内部 RC 或外部 32.768kHz 晶振（GPIO15/16）；深睡计时精度要求高时才需要外部晶振。

## 来源

- ESP32-S3 Series Datasheet（v2.2）：规格、Boot Configurations（strapping 表）、引脚功能。https://documentation.espressif.com/esp32-s3_datasheet_en.pdf
- ESP-IDF 编程指南 ESP32-S3 GPIO 页：45 GPIO、ADC/RTC 通道表、SPI0/1 与 USB-JTAG 注释。https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/gpio.html
- esptool 文档 ESP32-S3 Boot Mode Selection：GPIO0/GPIO46 下载模式、自动复位电路。https://docs.espressif.com/projects/esptool/en/latest/esp32s3/advanced-topics/boot-mode-selection.html
- ESP32-S3-DevKitC-1 用户指南：U0TXD/U0RXD、MTMS/MTDI/MTDO/MTCK、TOUCH 通道引脚功能。https://documentation.espressif.com/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html

核实日期 2026-12-26。板级引脚随板卡版本变化，不写死通用值；维护者参考板为 ESP32-S3 开发板 N16R8（DevKitC-1 形制、ESP32-S3-WROOM-1-N16R8 模组，16MB flash + 8MB 八线 PSRAM 故 GPIO33–37 被 PSRAM 占用，板载 WS2812B RGB LED 接 GPIO48，BOOT/RESET 按键；双 Type-C 口：一口经 CH340C 转串口（烧录与日志，需装串口驱动），一口为原生 USB-OTG（GPIO19/20，做 USB 主机对外供 5V 需短接板上 IN-OUT 焊盘）；电源红灯不可控，串口收发有指示灯），按商家引脚图与硬件说明记录，待实机点亮确认。商家文案称 GPIO47/48 为原生 USB 引脚、ADC1 为 GPIO0–7/16–21，与数据手册不符（USB 为 GPIO19/20，ADC1 为 GPIO1–10），不采信。其他板子以各自原理图/引脚图为准。
