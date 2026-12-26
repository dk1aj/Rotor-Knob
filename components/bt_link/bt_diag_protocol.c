#include "bt_diag_protocol.h"

#define HELLO_INTERVAL_US 1000000
#define PING_INTERVAL_US 5000000
#define LINK_TIMEOUT_US 15000000

static bool send_frame(bt_diag_protocol_t *link, uint8_t type, const uint8_t *p, uint16_t len)
{
    if (link->send(link->ctx, type, p, len)) return true;
    ++link->status.tx_errors;
    return false;
}

static void hello(bt_diag_protocol_t *link, bool ask)
{
    const uint8_t payload[] = { BTL_PROTO, ask ? BTL_HELLO_ASK : 0, 'k', 'n', 'o', 'b' };
    send_frame(link, BTL_HELLO, payload, sizeof payload);
}

static void received_frame(bt_diag_protocol_t *link, int64_t now)
{
    const uint8_t *p = link->rx.buf;
    const uint16_t len = link->rx.len;
    bt_diag_status_t *status = &link->status;
    switch (link->rx.type) {
    case BTL_HELLO: {
        if (len < 2 || len > sizeof status->version + 1 || !p[0]) break;
        const bool ask = (p[1] & BTL_HELLO_ASK) != 0;
        if (!status->present || ask || status->proto != p[0]) {
            link->waiting = false;
            link->last_reply_us = now;
            link->next_send_us = now + 1000;
            status->rtt_valid = false;
        }
        status->present = true;
        status->proto = p[0];
        const size_t version_len = len - 2;
        size_t i = 0;
        for (; i < version_len && p[i + 2]; ++i) {
            const uint8_t c = p[i + 2];
            status->version[i] = c >= 32 && c <= 126 && c != '"' && c != '\\' ? c : '?';
        }
        status->version[i] = 0;
        if (ask) hello(link, false);
        return;
    }
    case BTL_PING:
        if (len != 4) break;
        send_frame(link, BTL_PONG, p, len);
        return;
    case BTL_PONG: {
        if (len != 4 || !link->waiting || !status->present) break;
        const uint32_t sequence = (uint32_t)p[0] | (uint32_t)p[1] << 8 |
                                  (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
        if (sequence != link->sequence || now - link->sent_us >= LINK_TIMEOUT_US) break;
        link->waiting = false;
        link->last_reply_us = now;
        status->rtt_us = (uint32_t)(now - link->sent_us);
        status->rtt_valid = true;
        ++status->pongs;
        return;
    }
    default:
        /* Bluetooth state, audio, PTT and update traffic have no consumer. */
        return;
    }
    ++status->message_errors;
}

void bt_diag_receive(bt_diag_protocol_t *link, const uint8_t *data, size_t len, int64_t now)
{
    for (size_t i = 0; i < len; ++i)
        if (btl_rx_put(&link->rx, data[i])) received_frame(link, now);
    link->status.frame_errors = link->rx.bad;
}

void bt_diag_tick(bt_diag_protocol_t *link, int64_t now)
{
    bt_diag_status_t *status = &link->status;
    if (status->present && now - link->last_reply_us >= LINK_TIMEOUT_US) {
        status->present = false;
        status->version[0] = 0;
        status->proto = 0;
        status->rtt_valid = false;
        link->waiting = false;
        link->next_send_us = now;
        ++status->timeouts;
    }
    if (now < link->next_send_us) return;
    if (!status->present) {
        hello(link, true);
        link->next_send_us = now + HELLO_INTERVAL_US;
        return;
    }
    const uint32_t seq = link->sequence + 1;
    const uint8_t payload[] = { seq, seq >> 8, seq >> 16, seq >> 24 };
    link->next_send_us = now + HELLO_INTERVAL_US;
    if (send_frame(link, BTL_PING, payload, sizeof payload)) {
        link->sequence = seq;
        link->sent_us = now;
        link->waiting = true;
        link->next_send_us = now + PING_INTERVAL_US;
        ++status->pings;
    }
}
