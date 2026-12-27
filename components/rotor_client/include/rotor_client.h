/* SPDX-License-Identifier: Apache-2.0 */
#ifndef ROTOR_CLIENT_H
#define ROTOR_CLIENT_H
#include <stdbool.h>
#include <stdint.h>
#include "esp_err.h"
typedef enum { ROTOR_CMD_GO=1, ROTOR_CMD_STOP, ROTOR_CMD_PARK } rotor_cmd_t;
typedef struct {
    bool link_ok, position_valid, position_stale, simulated;
    uint16_t geographic_tenths;
    uint32_t age_ms, queries, replies, invalid_replies;
    uint32_t link_age_ms, unavailable_replies;
    uint32_t target_packets, invalid_target_packets;
    uint8_t last_command;
    bool last_send_ok;
} rotor_status_t;
esp_err_t rotor_client_start(void);
esp_err_t rotor_client_command(rotor_cmd_t command, uint16_t mechanical_target_deg, uint32_t generation);
/* Browser commands include the observed command revision. The first accepted
 * request advances it, so a delayed/repeated GO or PARK cannot be replayed. */
uint32_t rotor_client_command_revision(void);
esp_err_t rotor_client_command_checked(rotor_cmd_t command, uint16_t mechanical_target_deg,
                                       uint32_t generation, uint32_t revision);
void rotor_client_test(void);
void rotor_client_status(rotor_status_t *out);
#endif
