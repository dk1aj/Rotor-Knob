#pragma once
#include "esp_err.h"
#include <stdint.h>
typedef struct { uint32_t addr; } fake_ip_t;
typedef struct { fake_ip_t ip; } esp_netif_ip_info_t;
typedef int esp_netif_t;
#define IPSTR "%u.%u.%u.%u"
#define IP2STR(p) ((unsigned char *)&(p)->addr)[0], ((unsigned char *)&(p)->addr)[1], ((unsigned char *)&(p)->addr)[2], ((unsigned char *)&(p)->addr)[3]
esp_netif_t *esp_netif_get_handle_from_ifkey(const char *key);
esp_err_t esp_netif_get_ip_info(esp_netif_t *n, esp_netif_ip_info_t *ip);
