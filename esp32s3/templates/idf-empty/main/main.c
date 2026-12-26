/* ESP32-S3 ESP-IDF 最小骨架: 点灯 + 日志。引脚为示例, 实际按引脚分配表改。 */
#include "driver/gpio.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

static const char *TAG = "idf-empty";
#define LED_GPIO GPIO_NUM_4 /* 示例引脚: 先查板载 LED 实际接法, 待实测 */

void app_main(void)
{
    gpio_config_t io = {
        .pin_bit_mask = (1ULL << LED_GPIO),
        .mode = GPIO_MODE_OUTPUT,
    };
    ESP_ERROR_CHECK(gpio_config(&io));
    ESP_LOGI(TAG, "idf-empty start");
    while (1) {
        gpio_set_level(LED_GPIO, 1);
        vTaskDelay(pdMS_TO_TICKS(500)); /* 示例延时 */
        gpio_set_level(LED_GPIO, 0);
        vTaskDelay(pdMS_TO_TICKS(500));
    }
}
