# The inherited radio firmware OTA path remains disabled in Rotor-Knob.
idf_component_register(
    SRCS "rotorknob_disabled.c"
    INCLUDE_DIRS "include"
    REQUIRES app_update esp_https_ota esp_http_client esp-tls mbedtls nvs_flash esp_app_format esp_timer
    PRIV_REQUIRES sd_cache bootloader_support
)
