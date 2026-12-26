# ESP-IDF 外设配方（API 名已核实）

只写核实过的函数名。表里没有的去查已安装 ESP-IDF 头文件或官方编程指南，不要类推。

**版本口径**：以下按 ESP-IDF v5.x–v6.1 编程指南核实。新旧两代驱动并存处已标注：ADC 用 `adc_oneshot` 新驱动（旧 `adc1_get_raw()`/`adc2_get_raw()` 在 v5 起弃用、v6 已移除，不要再写）；I2C 用 `i2c_master` 新驱动（legacy `i2c_param_config()`/`i2c_driver_install()` 在 v5.2 起弃用）。用户 IDF 版本更旧时先确认头文件里有没有这些函数。

## GPIO（driver/gpio.h）

- 配置：`gpio_config(&cfg)` 一次配模式/上下拉/中断，**会覆盖该脚全部现有配置**；双用途脚（如 LEDC 输出又要读输入）先 `gpio_config` 设输入、再调外设驱动，或用 `gpio_input_enable()`。
- 输出/输入：`gpio_set_level(pin, level)`、`gpio_get_level(pin)`（没配输入使能时读回恒 0）。
- 方向/上下拉：`gpio_set_direction()`、`gpio_set_pull_mode()`；复位脚状态 `gpio_reset_pin()`。
- 中断：`gpio_install_isr_service(flags)` + `gpio_isr_handler_add(pin, handler, arg)`；或 `gpio_isr_register()` 整组注册，二选一不要混。
- 排查引脚配置：`gpio_dump_io_configuration(stdout, mask)`，输出里 `**RESERVED**` 表示脚被 flash/PSRAM 占用。

## UART（driver/uart.h，3 个控制器）

顺序：装驱动 → 配参数 → 配引脚 → 收发。

- `uart_driver_install(port, rx_buf, tx_buf, queue_size, &queue, flags)`
- `uart_param_config(port, &uart_config_t{baud_rate, data_bits, parity, stop_bits, flow_ctrl, ...})`
- `uart_set_pin(port, tx, rx, rts, cts, UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE)`
- 发送 `uart_write_bytes(port, data, len)`；接收 `uart_read_bytes(port, buf, len, timeout_ticks)`，先 `uart_get_buffered_data_len()` 查可读字节数；`uart_flush()` 清接收缓冲。
- UART0 默认脚 GPIO43/44 是控制台；业务串口优先用 UART1/UART2 映射到空闲 GPIO，不要抢控制台。

## LEDC PWM（driver/ledc.h，8 通道，仅低速模式）

S3 的 LEDC **只有低速模式**（`LEDC_LOW_SPEED_MODE`），没有经典 ESP32 的高速模式，写 `LEDC_HIGH_SPEED_MODE` 是错的。

- 先配定时器 `ledc_timer_config(&ledc_timer_config_t{speed_mode, timer_num, freq_hz, duty_resolution, clk_cfg})`，再配通道 `ledc_channel_config(&ledc_channel_config_t{gpio_num, speed_mode, channel, timer_sel, duty, hpoint})`。
- 改占空比：`ledc_set_duty()` 后必须 `ledc_update_duty()` 才生效（下一个 PWM 周期）；多任务改同一通道用线程安全的 `ledc_set_duty_and_update()`。
- 频率与分辨率互斥：5kHz 时最高 13 位分辨率（官方文档示例）；`ledc_find_suitable_duty_resolution()` 可算上限。
- 渐变：`ledc_fade_func_install()` + `ledc_set_fade_with_time()` + `ledc_fade_start()`。
- 坑：定时器用最大分辨率时占空比不能设满量程 `(2**duty_resolution)`，硬件计数器溢出（官方文档明示）。

## ADC（esp_adc/adc_oneshot.h，新驱动）

- 建单元：`adc_oneshot_new_unit(&adc_oneshot_unit_init_cfg_t{unit_id, ulp_mode}, &handle)`；配通道 `adc_oneshot_config_channel(handle, channel, &adc_oneshot_chan_cfg_t{atten, bitwidth})`；读数 `adc_oneshot_read(handle, channel, &raw)`。
- 通道映射：ADC1_CH0–9 = GPIO1–10，ADC2_CH0–9 = GPIO11–20。默认 12 位。
- 衰减 `ADC_ATTEN_DB_0/2_5/6/12`（旧代码里的 `ADC_ATTEN_DB_11` 是旧命名，量程口径以已安装头文件为准）。
- **ADC2 与 Wi-Fi 共用**：`adc_oneshot_read()` 有互斥保护，但 Wi-Fi 占用时可能返回 `ESP_ERR_TIMEOUT` 且读数无效；返回值必须检查。Wi-Fi 工程优先 ADC1。
- 要电压值走校准驱动（adc_cali），不要拿 raw 值按 1100mV 参考电压硬算——实际 Vref 在 1000–1200mV 间漂移。

## I2C（driver/i2c_master.h，新驱动，2 个控制器）

总线-设备两层模型：

- 建总线 `i2c_new_master_bus(&i2c_master_bus_config_t{i2c_port, sda_io_num, scl_io_num, clk_source, glitch_ignore_cnt}, &bus_handle)`；加设备 `i2c_master_bus_add_device(bus, &i2c_device_config_t{dev_addr_length, device_address, scl_speed_hz}, &dev_handle)`。
- 传输：`i2c_master_transmit(dev, data, len, timeout_ms)`、`i2c_master_receive()`、`i2c_master_transmit_receive()`；探测地址 `i2c_master_probe()`。
- `device_address` 传 7 位地址本身，不要左移拼读写位。
- SCL 最高 400kHz（Fast-mode）；上拉电阻官方推荐 2–5kΩ（示例范围），内部上拉不够强，高速时必须外接。
- legacy 驱动（`i2c_param_config` + `i2c_master_cmd_link_create` 一套）不要与新驱动混用在同一总线。

## SPI 主机（driver/spi_master.h）

总线-设备两层模型，S3 可用 SPI2/SPI3（SPI0/1 是 flash/PSRAM 的，驱动不支持）：

- 建总线 `spi_bus_initialize(host, &spi_bus_config_t{mosi_io_num, miso_io_num, sclk_io_num, max_transfer_sz}, SPI_DMA_CH_AUTO)`；加设备 `spi_bus_add_device(host, &spi_device_interface_config_t{clock_speed_hz, mode, spics_io_num, queue_size}, &handle)`。
- 传输：`spi_device_polling_transmit(handle, &spi_transaction_t{length, tx_buffer, rx_buffer})`（忙等，短传输）；`spi_device_transmit()`（中断驱动，长传输）。`length` 单位是**位**不是字节。
- CS 由驱动自动管理（配了 `spics_io_num` 就不要再手动拉 CS）。
- 引脚可任意映射，但走 IO MUX 的原生脚能跑更高时钟；高速（>26MHz 量级）前先查官方文档的引脚与时序说明，不要凭经验承诺速率。

## 通用

- 错误处理：驱动函数返回 `esp_err_t`，初始化路径用 `ESP_ERROR_CHECK()` 包裹，不要吞返回值。
- 日志：`ESP_LOGI(TAG, ...)`（esp_log.h）；控制台走 UART0 还是 USB Serial/JTAG 由 menuconfig 决定。
- 延时：任务里用 `vTaskDelay(pdMS_TO_TICKS(ms))`，不要忙等空转；微秒级忙等用 `esp_rom_delay_us()` 并注明阻塞。

## 来源

- ESP-IDF 编程指南 ESP32-S3：GPIO / UART / LEDC / ADC / I2C / SPI Master 各页。https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/
- ADC2 与 Wi-Fi 共用、读数可能超时：ESP-IDF ADC oneshot 驱动页 Hardware Limitations。https://docs.espressif.com/projects/esp-idf/en/v5.1.2/esp32s3/api-reference/peripherals/adc_oneshot.html

核实日期 2026-12-26（编程指南 stable 为 v6.1.1）。函数签名细节以已安装 IDF 头文件为准。
