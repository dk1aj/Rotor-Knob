idf_component_register(
    SRCS "main.c" "companion_link.c"
    PRIV_INCLUDE_DIRS "../../components/bt_link/include"
    PRIV_REQUIRES esp_driver_uart esp_app_format esp_timer
)
