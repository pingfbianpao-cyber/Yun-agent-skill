# ESP-IDF 工作流与工程纪律

## 工程结构（idf.py）

```
<工程>/
├── CMakeLists.txt            # 工程级，include($ENV{IDF_PATH}/tools/cmake/project.cmake)
├── sdkconfig                 # 生成物：menuconfig 的完整结果，不手改、不必入库
├── sdkconfig.defaults        # 可复现配置沉淀：只写与默认不同的选项，入库
├── partitions.csv            # 自定义分区表（用自定义分区时才有）
├── idf_component.yml         # 组件依赖声明（用组件管理器时才有）
├── managed_components/       # 组件管理器下载的依赖，生成物，不手改
├── main/
│   ├── CMakeLists.txt        # idf_component_register(SRCS ... INCLUDE_DIRS ...)
│   └── main.c                # void app_main(void) 入口
└── build/                    # 构建产物，生成物
```

常用命令：`idf.py set-target esp32s3`（新工程先定目标）、`idf.py menuconfig`、`idf.py build`、`idf.py -p <端口> flash monitor`、`idf.py fullclean`（改 target/大改配置后）。

## sdkconfig 纪律（本 skill 的核心对应关系）

- **`sdkconfig` 是生成物，不手改。** 改配置走 `idf.py menuconfig`；改完把与默认不同的选项抄进 `sdkconfig.defaults` 沉淀，换机器/删 sdkconfig 后构建能复现。手改 sdkconfig 的下场和手改 ti_msp_dl_config 一样：下次 menuconfig/fullclean 就没了，还查不出是谁改的。
- 交付配置清单时写**选项名 + 值**（如 `CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y`），不要贴整份 sdkconfig。
- `sdkconfig.defaults` 只放增量；把整份 sdkconfig 拷进去会在 IDF 升级时把旧默认值钉死。
- 改了 flash 大小/PSRAM/分区相关选项后要 `idf.py fullclean` 再构建，并确认分区表与实际 flash 容量匹配（模组型号决定，如 N8=8MB、N16=16MB，R8=8MB PSRAM，命名口径以模组数据手册为准）。

## 分区表要点

- 默认分区表（single app / OTA 双分区等）在 menuconfig 里选；自定义写 `partitions.csv` 并在 menuconfig 指定。
- OTA 升级需要双 app 分区 + otadata；不需要 OTA 的工程用单 app 分区能省 flash。
- 分区偏移/大小有对齐要求，改分区表后必须重新烧录全片（只烧 app 不生效），交付说明里要写清。

## 组件与依赖

- 官方组件走 ESP Component Registry：`idf.py add-dependency <组件>` 或手写 `idf_component.yml`，依赖下载到 `managed_components/`。
- **`managed_components/` 不手改**：改了下次拉取就被覆盖。要改第三方组件行为，优先用其配置选项；必须改源码时把组件拷进工程 `components/` 自行维护并注明来源与版本。
- 自己的代码放 `main/` 或 `components/<名字>/`，每个组件一份 `CMakeLists.txt` 用 `idf_component_register` 声明源文件与依赖（`REQUIRES`/`PRIV_REQUIRES`）。

## Arduino 备选轨边界

- arduino-esp32 是预编译的 ESP-IDF 库：**工程里的 sdkconfig 改了不生效**，menuconfig 里能改的选项（控制台走 USB、PSRAM 模式、分区等）在 Arduino 轨只能用 IDE 菜单提供的板级选项，或转 ESP-IDF / Arduino-as-component。
- Arduino 轨的入口是 `setup()`/`loop()`，引脚用 Arduino 编号/别名（如 DevKitC-1 的板载 LED 别名随板卡定义文件变化）；交付时注明走的是哪条轨，不要把 IDF 的 `app_main` 和 Arduino 的 `setup/loop` 混在一个工程里。
- 两条轨的引脚纪律相同：strapping/flash/USB 脚的约束是硬件的，与框架无关。

## 烧录与日志

- 串口下载：UART0（GPIO43/44）经 USB 转串口桥，esptool 靠 DTR/RTS 自动复位进下载模式（电路对 EN/GPIO0 的接法见 esptool 文档）；自动复位不可靠时手动按住 BOOT 复位。
- USB Serial/JTAG 下载：GPIO19/20 直连电脑 USB，不需要串口桥；控制台也走这条时 menuconfig 选 USB Serial/JTAG console。注意：应用把 GPIO19/20 改成普通 GPIO 后 USB 下载/日志同时失效，救砖要靠 UART0 或手动进下载模式。
- ROM 日志波特率 115200，打印在 UART0 与 USB Serial/JTAG（受 GPIO46 与 eFuse 控制，默认开）。

## 来源

- ESP-IDF 编程指南：Build System、Project Configuration（sdkconfig/sdkconfig.defaults）、Partition Tables、Component Manager。https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/
- esptool 文档 ESP32-S3 Boot Mode Selection。https://docs.espressif.com/projects/esptool/en/latest/esp32s3/advanced-topics/boot-mode-selection.html

核实日期 2026-12-26。idf.py 命令与选项随 IDF 版本演进，以已安装版本的 `idf.py --help` 为准。
