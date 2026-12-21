/* SPDX-License-Identifier: Apache-2.0 */
#pragma once
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define ROTOR_CONFIG_VERSION 1u
#define ROTOR_FAVORITE_COUNT 10u
#define ROTOR_FAVORITE_NAME_BYTES 30u
typedef struct {
    char name[ROTOR_FAVORITE_NAME_BYTES + 1];
    uint16_t target;
} rotor_favorite_t;
typedef struct {
    uint32_t version;
    rotor_favorite_t slots[ROTOR_FAVORITE_COUNT];
} rotor_favorites_t;
typedef struct {
    uint32_t version;
    char host[16], callsign[16], locator[9];
    char ip[16], mask[16], gateway[16], dns[16];
    char ssid[33], password[65]; /* snapshot of existing Wi-Fi profiles */
    uint16_t command_port, local_port, encoder_step, brightness, rotation;
    uint16_t saver, idle_minutes, ring, opacity, long_path, dhcp, demo, haptic;
} rotor_config_t;

typedef enum { RC_ROTOR, RC_DISPLAY, RC_STATION, RC_NETWORK, RC_SYSTEM } rotor_category_t;
typedef enum { RC_TEXT, RC_NUMBER, RC_CHOICE, RC_PASSWORD } rotor_field_kind_t;
typedef enum {
    RC_HOST, RC_COMMAND_PORT, RC_LOCAL_PORT, RC_ENCODER_STEP,
    RC_BRIGHTNESS, RC_ROTATION, RC_SAVER, RC_IDLE, RC_RING, RC_OPACITY,
    RC_CALLSIGN, RC_LOCATOR, RC_PATH, RC_SSID, RC_WIFI_PASS, RC_DHCP,
    RC_IP, RC_MASK, RC_GATEWAY, RC_DNS, RC_DEMO, RC_HAPTIC, RC_FIELD_COUNT
} rotor_field_id_t;
typedef struct {
    const char *key, *label;
    rotor_category_t category;
    rotor_field_kind_t kind;
    size_t offset, size;
    uint16_t min, max;
    const char *choices; /* newline-separated display labels; values are indices */
} rotor_field_t;
extern const rotor_field_t rotor_fields[RC_FIELD_COUNT];
void rotor_config_defaults(rotor_config_t *out);
bool rotor_config_valid(const rotor_config_t *cfg);
bool rotor_config_set(rotor_config_t *cfg, rotor_field_id_t field, const char *value);
void rotor_config_text(const rotor_config_t *cfg, rotor_field_id_t field, char *out, size_t cap);
void rotor_config_display(const rotor_config_t *cfg, rotor_field_id_t field, char *out, size_t cap);
bool rotor_config_ipv4(const char *text, uint32_t *out);
