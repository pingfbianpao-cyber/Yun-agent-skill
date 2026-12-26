# 常见坑（官方文档核实）

## 引脚类

1. **GPIO45 拉高 = flash 电压切 1.8V**：复位时 GPIO45 为高，VDD_SPI 从 3.3V 切到内部 1.8V LDO，3.3V flash/PSRAM 的板子直接起不来，现象像「程序没烧进去」。外围电路（LED、上拉、传感器输出）都可能把它拉高。默认不分配 GPIO45；非用不可时在引脚表交代复位电平为低。
2. **GPIO0/GPIO46 破坏下载模式**：GPIO0 被强拉高则无法进下载模式；GPIO46 被拉高则下载模式进不去（下载要求 GPIO0=0 且 GPIO46=0）。把按键/传感器接这两脚前先想清楚复位瞬间电平。
3. **GPIO3 无内部上下拉**：复位时悬空电平不定。数据手册要求外部电路给确定电平（不能高阻）；接高阻信号源（如某些传感器开漏输出无上拉）时先补上拉/下拉。
4. **flash/PSRAM 脚误用**：GPIO26–32 连着 SPI flash/PSRAM，代码里配成 GPIO 轻则读不到 flash、重则起不来；八线模组 GPIO33–37 同理。先确认模组是四线还是八线，不确定按八线处理。
5. **USB 脚占用**：GPIO19/20 改成普通 GPIO 后 USB Serial/JTAG 与 USB OTG 同时失效——下载、日志、调试一起没。占用前确认有 UART0 救砖路径。
6. **UART0 脚占用**：GPIO43/44 是 ROM 日志与默认控制台。分给业务外设后串口日志消失、串口下载也要改道，先在 menuconfig 把控制台切走再占用。
7. **ADC2 + Wi-Fi**：ADC2（GPIO11–20）被 Wi-Fi 驱动共用，`adc_oneshot_read()` 可能返回 `ESP_ERR_TIMEOUT`。不查返回值就会拿无效读数算下去。Wi-Fi 工程模拟量放 ADC1（GPIO1–10）。
8. **3.3V 电平**：GPIO 不耐 5V。5V 供电模块（很多 Arduino 时代传感器）的信号线直连可能损坏或异常，先确认电平兼容或加电平转换。
9. **EN 脚复位电路**：EN 内部上拉很弱，自动复位电路（DTR/RTS）不可靠时先查 EN 对地电容（官方建议 1–10µF 量级，示例范围）与上拉，而不是怀疑固件。

## 配置/代码类

10. **手改 sdkconfig**：下次 menuconfig/fullclean 就被覆盖或与 defaults 打架。改配置走 menuconfig，沉淀到 `sdkconfig.defaults`。
11. **Arduino 轨改 sdkconfig 无效**：arduino-esp32 是预编译库，sdkconfig 改了不生效。需要改控制台/PSRAM/分区等选项时转 ESP-IDF 或 Arduino-as-component，不要宣称已改好。
12. **新旧驱动混写**：ADC 旧驱动 `adc1_get_raw()` 在新 IDF 已移除；I2C legacy 与 `i2c_master` 新驱动不能同总线混用。先确认 IDF 版本再选 API。
13. **LEDC 高速模式不存在**：S3 只有低速模式，照抄经典 ESP32 例程的 `LEDC_HIGH_SPEED_MODE` 编译不过；改占空比忘调 `ledc_update_duty()` 则输出不变。
14. **SPI 长度单位是位**：`spi_transaction_t.length` 以 bit 计，写成字节数只发 1/8 数据，现象像外设不响应。
15. **I2C 地址左移**：新驱动 `device_address` 传 7 位地址本身，左移一位拼读写位是旧习惯，地址错了全程 NACK。
16. **app_main 里忙等/死循环不喂狗**：IDF 默认开任务看门狗，长忙等或高优先级任务死循环会触发复位。延时用 `vTaskDelay` 让出 CPU；确需长计算时分片或按官方文档处理看门狗，不要直接关掉看门狗了事。
17. **任务栈太小**：printf 浮点、深层调用、JSON 解析都吃栈，默认小栈会溢出复位（Guru Meditation）。栈大小是示例值，要按实际调用链估并留余量，交付时标注。

## 工具链类

18. **改 target/分区/flash 选项后不 fullclean**：旧 build 残留导致配置不生效或烧录错位。`idf.py set-target` 与大改配置后 `idf.py fullclean`。
19. **路径中文/空格**：构建工具链对中文路径不友好（社区经验，非乐鑫官方承诺）——工程放纯英文短路径能少一类怪问题。此条为经验提示，标注非官方。
20. **串口被占用/自动复位抽风**：monitor 开着时 flash 会失败；某些串口终端打开时拉 DTR/RTS 把板子按在复位里。先关 monitor 再烧，终端关硬件流控。
21. **eFuse 不可逆**：烧 eFuse（禁下载、改 VDD_SPI 强制、关 JTAG 等）一次定终身，烧错芯片报废。任何 eFuse 操作先警告、经用户确认、且先在可牺牲的板子上验证。

## 来源

- ESP32-S3 数据手册 Boot Configurations；ESP-IDF 编程指南 GPIO/ADC/LEDC/I2C/SPI 页；esptool Boot Mode Selection。链接见 chip-overview.md 与 driver-recipes.md 末尾。

核实日期 2026-12-26。硅片勘误（Errata）未在本 skill 逐条核实，涉及外设异常时查乐鑫官方 ESP32-S3 Errata，不要凭记忆引用条目号。
