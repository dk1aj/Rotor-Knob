idf_component_register(
    SRCS "kv.c" "kv_tlv.c" "kv_nvs.c" "kv_writer.c" "kv_ns.c"
    INCLUDE_DIRS "include"
    REQUIRES esp_common nvs_flash
    PRIV_REQUIRES esp_timer esp_system log heap
)
