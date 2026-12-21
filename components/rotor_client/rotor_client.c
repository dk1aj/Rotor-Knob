/* SPDX-License-Identifier: Apache-2.0 */
#include "rotor_client.h"
#include "rotor.h"
#include "rotor_settings.h"
#include "net_prov.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"
#include "lwip/inet.h"
#include "lwip/sockets.h"
#include <stdatomic.h>
#include <stdio.h>
#include <string.h>
#include <sys/time.h>
#include <unistd.h>

#if VFO_RADIO_ROTORKNOB
static const char *TAG = "rotor_udp";
static atomic_ullong s_pending; /* generation:32, command:16, target:16 */
static atomic_int s_position = -1;
static atomic_llong s_sample_us;
static atomic_uint s_generation, s_queries, s_replies, s_invalid;
static atomic_bool s_link, s_demo, s_test, s_last_ok;
static atomic_uchar s_last_command;
static bool s_started;
static SemaphoreHandle_t s_command_lock;
static atomic_uint s_command_revision;

uint32_t rotor_client_command_revision(void) { return atomic_load(&s_command_revision); }

static void invalidate(void)
{
    atomic_store(&s_position, -1);
    atomic_store(&s_sample_us, 0);
    atomic_store(&s_link, false);
}

void rotor_client_status(rotor_status_t *out)
{
    if (!out) return;
    const uint32_t current = rotor_settings_get(NULL);
    const int p = atomic_load(&s_position);
    const int64_t sample = atomic_load(&s_sample_us), now = esp_timer_get_time();
    const uint64_t age_us = sample > 0 && now >= sample ? (uint64_t)(now - sample) : UINT64_MAX;
    const uint64_t age_ms = age_us / 1000;
    bool same = current == atomic_load(&s_generation) &&
                (atomic_load(&s_demo) || net_prov_is_connected());
    *out = (rotor_status_t){
        .age_ms = same && age_ms < UINT32_MAX ? (uint32_t)age_ms : UINT32_MAX,
        .position_valid = same && p >= 0 && age_us < (uint64_t)ROTOR_FEEDBACK_STALE_MS * 1000,
        .geographic_tenths = p < 0 ? 0 : (uint16_t)p,
        .simulated = same && atomic_load(&s_demo),
        .queries = atomic_load(&s_queries), .replies = atomic_load(&s_replies),
        .invalid_replies = atomic_load(&s_invalid),
        .last_command = same ? atomic_load(&s_last_command) : 0,
        .last_send_ok = same && atomic_load(&s_last_ok),
    };
    out->link_ok = out->position_valid && atomic_load(&s_link);
}

static esp_err_t queue_command(rotor_cmd_t command, uint16_t target, uint32_t expected_generation,
                               bool check_revision, uint32_t revision)
{
    if (!s_command_lock) return ESP_ERR_INVALID_STATE;
    if (command < ROTOR_CMD_GO || command > ROTOR_CMD_PARK || target > ROTOR_MECH_MAX_DEG) return ESP_ERR_INVALID_ARG;
    rotor_config_t cfg;
    uint32_t gen = rotor_settings_get(&cfg);
    if (gen != expected_generation) return ESP_ERR_INVALID_STATE;
    rotor_status_t status;
    rotor_client_status(&status);
    if (!cfg.demo && (!cfg.host[0] || !net_prov_is_connected() || (command != ROTOR_CMD_STOP && !status.link_ok)))
        return ESP_ERR_INVALID_STATE;
    unsigned long long request = ((uint64_t)gen << 32) | ((uint64_t)command << 16) | target;
    xSemaphoreTake(s_command_lock, portMAX_DELAY);
    esp_err_t err = ESP_ERR_INVALID_STATE;
    if (!check_revision || revision == atomic_load(&s_command_revision)) {
        if (command == ROTOR_CMD_STOP) { atomic_store(&s_pending, request); err = ESP_OK; }
        else {
            unsigned long long empty = 0;
            if (atomic_compare_exchange_strong(&s_pending, &empty, request)) err = ESP_OK;
        }
        if (err == ESP_OK) atomic_fetch_add(&s_command_revision, 1);
    }
    xSemaphoreGive(s_command_lock);
    return err;
}

esp_err_t rotor_client_command(rotor_cmd_t command, uint16_t target, uint32_t generation)
{
    return queue_command(command, target, generation, false, 0);
}

esp_err_t rotor_client_command_checked(rotor_cmd_t command, uint16_t target,
                                       uint32_t generation, uint32_t revision)
{
    return queue_command(command, target, generation, true, revision);
}

void rotor_client_test(void) { atomic_store(&s_test, true); }

static int send_live(int fd, const struct sockaddr_in *dest, uint32_t gen, const char *msg, size_t n)
{
    if (!rotor_settings_live_guard(gen)) return -1;
    int sent = sendto(fd, msg, n, 0, (const struct sockaddr *)dest, sizeof *dest);
    rotor_settings_release();
    return sent;
}

static void rotor_task(void *arg)
{
    (void)arg;
    uint32_t generation = 0;
    int fd = -1;
    int64_t query_at = 0;
    int demo_pos = 720, demo_target = 720;
    for (;;) {
        rotor_config_t cfg;
        uint32_t gen = rotor_settings_get(&cfg);
        if (generation != gen) {
            if (fd >= 0) { close(fd); fd = -1; }
            invalidate();
            atomic_store(&s_pending, 0);
            atomic_store(&s_last_command, 0);
            atomic_store(&s_demo, cfg.demo != 0);
            generation = gen;
            atomic_store(&s_generation, generation);
            query_at = 0;
            demo_target = demo_pos = 720;
        }
        uint64_t pending = atomic_exchange(&s_pending, 0);
        rotor_cmd_t cmd = (uint32_t)(pending >> 32) == gen ? (rotor_cmd_t)((pending >> 16) & 0xFFFF) : 0;
        uint16_t target = (uint16_t)pending;
        if (cfg.demo) {
            /* A local simulation. There is no socket or name lookup in this mode. */
            if (cmd == ROTOR_CMD_GO) demo_target = target * 10;
            else if (cmd == ROTOR_CMD_PARK) demo_target = 0;
            else if (cmd == ROTOR_CMD_STOP) demo_target = demo_pos;
            if (cmd) { atomic_store(&s_last_command, cmd); atomic_store(&s_last_ok, true); }
            int delta = demo_target - demo_pos;
            demo_pos += delta > 5 ? 5 : delta < -5 ? -5 : delta;
            atomic_store(&s_position, rotor_geo_normalize_tenths(demo_pos));
            atomic_store(&s_sample_us, esp_timer_get_time());
            atomic_store(&s_link, true);
            atomic_store(&s_test, false);
            vTaskDelay(pdMS_TO_TICKS(100));
            continue;
        }
        uint32_t ip;
        if (!net_prov_is_connected() || !rotor_config_ipv4(cfg.host, &ip)) {
            if (fd >= 0) { close(fd); fd = -1; }
            invalidate();
            vTaskDelay(pdMS_TO_TICKS(100));
            continue;
        }
        struct sockaddr_in dest = { .sin_family = AF_INET, .sin_port = htons(cfg.command_port), .sin_addr.s_addr = htonl(ip) };
        if (fd < 0) {
            if (cmd == ROTOR_CMD_GO || cmd == ROTOR_CMD_PARK) cmd = 0;
            if (!rotor_settings_live_guard(gen)) continue;
            fd = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
            rotor_settings_release();
            if (fd >= 0) {
                struct timeval tv = { .tv_sec = 0, .tv_usec = 100000 };
                setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv);
                setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof tv);
                struct sockaddr_in local = { .sin_family = AF_INET, .sin_port = htons(cfg.local_port), .sin_addr.s_addr = INADDR_ANY };
                if (bind(fd, (struct sockaddr *)&local, sizeof local) < 0) {
                    ESP_LOGW(TAG, "UDP local port %u bind failed", cfg.local_port);
                    close(fd); fd = -1;
                }
            }
            if (fd < 0) { invalidate(); vTaskDelay(pdMS_TO_TICKS(500)); continue; }
            query_at = 0;
        }
        if (cmd) {
            rotor_status_t status;
            rotor_client_status(&status);
            char msg[64]; int n = 0;
            if (cmd == ROTOR_CMD_GO && status.link_ok) n = snprintf(msg, sizeof msg, "<PST><AZIMUTH>%u</AZIMUTH></PST>", target);
            else if (cmd == ROTOR_CMD_STOP) n = snprintf(msg, sizeof msg, "<PST><STOP>1</STOP></PST>");
            else if (cmd == ROTOR_CMD_PARK && status.link_ok) n = snprintf(msg, sizeof msg, "<PST><PARK>1</PARK></PST>");
            atomic_store(&s_last_command, cmd);
            atomic_store(&s_last_ok, n > 0 && send_live(fd, &dest, gen, msg, (size_t)n) == n);
        }
        int64_t now = esp_timer_get_time();
        bool test = atomic_exchange(&s_test, false);
        if (now >= query_at || test) {
            static const char query[] = "<PST>AZ?</PST>";
            if (send_live(fd, &dest, gen, query, sizeof query - 1) == sizeof query - 1)
                atomic_fetch_add(&s_queries, 1);
            query_at = now + 1000000;
        }
        char packet[64];
        struct sockaddr_in from = {0}; socklen_t len = sizeof from;
        int got = recvfrom(fd, packet, sizeof packet, 0, (struct sockaddr *)&from, &len);
        if (got > 0) {
            uint16_t az;
            bool expected = from.sin_family == AF_INET && from.sin_addr.s_addr == dest.sin_addr.s_addr &&
                            from.sin_port == dest.sin_port;
            if (expected && rotor_parse_az_reply(packet, (size_t)got, &az)) {
                atomic_store(&s_position, az);
                atomic_store(&s_sample_us, esp_timer_get_time());
                atomic_store(&s_link, true);
                atomic_fetch_add(&s_replies, 1);
            } else {
                if (expected) invalidate();
                atomic_fetch_add(&s_invalid, 1);
            }
        }
    }
}

esp_err_t rotor_client_start(void)
{
    if (s_started) return ESP_OK;
    if (!s_command_lock) s_command_lock = xSemaphoreCreateMutex();
    if (!s_command_lock) return ESP_ERR_NO_MEM;
    if (xTaskCreate(rotor_task, "rotor_udp", 4096, NULL, 5, NULL) != pdPASS) return ESP_ERR_NO_MEM;
    s_started = true;
    return ESP_OK;
}
#endif

