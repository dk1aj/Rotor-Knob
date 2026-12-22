idf_component_register(
    SRCS "ui.c" "fit_text.c" "splash.c" "rfguru_logo.c" "font_hack_46.c"
         "saver.c" "clockface.c" "font_matrix_18.c" "font_hack_96.c" "rotor_menu.c"
    INCLUDE_DIRS "include"
    REQUIRES panel hal_touch lvgl esp_lvgl_port net_prov vfo_core wallclock
)
