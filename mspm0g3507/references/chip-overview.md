# MSPM0G3507 芯片概览

## 规格

- 内核：Arm Cortex-M0+（带 MPU），最高 80MHz
- Flash：128KB（带 ECC）；SRAM：32KB（硬件奇偶校验）。注意同系列 G3505 为 32KB/16KB、G3506 为 64KB/32KB，不要把家族「up to」值安到 3507 头上
- 供电：1.62–3.6V
- 温度：看订货后缀——T 版 −40~+105°C，S/Q 版 −40~+125°C，不要笼统说 125°C
- 封装（均为 0.5mm 间距）：64 引脚 LQFP（PM）、48 LQFP（PT）、48 VQFN（RGZ）、32 VQFN（RHB）、28 VSSOP（28DGS）；最多 60 GPIO 仅 64 引脚封装
- 低功耗（产品页典型值）：RUN 101µA/MHz、SLEEP 40µA/MHz、STOP 190µA @4MHz、STANDBY 1.5µA（32kHz LFXT，保留 RTC+SRAM+CPU 状态）、SHUTDOWN 80nA（IO 保持/唤醒）

## 外设清单

| 外设 | 数量与要点 |
|---|---|
| UART | ×4；UART0 支持 LIN/IrDA/DALI/智能卡/曼彻斯特；其余三个支持 STANDBY 低功耗运行。输入时钟上限 PD1 80MHz / PD0 40MHz，波特率上限 10MBaud（PD1）/ 5MBaud（PD0） |
| I2C | ×2，FM+ 1Mbit/s，SMBus/PMBus，STOP 唤醒；必须外接上拉，FM+ 推荐 2.2kΩ |
| SPI | ×2，其中一个最高 32Mbit/s |
| CAN | ×1，CAN 2.0 A/B + CAN-FD（MCAN，ISO 11898-1:2015）；需外接收发器 |
| ADC | ×2 同步采样 12 位 SAR，各 4Msps，最多 17 个外部通道（随封装）；硬件平均下 14 位有效 @250ksps；另有 10/8 位模式、最多 12 个转换缓冲；内置温度传感器 |
| DAC | ×1，12 位 1Msps，带输出缓冲 |
| 比较器 COMP | ×3，8 位参考 DAC，高速模式传播延迟 32ns，低功耗模式低至 1µA |
| 运放 OPA | ×2，零漂移斩波，0.5µV/°C，可编程增益最高 32×（增益级只在负端） |
| GPAMP | ×1，通用运放（外接 R/C 做缓冲/放大） |
| VREF | 共享，内部 1.4V 或 2.5V，或经 VREF+/VREF− 引脚外接；VREF 引脚需退耦电容。ADC/OPA/GPAMP/COMP/DAC 间有可编程模拟互连 |
| DMA | 7 通道 |
| MATHACL | 除法、开方、乘加、三角函数加速 |
| 定时器 | ×7，最多 22 路 PWM：TIMA0（16 位，4 CC，重复计数、死区、互补、故障输入）、TIMA1（16 位，2 CC，死区/互补/故障）、TIMG0/TIMG6/TIMG7/TIMG8（16 位，各 2 CC）、TIMG12（32 位，2 CC，无预分频）；其余带 8 位预分频。QEI/Hall 只在 TIMG8。TIMG0/TIMG8 支持 STANDBY 低功耗（PD0） |
| WWDT | ×2 窗口看门狗 |
| RTC | ×1，闹钟 + 日历 |
| 安全 | AES-128/256、CRC-16/32、TRNG |
| I/O 类型 | 2× 5V 容忍开漏（ODIO，即 PA0/PA1）、2× 高驱动 20mA（HDIO）、最多 5× 高速（HSIO，最高 40MHz）；普通/高速 IO 源/灌约 6mA 典型，总 IO 电流 < IVDD（80mA 典型） |

注意：硬件指南的 TIMG 通用表列了家族的 TIMG0–TIMG14，G3507 上只有上表 7 个定时器实例，不要引用不存在的实例。

## 时钟树

- **SYSOSC**：内部，工厂校准 32MHz（base）与 4MHz（low）；用户校准 24 或 16MHz。精度最高 ±1.2%；全温 base ±2.5%，外接 ROSC 引脚 100kΩ ±0.1%/25ppm 电阻做 FCL 可改善（FCL 电路误差 −40~85°C ±0.75%）
- **LFOSC**：内部 32.768kHz，±3%。**LFXT**：外部 32.768kHz 晶振。**HFXT**：外部 4–48MHz 晶振/谐振器。另有数字旁路输入 LFCLK_IN / HFCLK_IN，与各自晶振互斥
- **SYSPLL**：可编程，3 路输出（SYSPLLCLK0/1/2X），升 80MHz 靠它。TI 示例路径：SYSOSC 32MHz → SYSPLL → SYSPLLCLK2X = 80MHz → MCLK
- 分布时钟：**MCLK**（PD1 总线，源自 SYSOSC/LFCLK/HSCLK）；**CPUCLK** 源自 MCLK；**HSCLK** 源自 HFCLK 或 SYSPLL；**ULPCLK**（PD0 总线）**最高 40MHz**——MCLK=80MHz 时必须分频（如 /2）；**MFCLK / MFPCLK** 固定 4MHz；**LFCLK** 32kHz
- **80MHz 条件**：SYSPLL（SYSOSC 本身最高 32MHz）+ **2 个 Flash 等待状态**。等待状态上限：0 WS ≤24MHz，1 WS ≤48MHz，2 WS ≤80MHz。在 SysConfig 时钟树里配，不要手写 PLL 寄存器序列（分频公式未在本 skill 核实）
- CLK_OUT 可选源：SYSPLLCLK1、HFCLK、SYSOSC、ULPCLK、MFCLK、LFCLK，分频 /1–/128

## 特殊引脚（分配前必查）

- **PA0 / PA1**：仅有的两个 5V 容忍开漏引脚；PA0=I2C0_SDA、PA1=I2C0_SCL（也是 BSL 的 I2C 引脚）。开漏输出高电平**必须外接上拉**（作 UART 用也一样），上拉可到 5V；建议串 ≥250Ω（270Ω）限流。其余引脚不耐 5V，绝不把普通引脚上拉到 5V
- **PA18**：默认 BSL 触发脚，高电平有效——平时必须下拉，否则复位后进 BSL；可在 NONMAIN 配置里改映射
- **PA19 / PA20**：SWDIO（内部上拉）/ SWCLK（内部下拉），无需外接电阻；只有 2 线 SWD。占用等于放弃在线调试
- **PA10 / PA11**：UART0 TX/RX，也是 BSL 串口；LP-MSPM0G3507 上可经跳线接 XDS110 回传串口
- **NRST**：低有效，**无内部上拉**，必须外部上拉否则不启动；推荐 47kΩ 上拉 + 10nF 到 VSS（清单允许 10–100nF）。低脉冲 <1s 为 BOOTRST，>1s 为 POR
- **VCORE**：只接 470nF 到 VSS，绝不供电、不带负载（内部 1.35V 内核稳压器）
- **VDD 退耦**：10µF + 100nF 靠近引脚
- **ROSC**：只接 SYSOSC FCL 的 100kΩ 电阻到 VSS；不用 FCL 就悬空
- BSL（ROM）接口：UART0（PA10/PA11）与 I2C0（PA0/PA1）自动选择，BOOTRST 后由触发 GPIO 唤起

## 引脚复用要点（Datasheet Rev.C 表 6-2 核实）

模拟功能引脚：PINCM.PF 与 PINCM.PC 均设 0（SysConfig 自动处理，不要手写）。

- **时钟特殊脚**：PA2=ROSC、PA3=LFXIN、PA4=LFXOUT/LFCLK_IN、PA5=HFXIN、PA6=HFXOUT/HFCLK_IN
- **CAN**：CAN_TX 可选 PA12 / PA26，CAN_RX 可选 PA13 / PA27（数字复用，非固定脚；需外接收发器）
- **DAC**：DAC_OUT = PA15（与 A1_0、OPA0_IN2+、OPA1_IN2+、COMP0_IN3+、COMP1_IN3+ 同脚，互斥）
- **OPA0**：IN0±=PA26/PA27、IN1±=PA25/PA24、IN2+=PA15、OUT=PA22
- **OPA1**：IN0±=PB19/PB20、IN1±=PA18/PA17、IN2+=PA15、OUT=PA16
- **GPAMP**：IN+=PA26、IN−=PA18、OUT=PA22（与 OPA0_OUT 同脚）
- **COMP0**：IN0±=PA26/PA27、IN1±=PA18/PA17、IN2±=PA14/PA13、IN3+=PA15；OUT 可选 PA10/PA11/PB23
- **COMP1**：IN0±=PB26/PB27、IN1±=PB24/PA23、IN2±=PB18/PB17、IN3+=PA15；OUT 可选 PA3/PB8/PB10
- **COMP2**：IN0±=PB21/PB22、IN1±=PB19/PA21；OUT 可选 PA16/PB19/PB27
- **VREF**：VREF+=PA23、VREF−=PA21
- **ADC0 通道**：A0_0=PA27、A0_1=PA26、A0_2=PA25、A0_3=PA24、A0_4=PB25、A0_5=PB24、A0_6=PB20、A0_7=PA22、A0_12=PA14（64 脚封装全有；小封装 PB25/PB24/PB20 可能不存在，以表 6-2 封装列为准）
- **ADC1 通道**：A1_0=PA15、A1_1=PA16、A1_2=PA17、A1_3=PA18、A1_4=PB17、A1_5=PB18、A1_6=PB19、A1_7=PA21
- 高驱动脚：PA10、PA11、PA28、PA31；高速脚含 PA12–PA14、PA19 等（表 6-2 IO 结构列）

仍未逐脚核实：PA28–PA31、PB20–PB27 的全部数字复用组合与各封装引脚号——分配时查 Datasheet 表 6-2 或 SysConfig 引脚视图，不要凭记忆写。

## PA7–PA9、PB0–PB19 完整数字复用表（Datasheet 表 6-2）

引脚号列：64 LQFP / 48 LQFP·VQFN / 32 VQFN / 28 VSSOP；「–」表示该封装无此引脚。方括号为 PINCM 复用序号（对应 PINCM 寄存器选择项，具体使能在 SysConfig 或 DriverLib 引脚配置中选择）。模拟信号为模拟外设专用连接，数字复用不可同时占用。

> 边界：本表是**芯片引脚复用**（某引脚能配成什么外设功能），**不等于天猛星板级连接**——板上 LED/按键/串口实际接到哪颗芯片引脚，仍以天猛星原理图或实测为准，禁止用 LaunchPad 映射顶替。

### PA7、PA8、PA9

| PINCM | 引脚 | 模拟信号 | 数字复用功能 | 64LQFP | 48 | 32 | 28 | IO 结构 |
|---|---|---|---|---|---|---|---|---|
| 14 | PA7 | — | COMP0_OUT [2] / CLK_OUT [3] / TIMG8_C0 [4] / TIMA0_C2 [5] / TIMG8_IDX [6] / TIMG7_C1 [7] / TIMA0_C1 [8] | 49 | 13 | 11 | – | 标准 |
| 19 | PA8 | — | UART1_TX [2] / SPI0_CS0 [3] / UART0_RTS [4] / TIMA0_C0 [5] / TIMA1_C0N [6] | 54 | 16 | 12 | – | 标准 |
| 20 | PA9 | — | UART1_RX [2] / SPI0_PICO [3] / UART0_CTS [4] / TIMA0_C1 [5] / RTC_OUT [6] / TIMA0_C0N [7] / TIMA1_C1N [8] / CLK_OUT [9] | 55 | 17 | 13 | 14 | 高速 |

### PB 口（PB0–PB19）

| PINCM | 引脚 | 模拟信号 | 数字复用功能 | 64LQFP | 48 | 32 | 28 | IO 结构 |
|---|---|---|---|---|---|---|---|---|
| 12 | PB0 | — | UART0_TX [2] / SPI1_CS2 [3] / TIMA1_C0 [4] / TIMA0_C2 [5] | 47 | – | – | – | 标准 |
| 13 | PB1 | — | UART0_RX [2] / SPI1_CS3 [3] / TIMA1_C1 [4] / TIMA0_C2N [5] | 48 | – | – | – | 标准 |
| 15 | PB2 | — | UART3_TX [2] / UART2_CTS [3] / I2C1_SCL [4] / TIMA0_C3 [5] / UART1_CTS [6] / TIMG6_C0 [7] / TIMA1_C0 [8] | 50 | 14 | – | – | 标准 |
| 16 | PB3 | — | UART3_RX [2] / UART2_RTS [3] / I2C1_SDA [4] / TIMA0_C3N [5] / UART1_RTS [6] / TIMG6_C1 [7] / TIMA1_C1 [8] | 51 | 15 | – | – | 标准 |
| 17 | PB4 | — | UART1_TX [2] / UART3_CTS [3] / TIMA1_C0 [4] / TIMA0_C2 [5] / TIMA1_C0N [6] | 52 | – | – | – | 标准 |
| 18 | PB5 | — | UART1_RX [2] / UART3_RTS [3] / TIMA1_C1 [4] / TIMA0_C2N [5] / TIMA1_C1N [6] | 53 | – | – | – | 标准 |
| 23 | PB6 | — | UART1_TX [2] / SPI1_CS0 [3] / SPI0_CS1 [4] / TIMG8_C0 [5] / UART2_CTS [6] / TIMG6_C0 [7] / TIMA1_C0N [8] | 58 | 20 | – | – | 标准 |
| 24 | PB7 | — | UART1_RX [2] / SPI1_POCI [3] / SPI0_CS2 [4] / TIMG8_C1 [5] / UART2_RTS [6] / TIMG6_C1 [7] / TIMA1_C1N [8] | 59 | 21 | – | – | 标准 |
| 25 | PB8 | — | UART1_CTS [2] / SPI1_PICO [3] / TIMA0_C0 [4] / COMP1_OUT [5] | 60 | 22 | – | – | 标准 |
| 26 | PB9 | — | UART1_RTS [2] / SPI1_SCK [3] / TIMA0_C1 [4] / TIMA0_C0N [5] | 61 | 23 | – | – | 标准 |
| 27 | PB10 | — | TIMG0_C0 [2] / TIMG8_C0 [3] / COMP1_OUT [4] / TIMG6_C0 [5] | 62 | – | – | – | 标准 |
| 28 | PB11 | — | TIMG0_C1 [2] / TIMG8_C1 [3] / CLK_OUT [4] / TIMG6_C1 [5] | 63 | – | – | – | 标准 |
| 29 | PB12 | — | UART3_TX [2] / TIMA0_C2 [3] / TIMA_FAL1 [4] / TIMA0_C1 [5] | 64 | – | – | – | 标准 |
| 30 | PB13 | — | UART3_RX [2] / TIMA0_C3 [3] / TIMG12_C0 [4] / TIMA0_C1N [5] | 1 | – | – | – | 标准 |
| 31 | PB14 | — | SPI1_CS3 [2] / SPI1_POCI [3] / SPI0_CS3 [4] / TIMG12_C1 [5] / TIMG8_IDX [6] / TIMA0_C0 [7] | 2 | 24 | – | – | 标准 |
| 32 | PB15 | — | UART2_TX [2] / SPI1_PICO [3] / UART3_CTS [4] / TIMG8_C0 [5] / TIMG7_C0 [6] | 3 | 25 | – | – | 标准 |
| 33 | PB16 | — | UART2_RX [2] / SPI1_SCK [3] / UART3_RTS [4] / TIMG8_C1 [5] / TIMG7_C1 [6] | 4 | 26 | – | – | 标准 |
| 43 | PB17 | A1_4 / COMP1_IN2- | UART2_TX [2] / SPI0_PICO [3] / SPI1_CS1 [4] / TIMA1_C0 [5] / TIMA0_C2 [6] | 14 | 36 | – | – | 标准 |
| 44 | PB18 | A1_5 / COMP1_IN2+ | UART2_RX [2] / SPI0_SCK [3] / SPI1_CS2 [4] / TIMA1_C1 [5] / TIMA0_C2N [6] | 15 | 37 | – | – | 标准 |
| 45 | PB19 | A1_6 / COMP2_IN1+ / OPA1_IN0+ | COMP2_OUT [2] / SPI0_POCI [3] / TIMG8_C1 [4] / UART0_CTS [5] / TIMG7_C1 [6] | 16 | 38 | – | – | 标准 |

## 来源（TI 官方，2026-12-24 核实）

- 产品页：https://www.ti.com/product/MSPM0G3507
- 硬件开发指南 SLAAE76：https://www.ti.com/lit/pdf/slaae76
- TRM SLAU846：https://www.ti.com/lit/ug/slau846c/slau846c.pdf
- Bootloader SLAAE88：https://www.ti.com/lit/pdf/slaae88
- SDK 示例 README（LP-MSPM0G3507）：https://dev.ti.com/tirex/explore/content/mspm0_sdk_2_11_00_07/examples/nortos/LP_MSPM0G3507/msp_subsystems/can_to_i2c_controller_bridge/README.html
