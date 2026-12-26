#include "bt_diag.h"

#include <inttypes.h>
#include <stdio.h>

#include "bt_diag_protocol.h"
#include "bt_link_uart.h"
#include "esp_attr.h"
#include "esp_heap_caps.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/idf_additions.h"
#include "freertos/task.h"

#define DIAG_STACK_BYTES 3072
#define DIAG_RX_BYTES 2048

static const char *TAG = "companion";
static portMUX_TYPE s_lock = portMUX_INITIALIZER_UNLOCKED;
static EXT_RAM_BSS_ATTR bt_diag_protocol_t s_link;
static struct {
    bt_diag_status_t link;
    esp_err_t uart_error;
    int32_t internal_delta, psram_delta;
    bool running;
} s_snapshot;

static bool send_frame(void *ctx, uint8_t type, const uint8_t *payload, uint16_t len)
{
    (void)ctx;
    char frame[7 + 6];
    if (len > 6 || (type != BTL_HELLO && type != BTL_PING && type != BTL_PONG)) return false;
    if (uart_wait_tx_done(BTL_UART, 0) != ESP_OK) return false;
    const size_t size = btl_frame((uint8_t *)frame, type, payload, len);
    return uart_tx_chars(BTL_UART, frame, size) == (int)size;
}

static void diag_task(void *arg)
{
    (void)arg;
    const int32_t internal_before = heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    const int32_t psram_before = heap_caps_get_free_size(MALLOC_CAP_SPIRAM);
    const esp_err_t err = bt_link_uart_open(DIAG_RX_BYTES, 0);
    const int32_t internal_delta = internal_before -
        (int32_t)heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    const int32_t psram_delta = psram_before - (int32_t)heap_caps_get_free_size(MALLOC_CAP_SPIRAM);
    taskENTER_CRITICAL(&s_lock);
    s_snapshot.running = err == ESP_OK;
    s_snapshot.uart_error = err;
    s_snapshot.internal_delta = internal_delta;
    s_snapshot.psram_delta = psram_delta;
    taskEXIT_CRITICAL(&s_lock);
    if (err != ESP_OK) {
        ESP_LOGW(TAG, "UART diagnostics unavailable: %s", esp_err_to_name(err));
        vTaskDeleteWithCaps(NULL);
        return;
    }

    ESP_LOGI(TAG, "UART1 diagnostic RX ring %d bytes, PSRAM stack %d bytes, "
             "UART init heap delta internal=%" PRId32 " PSRAM=%" PRId32,
             DIAG_RX_BYTES, DIAG_STACK_BYTES, internal_delta, psram_delta);
    s_link.send = send_frame;
    for (;;) {
        uint8_t chunk[256];
        const int first = uart_read_bytes(BTL_UART, chunk, 1, pdMS_TO_TICKS(20));
        if (first == 1) {
            const int rest = uart_read_bytes(BTL_UART, chunk + 1, sizeof chunk - 1, 0);
            bt_diag_receive(&s_link, chunk, 1 + (rest > 0 ? rest : 0), esp_timer_get_time());
        }
        bt_diag_tick(&s_link, esp_timer_get_time());
        taskENTER_CRITICAL(&s_lock);
        s_snapshot.link = s_link.status;
        taskEXIT_CRITICAL(&s_lock);
        /* Bound work even if a faulty peer floods the UART. */
        vTaskDelay(1);
    }
}

void bt_diag_start(void)
{
    if (xTaskCreatePinnedToCoreWithCaps(diag_task, "companion_diag", DIAG_STACK_BYTES,
                                       NULL, 1, NULL, 0, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT) == pdPASS)
        return;
    taskENTER_CRITICAL(&s_lock);
    s_snapshot.uart_error = ESP_ERR_NO_MEM;
    taskEXIT_CRITICAL(&s_lock);
    ESP_LOGW(TAG, "UART diagnostics task unavailable: no memory");
}

int bt_diag_json(char *buffer, size_t capacity)
{
    bt_diag_status_t status;
    esp_err_t err;
    int32_t internal_delta, psram_delta;
    bool running;
    taskENTER_CRITICAL(&s_lock);
    status = s_snapshot.link;
    err = s_snapshot.uart_error;
    internal_delta = s_snapshot.internal_delta;
    psram_delta = s_snapshot.psram_delta;
    running = s_snapshot.running;
    taskEXIT_CRITICAL(&s_lock);
    char rtt[11] = "null";
    if (status.rtt_valid) snprintf(rtt, sizeof rtt, "%" PRIu32, status.rtt_us);
    return snprintf(buffer, capacity,
                    "{\"uart_running\":%s,\"uart_error\":%d,\"present\":%s,"
                    "\"version\":\"%s\",\"protocol\":%u,\"rtt_us\":%s,"
                    "\"pings\":%" PRIu32 ",\"pongs\":%" PRIu32 ",\"timeouts\":%" PRIu32 ","
                    "\"frame_errors\":%" PRIu32 ",\"message_errors\":%" PRIu32 ","
                    "\"tx_errors\":%" PRIu32 ",\"uart_heap_internal_delta\":%" PRId32 ","
                    "\"uart_heap_psram_delta\":%" PRId32 "}",
                    running ? "true" : "false", (int)err, status.present ? "true" : "false",
                    status.version, (unsigned)status.proto, rtt,
                    status.pings, status.pongs, status.timeouts, status.frame_errors,
                    status.message_errors, status.tx_errors, internal_delta, psram_delta);
}
