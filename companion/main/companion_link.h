#pragma once

#include "bt_link_proto.h"

#include <stdbool.h>

typedef bool (*companion_send_t)(const uint8_t *frame, size_t size);

typedef struct {
    btl_rx_t rx;
    companion_send_t send;
    const char *version;
    uint32_t hello_rx;
    uint32_t hello_tx;
    uint32_t ping_rx;
    uint32_t pong_tx;
    uint32_t bad_payloads;
    uint32_t tx_errors;
} companion_link_t;

void companion_link_receive(companion_link_t *link, const uint8_t *bytes, size_t size);
