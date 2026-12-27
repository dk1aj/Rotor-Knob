/* SPDX-License-Identifier: Apache-2.0 */
#include "rotor.h"
#include <stdatomic.h>
#include <string.h>

/* Read or change the selection and its notification in a single atomic operation. */
static atomic_uint s_target;
#define TARGET_PENDING (1u << ROTOR_TARGET_ANGLE_BITS)
#define TARGET_REVISION_SHIFT (ROTOR_TARGET_ANGLE_BITS + 1u)
#define TARGET_VALID (UINT32_C(1) << 31)

int32_t rotor_geo_normalize_tenths(int32_t angle_tenths)
{
    int32_t a = angle_tenths % ROTOR_GEO_TURN_TENTHS;
    return a < 0 ? a + ROTOR_GEO_TURN_TENTHS : a;
}

int32_t rotor_geo_delta_tenths(int32_t actual_tenths, int32_t target_tenths)
{
    int32_t d = rotor_geo_normalize_tenths(target_tenths) -
                rotor_geo_normalize_tenths(actual_tenths);
    if (d > ROTOR_GEO_TURN_TENTHS / 2) d -= ROTOR_GEO_TURN_TENTHS;
    if (d < -ROTOR_GEO_TURN_TENTHS / 2) d += ROTOR_GEO_TURN_TENTHS;
    return d;
}

uint16_t rotor_target_detents(uint16_t target_deg, int32_t detents)
{
    int64_t next = (int64_t)target_deg + detents;
    if (next < 0) next = 0;
    if (next > ROTOR_MECH_MAX_DEG) next = ROTOR_MECH_MAX_DEG;
    return (uint16_t)next;
}

rotor_target_state_t rotor_target_state(void)
{
    const unsigned state = atomic_load(&s_target);
    return (rotor_target_state_t){
        .degrees = state & ROTOR_TARGET_ANGLE_MASK,
        .valid = (state & TARGET_VALID) != 0,
        .external_pending = (state & TARGET_PENDING) != 0,
        .external_revision = (state >> TARGET_REVISION_SHIFT) & ROTOR_TARGET_REVISION_MASK,
    };
}

bool rotor_target_select(uint16_t degrees)
{
    if (degrees > ROTOR_MECH_MAX_DEG) return false;
    unsigned state = atomic_load(&s_target);
    while (!atomic_compare_exchange_weak(&s_target, &state,
           (state & ~ROTOR_TARGET_ANGLE_MASK) | TARGET_VALID | degrees)) {}
    return true;
}

void rotor_target_turn(int32_t detents)
{
    unsigned state = atomic_load(&s_target);
    while (!atomic_compare_exchange_weak(&s_target, &state,
           (state & ~ROTOR_TARGET_ANGLE_MASK) | TARGET_VALID |
           rotor_target_detents(state & ROTOR_TARGET_ANGLE_MASK, detents))) {}
}

void rotor_target_receive_external(uint16_t degrees)
{
    if (degrees > ROTOR_MECH_MAX_DEG) return;
    /* The UDP task is the sole writer of the external revision. A new received
     * selection supersedes any encoder or browser selection made before it. */
    const uint32_t next = (rotor_target_state().external_revision + 1) & ROTOR_TARGET_REVISION_MASK;
    atomic_store(&s_target, (next << TARGET_REVISION_SHIFT) | TARGET_VALID | TARGET_PENDING | degrees);
}

void rotor_target_acknowledge_external(uint32_t revision)
{
    unsigned state = atomic_load(&s_target);
    while ((state & TARGET_PENDING) && ((state >> TARGET_REVISION_SHIFT) & ROTOR_TARGET_REVISION_MASK) == revision &&
           !atomic_compare_exchange_weak(&s_target, &state, state & ~TARGET_PENDING)) {}
}

bool rotor_parse_external_target(const char *data, size_t len, uint16_t *degrees)
{
    if (!data || !degrees || len != 11 || memcmp(data, "TARGET:", 7) || data[10] != '\r') return false;
    unsigned value = 0;
    for (size_t i = 7; i < 10; ++i) {
        if (data[i] < '0' || data[i] > '9') return false;
        value = value * 10 + (unsigned)(data[i] - '0');
    }
    if (value > ROTOR_MECH_MAX_DEG) return false;
    *degrees = (uint16_t)value;
    return true;
}

bool rotor_feedback_fresh(bool valid, uint32_t now_ms, uint32_t sample_ms)
{
    return valid && (uint32_t)(now_ms - sample_ms) < ROTOR_FEEDBACK_STALE_MS;
}

bool rotor_parse_az_reply(const char *data, size_t len, uint16_t *az_tenths)
{
    if (!data || !az_tenths || len < 7 || len > 24 || data[0] != 'A' ||
        data[1] != 'Z' || data[2] != ':') return false;

    /* A line terminator is part of the controller protocol; tolerate only
     * the optional LF following its required CR. */
    if (data[len - 1] != '\r' && !(len >= 2 && data[len - 2] == '\r' && data[len - 1] == '\n')) return false;
    size_t end = data[len - 1] == '\n' ? len - 2 : len - 1;
    if (end <= 3) return false;

    uint32_t whole = 0;
    size_t i = 3;
    size_t digits = 0;
    while (i < end && data[i] >= '0' && data[i] <= '9') {
        if (whole > 360u) return false;
        whole = whole * 10u + (uint32_t)(data[i++] - '0');
        digits++;
    }
    if (!digits || whole >= 360u) return false;

    uint32_t fraction = 0;
    if (i < end && data[i] == '.') {
        i++;
        if (i >= end || data[i] < '0' || data[i] > '9') return false;
        fraction = (uint32_t)(data[i++] - '0');
        /* More digits are accepted only when they are zero; precision is tenths. */
        while (i < end && data[i] >= '0' && data[i] <= '9') {
            if (data[i++] != '0') return false;
        }
    }
    if (i != end) return false;
    *az_tenths = (uint16_t)(whole * 10u + fraction);
    return true;
}
