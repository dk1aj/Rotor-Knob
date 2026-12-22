idf_build_get_property(radio_client VFO_RADIO_CLIENT)
idf_component_register(
    SRCS "app_main.c" "gpio_scan.c"
    INCLUDE_DIRS "."
    REQUIRES board netlog webcfg ota vfo_core hal_haptic hal_encoder panel hal_touch ui net_prov wallclock radio ${radio_client} rotor_client audio usb_net esp_psram driver esp_timer esp_driver_usb_serial_jtag espcoredump json bt_link sd_cache kvstore mbedtls nvs_flash
)
