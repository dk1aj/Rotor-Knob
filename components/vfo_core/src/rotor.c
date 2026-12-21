/* SPDX-License-Identifier: Apache-2.0 */
#include "rotor.h"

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
