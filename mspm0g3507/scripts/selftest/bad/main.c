#include "main.h"
int main(void) {
    HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_5);
    DL_DMA_setDstAddr(DMA, 0, 0);
    DL_UART_transmitData(UART0, 'x');
    DL_FooBar_doMagic(1);
    while (1) { }
}
