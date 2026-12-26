#include "bt_link_uart.h"

#include "board_pins.h"
#include "bt_link_proto.h"

esp_err_t bt_link_uart_open(int rx_bytes, int tx_bytes)
{
    const uart_config_t config = {
        .baud_rate = BTL_BAUD,
        .data_bits = UART_DATA_8_BITS,
        .parity = UART_PARITY_DISABLE,
        .stop_bits = UART_STOP_BITS_1,
        .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
        .source_clk = UART_SCLK_DEFAULT,
    };
    esp_err_t err = uart_driver_install(BTL_UART, rx_bytes, tx_bytes, 0, NULL, 0);
    if (err != ESP_OK) return err;
    err = uart_param_config(BTL_UART, &config);
    if (err == ESP_OK)
        err = uart_set_pin(BTL_UART, BOARD_PIN_COMPANION_TX, BOARD_PIN_COMPANION_RX,
                           UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE);
    if (err == ESP_OK) err = uart_set_rx_full_threshold(BTL_UART, 32);
    if (err == ESP_OK) err = uart_set_rx_timeout(BTL_UART, 4);
    if (err != ESP_OK) uart_driver_delete(BTL_UART);
    return err;
}
