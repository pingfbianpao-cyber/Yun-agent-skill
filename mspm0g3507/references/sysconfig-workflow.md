# SysConfig 工作流与工具链

## 工具链

- **CCS**：v20 起为 Theia 架构（v12.8 是最后一版 Eclipse 架构）。CCS 是 TI 首选免费 IDE，集成 SysConfig 与 TI Resource Explorer；新建工程选器件/LaunchPad、编译器（TI Arm Clang 或 Arm GCC）、RTOS/No-RTOS，可选打开 SysConfig，Build 后 F5 调试
- **MSPM0 SDK**：含 DriverLib（源码 + 预编译库）、数百个示例、SysConfig 支持（全部 DriverLib 外设代码生成、时钟树、NONMAIN、安全、工程配置）、中间件（IQMath、EEPROM 仿真、电机控制、LIN、Modbus、USB、Edge AI 等）、FreeRTOS 内核 + DPL + TI POSIX、TI-Drivers。**不要写死「最新 SDK 版本」**，看已安装 SDK 的 release notes；API 以已安装头文件为准
- **SysConfig 独立版**：有独立安装包，也集成在 CCS 里，可手动集成进 IAR/Keil，或用 dev.ti.com 云端版。用 IAR/Keil/其他 IDE 时独立版是必需的；无 IDE 时独立版只能生成/评估代码，不能运行示例
- **Keil / IAR**：官方支持，DriverLib 以源码+预编译库形式提供。限制：Drivers/DriverLib 示例全平台支持，其他目录（demos/中间件/子系统）可能只有 CCS 版。Keil 需 Device Family Pack；手动集成 SysConfig：改 `<SDK>/tools/keil/syscfg.bat` 的 SYSCFG_PATH 并导入 `MSPM0_SDK_syscfg_menu_import.cfg`，且同一时间只能开一个 SysConfig GUI。已知问题：Keil 用 CMSIS-DAP 模式可能有连接问题（SDK FAQ）。IAR 集成走 `<SDK>/tools/iar/sysconfig_iar_setup.xml` + `MSPM0_SDK.custom_argvars`
- **调试**：2 线 SWD（PA19=SWDIO、PA20=SWCLK）。LP-MSPM0G3507 板载 XDS110，跳线 J101 15:16/13:14 接通调试、断开释放引脚；PA10/PA11 UART0 可接 XDS110 回传串口。XDS110 支持 SWD、BSL、MTB 跟踪、EnergyTrace，CCS/IAR/Keil 均可

## SysConfig 生成文件

- `.syscfg` 是可编辑的事实来源：类 JavaScript 脚本（`scripting.addModule("/ti/driverlib/...")`、`addInstance()`、`$name`、属性如 `targetBaudRate`、`enableFIFO`），带 `//@cliArgs --device ... --board /ti/boards/LP_MSPM0G3507 --rtos nortos` 元数据。在 CCS/IAR/Keil 里双击打开 SysConfig GUI，保存即重新生成
- 生成文件对：**`ti_msp_dl_config.c` / `ti_msp_dl_config.h`**，文件头写明 "DO NOT EDIT - This file is generated for the MSPM0G350X by the SysConfig tool"。**绝不手改**——改 `.syscfg` 重新生成。（TI-Drivers/FreeRTOS 示例生成的是 `ti_drivers_config.c/h`，同样不可手改，两条轨不要混）
- 入口：**`SYSCFG_DL_init()`**，在 `main()` 里 `#include "ti_msp_dl_config.h"` 后、使用外设前调用一次。它依次调 `SYSCFG_DL_initPower()`、`SYSCFG_DL_GPIO_init()`、各模块 `SYSCFG_DL_<NAME>_init()`（如 `SYSCFG_DL_UART_0_init()`、`SYSCFG_DL_PWM_0_init()`、`SYSCFG_DL_ADC12_0_init()`），某些配置还有 `SYSCFG_DL_saveConfiguration()/restoreConfiguration()`。生成函数带 `SYSCONFIG_WEAK`

## 宏命名规律（实例名由用户定，宏名随之变）

规律：**用户在 SysConfig 里给实例起的名字**（默认后缀 `0`，可改如 `LED_ERROR`、`TIMER_HEARTBEAT`）+ 后缀。已核实的形态：

- GPIO 组 `GPIO_LEDS`：`GPIO_LEDS_PORT`（如 `(GPIOB)`）、`GPIO_LEDS_USER_LED_1_PIN`（如 `(DL_GPIO_PIN_22)`）、`GPIO_LEDS_USER_LED_1_IOMUX`（如 `(IOMUX_PINCM50)`）；中断：`GPIO_SWITCHES_INT_IRQN`、`GPIO_SWITCHES_USER_SWITCH_1_IIDX`、`GPIO_SWITCHES_PORT`
- UART 实例 `UART_0`：`UART_0_INST`（=UART0）、`UART_0_INST_IRQHandler`、`UART_0_INST_INT_IRQN`、`UART_0_BAUD_RATE`、`UART_0_IBRD_<频率>_MHZ_<波特率>_BAUD`、`UART_0_FBRD_..._BAUD`；引脚宏形态 `GPIO_UART_0_IOMUX_TX/RX`
- 其他实例：`PWM_0_INST`、`TIMER_0_INST`、`ADC12_0_INST`、`I2C_0_INST`、`SPI_0_INST`、`WWDT0_INST`、`DMA_CH0_CHAN_ID`，各带 `_INST_INT_IRQN` / `_INST_IRQHandler`（适用时）；另有 `CPUCLK_FREQ`、`POWER_STARTUP_DELAY`

**纪律：永远不要猜宏名——读工程里实际生成的 `ti_msp_dl_config.h`。** 用户在 SysConfig 里改了实例名，宏名全变。还没有生成文件时用占位写法并标注「以生成文件为准」。

## 示例工程路径

- 形态：`<SDK>/examples/nortos/LP_MSPM0G3507/driverlib/<示例名>/`，下有各 IDE 子目录（`ticlang/`、`keil/` 已核实；`gcc/`、`iar/` 子目录名待核实）
- 已核实存在的示例：`empty`、`gpio_toggle_output`、`adc12_single_conversion`、`timx_timer_mode_pwm_edge_sleep`、`dma_block_transfer`、`uart_echo_interrupts`、`wwdt_window_mode_periodic_reset`、`demos/out_of_box`
- 空工程三种：`empty`（SysConfig + 预编译 DriverLib）、`empty_driverlib_src`（SysConfig + DriverLib 源码）、`empty_library`（无 SysConfig）
- FreeRTOS：SDK 含 FreeRTOS 内核 + DPL + POSIX；FAQ 确认基础 DriverLib FreeRTOS 示例支持 CCS/IAR/Keil；无 TI-RTOS 计划。TI-Drivers 的 FreeRTOS 示例（LP_MSPM0G3507）含 `empty_freertos`、`gpiointerrupt`、`uart_echo`、`uart_callback`、`adc_singlechannel`、`i2c_controller`、`spi_controller`。TI-Drivers 是更高层封装、代码更大，agent 生成代码默认走 DriverLib+SysConfig，用户明确要求才走 TI-Drivers/FreeRTOS

## 来源（TI 官方，2026-12-24 核实）

- SDK release notes：https://software-dl.ti.com/msp430/esd/MSPM0-SDK/2_09_00_01/release_notes_mspm0_sdk_2_09_00_01.html
- DriverLib API 指南（G1x0x/G3x0x）：https://software-dl.ti.com/msp430/esd/MSPM0-SDK/latest/docs/english/driverlib/mspm0g1x0x_g3x0x_api_guide/html/index.html
- CCS Theia 快速入门：https://dev.ti.com/tirex/content/mspm0_sdk_2_01_00_03/docs/english/quickstart_guides/doc_guide/doc_guide-srcs/quickstart_guide_ccs_theia.html
- SysConfig 指南：https://dev.ti.com/tirex/content/mspm0_sdk_1_10_00_05/docs/english/tools/sysconfig_guide/doc_guide/doc_guide-srcs/sysconfig_guide.html
- Keil 快速入门：https://dev.ti.com/tirex/content/mspm0_sdk_1_30_00_03/docs/english/quickstart_guides/doc_guide/doc_guide-srcs/quickstart_guide_keil.html
- 已知问题 FAQ：https://software-dl.ti.com/msp430/esd/MSPM0-SDK/2_04_00_06/docs/english/known_issues_faq/known_issues_faq_mspm0_sdk_2_04_00_06.html

## Keil 路线（liz 默认）细则

- 前置：Keil MDK + MSPM0 Device Family Pack（DFP）+ MSPM0 SDK + 独立 SysConfig 工具，四者版本按 SDK release notes 的验证组合对齐
- **天猛星官方手册的版本钉子**（立创入门手册 keil-beginner，2026-12-25 核实）：Keil MDK-Arm uVision **v5.38a 或更高 + Arm Clang v6.16+，但不能用 V5.41 及以上**（手册称实测发现，旧版走其网盘）；SysConfig **1.21.x**；MSPM0 SDK + MSPM0G 系列芯片包（DFP）。**但立创官方 PID 套件工程实际用 SysConfig 1.23.0+4000（成品工程 1.23.1+4034）+ SDK 2.04.00.06 + DFP 1.2.1 + Arm Clang V6.21（2026-12-25 工程元数据实测）**——手册 1.21.x 是旧钉子，以工程实测为准，不必降级。环境装不上/打不开先查这组版本组合，别先怀疑代码
- **天猛星工程创建流程**（手册 led/key/uart 各章一致）：把 SDK 里 G3507 空白工程 `empty` **复制到 SDK 根目录下**（不复制找不到文件，相对路径依赖）；Keil 打开后改三处路径——SysConfig 生成命令 `cmd.exe /C "$P../../tools/keil/syscfg.bat '$P' empty.syscfg"`（原为 `$P../../../../../../tools/...`）、头文件路径、链接器库 `../../source/ti/driverlib/lib/keil/m0p/mspm0g1x0x_g3x0x/driverlib.a`；编译无报错即骨架通。改配置时先在 Keil 里打开 `.syscfg` 并保持为主窗口，再从 Tools 菜单唤起 SysConfig GUI（没打开工程/`.cfg` 直接点会报错）；保存后回 Keil 编译自动更新 `ti_msp_dl_config.c/h`，没更新就手动把 SysConfig 里生成的 .c/.h 内容复制过来（手册 §3.5.5）
- **库的叫法**：手册与 SDK 全程是 DriverLib（`dl_gpio.h`、`DL_GPIO_setPins`、`driverlib.a`），立创没有封装 HAL 层；「HAL 库」是 STM32 叫法，MSPM0 对应物就是 DriverLib + SysConfig 生成初始化
- 改配置：Keil 里改不了 `.syscfg`。用独立 SysConfig 打开工程的 `.syscfg`，改完保存，工具重新生成 `ti_msp_dl_config.c/h`；生成输出目录在 SysConfig 里设置，指向 Keil 工程目录（或工程包含路径内），生成后回 Keil 确认这两个文件在工程里、路径正确、时间戳已更新，再编译
- 也可以把 SysConfig 集成进 Keil 菜单（改 `tools/keil/syscfg.bat` 的 SYSCFG_PATH + 导入 `MSPM0_SDK_syscfg_menu_import.cfg`），从 Keil 里唤起 GUI；同一时间只能开一个 SysConfig GUI
- SDK 示例 Keil 版在 `<SDK>/examples/.../keil/` 下打开 `.uvprojx`（RTOS 示例是 `.uvmpw` 工作区，用 Batch Build）；demos/中间件/子系统示例可能只有 CCS 版
- 调试：SWD（PA19/PA20）；Keil 用 CMSIS-DAP 模式可能有连接问题（SDK FAQ），连不上先换调试器模式/驱动再怀疑代码
- **没有 HAL 库**：MSPM0 官方库就是 DriverLib。不要写 STM32 HAL 风格代码（句柄、HAL_* 函数、MX_*_Init、弱回调）；初始化靠 `SYSCFG_DL_init()`，运行时靠 `DL_*` 函数
