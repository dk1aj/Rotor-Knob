#pragma once

#include <stddef.h>

#define BT_DIAG_JSON_SIZE 448

/* Start once at boot. UART setup runs in the diagnostic task. */
void bt_diag_start(void);

/* Serialize a snapshot without allocating. */
int bt_diag_json(char *buffer, size_t capacity);
