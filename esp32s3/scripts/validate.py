#!/usr/bin/env python3
"""ESP32-S3 生成代码静态检查器（原创，配合 esp32s3 skill 使用）。

用法: python3 validate.py <工程目录或 .c/.h/.md 文件> [...]
退出码: 0 = 无 ERROR; 1 = 有 ERROR。

检查项（S3 口径，事实核实自乐鑫官方文档 2026-12-26）:
  E1  flash/PSRAM 脚 GPIO26-32 被代码占用; 八线 PSRAM 配置下 GPIO33-37 占用
  E2  strapping 脚 GPIO45 被配置/驱动 (复位拉高切 VDD_SPI 1.8V)
  E3  main.c 缺 app_main() 入口
  E4  STM32 HAL / MSPM0 DL_ 风格残留
  W1  strapping 脚 GPIO0/3/46 被占用, 须交代复位电平
  W2  USB 脚 GPIO19/20 被占用 (失去 USB Serial/JTAG 与 OTG)
  W3  UART0 脚 GPIO43/44 被占用 (控制台/ROM 日志)
  W4  ADC2 与 Wi-Fi 同时出现 (读数可能 ESP_ERR_TIMEOUT, 优先 ADC1)
  W5  旧驱动 API: adc1_get_raw/adc2_get_raw, legacy I2C (版本口径)
  W6  Arduino setup()/loop() 出现在 IDF 工程 main.c
  W7  引脚分配表 (Markdown) 同一引脚重复分配 / 保留脚被分配
"""
import re
import sys
from pathlib import Path

FLASH_PINS = set(range(26, 33))          # GPIO26-32 SPI0/1 flash/PSRAM
OCTAL_PINS = set(range(33, 38))          # GPIO33-37 八线 flash/PSRAM
STRAPPING_WARN = {0, 3, 46}
USB_PINS = {19, 20}
UART0_PINS = {43, 44}

GPIO_NUM = re.compile(r"\bGPIO_NUM_(\d+)\b")
SHIFT_MASK = re.compile(r"1ULL?\s*<<\s*(\d+)")
HAL_CALL = re.compile(r"\b(HAL_[A-Za-z0-9_]+|MX_[A-Za-z0-9_]+_Init|DL_[A-Za-z0-9_]+)\s*\(")
OLD_ADC = re.compile(r"\b(adc1_get_raw|adc2_get_raw|adc1_config_width|adc2_config_channel_atten)\s*\(")
LEGACY_I2C = re.compile(r"\b(i2c_param_config|i2c_driver_install|i2c_master_cmd_link_create)\s*\(")
ARDUINO_ENTRY = re.compile(r"^\s*void\s+(setup|loop)\s*\(\s*(?:void)?\s*\)", re.M)
PIN_ROW = re.compile(r"^\|\s*GPIO(\d+)\s*\|([^|]*)\|", re.M)


def pins_used(text):
    pins = {int(n) for n in GPIO_NUM.findall(text)}
    pins |= {int(n) for n in SHIFT_MASK.findall(text)}
    return pins


def check_c_file(path, text, errors, warns, octal):
    if path.name == "main.c" and "app_main" not in text:
        errors.append(f"{path}: E3 main.c 缺 app_main() 入口 (IDF 入口不是 main/setup)")
    for fn in sorted(set(HAL_CALL.findall(text))):
        errors.append(f"{path}: E4 非 ESP-IDF 风格残留 {fn}, S3 用 driver/ 头文件 API")
    for fn in sorted(set(OLD_ADC.findall(text))):
        warns.append(f"{path}: W5 旧 ADC 驱动 {fn}, 新 IDF 已移除, 改 adc_oneshot (查已安装头文件)")
    for fn in sorted(set(LEGACY_I2C.findall(text))):
        warns.append(f"{path}: W5 legacy I2C 驱动 {fn}, 新工程用 i2c_master 新驱动, 勿与新驱动混用")
    if path.name == "main.c" and ARDUINO_ENTRY.search(text):
        warns.append(f"{path}: W6 IDF 工程出现 Arduino setup()/loop(), 确认是否走 Arduino 轨")
    if "ADC_UNIT_2" in text and re.search(r"esp_wifi_(init|start)\s*\(", text):
        warns.append(f"{path}: W4 ADC2 与 Wi-Fi 同时使用, 读数可能 ESP_ERR_TIMEOUT, 模拟量优先 ADC1 (GPIO1-10)")
    for pin in sorted(pins_used(text)):
        if pin in FLASH_PINS:
            errors.append(f"{path}: E1 GPIO{pin} 是 flash/PSRAM 脚 (SPI0/1), 禁止占用")
        elif pin in OCTAL_PINS:
            if octal:
                errors.append(f"{path}: E1 GPIO{pin} 在八线 flash/PSRAM 配置下被占用, 禁止使用")
            else:
                warns.append(f"{path}: W1 GPIO{pin} 八线模组上是 flash/PSRAM 脚, 先确认模组四线/八线")
        elif pin == 45:
            errors.append(f"{path}: E2 GPIO45 是 VDD_SPI strapping 脚, 复位拉高切 1.8V, 默认勿分配")
        elif pin in STRAPPING_WARN:
            warns.append(f"{path}: W1 GPIO{pin} 是 strapping 脚, 交付说明须交代复位电平")
        elif pin in USB_PINS:
            warns.append(f"{path}: W2 GPIO{pin} 是 USB 脚, 占用失去 USB Serial/JTAG 与 OTG")
        elif pin in UART0_PINS:
            warns.append(f"{path}: W3 GPIO{pin} 是 UART0 脚, 占用影响控制台/ROM 日志/串口下载")


def check_md_file(path, text, errors, warns):
    seen = {}
    for pin_s, func in PIN_ROW.findall(text):
        pin, func = int(pin_s), func.strip()
        if pin in seen and seen[pin] != func:
            warns.append(f"{path}: W7 引脚 GPIO{pin} 重复分配: '{seen[pin]}' 与 '{func}'")
        seen.setdefault(pin, func)
        reserved = pin in FLASH_PINS or pin == 45
        if reserved and func and not any(k in func for k in ("勿", "禁用", "保留", "flash", "PSRAM", "strapping")):
            warns.append(f"{path}: W7 GPIO{pin} 是保留脚, 被分配为 '{func}'")


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    errors, warns, files = [], [], []
    for arg in argv[1:]:
        p = Path(arg)
        if p.is_dir():
            files += sorted(p.rglob("*.c")) + sorted(p.rglob("*.h")) + sorted(p.rglob("*.md"))
            files += sorted(p.rglob("sdkconfig")) + sorted(p.rglob("sdkconfig.defaults"))
        elif p.is_file():
            files.append(p)
        else:
            errors.append(f"{arg}: 路径不存在")
    octal = False
    texts = {}
    for f in files:
        try:
            texts[f] = f.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            errors.append(f"{f}: 读取失败 {e}")
    for f, t in texts.items():
        if f.name.startswith("sdkconfig") and re.search(
                r"CONFIG_(SPIRAM_MODE_OCT|ESPTOOLPY_OCT_FLASH)=y", t):
            octal = True
    checked = 0
    for f, t in texts.items():
        if f.name.startswith("sdkconfig"):
            continue
        checked += 1
        if f.suffix == ".md":
            check_md_file(f, t, errors, warns)
        else:
            check_c_file(f, t, errors, warns, octal)
    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"checked {checked} files: {len(errors)} errors, {len(warns)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
