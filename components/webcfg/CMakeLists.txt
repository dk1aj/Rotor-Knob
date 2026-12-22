# Embed only the existing Rotor-Knob pages and Wi-Fi provisioning resources.
idf_build_get_property(radio_client VFO_RADIO_CLIENT)
set(_pages "www/portal.html" "www/tz.txt")
# The IDF early requirements pass does not yet have the variant or the
# component's source/binary directories. Generate the asset on the real pass.
if(VFO_RADIO STREQUAL "rotorknob")
    list(APPEND _pages "www/rotor.html")
    set(_dashboard "${CMAKE_CURRENT_SOURCE_DIR}/www/dashboard.html")
    set(_dashboard_gz "${CMAKE_CURRENT_BINARY_DIR}/dashboard.html.gz")
    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${_dashboard}")
    execute_process(COMMAND "${PYTHON}" -c
        "import gzip,pathlib,sys; pathlib.Path(sys.argv[2]).write_bytes(gzip.compress(pathlib.Path(sys.argv[1]).read_bytes(),mtime=0))"
        "${_dashboard}" "${_dashboard_gz}" COMMAND_ERROR_IS_FATAL ANY)
endif()
idf_component_register(
    SRCS "webcfg.c"
    INCLUDE_DIRS "include"
    REQUIRES esp_http_server net_prov radio ${radio_client} usb_net ui audio ota vfo_core wallclock esp_app_format mbedtls lwip espcoredump spi_flash bt_link board netlog rotor_client json
    EMBED_TXTFILES ${_pages}
    EMBED_FILES ${_dashboard_gz}
)
