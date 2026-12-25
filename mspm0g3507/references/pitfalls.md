# 常见坑（官方文档核实）

## 引脚类

1. **PA0/PA1 开漏**：仅有的两个 5V 容忍开漏引脚。作 GPIO/UART 输出时没有外接上拉就出不了高电平，现象像「引脚坏了」。上拉可到 5V，建议串 ≥250Ω（270Ω）限流。其余引脚不耐 5V，上拉到 5V 会损坏或异常。
2. **PA18 进 BSL**：默认 BSL 触发脚，高电平有效。外围电路把 PA18 拉高（或悬空被干扰），复位后芯片进 ROM Bootloader 不跑用户程序，现象像「程序没烧进去」。平时确保下拉；改触发脚要改 NONMAIN 配置。
3. **PA19/PA20 占用**：SWDIO/SWCLK。把这两个脚分给外设后在线调试失效，可能只能靠 BSL 串口救砖。分配引脚时默认保留。
4. **NRST 无内部上拉**：自制板 NRST 不外接上拉芯片不启动。推荐 47kΩ 上拉 + 10nF 到 VSS。低脉冲 <1s 是 BOOTRST、>1s 是 POR，复位时序别混。
5. **VCORE 乱接**：VCORE 只接 470nF 到 VSS。给它供电或挂负载会让内部 1.35V 内核稳压器异常。
6. **未用引脚悬空**：EMC 考虑不要悬空；TI 建议设为 GPIO 输出低或输入带内部上下拉。（硬件指南清单与正文对 PINCMx.PF 取值说法略有差异，不要写死寄存器值，在 SysConfig 里配。）

## 时钟类

7. **80MHz 不是改个数字**：SYSOSC 本身最高 32MHz，80MHz 必须走 SYSPLL，且 Flash 要 2 等待状态（0 WS ≤24MHz、1 WS ≤48MHz、2 WS ≤80MHz）。在 SysConfig 时钟树里配，让生成代码处理顺序，不要手写 PLL 寄存器序列。
8. **ULPCLK 上限 40MHz**：MCLK=80MHz 时 PD0 域时钟必须分频（如 /2），挂在 ULPCLK 的外设（低功耗 UART、TIMG0/TIMG8 等）实际时钟跟着变，波特率/PWM 计算要按分频后的时钟。
9. **SYSOSC 精度影响波特率**：SYSOSC 最高 ±1.2%，无 FCL 全温 ±2.5%。UART 波特率误差继承功能时钟误差；对端容忍度低或温度范围大时，用 HFXT 或 ROSC 引脚 100kΩ ±0.1% 电阻做 FCL。ROSC 不用 FCL 时悬空，不要接别的电路。
10. **晶振引脚互斥**：LFXIN/LFXOUT、HFXIN/HFXOUT 接晶振需按晶振规格配负载电容；数字旁路输入 LFCLK_IN/HFCLK_IN 与各自晶振振荡器互斥，二选一。

## SysConfig / 代码类

11. **手改生成文件**：`ti_msp_dl_config.c/h` 每次保存 `.syscfg` 就被覆盖，手改必丢。改配置改 `.syscfg`。
12. **猜宏名**：宏名随 SysConfig 实例名变。读实际生成的 `ti_msp_dl_config.h`，不要凭示例工程的宏名写代码——示例里叫 `GPIO_LEDS`，用户工程里可能叫别的名字。
13. **UART API 两套命名**：`DL_UART_Main_*` 与 `DL_UART_*` 按 SDK 版本/家族并存，混用编译不过。用前查已安装 `dl_uart.h`。
14. **ADC 单次转换要重新使能**：每次单次转换后要再调 `DL_ADC12_enableConversions()` 才能触发下一次，只调 `startConversion` 会只采一次。
15. **DMA 函数拼写**：`DL_DMA_setDestAddr`，不是 `setDstAddr`。
16. **delay_cycles 不精确**：`DL_Common_delayCycles` 是「至少 N 周期」，约 10 周期偏差；WS2812 这类时序敏感的别靠它，用定时器/PWM+DMA。
17. **WWDT 窗口**：窗口看门狗喂早了同样复位；主循环里无脑狂喂 `DL_WWDT_restart` 会触发复位，按窗口参数安排喂狗点。
18. **GPIO 读值要掩码**：`DL_GPIO_readPins` 返回掩码后的位组，判断单引脚要再 `&` 引脚宏，不要直接和 1 比较。

## 工具链类

19. **Keil 示例不全**：SDK 的 demos/中间件/子系统示例可能只有 CCS 版，Keil 里找不到工程不是装错了。Keil 还需 Device Family Pack + 手动集成 SysConfig（改 syscfg.bat、导入菜单配置），同一时间只能开一个 SysConfig GUI；CMSIS-DAP 模式可能有连接问题。
20. **路径中文/空格**：CCS 构建对中文路径不友好（社区经验，非 TI 官方承诺）——工程放纯英文短路径能少一类怪问题。此条为经验提示，标注非官方。
21. **不要用 ST-LINK 下载调试**：存在锁芯片风险（天猛星资料包索引提醒）。用板载调试器或 TI 指定探针（XDS110 等）。
22. **SDK 版本对齐**：SysConfig、SDK、编译器版本要匹配 SDK release notes 的验证组合；升级 SDK 后先看 release notes 的 API 变更（如 UART 命名），再编译旧工程。

## Errata 硅片勘误（SLAZ742H，适用 MSPM0G3x0x/G1x0x/G3x0x-Q1，含 G3507）

来源：TI Errata SLAZ742H（2026-08 修订版，liz 资料包提供 PDF，条目已逐条核对原文）。下表条目在 Rev B/C/D 均存在（GPIO_ERR_03 为 Debug Only，Rev B/C）。开发前对照所用外设逐条核对；不适用 G3507 的汽车级（-Q1 专属）条目不要套用。Errata 会随版本修订，以 TI 产品页最新 PDF 为准：https://www.ti.com.cn/product/zh-cn/MSPM0G3507

- **GPIO_ERR_01 低功耗唤醒边沿丢失**：STANDBY/STOP/SLEEP 下单次 GPIO 边沿唤醒后，后续唤醒边沿可能丢失。Case 1（STANDBY0）：唤醒脚回到非唤醒态 <3 个 LFCLK 周期又再次有效，下一边沿检测不到——workaround：活跃模式期间确保该脚已撤销，或唤醒脉冲长于 3 个 LFCLK 周期。Case 2（STANDBY1）：唤醒脉冲在返回 STANDBY1 时仍有效，后续边沿全丢——workaround：唤醒边沿设为双边沿，或进 STANDBY1 前确保脉冲已撤销。
- **GPIO_ERR_03 调试读 IIDX 清中断**：调试器读 GPIO EVENT0 的 IIDX 会被当作 CPU 读而清掉中断。调试时改读 RIS 判断。
- **GPIO_ERR_04 fastwake 挡 DIN**：配了全局 fastwake-only 后，GPIO 引脚数据进不了 DIN 寄存器（能唤醒但读不到电平）。需要读 DIN 时不要用 fastwake-only。
- **GPIO_ERR_06 CPU 与 DMA 并发写 GPIO 丢失**：DMAMASK 本应只管 DMA，实际并发 DMA 访问时 CPU 对 DOUT/DOUTSET/DOUTCLR 的写也会被掩码吞掉。workaround：CPU 与 DMA 用的 GPIO 分开、互不访问对方位；必须共用时，CPU 写前先 `DL_GPIO_disableDMAAccess()`、写完 `DL_GPIO_enableDMAAccess()`。
- **I2C_ERR_01/02 SMBus quick command**：目标模式 SMBus quick command 读会拉住 SDA 阻止 STOP。workaround：地址 ACK 完成前往 TXFIFO 预填 MSB=1 的数据；quick command 读还需关时钟延展（CLKSTRETCH=0）。
- **I2C_ERR_03 MFCLK 时钟源唤醒失效**：I2C 目标模式用 MFCLK 作时钟源时，STOP2/STANDBY0/1 下收数据唤醒不了。需要低功耗唤醒就改用 BUSCLK。
- **I2C_ERR_04 目标唤醒时钟延展死锁**：目标模式开唤醒（SWUEN）且 SCL 被拉低（时钟延展或外部接地）时，控制器释放总线后目标无法释放时钟延展。workaround：禁用目标唤醒使能位 SWUEN。
- **I2C_ERR_05 传输中翻转 ACTIVE 卡死 SDA**：传输进行中翻转 ACTIVE 位会复位状态机但不复位 SDA/SCL 输出，SDA 可能卡 0、总线死锁。不要在传输中翻转 ACTIVE。
- **I2C_ERR_06 SMBus 高电平超时低速失效**：I2C 时钟 <24kHz（20kHz、10kHz）时 SMBus High timeout 误触发，传输一开始就超时进 IDLE。低速时不要用 SMBus High timeout 功能。
- **I2C_ERR_07 CTR 背靠背写**：连续写控制器 CTR 寄存器会导致下一次 CTR.START 发不出起始条件。所有 CTR 位含 START 一次写完，或两次写之间等一个时钟周期。
- **I2C_ERR_08 RXDONE 后立即读 FIFO**：RXDONE 中断时 FIFO 可能还没更新到最新数据。读前等 2 个 I2C CLK 周期（按 CLKSEL 选的时钟）。
- **I2C_ERR_09 低速地址匹配位滞后**：I2C 速度 <100kHz 时 ADDRMATCH 位可能来不及置位，中断里读到旧值。读前等至少 1 个 I2C CLK 周期。
- **I2C_ERR_10 无 STOP 时 BUSY 不清、进不了低功耗**：目标模式下传输没有 STOP 结尾，Busy 状态一直高，阻止低功耗重入。workaround：控制器每笔传输以 STOP 结尾，最后一字节不要发 NACK。
- **I2C_ERR_13 轮询 BUSY 误判完成**：置 BURSTRUN 后约 3 个 I2C 功能时钟 BUSY 才置位，立即轮询会误判已完成（CLKDIV 大、优化等级高时更易发生）。轮询前加软件延时 = 3 × CPU CLK / I2C 功能时钟。
- **I2C_ERR_15 SDA 毛刺唤醒后不回低功耗**：STOP/STANDBY 下 SDA 上 <4µs 毛刺会让 I2C 切到活跃且不回低功耗。workaround：加大总线电容（不超 I2C 标准上限）、提高总线电压、I2C 线远离噪声源；或周期唤醒检查 I2C 状态，非 IDLE 就复位重初始化。

其余模块（ADC/COMP/DAC/DMA/FLASH/SPI/TIMER/UART/VREF/WWDT 等）亦有勘误条目，未逐条摘录——用到对应外设前查 SLAZ742H 原文对应条目，不要假设没有。

## 板级差异（天猛星 vs LaunchPad）

芯片级内容（规格、外设、时钟、DriverLib、SysConfig）与 TI LP-MSPM0G3507 LaunchPad 通用；板级资源不通用：

- LaunchPad 板载 XDS110（跳线 J101 控制 SWD/回传串口通断）、板载 LED/按键/光传感器、32.768kHz 与 40MHz 晶振——这些是 LaunchPad 的，不要默认天猛星也有同样的接法
- **立创天猛星**：liz 的板子。板子 45×70mm，Type-C 接口，3.3V/5V 经自恢复保险丝引出到排针（立创 Wiki 设计解析，2026-12-24 核实）。
  - **板级引脚（立创官方入门手册核实，2026-12-25；手册引用原理图，可作板级依据）**：
    - 板载 LED：**PB22**，正极接 PB22、负极经限流电阻 R19 到 GND，**高电平点亮**（keil-beginner/led.html §3.4）；手册示例命名 LED1 / PIN_22（宏 `LED1_PORT`）；官方 PID 工程命名 DEBUG_LED / PIN_22（宏 `DEBUG_LED_PORT`、`DEBUG_LED_PIN_22_PIN`，SDK 2.04.00.06 生成头文件实测）。宏名随实例名变，读实际生成头文件
    - 用户按键 B21：**PB21** 接按键到 GND，软件上拉输入，**未按下高电平、按下低电平**（key.html §5.6）；宏 `KEY_PORT`、`KEY_PIN_21_PIN`
    - 三个按键：RST（复位，软件不可控）、BSL（接 **PA18**，进 BootLoader 串口升级用）、B21（用户按键 PB21）。上电时 PA18 须为低电平，否则进 BootLoader 不跑用户代码（key.html §5.6）
    - USB 转串口：板载 **CH340E**，接 **PA10/PA11 = UART0**，Type-C 数据线直连通信（uart.html §7.7；PA10=UART0_TX、PA11=UART0_RX 为芯片级复用）。注意 PA10/PA11 同时是 BSL 串口脚
    - 调试下载：手册全程用**外接 J-LINK**（接线 5V/CLK/DIO/GND，CLK=SWCLK、DIO=SWDIO），未提板载调试器——按无板载调试器处理，需外接 J-Link/DAPLink/XDS110；**禁用 ST-LINK（锁芯片，下载显示 PDSC）**（install.html、led.html）
  - **手册自身矛盾（引用时注意）**：exti.html §6.4 说按键「上升沿触发、按下后引脚被拉高」，与 key.html §5.6 的原理图描述（上拉输入、按下接 GND 变低）相反；以 key.html 原理图为准，按下应为下降沿。exti.html 还误写「LED 的 PA22 引脚」（应为 PB22）。手册例程代码仅作参考，电平逻辑以原理图描述为准、最终以实测为准。
  - **完整引脚表（立创官方开源 skill 仓库 lcsc/openkits-skills 的 mspm0kit-tianmengxing，2026-12-25 核实；与 Wiki 手册交叉印证 LED PB22、串口 PA10/PA11、按键 PB21 一致。封装 LQFP-64）**：
    - **不可分配**：PA2（频率精度控制，未引出）、**PA5/PA6 = 40MHz HFXT 晶振**（晶振频率由此解决，原待实测项关闭）、PA19/PA20（SWD）
    - **条件受限**：PA18（BSL 进入脚，复位时须低；板载 BSL 按键高电平有效）、PA21/PA23（VREF-/VREF+ 串电容到地，**只能做 GPIO**，不可 PWM/I2C/SPI/UART 等高速通信）、PA10/PA11（CH340 共用，排针可共用也可单独用）
    - **已占用板载外设（不要重复分配）**：PA10/PA11 UART0→CH340；W25Q64 Flash：PB6 CS、PB7 SPI1 MISO；LCD：PB8 SPI1 MOSI/LCD_SDA、PB9 SPI1 SCLK/LCD_SCL、PB10 LCD_RES、PB11 LCD_DC、PB14 LCD_CS、PB26 背光 BLK；PB21 用户按键、PB22 LED、NRST 复位按键。注意 PB8/PB9 是 Flash 与 LCD 共用 SPI1 总线。不带屏/不带 Flash 的工程里这些脚是否释放，按实际硬件确认
    - **可自由分配**：PA0、PA1、PA3、PA4、PA7、PA8、PA9、PA12–PA17、PA22、PA24–PA31、PB0–PB5、PB12、PB13、PB15–PB20、PB23–PB25、PB27（PA21/PA23 仅限 GPIO；PA0/PA1 开漏见坑 1）
    - **风险**：上表来自官方 skill 文本，**未见天猛星原理图 PDF**；与实物丝印/原理图不符时以实物为准，仍需实物二次核对。TX/RX 方向相对 MCU 而言，接 CH340 交叉连接
  - 仍待 liz 实测：板载调试器确切有无、LED/按键/串口/Flash/LCD 占用与实物是否一致（板卡版本差异）
  - 不要用 LaunchPad 的引脚冒充天猛星；第三方博客说法互相矛盾，不可采信

## 来源（TI 官方，2026-12-24 核实）

- 硬件开发指南 SLAAE76：https://www.ti.com/lit/pdf/slaae76
- Bootloader SLAAE88：https://www.ti.com/lit/pdf/slaae88
- TRM SLAU846：https://www.ti.com/lit/ug/slau846c/slau846c.pdf
- SDK 已知问题 FAQ：https://software-dl.ti.com/msp430/esd/MSPM0-SDK/2_04_00_06/docs/english/known_issues_faq/known_issues_faq_mspm0_sdk_2_04_00_06.html
- 天猛星第三方页面（仅作「不可采信」例证记录）：CSDN 移植文 https://blog.csdn.net/weixin_28278377/article/details/166531342
- 立创天猛星官方入门手册（Keil 版，2026-12-25 核实）：https://wiki.lckfb.com/zh-hans/tmx-mspm0g3507/keil-beginner/（install/led/key/exti/uart 章；板级引脚与版本钉子来源，注意 exti 章电平描述与 key 章矛盾）
- 立创官方开源 skill 仓库 lcsc/openkits-skills（2026-12-25 核实）：https://gitee.com/lcsc/openkits-skills （skills/mspm0kit-tianmengxing 完整引脚表；skills/mspm0-ccs 平台规则。未见原理图 PDF，板级表仍需实物核对）
- Errata SLAZ742H（MSPM0G3x0x/G1x0x/G3x0x-Q1，2026-08 修订）：liz 资料包 PDF 原文核对；最新版见产品页 https://www.ti.com.cn/product/zh-cn/MSPM0G3507
