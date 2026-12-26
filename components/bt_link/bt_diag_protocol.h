#pragma once

#include <stdbool.h>
#include "bt_link_proto.h"

typedef struct {
    bool present;
    bool rtt_valid;
    uint8_t proto;
    char version[33];
    uint32_t rtt_us;
    uint32_t pings, pongs, timeouts;
    uint32_t frame_errors, message_errors, tx_errors;
} bt_diag_status_t;

typedef bool (*bt_diag_send_t)(void *ctx, uint8_t type, const uint8_t *payload, uint16_t len);

typedef struct {
    btl_rx_t rx;
    bt_diag_status_t status;
    bt_diag_send_t send;
    void *ctx;
    int64_t next_send_us, last_reply_us, sent_us;
    uint32_t sequence;
    bool waiting;
} bt_diag_protocol_t;

void bt_diag_receive(bt_diag_protocol_t *link, const uint8_t *data, size_t len, int64_t now);
void bt_diag_tick(bt_diag_protocol_t *link, int64_t now);
