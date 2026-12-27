/* SPDX-License-Identifier: Apache-2.0 */
/* Rotor-Knob angle and UDP position rules. Pure C: shared by firmware and host tests. */
#ifndef VFO_ROTOR_H
#define VFO_ROTOR_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define ROTOR_GEO_TURN_TENTHS 3600
#define ROTOR_MECH_MAX_DEG 450
#define ROTOR_EXTERNAL_TARGET_PORT 12002u
#define ROTOR_TARGET_ANGLE_BITS 9u
#define ROTOR_TARGET_ANGLE_MASK ((1u << ROTOR_TARGET_ANGLE_BITS) - 1u)
#define ROTOR_TARGET_REVISION_MASK ((1u << 21) - 1u)
#define ROTOR_FEEDBACK_STALE_MS 3000u
#define ROTOR_AZ_UNAVAILABLE "AZ:NA\r"
#define ROTOR_TOLERANCE_TENTHS 20
/* Read-only documented controller constants, verified from the accepted
 * Yaesu-G1000DXC-Remote include/virtual_rotor.h (blob 1714a11c...,
 * lines 11 and 149-150). AZ? does not report these values at runtime. */
#define ROTOR_CONTROLLER_GO_TOLERANCE_TENTHS 25
#define ROTOR_CONTROLLER_PARK_TOLERANCE_TENTHS 0

/* Geographic angle normalized to [0, 3600) tenths of a degree. */
int32_t rotor_geo_normalize_tenths(int32_t angle_tenths);

/* Shortest signed geographic difference from actual to target, in tenths.
 * Exact opposition is represented clockwise as +1800. */
int32_t rotor_geo_delta_tenths(int32_t actual_tenths, int32_t target_tenths);

/* Encoder changes the explicit mechanical request, bounded to 0..450 degrees. */
uint16_t rotor_target_detents(uint16_t target_deg, int32_t detents);

typedef struct {
    uint16_t degrees;
    bool valid;
    bool external_pending;
    uint32_t external_revision;
} rotor_target_state_t;

rotor_target_state_t rotor_target_state(void);
bool rotor_target_select(uint16_t degrees);
void rotor_target_turn(int32_t detents);
void rotor_target_receive_external(uint16_t degrees);
void rotor_target_acknowledge_external(uint32_t revision);

/* Informational mechanical target, sent separately from measured AZ feedback. */
bool rotor_parse_external_target(const char *data, size_t len, uint16_t *degrees);

/* True only while validated feedback is younger than the stale threshold.
 * Unsigned subtraction intentionally handles uint32 tick wrap. */
bool rotor_feedback_fresh(bool valid, uint32_t now_ms, uint32_t sample_ms);

/* Parse the verified geographic reply `AZ:x.y\r` (optional final LF).
 * Return the value as tenths of a degree; reject malformed and >=360 values. */
bool rotor_parse_az_reply(const char *data, size_t len, uint16_t *az_tenths);

#endif
