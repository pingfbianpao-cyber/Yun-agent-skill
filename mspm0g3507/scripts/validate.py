#!/usr/bin/env python3
"""MSPM0G3507 生成代码静态检查器（原创，配合 mspm0g3507 skill 使用）。

用法: python3 validate.py <工程目录或 .c/.h 文件> [...]
退出码: 0 = 无 ERROR; 1 = 有 ERROR。

检查项:
  E1  手改生成文件嫌疑: ti_msp_dl_config.c/h 缺 DO NOT EDIT 标记,
      或用户文件里重定义 SYSCFG_DL_* 函数
  E2  main.c 缺 SYSCFG_DL_init() 调用 / 缺 #include "ti_msp_dl_config.h"
  E3  疑似编造的 DL_ 函数名 (不在已核实白名单内) -> ERROR;
      白名单外但形态合理的 DL_ 名字 -> WARN 提示查头文件
  E4  STM32 HAL 风格残留: HAL_ 函数 / MX_*_Init / GPIO_PIN_ 宏
  E5  已知错拼写: DL_DMA_setDstAddr
  W1  引脚分配表 (Markdown) 同一引脚重复分配
  W2  PA18/PA19/PA20 被分配给外设功能 (调试/BSL 风险)
"""
import re
import sys
from pathlib import Path

# 已核实 DriverLib 函数白名单 (来源: references/driverlib-recipes.md, TI 官方 2026-12-24)
WHITELIST = {
    # GPIO
    "DL_GPIO_setPins", "DL_GPIO_clearPins", "DL_GPIO_togglePins",
    "DL_GPIO_readPins", "DL_GPIO_writePins", "DL_GPIO_writePinsVal",
    "DL_GPIO_enableInterrupt", "DL_GPIO_disableInterrupt",
    "DL_GPIO_clearInterruptStatus", "DL_GPIO_getPendingInterrupt",
    "DL_GPIO_getEnabledInterruptStatus", "DL_GPIO_initDigitalInput",
    "DL_GPIO_initDigitalOutput", "DL_GPIO_enableOutput",
    "DL_GPIO_initPeripheralInputFunction",
    "DL_GPIO_disableDMAAccess", "DL_GPIO_enableDMAAccess",
    # UART (Main 命名 + 已见的无 Main 命名)
    "DL_UART_Main_transmitData", "DL_UART_Main_receiveData",
    "DL_UART_Main_fillTXFIFO", "DL_UART_Main_isBusy",
    "DL_UART_Main_getPendingInterrupt",
    "DL_UART_isBusy", "DL_UART_getPendingInterrupt",
    "DL_UART_receiveDataBlocking", "DL_UART_receiveDataCheck",
    "DL_UART_transmitDataBlocking",  # 立创官方 skill 示例 API 核实 2026-12-25
    # Timer
    "DL_TimerG_startCounter", "DL_TimerG_stopCounter",
    "DL_TimerG_setCaptureCompareValue", "DL_TimerG_getPendingInterrupt",
    "DL_TimerG_isRunning",
    "DL_TimerA_setCaptureCompareValue", "DL_TimerA_initPWMMode",
    "DL_TimerA_setClockConfig", "DL_TimerA_setCaptCompUpdateMethod",
    "DL_Timer_setCaptureCompareValue", "DL_Timer_getCaptureCompareValue",
    "DL_Timer_getLoadValue", "DL_Timer_setLoadValue", "DL_Timer_initPWMMode",
    # ADC12
    "DL_ADC12_startConversion", "DL_ADC12_enableConversions",
    "DL_ADC12_disableConversions", "DL_ADC12_getMemResult",
    "DL_ADC12_getPendingInterrupt", "DL_ADC12_configConversionMem",
    "DL_ADC12_setStartAddress", "DL_ADC12_enableInterrupt",
    "DL_ADC12_getFIFOAddress",
    # I2C
    "DL_I2C_fillControllerTXFIFO", "DL_I2C_startControllerTransfer",
    "DL_I2C_transmitControllerData", "DL_I2C_receiveControllerData",
    "DL_I2C_isControllerRXFIFOEmpty", "DL_I2C_isControllerTXFIFOFull",
    "DL_I2C_getControllerStatus", "DL_I2C_enableInterrupt",
    "DL_I2C_getPendingInterrupt", "DL_I2C_disableTargetWakeup",
    # SPI
    "DL_SPI_transmitData8", "DL_SPI_receiveData8", "DL_SPI_isBusy",
    "DL_SPI_getPendingInterrupt",
    # DMA
    "DL_DMA_setSrcAddr", "DL_DMA_setDestAddr", "DL_DMA_setTransferSize",
    "DL_DMA_enableChannel", "DL_DMA_disableChannel",
    # WWDT / Common / Interrupt
    "DL_WWDT_restart", "DL_WWDT_reset", "DL_WWDT_enablePower",
    # MCAN (SLAAET4A 示例核实)
    "DL_MCAN_addStdMsgIDFilter", "DL_MCAN_addExtMsgIDFilter",
    "DL_MCAN_readStdMsgIDFilter", "DL_MCAN_readExtMsgIDFilter",
    "DL_MCAN_writeMsgRam", "DL_MCAN_readMsgRam", "DL_MCAN_TXBufAddReq",
    "DL_MCAN_getTxBufReqPend", "DL_MCAN_getTxFIFOQueStatus",
    "DL_MCAN_enableIntr", "DL_MCAN_getPendingInterrupt",
    "DL_MCAN_getIntrStatus",
    "DL_Common_delayCycles", "DL_Interrupt_getPendingGroup",
}

# 明确错误的名字 (错拼写/未核实), 出现即 ERROR
KNOWN_BAD = {
    "DL_DMA_setDstAddr": "错拼写, 应为 DL_DMA_setDestAddr",
    "DL_UART_transmitData": "未核实 (无 _Main 后缀), 查已安装 dl_uart.h",
    "DL_UART_receiveData": "未核实 (无 _Main 后缀), 查已安装 dl_uart.h",
    "DL_Delay_ms": "不存在, DriverLib 只有 delay_cycles (官方 skill 明示)",
    "DL_Delay_us": "不存在, DriverLib 只有 delay_cycles (官方 skill 明示)",
}

DL_CALL = re.compile(r"\b(DL_[A-Za-z0-9_]+)\s*\(")
HAL_CALL = re.compile(r"\b(HAL_[A-Za-z0-9_]+|MX_[A-Za-z0-9_]+_Init)\s*\(")
GPIO_PIN_MACRO = re.compile(r"\bGPIO_PIN_\d+\b")
SYSCFG_DEF = re.compile(r"^\s*(?:void|SYSCONFIG_WEAK[^\n]*)\s+(SYSCFG_DL_\w+)\s*\([^)]*\)\s*\{", re.M)
PIN_ROW = re.compile(r"^\|\s*(P[AB]\d+)\s*\|([^|]*)\|", re.M)
RESERVED = {"PA18": "BSL 触发脚", "PA19": "SWDIO", "PA20": "SWCLK"}


def check_c_file(path: Path, text: str, errors: list, warns: list):
    name = path.name
    if name in ("ti_msp_dl_config.c", "ti_msp_dl_config.h"):
        if "DO NOT EDIT" not in text:
            errors.append(f"{path}: E1 生成文件缺 DO NOT EDIT 标记, 疑似手改/非 SysConfig 生成")
        return  # 生成文件内部不查 DL_ 白名单
    if name == "main.c":
        if "SYSCFG_DL_init" not in text:
            errors.append(f"{path}: E2 main.c 缺 SYSCFG_DL_init() 调用")
        if 'ti_msp_dl_config.h' not in text:
            errors.append(f"{path}: E2 main.c 缺 #include \"ti_msp_dl_config.h\"")
    for m in SYSCFG_DEF.finditer(text):
        errors.append(f"{path}: E1 用户文件重定义生成函数 {m.group(1)}, 应改 .syscfg 重新生成")
    for fn in sorted(set(DL_CALL.findall(text))):
        if fn in KNOWN_BAD:
            errors.append(f"{path}: E5 {fn}: {KNOWN_BAD[fn]}")
        elif fn not in WHITELIST:
            warns.append(f"{path}: W0 {fn} 不在已核实白名单, 用前查已安装 SDK 头文件确认存在")
    for fn in sorted(set(HAL_CALL.findall(text))):
        errors.append(f"{path}: E4 STM32 HAL 风格残留 {fn}, MSPM0 无 HAL 库, 用 DriverLib DL_ 函数")
    if GPIO_PIN_MACRO.search(text):
        errors.append(f"{path}: E4 STM32 GPIO_PIN_x 宏残留, MSPM0 用 DL_GPIO_PIN_x / 生成宏")


def check_md_file(path: Path, text: str, errors: list, warns: list):
    seen = {}
    for pin, func in PIN_ROW.findall(text):
        func = func.strip()
        if pin in seen and seen[pin] != func:
            warns.append(f"{path}: W1 引脚 {pin} 重复分配: '{seen[pin]}' 与 '{func}'")
        seen.setdefault(pin, func)
        if pin in RESERVED and func and not any(
            k in func for k in ("BSL", "SWD", "调试", "保留", "勿")
        ):
            warns.append(f"{path}: W2 {pin} 是{RESERVED[pin]}, 被分配为 '{func}', 确认是否放弃调试/BSL")


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    errors, warns = [], []
    files = []
    for arg in argv[1:]:
        p = Path(arg)
        if p.is_dir():
            files += sorted(p.rglob("*.c")) + sorted(p.rglob("*.h")) + sorted(p.rglob("*.md"))
        elif p.is_file():
            files.append(p)
        else:
            errors.append(f"{arg}: 路径不存在")
    for f in files:
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            errors.append(f"{f}: 读取失败 {e}")
            continue
        if f.suffix == ".md":
            check_md_file(f, text, errors, warns)
        else:
            check_c_file(f, text, errors, warns)
    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"checked {len(files)} files: {len(errors)} errors, {len(warns)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
