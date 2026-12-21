idf_component_register(SRCS "sd_vfo_cfg_repair.c"
                       INCLUDE_DIRS "."
                       REQUIRES fatfs sdmmc esp_driver_sdmmc)
