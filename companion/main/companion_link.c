#include "companion_link.h"

#include <string.h>

#define VERSION_MAX 32

static bool reply(companion_link_t *link, uint8_t type, const uint8_t *payload, uint16_t size)
{
    uint8_t frame[7 + 2 + VERSION_MAX];
    if (link->send(frame, btl_frame(frame, type, payload, size))) return true;
    ++link->tx_errors;
    return false;
}

static void handle_frame(companion_link_t *link)
{
    const uint8_t *payload = link->rx.buf;
    const uint16_t size = link->rx.len;
    switch (link->rx.type) {
    case BTL_HELLO: {
        if (size < 2 || size > 2 + VERSION_MAX || payload[0] == 0) break;
        ++link->hello_rx;
        if (!(payload[1] & BTL_HELLO_ASK)) return;

        uint8_t hello[2 + VERSION_MAX] = { BTL_PROTO, 0 };
        size_t length = 0;
        while (length < VERSION_MAX && link->version[length]) ++length;
        memcpy(hello + 2, link->version, length);
        if (reply(link, BTL_HELLO, hello, 2 + length)) ++link->hello_tx;
        return;
    }
    case BTL_PING:
        if (size != 4) break;
        ++link->ping_rx;
        if (reply(link, BTL_PONG, payload, size)) ++link->pong_tx;
        return;
    default:
        return;
    }
    ++link->bad_payloads;
}

void companion_link_receive(companion_link_t *link, const uint8_t *bytes, size_t size)
{
    for (size_t i = 0; i < size; ++i)
        if (btl_rx_put(&link->rx, bytes[i])) handle_frame(link);
}
