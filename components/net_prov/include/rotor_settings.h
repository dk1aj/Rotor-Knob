/* SPDX-License-Identifier: Apache-2.0 */
#pragma once
#include "esp_err.h"
#include "rotor_config.h"

/* Rotor settings are a versioned NVS blob, independent of SD health. Wi-Fi
 * continues to use net_prov's existing NVS profile list. */
esp_err_t rotor_settings_load(void);
uint32_t rotor_favorites_get(rotor_favorites_t *out);
esp_err_t rotor_favorite_save(unsigned slot, const char *name, uint16_t target, uint32_t revision);
uint32_t rotor_settings_get(rotor_config_t *out);
esp_err_t rotor_settings_save(const rotor_config_t *cfg, uint32_t generation);
/* Ordinary web saves must never reapply a Wi-Fi profile snapshot. */
esp_err_t rotor_settings_save_preserving_wifi(const rotor_config_t *cfg, uint32_t generation);
esp_err_t rotor_settings_backup(void);
esp_err_t rotor_settings_restore(uint32_t generation);
/* Hold the same lock used for saving across one short UDP send. A config
 * change invalidates every pending command; Demo never obtains this guard. */
bool rotor_settings_live_guard(uint32_t generation);
void rotor_settings_release(void);
void rotor_settings_ip(char *out, size_t cap);
void rotor_settings_set_haptic_available(bool available);
bool rotor_settings_haptic_available(void);
