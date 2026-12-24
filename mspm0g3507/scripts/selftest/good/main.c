#include "ti_msp_dl_config.h"
int main(void) {
    SYSCFG_DL_init();
    NVIC_ClearPendingIRQ(UART_0_INST_INT_IRQN);
    NVIC_EnableIRQ(UART_0_INST_INT_IRQN);
    while (1) {
        DL_GPIO_togglePins(GPIO_LEDS_PORT, GPIO_LEDS_USER_LED_1_PIN);
        DL_Common_delayCycles(32000000); /* 示例: 约1s@32MHz */
        while (DL_UART_Main_isBusy(UART_0_INST)) { }
        DL_UART_Main_transmitData(UART_0_INST, 'A');
    }
}
