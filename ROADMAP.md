# ROADMAP

后续计划，按优先级排。没有日期承诺，做完一项划掉一项。

## mspm0g3507

- [ ] **天猛星板级实机确认**：引脚表已按官方手册核实（LED PB22、按键 PB21、串口 PA10/11、40MHz 晶振），待实机项目验证与板卡版本一致性；板载调试器有无仍待确认。
- [ ] **OPA/COMP/DAC/GPAMP 函数名核实**：对照具体 MSPM0 SDK 版本的头文件逐一核实 DL_OPA/DL_COMP/DL_DAC/DL_GPAMP API，补全配方并扩 validate.py 白名单。
- [x] **templates/**：Keil 工程骨架模板 `mspm0g3507/templates/keil-empty/` 已按立创官方 PID 套件工程定版（SDK 2.04.00.06 / SysConfig 1.23.0+4000，含链接脚本，启动文件从 SDK 复制）；待多版本编译反馈确认兼容范围。
- [ ] **examples/**：可编译示例工程（点灯 + UART 回显）仍待实测后补。
- [x] 工具链版本钉版：模板定版版本 SDK 2.04.00.06 / SysConfig 1.23.0+4000 / DFP 1.2.1 已记录；其他版本组合待反馈补充。
- [ ] PA28–PA31、PB20–PB27 引脚复用逐脚核实补全。

## esp32s3

- [ ] **N16R8 参考板实机确认**：板载 WS2812B RGB LED GPIO48 点亮、八线 PSRAM 配置（`CONFIG_SPIRAM_MODE_OCT`）与分区表按 16MB flash 实测。
- [ ] **templates/idf-empty 编译验证**：在真实 ESP-IDF 环境编译烧录一遍，记录 IDF 版本。
- [ ] **硅片 Errata 逐条核实**：对照官方 Errata 文档补 pitfalls 条目号。
- [ ] ESP32-C3/C6 等其他型号 skill（单独核实引脚，不套 S3 表）。

## 仓库

- [x] **ESP32 子目录**：第二个 skill `esp32s3/` 已发布（v0.3.0，ESP-IDF 默认轨），结构与 mspm0g3507 一致。
- [ ] 检查器跨文件引脚冲突聚合（多 .c 文件占用同一引脚时报错）。
