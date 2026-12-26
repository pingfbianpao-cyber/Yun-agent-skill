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

## Wi-Fi（esp_wifi.h / esp_netif.h / esp_event.h，STA/AP）

S3 的 Wi-Fi 是 **2.4GHz 802.11b/g/n**，没有 5GHz、没有 Wi-Fi 6（802.11ax），不要按 C6 的口径写。STA、AP、STA+AP 共存三种模式（`WIFI_MODE_STA`/`WIFI_MODE_AP`/`WIFI_MODE_APSTA`）。

初始化顺序（官方 Station/AP General Scenario）：

1. `nvs_flash_init()`——Wi-Fi 配置与校准数据存 NVS，漏了这步后面会报 NVS 相关错误；返回 `ESP_ERR_NVS_NO_FREE_PAGES`/`ESP_ERR_NVS_NEW_VERSION_FOUND` 时 `nvs_flash_erase()` 后重试。
2. `esp_netif_init()` 建 LwIP 核心；`esp_event_loop_create_default()` 建默认事件循环（Wi-Fi/IP 事件都投递到这里）。
3. `esp_netif_create_default_wifi_sta()` 和/或 `esp_netif_create_default_wifi_ap()` 建默认网卡实例。
4. `wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT(); esp_wifi_init(&cfg)`——必须用宏初始化，不要手填结构体（`magic` 字段必须是 `WIFI_INIT_CONFIG_MAGIC`）；这是所有其他 Wi-Fi API 的前置。
5. `esp_event_handler_register(WIFI_EVENT, ESP_EVENT_ANY_ID, handler, NULL)` 与 `esp_event_handler_register(IP_EVENT, IP_EVENT_STA_GOT_IP, handler, NULL)` 注册事件回调（AP 模式另关注站点接入/离开事件，如 `WIFI_EVENT_AP_STACONNECTED`/`WIFI_EVENT_AP_STADISCONNECTED`，事件名以已安装版本头文件为准）。
6. `esp_wifi_set_mode()` 设模式；`esp_wifi_set_config(WIFI_IF_STA, &wifi_config_t{.sta = {ssid, password, ...}})` 写 STA 配置（AP 用 `WIFI_IF_AP` + `.ap` 字段：ssid/password/channel/max_connection/authmode）；`esp_wifi_start()` 启动。
7. STA 在收到 `WIFI_EVENT_STA_START` 后调 `esp_wifi_connect()`；**拿到 `IP_EVENT_STA_GOT_IP` 才算联网完成**，socket/HTTP/MQTT 必须等这个事件，`WIFI_EVENT_STA_CONNECTED` 只是关联上 AP、DHCP 还没给地址。
8. 断线 `WIFI_EVENT_STA_DISCONNECTED`：区分主动 `esp_wifi_disconnect()` 与意外断开，后者在回调里重调 `esp_wifi_connect()` 重连并重建 socket（LwIP 默认会 abort 旧 TCP 连接）。

其他要点：

- 国家码：默认国家信息不符合需求时 `esp_wifi_set_country()` 设置（决定可用信道集，如 12/13 信道开不开）；信道扫不到先查国家码，不要先怀疑天线。
- 省电：`esp_wifi_set_ps(WIFI_PS_MIN_MODEM)`（默认）/`WIFI_PS_MAX_MODEM`/`WIFI_PS_NONE`，`esp_wifi_init()` 之后调；MAX_MODEM 按 listen interval 醒来收 beacon，广播数据易丢，实时性要求高时用 NONE 并明说功耗代价。
- 配置结构体整体清零或先 get 再改（官方参数初始化纪律），0 表示默认值；Wi-Fi NVS 使能时 `esp_wifi_set_config()` 的配置会存 flash，重启后旧配置可能覆盖新代码里的值，排查「改了 SSID 不生效」先想这条。
- **ADC2 冲突**：Wi-Fi 运行时 ADC2（GPIO11–20）被共用，`adc_oneshot_read()` 可能返回 `ESP_ERR_TIMEOUT`，见 ADC 节与 pitfalls 第 7 条；模拟量优先 ADC1。
- 与 BLE 共存：Wi-Fi 与 BLE 共用一个 2.4GHz RF，靠时分复用（TDM）仲裁，同时用必须在 menuconfig 开软件共存（在 menuconfig 里找 Wireless Coexistence 相关项；菜单路径与宏名随 IDF 版本变化，以已安装版本的 menuconfig 实际项为准，不要照抄其他版本的宏名），不开会出现一方饿死/吞吐骤降。共存时把 Wi-Fi 与蓝牙协议栈任务放不同核可改善性能（官方建议）。
- sdkconfig：Wi-Fi 相关项在 menuconfig 的 Wi-Fi 节（如 `CONFIG_ESP_WIFI_STA_DISCONNECTED_PM_ENABLE` 断开状态省电）；改 sdkconfig.defaults 后删 sdkconfig 重新生成，不要手改 sdkconfig（见 idf-workflow 纪律）。

## BLE（仅 BLE 5.0，无经典蓝牙）

**S3 只有 Bluetooth LE 5.0（含 Bluetooth Mesh、Coded PHY 长距离、2M PHY、扩展广播），没有经典蓝牙 BR/EDR。** A2DP 音频、SPP 串口、HFP 这些经典蓝牙 profile 在 S3 上不存在，需求里出现就明说换经典 ESP32，不要写 `esp_a2dp_*`/`esp_spp_*` 一类 API 蒙混。

两条主机栈，menuconfig 里二选一（Component config → Bluetooth，先开 `CONFIG_BT_ENABLED`）：

- **NimBLE**（`CONFIG_BT_NIMBLE_ENABLED`）：BLE only，官方推荐、省内存，本 skill 默认轨。API 是 Apache NimBLE 原生风格（`ble_gap_*`/`ble_gatts_*`）。
- **Bluedroid**（`CONFIG_BT_BLUEDROID_ENABLED`）：双模栈，在 S3 上也只能跑 BLE；API 是乐鑫封装风格（`esp_ble_gap_*`/`esp_ble_gatts_*`）。已有 Bluedroid 代码或要用 BluFi/BLE Mesh 乐鑫组件时才选；新工程默认 NimBLE。

NimBLE 初始化顺序（官方 NimBLE 编程序列 + BLE 入门教程）：

1. `nvs_flash_init()`——控制器初始化要用 NVS 存配置/绑定信息，漏了起不来。
2. `nimble_port_init()` 初始化主机与控制器（v5 起一步完成；旧版教程里的 `esp_nimble_hci_and_controller_init()` 是 v4 时代写法，不要混用）。
3. 设回调：`ble_hs_cfg.reset_cb`、`ble_hs_cfg.sync_cb`、`ble_hs_cfg.store_status_cb = ble_store_util_status_rr`，然后 `ble_store_config_init()`；GAP/GATT 基础服务 `ble_svc_gap_init()`、`ble_svc_gatt_init()`，设备名 `ble_svc_gap_device_name_set(name)`（服务初始化函数名与签名以已安装版本 NimBLE 头文件为准，不同版本可能增减）。
4. `nimble_port_freertos_init(host_task)` 起主机任务，任务里调 `nimble_port_run()`（阻塞，返回即栈停止，随后 `nimble_port_freertos_deinit()`）。
5. **广播/扫描/连接只能在 `sync_cb` 触发后做**（主机与控制器同步完成）；在 `app_main` 里直接 `ble_gap_adv_start()` 是常见错误。
6. 广播：填 `struct ble_hs_adv_fields`（flags 含 `BLE_HS_ADV_F_DISC_GEN | BLE_HS_ADV_F_BREDR_UNSUP`、name/name_len/name_is_complete，字段的 is_present/len 不设等于没填），`ble_gap_adv_set_fields(&fields)` 后 `ble_gap_adv_start(BLE_OWN_ADDR_PUBLIC, NULL, BLE_HS_FOREVER, &adv_params, gap_event_handler, NULL)`；`adv_params.conn_mode`/`disc_mode` 决定可连接/可发现。传统广播包上限 31 字节（扫描响应再 31），名字+UUID 超了先砍名字或用扩展广播，不要硬塞。
7. 断开后广播自动停止，要继续被发现必须在 GAP 事件回调里重新 `ble_gap_adv_start()`。

Bluedroid 只给入口（不展开）：`esp_bt_controller_config_t cfg = BT_CONTROLLER_INIT_CONFIG_DEFAULT(); esp_bt_controller_init(&cfg)` → `esp_bt_controller_enable(ESP_BT_MODE_BLE)` → `esp_bluedroid_init()` → `esp_bluedroid_enable()`，之后用 `esp_ble_gap_register_callback()`/`esp_ble_gap_config_adv_data()`/`esp_ble_gap_start_advertising()` 一套；停用顺序反过来（`esp_bluedroid_disable/deinit` → `esp_bt_controller_disable/deinit`）。细节查官方 Bluedroid GAP API 页，不要凭 NimBLE 经验类推。

共存与功耗：与 Wi-Fi 同时用见 Wi-Fi 节共存条（软件共存开关必开）；BLE 扫描/广播间隔直接决定功耗，配方里写明间隔数值与单位（广播间隔单位 0.625ms，`BLE_GAP_ADV_ITVL_MS()` 宏换算），不要写「低功耗广播」这种没数字的话。

## 通用

- 错误处理：驱动函数返回 `esp_err_t`，初始化路径用 `ESP_ERROR_CHECK()` 包裹，不要吞返回值。
- 日志：`ESP_LOGI(TAG, ...)`（esp_log.h）；控制台走 UART0 还是 USB Serial/JTAG 由 menuconfig 决定。
- 延时：任务里用 `vTaskDelay(pdMS_TO_TICKS(ms))`，不要忙等空转；微秒级忙等用 `esp_rom_delay_us()` 并注明阻塞。

## 来源

- ESP-IDF 编程指南 ESP32-S3：GPIO / UART / LEDC / ADC / I2C / SPI Master 各页。https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/
- ADC2 与 Wi-Fi 共用、读数可能超时：ESP-IDF ADC oneshot 驱动页 Hardware Limitations。https://docs.espressif.com/projects/esp-idf/en/v5.1.2/esp32s3/api-reference/peripherals/adc_oneshot.html
- Wi-Fi 特性（802.11b/g/n、STA/AP/共存模式、Modem-sleep）、事件语义（STA_START/STA_CONNECTED/STA_DISCONNECTED/IP_EVENT_STA_GOT_IP）：ESP-IDF 编程指南 ESP32-S3 Wi-Fi Driver Overview。https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/wifi-driver/overview.html
- Wi-Fi 初始化/配置/启动/连接顺序、国家码、扫描：同指南 Station Scenarios。https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/wifi-driver/station-scenarios.html
- `esp_wifi_init` 必须最先调且用 `WIFI_INIT_CONFIG_DEFAULT`、`esp_wifi_set_mode/start/connect/set_ps`（默认 `WIFI_PS_MIN_MODEM`）：ESP-IDF Wi-Fi API 参考。https://docs.espressif.com/projects/esp-idf/en/release-v5.1/esp32s3/api-reference/network/esp_wifi.html
- 默认事件循环与 `esp_event_handler_register`：ESP-IDF Event Loop Library。https://docs.espressif.com/projects/esp-idf/en/v5.2-beta2/esp32s3/api-reference/system/esp_event.html
- S3 仅 2.4GHz Wi-Fi + Bluetooth 5 (LE)、无经典蓝牙、Wi-Fi/BLE 内部共存机制：ESP32-S3 数据手册 v2.2。https://documentation.espressif.com/esp32-s3_datasheet_en.pdf
- NimBLE 编程序列（nvs_flash_init → nimble_port_init → 回调配置 → nimble_port_freertos_init）：ESP-IDF NimBLE-based Host APIs。https://docs.espressif.com/projects/esp-idf/en/v5.3/esp32s3/api-reference/bluetooth/nimble/index.html
- NimBLE 广播（sync_cb 后启动、`ble_gap_adv_start`、广播间隔单位）：ESP-IDF BLE 入门教程 Device Discovery / Connection。https://docs.espressif.com/projects/esp-idf/en/release-v5.0/esp32s3/api-guides/ble/get-started/ble-device-discovery.html
- 栈选择开关（`CONFIG_BT_ENABLED`、`CONFIG_BT_NIMBLE_ENABLED` 官方推荐 BLE only 省内存、`CONFIG_BT_BLUEDROID_ENABLED` 双模）：ESP-IDF 配置项参考 ESP32-S3。https://docs.espressif.com/projects/esp-idf/en/v5.5.2/esp32s3/api-reference/kconfig-reference.html
- Bluedroid GAP 入口 API（`esp_ble_gap_register_callback/config_adv_data/start_advertising`）：ESP-IDF GAP API。https://docs.espressif.com/projects/esp-idf/en/v4.4.2/esp32s3/api-reference/bluetooth/esp_gap_ble.html
- 控制器 init/enable 与停用顺序：ESP-IDF Controller & HCI API。https://documentation.espressif.com/projects/esp-idf/zh_CN/v5.4.3/esp32s3/api-reference/bluetooth/controller_vhci.html
- Wi-Fi/BLE 共存（单 RF 时分复用、软件共存开关必开、任务分核建议）：ESP-IDF RF Coexistence。https://docs.espressif.com/projects/esp-idf/en/v5.0/esp32s3/api-guides/coexist.html

核实日期 2026-12-26（编程指南 stable 为 v6.1.1）。函数签名细节以已安装 IDF 头文件为准。
