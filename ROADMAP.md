# ROADMAP

后续计划，按优先级排。没有日期承诺，做完一项划掉一项。

## mspm0g3507

- [ ] **天猛星板级实测**：板载 LED 引脚与有效电平、按键引脚、USB 串口接哪个 UART、板载调试器类型、晶振有无与频率、BSL 按键接法。测出后补进 `references/pitfalls.md` 板级节，并去掉 README 的「待实测」标注。
- [ ] **OPA/COMP/DAC/GPAMP 函数名核实**：对照具体 MSPM0 SDK 版本的头文件逐一核实 DL_OPA/DL_COMP/DL_DAC/DL_GPAMP API，补全配方并扩 validate.py 白名单。
- [ ] **templates/ 与 examples/**：Keil 工程骨架模板（main.c 起步文件）与一个可编译的示例工程（点灯 + UART 回显），实测通过后再放进来。
- [ ] 工具链版本钉版：记录实测用的 Keil / DFP / SysConfig / SDK 版本组合。
- [ ] PA28–PA31、PB20–PB27 引脚复用逐脚核实补全。

## 仓库

- [ ] **ESP32 子目录**：第二个 skill，结构与 mspm0g3507 一致（SKILL.md + references/ + scripts/）。
- [ ] 检查器跨文件引脚冲突聚合（多 .c 文件占用同一引脚时报错）。
