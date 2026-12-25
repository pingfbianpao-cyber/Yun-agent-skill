/*
 * main.c - Yun-agent-skill 最小 Keil 工程模板 (天猛星 MSPM0G3507 点灯)
 *
 * 未经实机编译验证。编译通过后请回仓库反馈你的 SDK / Keil / SysConfig 版本。
 *
 * 前提: empty.syscfg 已在 SysConfig 里生成 ti_msp_dl_config.c/h 并放入工程。
 * 本文件只写运行时行为; 引脚复用/外设初始化/时钟全部由 .syscfg 决定,
 * ti_msp_dl_config.c/h 是生成文件, 不要手改。
 *
 * 宏名说明: LED1_PORT / LED1_PIN_22_PIN 是占位写法, 对应 .syscfg 里
 * GPIO 组名 LED1 + 引脚名 PIN_22 (立创官方手册示例即此命名)。
 * 实际宏名以你工程生成的 ti_msp_dl_config.h 为准:
 * 若生成头文件里是别的名字, 改下面两处宏, 不要改生成文件。
 * CPUCLK_FREQ 同样来自生成头文件。
 */
#include "ti_msp_dl_config.h"

int main(void)
{
    /* 初始化时钟/GPIO/UART 等全部 SysConfig 配置, 用外设前调用一次 */
    SYSCFG_DL_init();

    while (1) {
        /* 板载 LED: PB22, 高电平点亮 (官方手册核实, 待实机确认) */
        DL_GPIO_togglePins(LED1_PORT, LED1_PIN_22_PIN);

        /*
         * 约 0.5s 翻转一次。delay_cycles 是 DriverLib 唯一延时 API
         * (语义为"至少 N 个周期", 不精确, 只适合点灯这类粗延时;
         * 精确时序用定时器)。换算用生成宏 CPUCLK_FREQ, 不写死主频:
         * 默认时钟方案下 CPUCLK_FREQ 应为 32000000 (32MHz SYSOSC),
         * 若你在 SysConfig 里配了 80MHz, 这里会自动跟随。
         */
        delay_cycles(CPUCLK_FREQ / 2);
    }
}
