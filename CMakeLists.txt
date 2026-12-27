cmake_minimum_required(VERSION 3.16)

# Keep the accepted Rotor-Knob SDK configuration and signing settings.
if(NOT DEFINED SDKCONFIG_DEFAULTS)
    set(SDKCONFIG_DEFAULTS "${CMAKE_CURRENT_LIST_DIR}/sdkconfig.rotorknob")
endif()
if(NOT DEFINED SDKCONFIG)
    set(SDKCONFIG "${CMAKE_BINARY_DIR}/sdkconfig")
endif()

set(VFO_RADIO "rotorknob" CACHE STRING "Rotor-Knob firmware variant")
option(ROTOR_BEAM_MAP "Embed the verified private Natural Earth SVG Beam Map" ON)
if(NOT VFO_RADIO STREQUAL "rotorknob")
    message(FATAL_ERROR "Only VFO_RADIO=rotorknob is supported.")
endif()

# Keep the historical card driver and recovery source outside this build.
list(APPEND EXCLUDE_COMPONENTS sd_cache)

include($ENV{IDF_PATH}/tools/cmake/project.cmake)
idf_build_set_property(DEPENDENCIES_LOCK dependencies.rotorknob.lock)
# The clock client supplies the existing no-radio interface used by shared
# diagnostics; the independent rotor_client communicates with the controller.
idf_build_set_property(VFO_RADIO_CLIENT clock_client)
idf_build_set_property(COMPILE_DEFINITIONS "VFO_RADIO_ROTORKNOB=1" APPEND)
idf_build_set_property(COMPILE_DEFINITIONS "VFO_RX_ONLY=1" APPEND)

# Historical card bench fixtures belong to the card-enabled baseline.
if(VFO_KV_TEST)
    message(FATAL_ERROR "VFO_KV_TEST requires the historical card-enabled firmware.")
endif()

set(PROJECT_VER "v0.1.35")
project(vfo-knob-${VFO_RADIO})
