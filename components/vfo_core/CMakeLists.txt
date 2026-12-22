# Portable code linked by the accepted Rotor-Knob firmware.
idf_component_register(
    SRCS "src/vfo_tune.c" "src/ptt_fsm.c" "src/rotor.c" "src/rotor_config.c"
    INCLUDE_DIRS "include"
)
