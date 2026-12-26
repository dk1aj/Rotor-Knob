/* SPDX-License-Identifier: Apache-2.0 */
#include "bt_diag_protocol.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

typedef struct {
    uint8_t type, payload[8];
    uint16_t len;
    unsigned transmissions;
    bool fail;
} wire_t;

static bool send(void *ctx, uint8_t type, const uint8_t *p, uint16_t len)
{
    wire_t *wire = ctx;
    assert(type == BTL_HELLO || type == BTL_PING || type == BTL_PONG);
    assert(len <= sizeof wire->payload);
    if (type == BTL_HELLO) assert(len >= 2 && !(p[1] & ~BTL_HELLO_ASK));
    if (wire->fail) return false;
    wire->type = type;
    wire->len = len;
    memcpy(wire->payload, p, len);
    ++wire->transmissions;
    return true;
}

static void receive(bt_diag_protocol_t *link, uint8_t type, const uint8_t *p,
                    uint16_t len, int64_t now, bool bad_crc)
{
    uint8_t frame[BTL_MAX_PAYLOAD + 7];
    size_t size = btl_frame(frame, type, p, len);
    if (bad_crc) frame[size - 1] ^= 0x40;
    bt_diag_receive(link, frame, 2, now);
    bt_diag_receive(link, frame + 2, size - 2, now);
}

int main(void)
{
    assert(btl_crc16(0xffff, (const uint8_t *)"123456789", 9) == 0x29b1);
    wire_t wire = { 0 };
    bt_diag_protocol_t link = { .send = send, .ctx = &wire };
    bt_diag_tick(&link, 0);
    assert(wire.transmissions == 1 && wire.type == BTL_HELLO);
    assert(!link.status.present && wire.payload[1] == BTL_HELLO_ASK);
    bt_diag_tick(&link, 999999);
    assert(wire.transmissions == 1);
    for (int64_t now = 1000000; now <= 4000000; now += 1000000) bt_diag_tick(&link, now);
    assert(wire.transmissions == 5 && !link.status.present && !link.status.timeouts);

    const uint8_t peer[] = { BTL_PROTO, BTL_HELLO_ASK | BTL_HELLO_UPDATE, '1', '.', '3', '3', '"', '\\', 1 };
    receive(&link, BTL_HELLO, peer, sizeof peer, 4500000, true);
    assert(link.status.frame_errors == 1 && !link.status.present);
    const uint8_t too_long[] = { BTL_SYNC0, BTL_SYNC1, BTL_HELLO, 1, 4 };
    bt_diag_receive(&link, too_long, sizeof too_long, 4500001);
    assert(link.status.frame_errors == 2 && !link.status.present);
    receive(&link, BTL_HELLO, peer, 1, 4500002, false);
    assert(link.status.message_errors == 1 && !link.status.present);
    receive(&link, BTL_HELLO, peer, sizeof peer, 4500003, false);
    assert(link.status.present && link.status.proto == BTL_PROTO);
    assert(!strcmp(link.status.version, "1.33???"));
    assert(wire.type == BTL_HELLO && wire.payload[1] == 0);

    const int64_t sent = 4510000;
    bt_diag_tick(&link, sent);
    assert(wire.type == BTL_PING && wire.len == 4 && link.status.pings == 1);
    uint8_t pong[4];
    memcpy(pong, wire.payload, sizeof pong);
    pong[0] ^= 0x80;
    receive(&link, BTL_PONG, pong, sizeof pong, sent + 50, false);
    receive(&link, BTL_PONG, pong, 3, sent + 51, false);
    assert(link.status.message_errors == 3 && !link.status.rtt_valid);
    pong[0] ^= 0x80;
    receive(&link, BTL_PONG, pong, sizeof pong, sent + 275, false);
    assert(link.status.rtt_valid && link.status.rtt_us == 275 && link.status.pongs == 1);
    receive(&link, BTL_PONG, pong, sizeof pong, sent + 500, false);
    assert(link.status.pongs == 1 && link.status.message_errors == 4);

    const unsigned before = wire.transmissions;
    receive(&link, BTL_EVT_STATE, peer, sizeof peer, sent + 8000000, false);
    receive(&link, BTL_UPD_INFO, peer, sizeof peer, sent + 9000000, false);
    assert(wire.transmissions == before);
    wire.fail = true;
    bt_diag_tick(&link, sent + 10000000);
    assert(link.status.tx_errors == 1 && link.status.pings == 1);
    wire.fail = false;
    bt_diag_tick(&link, sent + 11000000);
    assert(link.status.pings == 2);
    const int64_t timeout = sent + 15000275;
    bt_diag_tick(&link, timeout);
    assert(link.status.timeouts == 1 && !link.status.present && !link.status.rtt_valid);
    assert(link.status.proto == 0 && link.status.version[0] == 0);
    assert(wire.type == BTL_HELLO && wire.payload[1] == BTL_HELLO_ASK);
    receive(&link, BTL_HELLO, peer, sizeof peer, timeout + 1000, false);
    bt_diag_tick(&link, timeout + 10000);
    receive(&link, BTL_PONG, wire.payload, 4, timeout + 10400, false);
    assert(link.status.present && link.status.pongs == 2 && link.status.rtt_us == 400);
    puts("PASS UART diagnostic protocol: missing/delayed peer, fragmented frames, CRC/length errors, RTT correlation, TX error, timeout, reconnection, restricted TX");
    return 0;
}
