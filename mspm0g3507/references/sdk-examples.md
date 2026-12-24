# SDK 官方例程清单（外设 → DriverLib / 例程目录）

MSPM0 SDK 安装后，例程一般位于 `examples/<device-family>/<peripheral>/`（如 `examples/nortos/...` 或按外设分类）；DriverLib 头文件位于 `source/ti/driverlib/m0p/`；API 文档随 SDK 本地生成。

> 边界：例程路径按 SDK 通用目录结构给出；实际目录名、函数名以开发机上安装的 SDK release 内文档为准。函数名、枚举参数跨版本可能调整，不要凭本表直接写配置代码。

| 外设 | DriverLib 前缀 / 头文件 | SDK 例程目录关键词 | 备注 |
|---|---|---|---|
| GPIO | DL_GPIO | GPIO | 输入/输出/中断/唤醒 |
| UART | DL_UART, DL_UART_MAIN | UART, UART_DMA | 4 路 UART；含 DMA 变体 |
| I2C | DL_I2C | I2C | 2 路 I2C，主/从 |
| SPI | DL_SPI | SPI | 2 路 SPI |
| CAN-FD (MCAN) | DL_MCAN | MCAN | 配套 MCAN 入门手册 SLAAET4A |
| ADC12 | DL_ADC12 | ADC, ADC12 | 2 路 12 位 4Msps ADC |
| DAC | DL_DAC | DAC | 12 位 1Msps DAC |
| 比较器 COMP | DL_COMP | COMP | 3 路高速比较器 |
| 运放 OPA | DL_OPA | OPA | 2 路可编程增益零漂移运放 |
| 通用放大器 GPAMP | DL_GPAMP | GPAMP | 1 路通用放大器 |
| 定时器 TIMG/TIMA | DL_TIMER, DL_TIMER_* | TIMG, TIMA | 通用定时器 / 高级控制定时器 |
| RTC | DL_RTC | RTC | 日历 / 报警模式 |
| DMA | DL_DMA | DMA | 7 通道 DMA |
| CRC | DL_CRC | CRC | CRC-16 / CRC-32 |
| TRNG | DL_TRNG | TRNG | 真随机数 |
| AES | DL_AES | AES | 128/256 位 |
| SYSCTL | DL_SYSCTL | SYSCTL | 时钟、复位、电源域 |
| WWDT | DL_WWDT | WWDT | 窗口看门狗 |

**核对方法（必做）**：在本机 SDK 目录 `examples` 下按上表关键词搜文件夹；打开任一例程 `.c`，对照 `driverlib` 头文件确认函数名与当前 SDK 版本一致。

已核实存在的 LP-MSPM0G3507 示例（路径形态见 `sysconfig-workflow.md`）：`empty`、`gpio_toggle_output`、`adc12_single_conversion`、`timx_timer_mode_pwm_edge_sleep`、`dma_block_transfer`、`uart_echo_interrupts`、`wwdt_window_mode_periodic_reset`、`demos/out_of_box`。

## 来源

- liz 提供的补充资料包（2026-12-24 整理，来源标注为 TI 官方 Datasheet SLASEX6 / ZHCSSC4C Rev. C、MSPM0 SDK 通用目录结构）；本机未安装 SDK，路径为通用结构，待开发机核对后回填实际目录名与 SDK 版本
