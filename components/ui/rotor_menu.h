/* SPDX-License-Identifier: Apache-2.0 */
#pragma once
#include "lvgl.h"
#include "ui.h"
void rotor_menu_open(lv_obj_t *parent);
bool rotor_menu_active(void);
void rotor_menu_favorites_sync(const rotor_favorites_t *favorites, uint32_t revision);
void rotor_menu_sync(const rotor_config_t *cfg, uint32_t generation, const char *ip, const char *diag);
bool rotor_menu_take(rotor_menu_request_t *out);
void rotor_menu_result(const char *text);
