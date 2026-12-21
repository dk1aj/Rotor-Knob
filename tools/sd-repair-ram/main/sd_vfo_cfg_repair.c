#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#include "driver/sdmmc_host.h"
#include "esp_err.h"
#include "esp_log.h"
#include "esp_vfs_fat.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "sdmmc_cmd.h"

static const char *TAG = "sd-repair";

#define MOUNT_POINT "/sd"
#define SOURCE_DIR  MOUNT_POINT "/VFO-CFG"

static bool exists(const char *path)
{
    struct stat st;
    return stat(path, &st) == 0;
}

static void report_forever(const char *result)
{
    for (;;) {
        printf("%s\n", result);
        fflush(stdout);
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}

void app_main(void)
{
    /* Leave time for esptool to release COM12 and a monitor to attach. */
    printf("REPAIR_READY action=rename-only source=VFO-CFG\n");
    fflush(stdout);
    vTaskDelay(pdMS_TO_TICKS(3000));

    sdmmc_host_t host = SDMMC_HOST_DEFAULT();
    sdmmc_slot_config_t slot = SDMMC_SLOT_CONFIG_DEFAULT();
    slot.width = 4;
    slot.clk = GPIO_NUM_4;
    slot.cmd = GPIO_NUM_3;
    slot.d0 = GPIO_NUM_5;
    slot.d1 = GPIO_NUM_6;
    slot.d2 = GPIO_NUM_42;
    slot.d3 = GPIO_NUM_2;

    const esp_vfs_fat_mount_config_t mount = {
        .format_if_mount_failed = false,
        .max_files = 4,
        .allocation_unit_size = 16 * 1024,
    };

    sdmmc_card_t *card = NULL;
    esp_err_t err = esp_vfs_fat_sdmmc_mount(MOUNT_POINT, &host, &slot, &mount, &card);
    if (err != ESP_OK) {
        static char result[96];
        snprintf(result, sizeof result, "REPAIR_FAIL step=mount error=0x%lx", (unsigned long)err);
        report_forever(result);
    }

    if (!exists(SOURCE_DIR)) {
        esp_vfs_fat_sdcard_unmount(MOUNT_POINT, card);
        report_forever("REPAIR_FAIL step=source reason=VFO-CFG-not-found");
    }

    char backup[32] = "";
    for (unsigned i = 0; i < 10; ++i) {
        snprintf(backup, sizeof backup, MOUNT_POINT "/VFO-BK%u", i);
        if (!exists(backup)) break;
        backup[0] = '\0';
    }
    if (!backup[0]) {
        esp_vfs_fat_sdcard_unmount(MOUNT_POINT, card);
        report_forever("REPAIR_FAIL step=backup reason=no-free-VFO-BK-slot");
    }

    errno = 0;
    if (rename(SOURCE_DIR, backup) != 0) {
        static char result[128];
        snprintf(result, sizeof result, "REPAIR_FAIL step=rename errno=%d", errno);
        esp_vfs_fat_sdcard_unmount(MOUNT_POINT, card);
        report_forever(result);
    }

    const bool source_gone = !exists(SOURCE_DIR);
    const bool backup_present = exists(backup);
    esp_vfs_fat_sdcard_unmount(MOUNT_POINT, card);

    if (!source_gone || !backup_present)
        report_forever("REPAIR_FAIL step=verify reason=directory-state-mismatch");

    static char result[96];
    const char *name = strrchr(backup, '/');
    snprintf(result, sizeof result, "REPAIR_SUCCESS backup=%s", name ? name + 1 : backup);
    ESP_LOGI(TAG, "%s", result);
    report_forever(result);
}
