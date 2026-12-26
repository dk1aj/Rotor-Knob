"""Run the production Rotor-Knob WLAN supervisor with an offline clock and WLAN."""

import os
import subprocess
from pathlib import Path


FIXTURE = r'''
#include <assert.h>
#include <setjmp.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define CONFIG_VFO_USB_NET 0
#define VFO_BT_RADIO 0
#define RADIO_ONLY_FN
#define ESP_OK 0
#define ESP_LOGE(...) ((void)0)
#define ESP_LOGW(...) ((void)0)
#define ESP_LOGI(...) ((void)0)
#define pdMS_TO_TICKS(ms) (ms)
typedef int esp_err_t;
typedef enum { NET_JOIN_IDLE, NET_JOIN_TRYING, NET_JOIN_FAILED, NET_JOIN_OK } net_join_t;
typedef enum { SAVED, PROVISION, UNREACHABLE } scenario_t;

static scenario_t scenario;
static bool s_wifi_started, s_on_usb, ap;
static unsigned starts, shown, ap_starts, ap_stops, ticks, dim_ticks, kept;
static int64_t now = 1000000, ap_at;
static jmp_buf done;

static int64_t esp_timer_get_time(void) { return now; }
static void net_prov_tick(void) { ++ticks; }
static int net_prov_wifi_count(void) { return scenario != PROVISION || kept ? 1 : 0; }
static bool net_prov_is_connected(void)
{
    return starts && ((scenario == SAVED && now >= 3000000) ||
                      (scenario == PROVISION && now >= 1500000));
}
static esp_err_t net_prov_wifi_start(void) { assert(!starts); ++starts; return ESP_OK; }
static int net_prov_ap_start(const char *ssid)
{
    assert(starts && !ap && !strcmp(ssid, "VFOKnob"));
    ++ap_starts; ap_at = now; ap = true; return ESP_OK;
}
static void net_prov_ap_stop(void) { assert(ap); ap = false; ++ap_stops; }
static const char *net_prov_wifi_now(void) { return "fixture WLAN"; }
static void net_prov_join_keep(void) { ++kept; }
static net_join_t net_prov_join_state(char *ssid, size_t size, char *why, size_t why_size)
{
    snprintf(ssid, size, "%s", net_prov_wifi_now());
    assert(why_size); why[0] = 0;
    return scenario == PROVISION && net_prov_is_connected() ? NET_JOIN_OK : NET_JOIN_IDLE;
}
static void ui_setup_show(const char *title, const char *message)
{
    assert(!strcmp(title, "WIFI SETUP") && !strstr(message, "radio"));
    ++shown;
}
static void ui_setup_hide(void) { assert(!ap); }
static void ui_dim_tick(bool transmitting) { assert(!transmitting); ++dim_ticks; }
static void vTaskDelay(unsigned ms)
{
    assert(ms == (ap ? 250 : 2000));
    now += 1000 * (int64_t)ms;
    if (now >= 32000000) longjmp(done, 1);
}

#include "startup_production.inc"

int main(int argc, char **argv)
{
    assert(argc == 2);
    if (!strcmp(argv[1], "provision")) scenario = PROVISION;
    else if (!strcmp(argv[1], "unreachable")) scenario = UNREACHABLE;
    else assert(!strcmp(argv[1], "saved"));

    if (!setjmp(done)) rotor_net_task(NULL);
    assert(starts == 1 && ticks > 10);
    if (scenario == SAVED) {
        assert(net_prov_is_connected() && !ap_starts && !shown && dim_ticks);
    } else if (scenario == PROVISION) {
        assert(net_prov_is_connected() && !ap && ap_starts == 1 && ap_stops == 1);
        assert(ap_at == 1000000 && kept == 1 && shown == 2 && dim_ticks);
    } else {
        assert(!net_prov_is_connected() && ap && ap_starts == 1 && !ap_stops);
        assert(ap_at >= 26000000 && ap_at <= 28000000 && shown == 1 && dim_ticks);
    }
    printf("PASS production network supervisor (%s) with no radio client or resolver\n", argv[1]);
    return 0;
}
'''


def main():
    root = Path(__file__).resolve().parents[2]
    build = Path(os.environ.get("ROTOR_HOST_BUILD_DIR", root / "build_rotorknob")).resolve()
    build.mkdir(parents=True, exist_ok=True)
    source = (root / "main/app_main.c").read_text(encoding="utf-8")

    def part(start, end):
        first = source.index(start)
        return source[first:source.index(end, first)]

    production = part("static void wifi_start_once(", "\n#if VFO_BT_RADIO")
    production += part("#define WIFI_SETUP_AFTER_US", "\n}") + "\n}\n"
    production += part("static void rotor_net_task(", "\n#else")
    (build / "startup_production.inc").write_text(production, encoding="utf-8")
    fixture = build / "startup_fixture.c"
    fixture.write_text(FIXTURE, encoding="utf-8")
    exe = build / "startup-offline.exe"
    subprocess.run(["gcc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(fixture), "-o", str(exe)], check=True)
    for scenario in ("saved", "provision", "unreachable"):
        subprocess.run([str(exe), scenario], check=True)


if __name__ == "__main__":
    main()
