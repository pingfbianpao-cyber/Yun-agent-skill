/*
 * main.c - Yun-agent-skill 最小 Keil 工程模板 (天猛星 MSPM0G3507 点灯)
 *
 * 结构与参数按立创官方简易 PID 入门套件工程定版
 * (SDK 2.04.00.06 / SysConfig 1.23.0+4000); 本文件自行编写。
 * 首次在你的机器编译后请回仓库反馈 SDK / Keil / SysConfig 版本。
 *
 * 前提: empty.syscfg 已生成 ti_msp_dl_config.c/h 并放入工程。
 * 引脚复用/外设初始化/时钟全部由 .syscfg 决定, 生成文件不要手改。
 *
 * 宏名已按官方工程生成头文件核实: GPIO 组 DEBUG_LED + 引脚 PIN_22
 * -> DEBUG_LED_PORT / DEBUG_LED_PIN_22_PIN; CPUCLK_FREQ = 80000000
 * (40MHz HFXT + SYSPLL)。你在 SysConfig 里改了实例名, 宏名随之变,
 * 以你工程实际生成的 ti_msp_dl_config.h 为准。
 */
#include "ti_msp_dl_config.h"

int main(void)
{
    /* 初始化时钟/GPIO/UART 等全部 SysConfig 配置, 用外设前调用一次 */
    SYSCFG_DL_init();

    while (1) {
        /* 板载 LED: PB22, 高电平点亮 */
        DL_GPIO_togglePins(DEBUG_LED_PORT, DEBUG_LED_PIN_22_PIN);

        /*
         * 约 0.5s 翻转一次。delay_cycles 是 DriverLib 唯一延时 API
         * (语义为"至少 N 个周期", 不精确, 只适合点灯这类粗延时;
         * 精确时序用定时器)。换算用生成宏 CPUCLK_FREQ, 不写死主频。
         * 若实际约 1.25s 才翻转, 说明没跑上 80MHz (约 32MHz),
         * 查 HFXT/时钟树配置并在烧录后按复位键再测。
         */
        delay_cycles(CPUCLK_FREQ / 2);
    }
}
