# DriverLib 配方（API 名已核实）

命名规律：`DL_<模块>_<动词><对象>(<实例或端口>, ...)`；中断挂起查询 `DL_<模块>_getPendingInterrupt()` 返回 `DL_<模块>_IIDX_*`；ISR 名来自生成宏 `<NAME>_INST_IRQHandler`，GPIO 中断走 `GROUP1_IRQHandler` + `DL_Interrupt_getPendingGroup(DL_INTERRUPT_GROUP_1)`。DriverLib 不提供 ISR，用户自己写。

前提：外设初始化（时钟、引脚复用、波特率分频、PWM 周期等）由 SysConfig 生成的 `SYSCFG_DL_init()` 完成；下面只写运行时操作。宏名（`*_INST`/`*_PORT`/`*_PIN`）以工程实际 `ti_msp_dl_config.h` 为准，下文用默认实例名举例（示例）。

**API/字段核实顺序**（参考立创官方 skill mspm0-ccs 的核实纪律，原创表述）：① 工程现有 `.syscfg` + 生成的 `ti_msp_dl_config.h`（实例名/端口/引脚/中断号/通道宏以这里为准）→ ② 本 skill references 的已核实配方 → ③ 本机 SDK `examples/**/*.syscfg` 与对应 C 例程 → ④ SDK 模块元数据 `source/ti/driverlib/.meta/<MODULE>.syscfg.js`（.syscfg 字段与枚举查这里，不要猜）→ ⑤ 同器件/同封装/同 SDK 与工具版本的 SysConfig GUI 输出 → ⑥ 小片段 snippets。改完 `.syscfg` 要跑 SysConfig 校验或重编译；没法本地校验就明说未校验，不要报「成功」。不要编造器件/封装/版本元数据；不要把 SysConfig 的 warning 当干净通过汇报。

## main 骨架

```c
#include "ti_msp_dl_config.h"

int main(void)
{
    SYSCFG_DL_init();
    /* 需要中断的外设：先清挂起再使能（示例：UART_0） */
    NVIC_ClearPendingIRQ(UART_0_INST_INT_IRQN);
    NVIC_EnableIRQ(UART_0_INST_INT_IRQN);

    while (1) {
        /* 主循环 */
    }
}
```

中断使能用 CMSIS 的 `NVIC_EnableIRQ()` / `NVIC_ClearPendingIRQ()`，不是 DriverLib 函数。

## GPIO

已核实：`DL_GPIO_setPins`、`DL_GPIO_clearPins`、`DL_GPIO_togglePins`、`DL_GPIO_readPins`（返回掩码后的位，要与引脚宏做 `&`）、`DL_GPIO_writePins`、`DL_GPIO_writePinsVal`、`DL_GPIO_enableInterrupt`、`DL_GPIO_disableInterrupt`、`DL_GPIO_clearInterruptStatus`、`DL_GPIO_getPendingInterrupt`、`DL_GPIO_getEnabledInterruptStatus`、`DL_GPIO_initDigitalInput`、`DL_GPIO_initDigitalOutput`、`DL_GPIO_enableOutput`、`DL_GPIO_initPeripheralInputFunction`。

```c
/* 示例：翻转 LED（引脚宏以生成文件为准） */
DL_GPIO_togglePins(GPIO_LEDS_PORT, GPIO_LEDS_USER_LED_1_PIN);

/* 示例：读按键，低电平按下（假设上拉输入） */
if ((DL_GPIO_readPins(GPIO_SWITCHES_PORT, GPIO_SWITCHES_USER_SWITCH_1_PIN) &
        GPIO_SWITCHES_USER_SWITCH_1_PIN) == 0) {
    /* 按下 */
}
```

EXTI（GPIO 中断）：SysConfig 里给 GPIO 组开中断并选边沿；运行时 `DL_GPIO_enableInterrupt(PORT, PIN)`，ISR 写 `GROUP1_IRQHandler`，先 `DL_Interrupt_getPendingGroup(DL_INTERRUPT_GROUP_1)` 判断来源，再 `DL_GPIO_getPendingInterrupt(PORT)` 取具体引脚，最后 `DL_GPIO_clearInterruptStatus(PORT, PIN)`。

## UART

已核实（Main 命名）：`DL_UART_Main_transmitData`、`DL_UART_Main_receiveData`、`DL_UART_Main_fillTXFIFO`、`DL_UART_Main_isBusy`、`DL_UART_Main_getPendingInterrupt` + `DL_UART_MAIN_IIDX_RX/TX`。

⚠ 命名并存（SDK 2.04.00.06 官方 PID 工程实测，2026-12-25）：同一工程里初始化/收发用 Main 命名（`DL_UART_Main_init/transmitData/receiveData/enableInterrupt` 等），中断状态查询却用无 `_Main` 的 `DL_UART_getPendingInterrupt` + `DL_UART_IIDX_RX`——两套在同一 SDK 里分工并存，不是二选一。立创官方 skill 示例另有 `DL_UART_transmitDataBlocking(uart, byte)`（无 _Main 阻塞发送）。**用之前核对已安装 SDK 的 `dl_uart.h`，照头文件实际存在的写。** `DL_UART_transmitData`（无 _Main、非 Blocking）在官方工程未出现，仍未核实，不要写。

```c
/* 示例：阻塞发一个字节（等发送空闲） */
while (DL_UART_Main_isBusy(UART_0_INST)) { }
DL_UART_Main_transmitData(UART_0_INST, 'A');   /* 示例字节 */
```

中断接收 ISR 形态：

```c
void UART_0_INST_IRQHandler(void)
{
    switch (DL_UART_Main_getPendingInterrupt(UART_0_INST)) {
        case DL_UART_MAIN_IIDX_RX:
            /* uint8_t b = DL_UART_Main_receiveData(UART_0_INST); */
            break;
        default:
            break;
    }
}
```

波特率在 SysConfig 里填目标值生成分频宏，不要手算 IBRD/FBRD。波特率精度继承功能时钟精度：SYSOSC 派生时钟最高 ±1.2%（无 FCL 全温 ±2.5%），要求严的场合用 HFXT 或 FCL+ROSC。

## 定时器 PWM

已核实：TIMG 用 `DL_TimerG_startCounter`、`DL_TimerG_stopCounter`、`DL_TimerG_setCaptureCompareValue(inst, val, DL_TIMER_CC_0_INDEX)`、`DL_TimerG_getPendingInterrupt`、`DL_TimerG_isRunning`；TIMA 用 `DL_TimerA_setCaptureCompareValue`、`DL_TimerA_initPWMMode`、`DL_TimerA_setClockConfig`、`DL_TimerA_setCaptCompUpdateMethod`；通用 `DL_Timer_setCaptureCompareValue`、`DL_Timer_getCaptureCompareValue`、`DL_Timer_getLoadValue`、`DL_Timer_setLoadValue`、`DL_Timer_initPWMMode`。

周期/频率在 SysConfig 的 PWM 模块里配（时钟源、预分频、周期计数）；运行时只改比较值调占空比：

```c
/* 示例：占空比 = 比较值 / (周期计数+1)，具体极性看 SysConfig 配置 */
DL_TimerG_setCaptureCompareValue(PWM_0_INST, duty_counts, DL_TIMER_CC_0_INDEX);
```

`DL_TimerG_setLoadValue` 与 `DL_Timer_setLoadValue` 的区别未核实，需要改周期时先查已安装头文件。QEI/Hall 编码器接口只有 TIMG8 有。

## ADC12

已核实：`DL_ADC12_startConversion`、`DL_ADC12_enableConversions`（单次转换后每次要重新使能）、`DL_ADC12_disableConversions`、`DL_ADC12_getMemResult(inst, DL_ADC12_MEM_IDX_0)`、`DL_ADC12_getPendingInterrupt` + `DL_ADC12_IIDX_MEM0_RESULT_LOADED`、`DL_ADC12_configConversionMem`、`DL_ADC12_setStartAddress`、`DL_ADC12_enableInterrupt`、`DL_ADC12_getFIFOAddress`。

参考源三选一（SysConfig 里配）：VDDA、内部 VREF 1.4V/2.5V、外部 VREF+ 引脚；输入范围不得超过所选参考。

```c
/* 示例：单次转换轮询（通道/参考在 SysConfig 配好） */
DL_ADC12_enableConversions(ADC12_0_INST);
DL_ADC12_startConversion(ADC12_0_INST);
/* 等待结果：轮询状态或用 IIDX_MEM0_RESULT_LOADED 中断，形态以 SDK 示例 adc12_single_conversion 为准 */
uint16_t raw = DL_ADC12_getMemResult(ADC12_0_INST, DL_ADC12_MEM_IDX_0);
```

## I2C 控制器

已核实：`DL_I2C_fillControllerTXFIFO`、`DL_I2C_startControllerTransfer(inst, addr, DL_I2C_CONTROLLER_DIRECTION_TX/RX, len)`、`DL_I2C_transmitControllerData`、`DL_I2C_receiveControllerData`、`DL_I2C_isControllerRXFIFOEmpty`、`DL_I2C_isControllerTXFIFOFull`、`DL_I2C_getControllerStatus`（+ `DL_I2C_CONTROLLER_STATUS_IDLE/BUSY_BUS/ERROR`）、`DL_I2C_enableInterrupt`、`DL_I2C_getPendingInterrupt`、`DL_I2C_disableTargetWakeup`。

流程：填 TX FIFO → `startControllerTransfer`（地址、方向、长度）→ 等状态回到 IDLE 或中断 → 读 RX FIFO。SDA/SCL 必须外接上拉（FM+ 推荐 2.2kΩ）；PA0/PA1 是开漏 5V 容忍脚，本就是 I2C0 默认脚。

## SPI

已核实：`DL_SPI_transmitData8`、`DL_SPI_receiveData8`、`DL_SPI_isBusy`、`DL_SPI_getPendingInterrupt` + `DL_SPI_IIDX_RX`。模式/位宽/时钟在 SysConfig 配。

## DMA

已核实：`DL_DMA_setSrcAddr(DMA, DMA_CH0_CHAN_ID, addr)`、**`DL_DMA_setDestAddr`**（是 Dest 不是 Dst，`DL_DMA_setDstAddr` 是错拼写）、`DL_DMA_setTransferSize`、`DL_DMA_enableChannel`、`DL_DMA_disableChannel`。通道触发源/模式在 SysConfig 配。

## 窗口看门狗 WWDT

已核实：`DL_WWDT_restart(WWDT0_INST)`（喂狗，必须在窗口打开期内）、`DL_WWDT_reset`、`DL_WWDT_enablePower`。窗口模式喂早了和喂晚了都会复位，窗口参数在 SysConfig 配。

## 延时

已核实：`DL_Common_delayCycles(uint32_t)`，宏别名 `delay_cycles(cycles)`。语义是「至少 N 个周期」，约有 10 周期偏差；精确延时用定时器，不要拿它做时序基准。换算毫秒时用生成宏 `CPUCLK_FREQ`，不要写死主频数字。**DriverLib 没有 `DL_Delay_ms()`/`DL_Delay_us()`**（立创官方 skill 明示，2026-12-25 核实），唯一延时 API 就是 `delay_cycles`，不要凭 STM32 习惯编造毫秒延时函数。诊断技巧：天猛星 80MHz 方案（40MHz HFXT + SYSPLL，ULPCLK/2）下 `delay_cycles(80000000)` 应约 1s；若约 2.5s，说明实际跑在约 32MHz（时钟没升上去），烧录后做一次 System Reset 或按复位键再测。

## CAN-FD（MCAN）

引脚：CAN_TX=PA12 或 PA26，CAN_RX=PA13 或 PA27（Datasheet 表 6-2）；必须外接 CAN 收发器，MCU 引脚不能直连总线。位时序、消息 RAM 分区、过滤器在 SysConfig 里配，`SYSCFG_DL_init()` 完成初始化。

已核实 API（TI MCAN 入门手册 SLAAET4A 示例代码）：`DL_MCAN_addStdMsgIDFilter`、`DL_MCAN_addExtMsgIDFilter`、`DL_MCAN_readStdMsgIDFilter`、`DL_MCAN_readExtMsgIDFilter`、`DL_MCAN_writeMsgRam`、`DL_MCAN_readMsgRam`、`DL_MCAN_TXBufAddReq`、`DL_MCAN_getTxBufReqPend`、`DL_MCAN_getTxFIFOQueStatus`、`DL_MCAN_enableIntr`、`DL_MCAN_getPendingInterrupt`、`DL_MCAN_getIntrStatus`；类型 `DL_MCAN_StdMsgIDFilterElement`、`DL_MCAN_ExtMsgIDFilterElement`、`DL_MCAN_TxBufElement`、`DL_MCAN_RxBufElement`。

流程（SLAAET4A）：SysConfig 配好后 → `DL_MCAN_addStdMsgIDFilter` 写过滤器（决定收哪些 ID、进哪个 FIFO/Buffer）→ 发送：填 `DL_MCAN_TxBufElement` → `DL_MCAN_writeMsgRam(inst, DL_MCAN_MEM_TYPE_BUF/FIFO, index, &txMsg)` → `DL_MCAN_TXBufAddReq` 请求发送 → 轮询 `DL_MCAN_getTxBufReqPend` 清零或等 TC 中断。接收：轮询中断状态或 `DL_MCAN_enableIntr` 开中断，ISR 里 `DL_MCAN_getPendingInterrupt` 判 `DL_MCAN_IIDX_LINE1`，再 `DL_MCAN_readMsgRam` 读出。

## 模拟外设 OPA / COMP / DAC / GPAMP（配置流程，TRM SLAU846G）

这四个的 DriverLib 函数名（DL_OPA/DL_COMP/DL_DAC/DL_GPAMP）本 skill 未逐一核实——**不要凭命名规律编造**，用前查 SDK 的 DriverLib API 指南对应模块页与 examples 例程。已核实的是配置流程与引脚（引脚见 chip-overview）：

- **通用纪律**：模拟引脚 PINCM.PF/PC=0（SysConfig 处理）；增益、参考源、模式都在 SysConfig 里配，运行时只做使能/改值类操作
- **COMP**（TRM 第 19 章）：快速/超低功耗两模式；参考源四选一（关/VDDA 经 8 位 DAC/VREF 经 8 位 DAC/VREF 直通，CTL2.REFSRC）；可编程迟滞；窗口比较模式（CTL1.WINCOMPEN）；消隐模式由定时器源触发（电机 PWM 场景）
- **DAC**（TRM 第 20 章）：**先配完所有控制寄存器再使能**；运行中改配置必须先禁用、改完再使能。输出脚 PA15 与 ADC1_0/OPA 输入同脚，注意互斥
- **OPA**（TRM 第 21 章）：可编程增益级只在负端，最高 32×；输入/输出引脚见 chip-overview
- **GPAMP**（TRM 第 22 章）：通用运放，外接 R/C 决定缓冲/放大形态；IN+=PA26、IN−=PA18、OUT=PA22

## 运行时纪律（参考立创官方 skill mspm0-ccs 规则，原创表述）

- **初始化拼写**：生成函数是 `SYSCFG_DL_init()`（小写 i），不要猜 `SYSCFG_DL_Init()`；以工程 `ti_msp_dl_config.h` 声明为准。用生成的外设前必须先调它。
- **所有权**：引脚复用、外设初始化、时钟、DMA、中断配置尽量留在 `.syscfg`，应用代码只写运行时行为。不要手写寄存器级外设配置（除非用户要求、DriverLib 表达不了、且注明理由）；不要对 SysConfig 已接管的外设再手工重初始化；不要随手改生成实例名（会连带打断应用代码）；不要删 SysConfig 元数据。
- **ISR 纪律**：清中断标志、做最小工作、把状态记给主循环/任务；与非 ISR 代码共享的变量加 `volatile`。ISR 里禁止长延时、阻塞串口 I/O、复杂解析、慢速总线事务、重控制逻辑。
- **FreeRTOS 工程**：工程含 FreeRTOSConfig.h/FreeRTOS.h/task.h/xTaskCreate/vTaskStartScheduler 时，先摸清现有任务/ISR 边界再改；ISR 里不加阻塞 DriverLib 调用；不无故替换现有队列/通知/信号量/任务延时模式；确认控制周期该放硬件定时器中断、任务延时、PWM/ADC 触发链还是主循环；保持与现有框架兼容，不要假设单文件 demo 布局。
- **外接模块**：传感器/显示/电机驱动/舵机/无线模块写驱动前，先收集数据手册、原理图或接线表、电平、协议、地址/模式脚、复位/使能脚、时序要求。反复改固件仍不通但 SysConfig/编译/烧录/逻辑都对时，让用户核对接线、供电、共地、电平转换、模块模式、地址脚、片选、UART TX/RX 交叉、上拉与测试方法，不要继续盲改代码。

## 未核实 / 不要写

- `DL_UART_transmitData`（无 _Main 后缀）
- `DL_DMA_setDstAddr`（错拼写）
- UART IIDX 枚举前缀的版本差异（`DL_UART_MAIN_IIDX_*` vs `DL_UART_IIDX_*`）——以已安装 `dl_uart.h` 为准
- OPA、COMP、DAC、GPAMP、MATHACL、AES 的 DriverLib 函数名——未逐一核实，查 SDK API 指南与 examples 后再写（MCAN 已核实，见上）

## 来源（TI 官方，2026-12-24 核实）

- DriverLib API 指南：https://software-dl.ti.com/msp430/esd/MSPM0-SDK/latest/docs/english/driverlib/mspm0g1x0x_g3x0x_api_guide/html/index.html
- DriverLib 概览：https://software-dl.ti.com/msp430/esd/MSPM0-SDK/latest/docs/english/driverlib/Driverlib_Overview.html
- SDK 示例（uart_rw_multibyte_fifo_poll、spi_controller_echo_interrupts、gpio_input_capture）：https://dev.ti.com/tirex/explore/content/mspm0_sdk_2_11_00_07/examples/nortos/LP_MSPM0G3507/driverlib/gpio_input_capture/README.html
- ADC/PWM 应用笔记：https://www.ti.com/lit/slyy237 、https://www.ti.com/lit/pdf/SLAAE81
- I2C 应用笔记：https://www.ti.com/lit/sd/swra796a/swra796a.pdf 、https://www.ti.com/lit/sd/slaae83a/slaae83a.pdf
- TimerA PWM：https://www.ti.com/lit/pdf/SDAA286
- DMA：https://www.ti.com/lit/sd/ssda007/ssda007.pdf
- WWDT API：https://software-dl.ti.com/msp430/esd/MSPM0-SDK/2_02_00_05/docs/english/driverlib/mspm0g1x0x_g3x0x_api_guide/html/group___w_w_d_t.html
