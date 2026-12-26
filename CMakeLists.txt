cmake_minimum_required(VERSION 3.16)

# Keep the accepted Rotor-Knob SDK configuration and signing settings.
if(NOT DEFINED SDKCONFIG_DEFAULTS)
    set(SDKCONFIG_DEFAULTS "${CMAKE_CURRENT_LIST_DIR}/sdkconfig.rotorknob")
endif()
if(NOT DEFINED SDKCONFIG)
    set(SDKCONFIG "${CMAKE_BINARY_DIR}/sdkconfig")
endif()

set(VFO_RADIO "rotorknob" CACHE STRING "Rotor-Knob firmware variant")
if(NOT VFO_RADIO STREQUAL "rotorknob")
    message(FATAL_ERROR "Only VFO_RADIO=rotorknob is supported.")
endif()

include($ENV{IDF_PATH}/tools/cmake/project.cmake)
idf_build_set_property(DEPENDENCIES_LOCK dependencies.rotorknob.lock)
# The clock client supplies the existing no-radio interface used by shared
# diagnostics; the independent rotor_client communicates with the controller.
idf_build_set_property(VFO_RADIO_CLIENT clock_client)
idf_build_set_property(COMPILE_DEFINITIONS "VFO_RADIO_ROTORKNOB=1" APPEND)
idf_build_set_property(COMPILE_DEFINITIONS "VFO_RX_ONLY=1" APPEND)

# Existing settings-storage bench test, disabled in normal signed firmware.
if(VFO_KV_TEST)
    idf_build_set_property(COMPILE_DEFINITIONS "VFO_KV_TEST=1" APPEND)
    message(WARNING "VFO_KV_TEST: this build has the settings' test endpoints")
endif()

set(PROJECT_VER "v0.1.18")
project(vfo-knob-${VFO_RADIO})
