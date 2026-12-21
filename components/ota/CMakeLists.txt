if(VFO_RADIO STREQUAL "rotorknob")
    set(_ota_source "rotorknob_disabled.c")
else()
    set(_ota_source "ota.c")
endif()
idf_component_register(
    SRCS "${_ota_source}"
    INCLUDE_DIRS "include"
    REQUIRES app_update esp_https_ota esp_http_client esp-tls mbedtls nvs_flash esp_app_format esp_timer
    PRIV_REQUIRES sd_cache bootloader_support
)
