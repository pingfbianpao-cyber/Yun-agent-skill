# idf-empty — ESP32-S3 ESP-IDF 最小工程模板

复制本目录为新工程后:

1. `idf.py set-target esp32s3`
2. 按板子改 `main/main.c` 的 LED_GPIO（示例值，先查板载 LED 实际引脚）
3. `idf.py build`
4. `idf.py -p <端口> flash monitor`

纪律：`sdkconfig` 是生成物不手改，配置增量沉淀到 `sdkconfig.defaults`；
交付前跑 skill 的 `scripts/validate.py <工程目录>`。

状态：起草版，未编译验证（起草环境无 ESP-IDF），待真机/真工具链确认后定版。
