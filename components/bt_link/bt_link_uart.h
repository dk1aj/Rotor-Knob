#pragma once

#include "driver/uart.h"

#define BTL_UART UART_NUM_1

esp_err_t bt_link_uart_open(int rx_bytes, int tx_bytes);
