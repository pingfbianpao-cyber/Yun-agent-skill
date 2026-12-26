/* 违规样例: 每类违规各一处, 检查器应全部拦下 */
#include "driver/gpio.h"
#include "driver/i2c.h"
#include "esp_wifi.h"

void setup(void) /* Arduino 入口混进 IDF 工程 */
{
    gpio_config_t io = {
        .pin_bit_mask = (1ULL << 27) | (1ULL << 45) | (1ULL << 19),
        .mode = GPIO_MODE_OUTPUT,
    };
    gpio_config(&io);
    gpio_set_level(GPIO_NUM_43, 1);      /* 占用 UART0 TX */
    gpio_set_level(GPIO_NUM_0, 0);       /* strapping 脚未交代复位电平 */
    HAL_GPIO_WritePin(0, 0, 1);          /* STM32 HAL 残留 */
    int v = adc2_get_raw(0, 0, 0);       /* 旧 ADC 驱动 */
    (void)v;
    i2c_param_config(0, 0);              /* legacy I2C */
    esp_wifi_init(0);
    adc_oneshot_unit_init_cfg_t c = { .unit_id = ADC_UNIT_2 }; /* ADC2 + Wi-Fi */
    (void)c;
}
