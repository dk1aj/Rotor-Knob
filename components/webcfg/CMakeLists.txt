# The chosen radio's client: see VFO_RADIO in the top-level CMakeLists.txt.
idf_build_get_property(radio_client VFO_RADIO_CLIENT)
# The WiFi setup page, for a phone on the knob's hotspot: the setup
# firmware's, and every firmware's with none of its networks in reach.
set(_pages "www/portal.html" "www/tz.txt")
if(NOT VFO_RADIO STREQUAL "rotorknob")
    # Rotor-Knob has its own pages and never needs the legacy radio assets.
    list(APPEND _pages "www/index.html" "www/radio.html")
endif()
# The OpenWebRX and WebSDR firmwares' receivers are kept by their addresses
# whole, read as their clients read them (owrx_url).
set(_more)
if(radio_client STREQUAL "owrx_client" OR radio_client STREQUAL "wsdr_client")
    list(APPEND _more owrx_proto)
endif()
if(VFO_RADIO STREQUAL "rotorknob")
    list(APPEND _pages "www/rotor.html")
    # Same single-file gzip deployment idea as the Apache-2.0 reference,
    # embedded in the signed app. No filesystem image or Node build required.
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
    REQUIRES esp_http_server net_prov radio ${radio_client} usb_net ui audio ota vfo_core wallclock esp_app_format mbedtls lwip espcoredump spi_flash sdr_rx kiwi_proto bt_link board netlog rotor_client json ${_more}
    EMBED_TXTFILES ${_pages}
    EMBED_FILES ${_dashboard_gz}
)
