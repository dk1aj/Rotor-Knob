#include "companion_link.h"

#include <inttypes.h>

#include "driver/uart.h"
#include "esp_app_desc.h"
#include "esp_log.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/task.h"

#define LINK_UART UART_NUM_1
#define LINK_TX 23
#define LINK_RX 18
#define LOG_INTERVAL_US 60000000

static const char *TAG = "companion";
static companion_link_t link;

static bool send_frame(const uint8_t *frame, size_t size)
{
    if (uart_wait_tx_done(LINK_UART, pdMS_TO_TICKS(1)) != ESP_OK) return false;
    return uart_tx_chars(LINK_UART, (const char *)frame, size) == (int)size;
}

void app_main(void)
{
    link.version = esp_app_get_description()->version;
    link.send = send_frame;
    ESP_LOGI(TAG, "Rotor-Knob-Companion %s reset=%d", link.version, (int)esp_reset_reason());

    const uart_config_t config = {
        .baud_rate = BTL_BAUD,
        .data_bits = UART_DATA_8_BITS,
        .parity = UART_PARITY_DISABLE,
        .stop_bits = UART_STOP_BITS_1,
        .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
        .source_clk = UART_SCLK_DEFAULT,
    };
    QueueHandle_t events;
    esp_err_t error = uart_driver_install(LINK_UART, 2048, 0, 8, &events, 0);
    if (error == ESP_OK) {
        error = uart_param_config(LINK_UART, &config);
        if (error == ESP_OK) error = uart_set_pin(LINK_UART, LINK_TX, LINK_RX,
                                                UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE);
        if (error == ESP_OK) error = uart_set_rx_full_threshold(LINK_UART, 32);
        if (error == ESP_OK) error = uart_set_rx_timeout(LINK_UART, 4);
        if (error != ESP_OK) uart_driver_delete(LINK_UART);
    }
    if (error != ESP_OK) {
        ESP_LOGE(TAG, "UART1 initialization failed: %s", esp_err_to_name(error));
        return;
    }
    ESP_LOGI(TAG, "UART1 %d baud TX=%d RX=%d protocol=%u", BTL_BAUD, LINK_TX, LINK_RX, BTL_PROTO);

    uint32_t uart_errors = 0;
    uint32_t reported_hello = 0;
    int64_t next_log = esp_timer_get_time() + LOG_INTERVAL_US;
    for (;;) {
        uart_event_t event;
        for (unsigned i = 0; i < 8 && xQueueReceive(events, &event, 0); ++i) {
            switch (event.type) {
            case UART_FIFO_OVF:
            case UART_BUFFER_FULL:
                ++uart_errors;
                link.rx.state = 0;
                uart_flush_input(LINK_UART);
                break;
            case UART_FRAME_ERR:
            case UART_PARITY_ERR:
                ++uart_errors;
                break;
            default:
                break;
            }
        }

        uint8_t bytes[128];
        const int first = uart_read_bytes(LINK_UART, bytes, 1, pdMS_TO_TICKS(20));
        if (first == 1) {
            const int rest = uart_read_bytes(LINK_UART, bytes + 1, sizeof bytes - 1, 0);
            companion_link_receive(&link, bytes, 1 + (rest > 0 ? rest : 0));
        }

        const int64_t now = esp_timer_get_time();
        if ((!reported_hello && link.hello_tx) || now >= next_log) {
            reported_hello = link.hello_tx;
            next_log = now + LOG_INTERVAL_US;
            ESP_LOGI(TAG, "HELLO rx=%" PRIu32 " tx=%" PRIu32 " PING rx=%" PRIu32 " PONG tx=%" PRIu32
                     " frame=%" PRIu32 " payload=%" PRIu32 " uart=%" PRIu32 " tx_error=%" PRIu32
                     " heap=%" PRIu32 " min_heap=%" PRIu32,
                     link.hello_rx, link.hello_tx, link.ping_rx, link.pong_tx, link.rx.bad,
                     link.bad_payloads, uart_errors, link.tx_errors,
                     esp_get_free_heap_size(), esp_get_minimum_free_heap_size());
        }
        vTaskDelay(1);
    }
}
