/* Host-only POSIX compatibility for the Windows LVGL renderer. */
#pragma once

#include <string.h>
#include <time.h>

#if defined(_WIN32)
static inline struct tm *lvhost_gmtime_r(const time_t *when, struct tm *out)
{
    const struct tm *shared = gmtime(when);
    if (!shared) return NULL;
    *out = *shared;
    return out;
}
#define gmtime_r lvhost_gmtime_r

static inline size_t lvhost_strlcpy(char *dst, const char *src, size_t cap)
{
    const size_t len = strlen(src);
    if (cap) {
        const size_t n = len < cap - 1 ? len : cap - 1;
        memcpy(dst, src, n);
        dst[n] = '\0';
    }
    return len;
}
#define strlcpy lvhost_strlcpy
#endif
