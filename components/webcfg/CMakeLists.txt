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

if(VFO_RADIO STREQUAL "rotorknob" AND ROTOR_BEAM_MAP)
    idf_build_get_property(_project_dir PROJECT_DIR)
    set(_map_directory "${_project_dir}/assets/maps")
    file(GLOB _private_map CONFIGURE_DEPENDS "${_map_directory}/private/beam-map.svg")
    if(NOT _private_map)
        message(FATAL_ERROR "Generate assets/maps/private/beam-map.svg from the confirmed private QTH before building.")
    endif()
    set(_qth "${_map_directory}/private/qth.json")
    set(_generator "${_map_directory}/generate-beam-map.py")
    file(GLOB _map_data CONFIGURE_DEPENDS "${_map_directory}/natural-earth/*.geojson.gz")
    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS
        "${_private_map}" "${_qth}" "${_generator}" ${_map_data})
    execute_process(COMMAND "${PYTHON}" "${_generator}" --qth "${_qth}" --verify COMMAND_ERROR_IS_FATAL ANY)

    set(_beam_map_gz "${CMAKE_CURRENT_BINARY_DIR}/beam-map.svg.gz")
    execute_process(COMMAND "${PYTHON}" -c
        "import gzip,pathlib,sys; pathlib.Path(sys.argv[2]).write_bytes(gzip.compress(pathlib.Path(sys.argv[1]).read_bytes(),mtime=0))"
        "${_private_map}" "${_beam_map_gz}" COMMAND_ERROR_IS_FATAL ANY)
    target_add_binary_data(${COMPONENT_LIB} "${_beam_map_gz}" BINARY RENAME_TO beam_map_svg_gz)
    target_compile_definitions(${COMPONENT_LIB} PRIVATE ROTOR_BEAM_MAP_AVAILABLE=1)
endif()
