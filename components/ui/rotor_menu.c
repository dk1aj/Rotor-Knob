/* SPDX-License-Identifier: Apache-2.0 */
#include "rotor_menu.h"
#if VFO_RADIO_ROTORKNOB
#include "rotor.h"
#include <stdio.h>
#include <stdatomic.h>
#include <string.h>

static lv_obj_t *root, *content, *header, *status, *editor, *diag_label;
static rotor_config_t current, draft;
static uint32_t generation, edit_generation;
static rotor_menu_request_t pending;
static atomic_bool active;
static int category = -1, field = -1;
static bool favorites_page;
static rotor_favorites_t favorites;
static uint32_t favorite_revision;
static rotor_menu_action_t confirm = RM_NONE;
static char ip_addr[20], diagnostics[192], notice[96];
static const char *categories[] = {"Rotor", "Display", "Station", "Network", "System"};

static void render(void);

static void label_style(lv_obj_t *label, uint32_t color, const lv_font_t *font)
{
    lv_obj_set_style_text_color(label, lv_color_hex(color), 0);
    lv_obj_set_style_text_font(label, font, 0);
}

static lv_obj_t *button(lv_obj_t *parent, const char *text, int w, int h, lv_event_cb_t cb, intptr_t arg)
{
    lv_obj_t *b = lv_button_create(parent);
    lv_obj_set_size(b, w, h);
    lv_obj_set_style_radius(b, 9, 0);
    lv_obj_set_style_bg_color(b, lv_color_hex(0x26394D), 0);
    lv_obj_set_style_border_width(b, 0, 0);
    lv_obj_set_style_pad_all(b, 3, 0);
    lv_obj_t *l = lv_label_create(b);
    lv_label_set_text(l, text);
    lv_label_set_long_mode(l, LV_LABEL_LONG_DOT);
    lv_obj_set_width(l, w - 10);
    lv_obj_set_style_text_align(l, LV_TEXT_ALIGN_CENTER, 0);
    label_style(l, 0xE3EDF8, &lv_font_montserrat_14);
    lv_obj_remove_flag(l, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_center(l);
    if (cb) lv_obj_add_event_cb(b, cb, LV_EVENT_CLICKED, (void *)arg);
    else lv_obj_remove_flag(b, LV_OBJ_FLAG_CLICKABLE);
    return b;
}

static void tell(const char *text)
{
    snprintf(notice, sizeof notice, "%s", text);
    if (status) lv_label_set_text(status, notice);
}

static void choose_category(lv_event_t *e)
{
    category = (int)(intptr_t)lv_event_get_user_data(e);
    field = -1; confirm = RM_NONE; notice[0] = 0;
    render();
}

static void choose_field(lv_event_t *e)
{
    field = (int)(intptr_t)lv_event_get_user_data(e);
    draft = current; edit_generation = generation;
    confirm = RM_NONE; notice[0] = 0;
    render();
}

static void back_cb(lv_event_t *e)
{
    (void)e;
    confirm = RM_NONE; notice[0] = 0;
    if (favorites_page) { favorites_page = false; render(); }
    else if (field >= 0) { field = -1; render(); }
    else if (category >= 0) { category = -1; render(); }
    else {
        lv_obj_delete(root);
        root = content = header = status = editor = diag_label = NULL;
        atomic_store(&active, false);
    }
}

static void submit(const char *value)
{
    if (pending.action != RM_NONE) { tell("Please wait"); return; }
    if (!rotor_config_set(&draft, field, value) || !rotor_config_valid(&draft)) {
        tell(field == RC_LOCATOR ? "Use valid 4, 6 or 8 chars" : "Invalid value / IP settings");
        return;
    }
    pending = (rotor_menu_request_t){ .action = RM_SAVE, .config = draft, .generation = edit_generation };
    field = -1; tell("Saving..."); render();
}

static void save_cb(lv_event_t *e)
{
    (void)e;
    if (editor) submit(lv_textarea_get_text(editor));
}

/* A single uppercase keypad covers every Maidenhead character. Its buttons
 * stay in fixed positions and there is no number-mode switch. */
static const char * const locator_keys[] = {
    "A", "B", "C", "D", "E", "F", "\n",
    "G", "H", "I", "J", "K", "L", "\n",
    "M", "N", "O", "P", "Q", "R", "\n",
    "S", "T", "U", "V", "W", "X", "\n",
    "0", "1", "2", "3", "4", "5", "\n",
    "6", "7", "8", "9", "CLR", LV_SYMBOL_BACKSPACE, ""
};

static void locator_key_cb(lv_event_t *e)
{
    lv_obj_t *keys = lv_event_get_target(e);
    const char *key = lv_buttonmatrix_get_button_text(keys, lv_buttonmatrix_get_selected_button(keys));
    if (!key || !editor) return;
    lv_textarea_set_cursor_pos(editor, LV_TEXTAREA_CURSOR_LAST);
    if (!strcmp(key, "CLR")) lv_textarea_set_text(editor, "");
    else if (!strcmp(key, LV_SYMBOL_BACKSPACE)) lv_textarea_delete_char(editor);
    else lv_textarea_add_char(editor, (uint32_t)key[0]);
    tell("4, 6 or 8 characters");
}

static void locator_editor(void)
{
    lv_obj_set_size(editor, 224, 32);
    lv_obj_set_style_pad_all(editor, 3, 0);
    lv_obj_t *keys = lv_buttonmatrix_create(content);
    lv_obj_set_size(keys, 224, 140);
    lv_buttonmatrix_set_map(keys, locator_keys);
    lv_buttonmatrix_set_button_ctrl_all(keys, LV_BUTTONMATRIX_CTRL_CLICK_TRIG);
    lv_obj_set_style_pad_all(keys, 2, 0);
    lv_obj_set_style_pad_row(keys, 2, 0);
    lv_obj_set_style_pad_column(keys, 2, 0);
    lv_obj_set_style_text_font(keys, &lv_font_montserrat_14, LV_PART_ITEMS);
    lv_obj_add_event_cb(keys, locator_key_cb, LV_EVENT_VALUE_CHANGED, NULL);
    lv_obj_t *actions = lv_obj_create(content);
    lv_obj_remove_style_all(actions);
    lv_obj_set_size(actions, 224, 32);
    lv_obj_remove_flag(actions, LV_OBJ_FLAG_SCROLLABLE);
    lv_obj_align(button(actions, "Cancel", 108, 32, back_cb, 0), LV_ALIGN_LEFT_MID, 0, 0);
    lv_obj_align(button(actions, "Save", 108, 32, save_cb, 0), LV_ALIGN_RIGHT_MID, 0, 0);
    tell("4, 6 or 8 characters");
}

static void choice_cb(lv_event_t *e)
{
    unsigned index = (unsigned)(intptr_t)lv_event_get_user_data(e);
    unsigned value = field == RC_ENCODER_STEP ? (index ? 5 : 1) : field == RC_ROTATION ? index * 180 : index;
    char text[8]; snprintf(text, sizeof text, "%u", value); submit(text);
}

static void action_cb(lv_event_t *e)
{
    rotor_menu_action_t action = (rotor_menu_action_t)(intptr_t)lv_event_get_user_data(e);
    if (pending.action != RM_NONE) { tell("Please wait"); return; }
    if (action != RM_TEST && confirm != action) { confirm = action; tell("Tap again to confirm"); return; }
    confirm = RM_NONE;
    pending = (rotor_menu_request_t){ .action = action, .generation = generation };
    tell(action == RM_TEST ? "AZ? query requested" : "Please wait...");
}

static void note(const char *text)
{
    lv_obj_t *l = lv_label_create(content);
    lv_obj_set_width(l, 224); lv_label_set_long_mode(l, LV_LABEL_LONG_WRAP);
    label_style(l, 0xBACBDD, &lv_font_montserrat_14);
    lv_label_set_text(l, text);
    diag_label = l;
}

static void rotor_diagnostics(char *text, size_t cap)
{
    snprintf(text, cap, "Controller (documented)\nGO +/- %.1f°; PARK %u°\nDisplay tolerance: %u°\n%s",
             ROTOR_CONTROLLER_GO_TOLERANCE_TENTHS / 10.0, (unsigned)ROTOR_CONTROLLER_PARK_TOLERANCE_TENTHS / 10,
             (unsigned)ROTOR_TOLERANCE_TENTHS / 10, diagnostics);
}

static void favorites_cb(lv_event_t *e)
{
    (void)e;
    favorites_page = true;
    render();
}

void rotor_menu_favorites_sync(const rotor_favorites_t *value, uint32_t revision)
{
    if (favorite_revision == revision) return;
    favorite_revision = revision;
    favorites = *value;
    if (root && favorites_page) render();
}

static void render(void)
{
    lv_obj_clean(content); editor = diag_label = NULL;
    lv_obj_set_scroll_dir(content, LV_DIR_VER);
    lv_obj_set_flex_flow(content, LV_FLEX_FLOW_COLUMN);
    lv_obj_set_style_pad_row(content, 5, 0);
    if (favorites_page) {
        lv_label_set_text(header, "Favorites");
        for (unsigned i = 0; i < ROTOR_FAVORITE_COUNT; ++i) {
            if (!favorites.slots[i].name[0]) continue;
            char text[64];
            snprintf(text, sizeof text, "%s  %u°", favorites.slots[i].name, favorites.slots[i].target);
            button(content, text, 224, 44, NULL, 0);
        }
        note("TARGET: use encoder\nEdit favorites in the web dashboard");
    } else if (field >= 0) {
        const rotor_field_t *f = &rotor_fields[field];
        lv_label_set_text(header, f->label);
        if (f->kind == RC_CHOICE) {
            unsigned index = 0;
            for (const char *p = f->choices; p && *p; ++index) {
                char text[32]; snprintf(text, sizeof text, "%.*s", (int)strcspn(p, "\n"), p);
                button(content, text, 224, 44, choice_cb, index);
                p = strchr(p, '\n'); if (p) ++p;
            }
        } else {
            char text[65]; rotor_config_text(&draft, field, text, sizeof text);
            editor = lv_textarea_create(content);
            lv_obj_set_size(editor, 224, 42);
            lv_textarea_set_one_line(editor, true);
            lv_textarea_set_max_length(editor, f->kind == RC_NUMBER ? 5 : f->size - 1);
            lv_textarea_set_text(editor, text);
            lv_textarea_set_password_mode(editor, f->kind == RC_PASSWORD);
            if (field == RC_LOCATOR) {
                locator_editor();
            } else {
                lv_obj_t *kb = lv_keyboard_create(content);
                lv_obj_set_size(kb, 224, 124);
                lv_keyboard_set_mode(kb, f->kind == RC_NUMBER || field == RC_HOST || (field >= RC_IP && field <= RC_DNS)
                                    ? LV_KEYBOARD_MODE_NUMBER : LV_KEYBOARD_MODE_TEXT_LOWER);
                lv_keyboard_set_textarea(kb, editor);
                lv_obj_add_event_cb(kb, save_cb, LV_EVENT_READY, NULL);
                lv_obj_t *actions = lv_obj_create(content);
                lv_obj_remove_style_all(actions);
                lv_obj_set_size(actions, 224, 34);
                lv_obj_remove_flag(actions, LV_OBJ_FLAG_SCROLLABLE);
                lv_obj_align(button(actions, "Cancel", 108, 34, back_cb, 0), LV_ALIGN_LEFT_MID, 0, 0);
                lv_obj_align(button(actions, "Save", 108, 34, save_cb, 0), LV_ALIGN_RIGHT_MID, 0, 0);
            }
        }
    } else if (category < 0) {
        lv_label_set_text(header, "CONFIG");
        for (int i = 0; i < 5; ++i) button(content, categories[i], 224, 37, choose_category, i);
    } else {
        lv_label_set_text(header, categories[category]);
        for (int i = 0; i < RC_FIELD_COUNT; ++i) {
            if ((int)rotor_fields[i].category != category) continue;
            char value[65], text[100];
            rotor_config_display(&current, i, value, sizeof value);
            snprintf(text, sizeof text, "%s\n%s", rotor_fields[i].label, value);
            button(content, text, 224, 48, choose_field, i);
        }
        if (category == RC_ROTOR) {
            button(content, "Connection test (AZ?)", 224, 38, action_cb, RM_TEST);
            button(content, "Favorites", 224, 38, favorites_cb, 0);
            char text[300]; rotor_diagnostics(text, sizeof text); note(text);
        } else if (category == RC_NETWORK) {
            char text[100]; snprintf(text, sizeof text, "Current IP: %s\nWi-Fi/IP changes apply on reboot", ip_addr[0] ? ip_addr : "offline"); note(text);
        } else if (category == RC_SYSTEM) {
            button(content, "Backup config", 224, 39, action_cb, RM_BACKUP);
            button(content, "Restore config", 224, 39, action_cb, RM_RESTORE);
            button(content, "Reboot", 224, 39, action_cb, RM_REBOOT);
            note(diagnostics);
        }
    }
    lv_obj_scroll_to_y(content, 0, LV_ANIM_OFF);
    lv_label_set_text(status, notice);
}

bool rotor_menu_active(void) { return atomic_load(&active); }

void rotor_menu_open(lv_obj_t *parent)
{
    if (root) return;
    category = field = -1; favorites_page = false; confirm = RM_NONE; notice[0] = 0;
    root = lv_obj_create(parent);
    atomic_store(&active, true);
    lv_obj_remove_style_all(root); lv_obj_set_size(root, 360, 360);
    lv_obj_set_style_bg_color(root, lv_color_hex(0x0B1424), 0);
    lv_obj_set_style_bg_opa(root, LV_OPA_COVER, 0);
    lv_obj_remove_flag(root, LV_OBJ_FLAG_SCROLLABLE | LV_OBJ_FLAG_EVENT_BUBBLE | LV_OBJ_FLAG_GESTURE_BUBBLE);
    header = lv_label_create(root); label_style(header, 0xFFFFFF, &lv_font_montserrat_20);
    lv_obj_align(header, LV_ALIGN_TOP_MID, 0, 29);
    content = lv_obj_create(root);
    lv_obj_remove_style_all(content); lv_obj_set_size(content, 236, 232);
    lv_obj_set_pos(content, 62, 58);
    lv_obj_set_style_pad_all(content, 5, 0);
    lv_obj_set_scrollbar_mode(content, LV_SCROLLBAR_MODE_AUTO);
    lv_obj_set_style_bg_color(content, lv_color_hex(0x7794B2), LV_PART_SCROLLBAR);
    lv_obj_set_style_bg_opa(content, LV_OPA_70, LV_PART_SCROLLBAR);
    lv_obj_set_style_width(content, 3, LV_PART_SCROLLBAR);
    status = lv_label_create(root); lv_obj_set_width(status, 228);
    lv_label_set_long_mode(status, LV_LABEL_LONG_DOT);
    lv_obj_set_style_text_align(status, LV_TEXT_ALIGN_CENTER, 0);
    label_style(status, 0xFFB84D, &lv_font_montserrat_14);
    lv_obj_align(status, LV_ALIGN_TOP_MID, 0, 290);
    /* Center the sole navigation button on the circular glass. Retain the
     * original hit target through finger roll, just as on the dial's CONFIG.
     * The extended area starts below the scrolling content. */
    lv_obj_t *back = button(root, "Back", 120, 36, back_cb, 0);
    lv_obj_align(back, LV_ALIGN_CENTER, 0, 142);
    lv_obj_set_ext_click_area(back, 8);
    lv_obj_add_flag(back, LV_OBJ_FLAG_CLICKABLE | LV_OBJ_FLAG_PRESS_LOCK);
    lv_obj_remove_flag(back, LV_OBJ_FLAG_EVENT_BUBBLE | LV_OBJ_FLAG_GESTURE_BUBBLE);
    render();
}

void rotor_menu_sync(const rotor_config_t *cfg, uint32_t gen, const char *ip, const char *diag)
{
    bool changed = generation != gen || memcmp(&current, cfg, sizeof current);
    current = *cfg; generation = gen;
    snprintf(ip_addr, sizeof ip_addr, "%s", ip ? ip : "");
    snprintf(diagnostics, sizeof diagnostics, "%s", diag ? diag : "");
    if (!root || field >= 0 || favorites_page) return;
    if (changed) render();
    else if (diag_label && category == RC_SYSTEM && strcmp(lv_label_get_text(diag_label), diagnostics)) lv_label_set_text(diag_label, diagnostics);
    else if (diag_label && category == RC_NETWORK) {
        char text[100]; snprintf(text, sizeof text, "Current IP: %s\nWi-Fi/IP changes apply on reboot", ip_addr[0] ? ip_addr : "offline");
        if (strcmp(lv_label_get_text(diag_label), text)) lv_label_set_text(diag_label, text);
    }
    else if (diag_label && category == RC_ROTOR) {
        char text[300]; rotor_diagnostics(text, sizeof text);
        if (strcmp(lv_label_get_text(diag_label), text)) lv_label_set_text(diag_label, text);
    }
}

bool rotor_menu_take(rotor_menu_request_t *out)
{
    if (pending.action == RM_NONE) return false;
    *out = pending; pending.action = RM_NONE; return true;
}

void rotor_menu_result(const char *text) { tell(text); }
#endif
