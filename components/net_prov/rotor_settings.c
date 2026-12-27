/* SPDX-License-Identifier: Apache-2.0 */
#include "rotor_settings.h"
#include "rotor.h"
#include "net_prov.h"
#include "nvs.h"
#include "esp_netif.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include <stdio.h>
#include <stdatomic.h>
#include <string.h>

#if VFO_RADIO_ROTORKNOB
static const char *TAG = "rotor_settings";
static SemaphoreHandle_t s_lock;
static rotor_config_t s_cfg;
static uint32_t s_generation;
static rotor_favorites_t s_favorites;
static uint32_t s_favorite_revision;

static bool favorite_valid(const rotor_favorite_t *favorite)
{
    if (!memchr(favorite->name, 0, sizeof favorite->name) ||
        favorite->target > ROTOR_MECH_MAX_DEG) return false;
    bool visible = false;
    const unsigned char *p = (const unsigned char *)favorite->name;
    while (*p) {
        uint32_t cp = *p++;
        if (cp >= 0x80) {
            unsigned continuation;
            uint32_t minimum;
            if (cp >= 0xC2 && cp <= 0xDF) { continuation = 1; minimum = 0x80; cp &= 0x1F; }
            else if (cp >= 0xE0 && cp <= 0xEF) { continuation = 2; minimum = 0x800; cp &= 0x0F; }
            else if (cp >= 0xF0 && cp <= 0xF4) { continuation = 3; minimum = 0x10000; cp &= 0x07; }
            else return false;
            while (continuation--) {
                if ((*p & 0xC0) != 0x80) return false;
                cp = (cp << 6) | (*p++ & 0x3F);
            }
            if (cp < minimum || cp > 0x10FFFF || (cp >= 0xD800 && cp <= 0xDFFF)) return false;
        }
        if (cp < 32 || (cp >= 0x7F && cp <= 0x9F)) return false;
        if (cp != ' ') visible = true;
    }
    return !favorite->name[0] || visible;
}
static atomic_bool s_haptic_available;
void rotor_settings_set_haptic_available(bool available) { atomic_store(&s_haptic_available, available); }
bool rotor_settings_haptic_available(void) { return atomic_load(&s_haptic_available); }
typedef struct {
    rotor_config_t cfg;
    uint32_t count;
    net_wifi_t wifi[NET_PROV_WIFIS];
} rotor_backup_t;

static esp_err_t read_blob(const char *key, void *out, size_t size)
{
    nvs_handle_t nvs;
    esp_err_t err = nvs_open("rotorcfg", NVS_READONLY, &nvs);
    if (err != ESP_OK) return err;
    size_t length = size;
    err = nvs_get_blob(nvs, key, out, &length);
    nvs_close(nvs);
    return err == ESP_OK && length != size ? ESP_ERR_INVALID_SIZE : err;
}

static esp_err_t write_blob(const char *key, const void *value, size_t size)
{
    nvs_handle_t nvs;
    esp_err_t err = nvs_open("rotorcfg", NVS_READWRITE, &nvs);
    if (err != ESP_OK) return err;
    err = nvs_set_blob(nvs, key, value, size);
    if (err == ESP_OK) err = nvs_commit(nvs);
    nvs_close(nvs);
    return err;
}

static void wifi_snapshot(rotor_config_t *cfg)
{
    net_wifi_t w = {0};
    net_prov_wifi_get(0, &w);
    memcpy(cfg->ssid, w.ssid, sizeof cfg->ssid);
    memcpy(cfg->password, w.pass, sizeof cfg->password);
}

esp_err_t rotor_settings_load(void)
{
    if (!s_lock) s_lock = xSemaphoreCreateMutex();
    if (!s_lock) return ESP_ERR_NO_MEM;
    rotor_config_t cfg;
    esp_err_t err = read_blob("active", &cfg, sizeof cfg);
    if (err == ESP_OK && rotor_config_valid(&cfg)) {
        s_cfg = cfg;
    } else {
        rotor_config_defaults(&s_cfg);
        /* Upgrade from v0.1.0, whose endpoint and display lived in KV. */
        if (err == ESP_ERR_NVS_NOT_FOUND) {
            const vfo_cfg_t *old = net_prov_cfg();
            rotor_config_set(&s_cfg, RC_HOST, old->radio_host);
            if (old->radio_port) s_cfg.command_port = old->radio_port;
            s_cfg.brightness = net_prov_brightness();
            s_cfg.rotation = net_prov_turned() ? 180 : 0;
            net_screen_t screen;
            net_prov_screen(&screen);
            s_cfg.saver = screen.saver == NET_SAVER_CLOCK ? 1 : screen.saver == NET_SAVER_DIGITAL ? 2 : 0;
            if (screen.after && screen.after <= 1440) s_cfg.idle_minutes = screen.after;
            if (!rotor_config_valid(&s_cfg)) rotor_config_defaults(&s_cfg);
            err = write_blob("active", &s_cfg, sizeof s_cfg);
        } else {
            if (err == ESP_OK) err = ESP_ERR_INVALID_STATE;
            ESP_LOGW(TAG, "Saved rotor configuration preserved after load failure: %s", esp_err_to_name(err));
        }
    }
    /* Independent, versioned record: upgrading preserves the existing
     * active and backup config layouts, including Wi-Fi profile migration. */
    rotor_favorites_t favorites;
    bool valid = read_blob("favorites", &favorites, sizeof favorites) == ESP_OK && favorites.version == 1;
    for (unsigned i = 0; valid && i < ROTOR_FAVORITE_COUNT; ++i)
        valid = favorite_valid(&favorites.slots[i]);
    s_favorites = valid ? favorites : (rotor_favorites_t){ .version = 1 };
    s_favorite_revision = 1;
    s_generation = 1;
    ESP_LOGI(TAG, "Rotor configuration loaded from NVS; storage status %s", esp_err_to_name(err));
    return err;
}

uint32_t rotor_settings_get(rotor_config_t *out)
{
    if (!s_lock) { if (out) rotor_config_defaults(out); return 0; }
    xSemaphoreTake(s_lock, portMAX_DELAY);
    uint32_t generation = s_generation;
    if (out) { *out = s_cfg; wifi_snapshot(out); }
    xSemaphoreGive(s_lock);
    return generation;
}

uint32_t rotor_favorites_get(rotor_favorites_t *out)
{
    if (!s_lock) {
        if (out) *out = (rotor_favorites_t){ .version = 1 };
        return 0;
    }
    xSemaphoreTake(s_lock, portMAX_DELAY);
    if (out) *out = s_favorites;
    uint32_t revision = s_favorite_revision;
    xSemaphoreGive(s_lock);
    return revision;
}

esp_err_t rotor_favorite_save(unsigned slot, const char *name, uint16_t target, uint32_t revision)
{
    if (!s_lock || slot >= ROTOR_FAVORITE_COUNT || !name ||
        strlen(name) > ROTOR_FAVORITE_NAME_BYTES || target > ROTOR_MECH_MAX_DEG) return ESP_ERR_INVALID_ARG;
    rotor_favorite_t favorite = { .target = target };
    memcpy(favorite.name, name, strlen(name));
    if (!favorite_valid(&favorite)) return ESP_ERR_INVALID_ARG;
    xSemaphoreTake(s_lock, portMAX_DELAY);
    esp_err_t err = ESP_ERR_INVALID_STATE;
    if (revision == s_favorite_revision) {
        rotor_favorites_t next = s_favorites;
        next.slots[slot] = favorite;
        err = write_blob("favorites", &next, sizeof next);
        if (err == ESP_OK) { s_favorites = next; ++s_favorite_revision; }
    }
    xSemaphoreGive(s_lock);
    return err;
}

static void wifi_list(rotor_backup_t *out)
{
    out->count = 0;
    for (int i = 0; i < NET_PROV_WIFIS; ++i)
        if (net_prov_wifi_get(i, &out->wifi[i])) ++out->count;
    wifi_snapshot(&out->cfg);
}

/* Commit the versioned config after the existing profile store accepts a new
 * network. Restore the profile list if the config commit fails. */
static esp_err_t commit_locked(const rotor_config_t *cfg, const rotor_backup_t *restore, bool update_wifi)
{
    rotor_backup_t old = { .cfg = s_cfg };
    if (update_wifi || restore) wifi_list(&old);
    bool wifi_changed = restore || (update_wifi && (strcmp(old.cfg.ssid, cfg->ssid) || strcmp(old.cfg.password, cfg->password)));
    esp_err_t err = ESP_OK;
    if (restore) err = net_prov_wifis_save(restore->wifi, restore->count);
    else if (wifi_changed) err = cfg->ssid[0] ? net_prov_wifi_add(cfg->ssid, cfg->password) : net_prov_wifis_save(NULL, 0);
    rotor_config_t stored = *cfg;
    /* Credentials remain in the existing Wi-Fi list. Only backup snapshots
     * carry them; a settings read gets the current preferred network. */
    memset(stored.ssid, 0, sizeof stored.ssid);
    memset(stored.password, 0, sizeof stored.password);
    /* A repeated ordinary save must not invalidate an in-flight command. */
    if (!update_wifi && !restore && !memcmp(&stored, &s_cfg, sizeof stored)) return ESP_OK;
    if (err == ESP_OK && memcmp(&stored, &s_cfg, sizeof stored)) err = write_blob("active", &stored, sizeof stored);
    if (err != ESP_OK) {
        if (wifi_changed && net_prov_wifis_save(old.wifi, old.count) != ESP_OK)
            ESP_LOGE(TAG, "Wi-Fi rollback could not be persisted");
        return err;
    }
    s_cfg = stored;
    ++s_generation;
    return ESP_OK;
}

static esp_err_t save(const rotor_config_t *cfg, uint32_t generation, bool update_wifi)
{
    if (!s_lock || !rotor_config_valid(cfg)) return ESP_ERR_INVALID_ARG;
    xSemaphoreTake(s_lock, portMAX_DELAY);
    esp_err_t err = generation == s_generation ? commit_locked(cfg, NULL, update_wifi) : ESP_ERR_INVALID_STATE;
    xSemaphoreGive(s_lock);
    return err;
}

esp_err_t rotor_settings_save(const rotor_config_t *cfg, uint32_t generation)
{
    return save(cfg, generation, true);
}

esp_err_t rotor_settings_save_preserving_wifi(const rotor_config_t *cfg, uint32_t generation)
{
    return save(cfg, generation, false);
}

esp_err_t rotor_settings_backup(void)
{
    if (!s_lock) return ESP_ERR_INVALID_STATE;
    xSemaphoreTake(s_lock, portMAX_DELAY);
    rotor_backup_t backup = { .cfg = s_cfg };
    wifi_list(&backup);
    esp_err_t err = write_blob("backup", &backup, sizeof backup);
    xSemaphoreGive(s_lock);
    return err;
}

esp_err_t rotor_settings_restore(uint32_t generation)
{
    if (!s_lock) return ESP_ERR_INVALID_STATE;
    xSemaphoreTake(s_lock, portMAX_DELAY);
    rotor_backup_t backup;
    esp_err_t err = generation == s_generation ? read_blob("backup", &backup, sizeof backup) : ESP_ERR_INVALID_STATE;
    if (err == ESP_OK && (!rotor_config_valid(&backup.cfg) || backup.count > NET_PROV_WIFIS)) err = ESP_ERR_INVALID_ARG;
    for (unsigned i = 0; err == ESP_OK && i < backup.count; ++i) {
        rotor_config_t c = backup.cfg;
        if (!memchr(backup.wifi[i].ssid, 0, sizeof backup.wifi[i].ssid) ||
            !memchr(backup.wifi[i].pass, 0, sizeof backup.wifi[i].pass) ||
            !backup.wifi[i].ssid[0] || !rotor_config_set(&c, RC_SSID, backup.wifi[i].ssid) ||
            !rotor_config_set(&c, RC_WIFI_PASS, backup.wifi[i].pass)) err = ESP_ERR_INVALID_ARG;
    }
    if (err == ESP_OK) err = commit_locked(&backup.cfg, &backup, true);
    xSemaphoreGive(s_lock);
    return err;
}

bool rotor_settings_live_guard(uint32_t generation)
{
    if (!s_lock) return false;
    xSemaphoreTake(s_lock, portMAX_DELAY);
    if (generation == s_generation && !s_cfg.demo && s_cfg.host[0] && net_prov_is_connected()) return true;
    xSemaphoreGive(s_lock);
    return false;
}

void rotor_settings_release(void) { xSemaphoreGive(s_lock); }

void rotor_settings_ip(char *out, size_t cap)
{
    esp_netif_t *netif = esp_netif_get_handle_from_ifkey("WIFI_STA_DEF");
    esp_netif_ip_info_t ip;
    if (cap) out[0] = 0;
    if (net_prov_is_connected() && netif && esp_netif_get_ip_info(netif, &ip) == ESP_OK)
        snprintf(out, cap, IPSTR, IP2STR(&ip.ip));
}
#endif
