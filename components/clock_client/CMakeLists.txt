# Preserve the no-radio implementation for shared diagnostics and UI calls.
idf_component_register(
    SRCS "clock_client.c"
    INCLUDE_DIRS "include"
    REQUIRES radio vfo_core net_prov audio bt_link wallclock esp_http_server
)
if(VFO_RADIO STREQUAL "rotorknob")
    target_compile_definitions(${COMPONENT_LIB} PRIVATE ROTOR_KNOB_NO_CLOCK_WEB=1)
endif()
