# ESP-IDF 官方例程清单（版本无关参考）

ESP-IDF 仓库 `examples/` 下的官方例程是查 API 用法的第一手资料。本清单是**参考索引，不是版本承诺**：每个人的 IDF 版本不一样，例程目录随版本增删、改名、换驱动（例如 ADC 例程旧版叫 `single_read`/`dma_read`、新版叫 `oneshot_read`/`continuous_read`；I2C 例程旧版 `i2c_simple` 是 legacy 驱动、新版 `i2c_basic` 是新驱动）。下表路径是近年版本（v5.x–v6.x）编程指南 Application Example 链接与官方仓库核实过的常见形态，**在你的 IDF 里找不到同名目录不等于没有例程**，按下面「怎么找」处理。

## 怎么找（先找再写）

1. 先在已安装 IDF 的 `$IDF_PATH/examples/` 里按关键词找目录（如 `find $IDF_PATH/examples -maxdepth 3 -iname '*uart*'`，或在 VS Code 的 ESP-IDF 插件里 Show Examples）。找到的例程与你的 IDF 版本天然匹配，优先用它。
2. 找不到就查**你这个版本**编程指南对应外设页的 Application Example 节（docs.espressif.com 选对版本和 ESP32-S3 目标），那里给的路径就是该版本的官方例程位置。
3. 例程代码与已安装版本头文件冲突时（函数不存在、签名对不上、sdkconfig 项报错），**以头文件为准**，不要把新版例程整段贴进旧版工程，也不要反过来。先确认 `idf.py --version`，再决定照哪个版本的写法。
4. 例程 README 顶部有 Supported Targets 表，确认含 ESP32-S3 再跑；不含 S3 的例程只能参考思路，引脚与外设差异要逐项核。

## 参考索引

| 需求 | 例程目录（参考路径） | 备注 |
|---|---|---|
| 最小工程/日志通道 | `get-started/hello_world` | 先确认控制台通道（UART0 还是 USB Serial/JTAG，menuconfig 选）再写日志 |
| 点灯（含 WS2812B） | `get-started/blink` | 普通 LED 走 GPIO、可寻址 LED 走 led_strip；引脚在 Example Configuration 里改，S3-DevKitC-1 的板载 RGB LED 在 GPIO48 |
| GPIO 配置/中断 | `peripherals/gpio/generic_gpio` | GPIO 配置与中断 |
| UART 收发/事件 | `peripherals/uart/uart_echo`、`uart_events` | 驱动安装与事件队列 |
| LEDC PWM/渐变 | `peripherals/ledc/ledc_basic`、`ledc_fade` | S3 只有低速模式 |
| ADC 单次采样 | `peripherals/adc/oneshot_read` | 新驱动 adc_oneshot，含校准换算 mV |
| ADC 连续采样 | `peripherals/adc/continuous_read` | DMA 连续模式 |
| I2C 主机 | `peripherals/i2c/i2c_basic` | 新驱动 i2c_master，读 MPU9250 示例；旧版本可能是 legacy 驱动的 `i2c_simple`，别混用 |
| SPI 主机 | `peripherals/spi_master/hd_eeprom`、`lcd` | 总线-设备模型；hd_eeprom 是半双工 EEPROM，lcd 是 DMA 刷屏 |
| Wi-Fi STA/AP | `wifi/getting_started/station`、`softAP` | 先跑通官方例程再改业务 |
| Wi-Fi 配网 | `provisioning/wifi_prov_mgr` | BLE/SoftAP 传输下发 SSID/密码；新版本组件可能改名（如 network_provisioning），找不到按 provisioning 关键词找 |
| BLE 外设（NimBLE） | `bluetooth/nimble/bleprph` | 本 skill 默认轨的参考实现：广播、GATT 服务、连接事件 |
| BLE 外设（Bluedroid） | `bluetooth/bluedroid/ble/gatt_server_service_table`（官方推荐的属性表方式）、`gatt_server` | 只在选 Bluedroid 栈时参考；注意 `ble_spp_server` 是 BLE 的 SPP 式透传，不是经典蓝牙 SPP |
| Wi-Fi+BLE 共存 | `bluetooth/nimble` 下找 `bleprph_wifi_coex`（目录名随版本，找不到按 coex 关键词搜） | 共存开关与任务分核的参考接法，见 driver-recipes 共存条 |
| 深睡唤醒 | `system/deep_sleep` | 定时/EXT0/EXT1/Touch 等唤醒源；注意例程里 S3 的 EXT0 用 GPIO3，那是 strapping 脚，换板先过引脚纪律 |
| Wi-Fi/BLE 省电 | `wifi/power_save`、`bluetooth/nimble/power_save` | Modem-sleep + 自动 Light-sleep 保连接 |

## 用法纪律

- 先让官方例程在目标板上跑通，再往里加业务；跑不通先查版本/target/引脚，不要先改例程逻辑。
- 例程里的引脚号、SSID、UUID 都是示例值，换板必须按引脚分配表改，改完过 validate.py。
- 例程的 sdkconfig.defaults 是该例程的配套配置，借代码时连同相关配置项一起核对，不要只抄 .c 文件。
- 本清单没覆盖的外设（TWAI、I2S、RMT、USB 等）同样按「怎么找」在 `$IDF_PATH/examples/peripherals/` 里按关键词找，找不到就查该版本编程指南，不要凭记忆编例程名。

核实日期 2026-12-26。路径据 ESP-IDF 编程指南各页 Application Example 节与官方仓库 examples 目录结构核实（gpio/uart/ledc/adc/i2c/spi_master/bluedroid GATT/deep_sleep 页及 examples README 的分类布局）；provisioning 与共存例程目录名版本间有变化，已按关键词查找口径标注。
