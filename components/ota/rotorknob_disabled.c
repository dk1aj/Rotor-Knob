/* Rotor-Knob deliberately has no inherited RF.Guru OTA or companion updater. */
#include "ota.h"

#include <string.h>

#include "esp_app_desc.h"
#include "esp_ota_ops.h"

static ota_status_t s_status;

esp_err_t ota_init(void)
{
    memset(&s_status, 0, sizeof s_status);
    s_status.phase = OTA_IDLE;
    const esp_app_desc_t *d = esp_app_get_description();
    if (d) strlcpy(s_status.running, d->version, sizeof s_status.running);
    strlcpy(s_status.message, "updates disabled for Rotor-Knob", sizeof s_status.message);
    return ESP_OK;
}

esp_err_t ota_set_interval(uint32_t hours) { (void)hours; return ESP_OK; }
bool ota_check_due(void) { return false; }
void ota_clear_due(void) { }

void ota_mark_valid(void)
{
    const esp_partition_t *p = esp_ota_get_running_partition();
    esp_ota_img_states_t state;
    if (p && esp_ota_get_state_partition(p, &state) == ESP_OK && state == ESP_OTA_IMG_PENDING_VERIFY)
        (void)esp_ota_mark_app_valid_cancel_rollback();
}

esp_err_t ota_start_check(bool install) { (void)install; return ESP_ERR_NOT_SUPPORTED; }
void ota_get_status(ota_status_t *out) { if (out) *out = s_status; }
esp_err_t ota_start_switch(const char *radio) { (void)radio; return ESP_ERR_NOT_SUPPORTED; }
esp_err_t ota_fetch_version(const char *radio, char *ver, size_t cap)
{ (void)radio; if (ver && cap) ver[0] = 0; return ESP_ERR_NOT_SUPPORTED; }
esp_err_t ota_fetch_index(char *buf, size_t cap)
{ if (buf && cap) buf[0] = 0; return ESP_ERR_NOT_SUPPORTED; }
esp_err_t ota_cache(const char *radio, volatile bool *stop, volatile int *pct)
{ (void)radio; (void)stop; if (pct) *pct = 0; return ESP_ERR_NOT_SUPPORTED; }
esp_err_t ota_card_index(char *buf, size_t cap)
{ if (buf && cap) buf[0] = 0; return ESP_ERR_NOT_SUPPORTED; }
bool ota_card_has(const char *radio, char *ver, size_t cap)
{ (void)radio; if (ver && cap) ver[0] = 0; return false; }
const char *ota_radio(void) { return "rotorknob"; }
const char *ota_base_url(void) { return ""; }
const char *ota_root_url(void) { return ""; }
bool ota_is_newer(const char *candidate, const char *running)
{ (void)candidate; (void)running; return false; }
bool ota_companion_image_ok(const uint8_t *img, size_t n, char *ver, size_t cap, uint8_t app_sha8[8])
{ (void)img; (void)n; if (ver && cap) ver[0] = 0; if (app_sha8) memset(app_sha8, 0, 8); return false; }
void ota_companion_offer(ota_comp_offer_t *out) { if (out) memset(out, 0, sizeof *out); }
esp_err_t ota_companion_card_look(void) { return ESP_ERR_NOT_SUPPORTED; }
esp_err_t ota_companion_fetch(bool network, bool in_session)
{ (void)network; (void)in_session; return ESP_ERR_NOT_SUPPORTED; }
bool ota_companion_busy(void) { return false; }
bool ota_companion_stop(const char *why) { (void)why; return false; }
uint8_t *ota_companion_take(size_t *len, uint8_t sha256[32])
{ if (len) *len = 0; if (sha256) memset(sha256, 0, 32); return NULL; }
bool ota_writing(void) { return false; }
void ota_watchdog_relax(bool relaxed) { (void)relaxed; }
void ota_set_flash_hook(void (*before)(void)) { (void)before; }
bool ota_busy(void) { return false; }
esp_err_t ota_upload_begin(const char *radio, size_t size)
{ (void)radio; (void)size; return ESP_ERR_NOT_SUPPORTED; }
esp_err_t ota_upload_write(const void *data, size_t len)
{ (void)data; (void)len; return ESP_ERR_NOT_SUPPORTED; }
esp_err_t ota_upload_end(void) { return ESP_ERR_NOT_SUPPORTED; }
void ota_upload_abort(void) { }
