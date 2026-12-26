#include "bt_diag_protocol.h"
#include "companion_link.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

static struct wire {
    uint8_t bytes[64];
    size_t size;
} to_companion, to_primary;

static void enqueue(struct wire *wire, const uint8_t *bytes, size_t size)
{
    assert(wire->size == 0 && size <= sizeof wire->bytes);
    memcpy(wire->bytes, bytes, size);
    wire->size = size;
}

static bool primary_send(void *context, uint8_t type, const uint8_t *payload, uint16_t size)
{
    (void)context;
    uint8_t frame[32];
    assert(size <= sizeof frame - 7);
    enqueue(&to_companion, frame, btl_frame(frame, type, payload, size));
    return true;
}

static bool companion_send(const uint8_t *frame, size_t size)
{
    enqueue(&to_primary, frame, size);
    return true;
}

static void deliver(companion_link_t *companion, bt_diag_protocol_t *primary, int64_t now)
{
    const size_t size = to_companion.size;
    to_companion.size = 0;
    for (size_t i = 0; i < size; ++i)
        companion_link_receive(companion, to_companion.bytes + i, 1);
    const size_t reply_size = to_primary.size;
    to_primary.size = 0;
    for (size_t i = 0; i < reply_size; ++i)
        bt_diag_receive(primary, to_primary.bytes + i, 1, now);
}

int main(void)
{
    bt_diag_protocol_t primary = { .send = primary_send };
    const companion_link_t initial = { .send = companion_send, .version = "v0.1.0" };
    companion_link_t companion = initial;

    bt_diag_tick(&primary, 0);
    assert(!primary.status.present);
    to_companion.size = 0; /* The peer starts after the first HELLO. */

    bt_diag_tick(&primary, 1000000);
    deliver(&companion, &primary, 1000100);
    assert(primary.status.present && primary.status.proto == BTL_PROTO);
    assert(!strcmp(primary.status.version, initial.version));
    assert(companion.hello_rx == 1 && companion.hello_tx == 1);

    bt_diag_tick(&primary, 1002000);
    deliver(&companion, &primary, 1002300);
    assert(primary.status.pings == 1 && primary.status.pongs == 1);
    assert(primary.status.rtt_valid && primary.status.rtt_us == 300);
    assert(companion.ping_rx == 1 && companion.pong_tx == 1);

    const uint8_t sequence[] = { 0x12, 0x34, 0x56, 0x78 };
    uint8_t frame[20];
    size_t size = btl_frame(frame, BTL_PING, sequence, sizeof sequence);
    frame[size - 1] ^= 0x80;
    companion_link_receive(&companion, frame, size);
    assert(companion.rx.bad == 1 && !to_primary.size);

    size = btl_frame(frame, BTL_PING, sequence, 3);
    companion_link_receive(&companion, frame, size);
    assert(companion.bad_payloads == 1 && !to_primary.size);
    size = btl_frame(frame, BTL_CMD_CONNECT, sequence, sizeof sequence);
    companion_link_receive(&companion, frame, size);
    assert(!to_primary.size);

    bt_diag_tick(&primary, 16002300);
    assert(!primary.status.present && primary.status.timeouts == 1);
    to_companion.size = 0;
    companion = initial; /* Clean companion restart. */
    bt_diag_tick(&primary, 17002300);
    deliver(&companion, &primary, 17002400);
    assert(primary.status.present && companion.hello_tx == 1);
    bt_diag_tick(&primary, 17004000);
    deliver(&companion, &primary, 17004250);
    assert(primary.status.pongs == 2 && primary.status.rtt_us == 250);
    assert(companion.pong_tx == 1);

    puts("PASS paired firmware protocol: HELLO identity, correlated PONG, bad CRC, "
         "invalid lengths, ignored commands and reconnect after peer reset");
    return 0;
}
