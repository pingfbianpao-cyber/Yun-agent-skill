# ESP-IDF 官方例程清单

ESP-IDF 仓库 `examples/` 下的官方例程是查 API 用法的第一手资料。路径为通用结构（随 IDF 版本增删，以已安装 IDF 的 examples 目录为准），不要凭记忆写死某个例程一定存在。

| 需求 | 例程目录关键词 | 备注 |
|---|---|---|
| 点灯/GPIO 中断 | `peripherals/gpio/generic_gpio` | GPIO 配置与中断 |
| UART 收发/事件 | `peripherals/uart/uart_echo`、`uart_events` | 驱动安装与事件队列 |
| LEDC PWM/渐变 | `peripherals/ledc/ledc_basic`、`ledc_fade` | S3 只有低速模式 |
| ADC 单次采样 | `peripherals/adc/oneshot_read` | 新驱动 adc_oneshot |
| ADC 连续采样 | `peripherals/adc/continuous_read` | DMA 连续模式 |
| I2C 主机 | `peripherals/i2c/i2c_basic` | 新驱动 i2c_master（旧版本目录名可能不同） |
| SPI 主机 | `peripherals/spi_master` | 总线-设备模型 |
| Wi-Fi STA/AP | `wifi/getting_started/station`、`softAP` | 先跑通官方例程再改业务 |
| 深睡唤醒 | `system/deep_sleep` | RTC GPIO 唤醒 |
| USB Serial/JTAG 控制台 | menuconfig 选 console 后看 `get-started/hello_world` | 先确认控制台通道再写日志 |

用法纪律：先让官方例程在目标板上跑通，再往里加业务；例程里的引脚号是示例值，换板必须按引脚分配表改。例程与已安装 IDF 版本不匹配时以头文件为准，不要把新版例程代码整段贴进旧版工程。

核实日期 2026-12-26。例程目录名据 ESP-IDF 编程指南各外设页的 Application Example 链接核实（gpio/uart/ledc 页）；其余为通用结构关键词，标注待按已安装版本确认。
