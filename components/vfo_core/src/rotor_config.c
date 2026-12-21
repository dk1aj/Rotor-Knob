/* SPDX-License-Identifier: Apache-2.0 */
#include "rotor_config.h"
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define TXT(k,l,c,f,t) {k,l,c,t,offsetof(rotor_config_t,f),sizeof(((rotor_config_t *)0)->f),0,0,NULL}
#define NUM(k,l,c,f,a,b) {k,l,c,RC_NUMBER,offsetof(rotor_config_t,f),sizeof(uint16_t),a,b,NULL}
#define CH(k,l,c,f,a,b,s) {k,l,c,RC_CHOICE,offsetof(rotor_config_t,f),sizeof(uint16_t),a,b,s}
const rotor_field_t rotor_fields[RC_FIELD_COUNT] = {
    TXT("host","Controller IP",RC_ROTOR,host,RC_TEXT),
    NUM("command_port","Command port",RC_ROTOR,command_port,1,65535),
    NUM("local_port","Local port",RC_ROTOR,local_port,1,65535),
    CH("encoder_step","Encoder step",RC_ROTOR,encoder_step,1,5,"1°\n5°"),
    NUM("brightness","Brightness %",RC_DISPLAY,brightness,10,100),
    CH("rotation","Rotation",RC_DISPLAY,rotation,0,180,"0°\n180°"),
    CH("saver","Screensaver",RC_DISPLAY,saver,0,2,"Off\nAnalog\nDigital"),
    NUM("idle_minutes","Idle (min)",RC_DISPLAY,idle_minutes,1,1440),
    CH("ring","Progress ring",RC_DISPLAY,ring,0,1,"Off\nOn"),
    NUM("opacity","Ring opacity %",RC_DISPLAY,opacity,0,100),
    TXT("callsign","Callsign",RC_STATION,callsign,RC_TEXT),
    TXT("locator","Maidenhead",RC_STATION,locator,RC_TEXT),
    CH("long_path","Bearing path",RC_STATION,long_path,0,1,"Short Path\nLong Path"),
    TXT("ssid","Wi-Fi SSID",RC_NETWORK,ssid,RC_TEXT),
    TXT("password","Wi-Fi password",RC_NETWORK,password,RC_PASSWORD),
    CH("dhcp","IP assignment",RC_NETWORK,dhcp,0,1,"Static\nDHCP"),
    TXT("ip","Static IP",RC_NETWORK,ip,RC_TEXT),
    TXT("mask","Netmask",RC_NETWORK,mask,RC_TEXT),
    TXT("gateway","Gateway",RC_NETWORK,gateway,RC_TEXT),
    TXT("dns","DNS server",RC_NETWORK,dns,RC_TEXT),
    CH("demo","Operating mode",RC_SYSTEM,demo,0,1,"Live\nDemo"),
    CH("haptic","Haptic feedback",RC_SYSTEM,haptic,0,1,"Off\nOn"),
};

void rotor_config_defaults(rotor_config_t *out)
{
    memset(out, 0, sizeof *out);
    out->version = ROTOR_CONFIG_VERSION;
    out->command_port = 12000; out->local_port = 12001;
    out->encoder_step = 5; out->brightness = 80; out->idle_minutes = 5;
    out->ring = 1; out->opacity = 40; out->dhcp = 1; out->haptic = 1;
    strcpy(out->callsign, "DK1AJ");
}

bool rotor_config_ipv4(const char *text, uint32_t *out)
{
    if (!text || !*text) return false;
    uint32_t value = 0;
    for (unsigned part = 0; part < 4; ++part) {
        unsigned octet = 0, digits = 0;
        while (*text >= '0' && *text <= '9') {
            if (++digits > 3) return false;
            octet = octet * 10 + (unsigned)(*text++ - '0');
        }
        if (!digits || octet > 255) return false;
        value = (value << 8) | octet;
        if (part != 3 && *text++ != '.') return false;
    }
    if (*text) return false;
    if (out) *out = value;
    return true;
}

static bool unicast(const char *text, uint32_t *out)
{
    uint32_t ip;
    if (!rotor_config_ipv4(text, &ip) || (ip >> 24) == 0 || (ip >> 24) == 127 || (ip >> 24) >= 224) return false;
    if (out) *out = ip;
    return true;
}

static bool locator_valid(const char *s)
{
    size_t n = strlen(s);
    if (!n) return true;
    if (n != 4 && n != 6 && n != 8) return false;
    for (size_t i = 0; i < n; ++i) {
        char lo = i < 2 || (i >= 4 && i < 6) ? 'A' : '0';
        char hi = i < 2 ? 'R' : i >= 4 && i < 6 ? 'X' : '9';
        if (s[i] < lo || s[i] > hi) return false;
    }
    return true;
}

static bool numeric_valid(rotor_field_id_t id, unsigned value)
{
    const rotor_field_t *f = &rotor_fields[id];
    return value >= f->min && value <= f->max &&
           (id != RC_ENCODER_STEP || value == 1 || value == 5) &&
           (id != RC_ROTATION || value == 0 || value == 180);
}

static bool text_valid(rotor_field_id_t id, const char *s)
{
    if (id == RC_HOST || id == RC_IP || id == RC_GATEWAY || id == RC_DNS)
        return !*s || unicast(s, NULL);
    if (id == RC_MASK) {
        uint32_t mask;
        return !*s || (rotor_config_ipv4(s, &mask) && mask && mask != UINT32_MAX && ((~mask & (~mask + 1u)) == 0));
    }
    if (id == RC_LOCATOR) return locator_valid(s);
    if (id == RC_CALLSIGN) {
        if (!*s) return false;
        for (; *s; ++s) if (!isalnum((unsigned char)*s) && *s != '/' && *s != '-') return false;
    }
    if (id == RC_WIFI_PASS) {
        size_t n = strlen(s);
        if (n && n < 8) return false;
        if (n == 64) for (size_t i = 0; i < n; ++i) if (!isxdigit((unsigned char)s[i])) return false;
    }
    for (; *s; ++s) if ((unsigned char)*s < 32 || (unsigned char)*s == 127) return false;
    return true;
}

bool rotor_config_valid(const rotor_config_t *cfg)
{
    if (!cfg || cfg->version != ROTOR_CONFIG_VERSION) return false;
    for (unsigned i = 0; i < RC_FIELD_COUNT; ++i) {
        const rotor_field_t *f = &rotor_fields[i];
        const char *p = (const char *)cfg + f->offset;
        if (f->kind == RC_TEXT || f->kind == RC_PASSWORD) {
            if (!memchr(p, 0, f->size) || !text_valid(i, p)) return false;
        } else if (!numeric_valid(i, *(const uint16_t *)p)) return false;
    }
    if (!cfg->dhcp) {
        uint32_t ip, mask, gateway;
        if (!unicast(cfg->ip, &ip) || !rotor_config_ipv4(cfg->mask, &mask) ||
            !unicast(cfg->gateway, &gateway) || (ip & mask) != (gateway & mask) ||
            (ip & ~mask) == 0 || (ip & ~mask) == ~mask || ip == gateway ||
            (gateway & ~mask) == 0 || (gateway & ~mask) == ~mask) return false;
    }
    return cfg->ssid[0] || !cfg->password[0];
}

bool rotor_config_set(rotor_config_t *cfg, rotor_field_id_t id, const char *value)
{
    if (!cfg || (unsigned)id >= RC_FIELD_COUNT || !value) return false;
    const rotor_field_t *f = &rotor_fields[id];
    char *p = (char *)cfg + f->offset;
    if (f->kind == RC_TEXT || f->kind == RC_PASSWORD) {
        char text[65];
        size_t n = strlen(value);
        if (n >= f->size) return false;
        memcpy(text, value, n + 1);
        if (id == RC_CALLSIGN || id == RC_LOCATOR)
            for (size_t i = 0; i < n; ++i) text[i] = (char)toupper((unsigned char)text[i]);
        if (!text_valid(id, text)) return false;
        memset(p, 0, f->size);
        memcpy(p, text, n + 1);
    } else {
        if (!*value) return false;
        unsigned n = 0;
        for (; *value; ++value) {
            if (*value < '0' || *value > '9') return false;
            n = n * 10 + (unsigned)(*value - '0');
            if (n > 65535) return false;
        }
        if (!numeric_valid(id, n)) return false;
        *(uint16_t *)p = (uint16_t)n;
    }
    return true;
}

void rotor_config_text(const rotor_config_t *cfg, rotor_field_id_t id, char *out, size_t cap)
{
    if (!cap) return;
    const rotor_field_t *f = &rotor_fields[id];
    const char *p = (const char *)cfg + f->offset;
    if (f->kind == RC_TEXT || f->kind == RC_PASSWORD) snprintf(out, cap, "%s", p);
    else snprintf(out, cap, "%u", (unsigned)*(const uint16_t *)p);
}

void rotor_config_display(const rotor_config_t *cfg, rotor_field_id_t id, char *out, size_t cap)
{
    const rotor_field_t *f = &rotor_fields[id];
    if (f->kind == RC_PASSWORD) { snprintf(out, cap, "%s", cfg->password[0] ? "Stored" : "Open"); return; }
    if (f->kind == RC_CHOICE) {
        unsigned i = *(const uint16_t *)((const char *)cfg + f->offset);
        if (id == RC_ENCODER_STEP) i = i == 5;
        if (id == RC_ROTATION) i = i == 180;
        const char *s = f->choices;
        while (i-- && strchr(s, '\n')) s = strchr(s, '\n') + 1;
        snprintf(out, cap, "%.*s", (int)strcspn(s, "\n"), s);
        return;
    }
    rotor_config_text(cfg, id, out, cap);
    if (!*out) snprintf(out, cap, "(not set)");
}
