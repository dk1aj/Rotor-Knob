# Native LVGL tests for the Rotor-Knob face and its clock screensaver.
ROOT := ../..
LVGL := $(ROOT)/managed_components/lvgl__lvgl
UI   := $(ROOT)/components/ui
CORE := $(ROOT)/components/vfo_core
SRCS := $(shell find $(LVGL)/src -name '*.c')
OBJS := $(patsubst $(LVGL)/%.c,obj/%.o,$(SRCS))
CFLAGS := -O2 -g -DLV_CONF_INCLUDE_SIMPLE -I. -I$(LVGL) -I$(UI)/include -w
FONTS := -DLV_FONT_MONTSERRAT_20=1 -DLV_FONT_MONTSERRAT_28=1 -DLV_FONT_MONTSERRAT_48=1
FONT_OBJS := obj/fonts/lv_font_montserrat_20.o obj/fonts/lv_font_montserrat_28.o \
             obj/fonts/lv_font_montserrat_48.o
OUT ?= .
UI_SRCS := $(UI)/ui.c $(UI)/fit_text.c $(UI)/font_hack_46.c $(CORE)/src/vfo_tune.c \
           $(UI)/saver.c $(UI)/clockface.c $(UI)/font_matrix_18.c $(UI)/font_hack_96.c
SLAB_FLAGS := -O1 -g -DLV_CONF_INCLUDE_SIMPLE -Istub -I. -isystem $(LVGL) -I$(UI) -I$(UI)/include \
              -I$(ROOT)/components/net_prov/include -I$(CORE)/include \
              -I$(ROOT)/components/wallclock/include -include host_compat.h $(FONTS) -Wall -Wextra \
              -Wno-unused-parameter
ROTOR_SRCS := $(CORE)/src/rotor.c $(CORE)/src/rotor_config.c $(UI)/rotor_menu.c
ROTOR_PLATE := $(UI)/assets/rotor_glass.rgb565
ROTOR_PLATE_OBJ := obj/rotor_glass.o
ROTOR_VERSION := $(shell sed -n 's/^[[:space:]]*set(PROJECT_VER "\(v[0-9.]*\)").*/\1/p' $(ROOT)/CMakeLists.txt)

all: slab_rotorknob clockfaces

obj/%.o: $(LVGL)/%.c lv_conf.h
	@mkdir -p $(dir $@)
	@$(CC) $(CFLAGS) -c $< -o $@

obj/fonts/%.o: $(LVGL)/src/font/%.c lv_conf.h
	@mkdir -p obj/fonts
	@$(CC) $(CFLAGS) $(FONTS) -c $< -o $@

$(ROTOR_PLATE_OBJ): $(ROTOR_PLATE)
	@mkdir -p $(dir $@)
	@printf '%s\n' '#ifdef _WIN32' '.section .rdata,"dr"' '#else' '.section .rodata' '#endif' \
	    '.balign 4' '.global _binary_rotor_glass_rgb565_start' '_binary_rotor_glass_rgb565_start:' \
	    '.incbin "$(ROTOR_PLATE)"' '#ifndef _WIN32' '.section .note.GNU-stack,"",@progbits' '#endif' \
	    | $(CC) -x assembler-with-cpp -c -o $@ -

slab_rotorknob: slab.c $(UI_SRCS) $(ROTOR_SRCS) $(ROOT)/CMakeLists.txt $(wildcard stub/*.h) $(FONT_OBJS) $(OBJS) $(ROTOR_PLATE_OBJ)
	$(CC) $(SLAB_FLAGS) -ffunction-sections -fdata-sections -DVFO_RADIO_ROTORKNOB=1 -DROTOR_HOST_VERSION='"$(ROTOR_VERSION)"' slab.c $(UI_SRCS) $(ROTOR_SRCS) \
	    $(FONT_OBJS) $(OBJS) $(ROTOR_PLATE_OBJ) -Wl,--gc-sections -lm -o $@

rotorknob-check: slab_rotorknob
	mkdir -p $(OUT)
	./slab_rotorknob $(OUT)

splash_rotorknob: slab.c $(UI_SRCS) $(ROTOR_SRCS) $(UI)/splash.c $(UI)/dk1aj_logo.c $(ROOT)/CMakeLists.txt $(wildcard stub/*.h) $(FONT_OBJS) $(OBJS) $(ROTOR_PLATE_OBJ)
	$(CC) $(SLAB_FLAGS) -ffunction-sections -fdata-sections -DVFO_RADIO_ROTORKNOB=1 -DROTOR_HOST_SPLASH_TEST=1 -DROTOR_HOST_VERSION='"$(ROTOR_VERSION)"' slab.c $(UI_SRCS) $(ROTOR_SRCS) $(UI)/splash.c $(UI)/dk1aj_logo.c \
	    $(FONT_OBJS) $(OBJS) $(ROTOR_PLATE_OBJ) -Wl,--gc-sections -lm -o $@

splash-check: splash_rotorknob
	mkdir -p $(OUT)
	./splash_rotorknob $(OUT) normal
	./splash_rotorknob $(OUT) inverted
	./splash_rotorknob $(OUT) interrupted

clockfaces: clockfaces.c $(UI)/clockface.c $(UI)/clockface.h $(UI)/font_hack_96.c $(FONT_OBJS) $(OBJS)
	$(CC) $(SLAB_FLAGS) clockfaces.c $(UI)/clockface.c $(UI)/font_hack_96.c $(FONT_OBJS) $(OBJS) -lm -o $@

clockfaces-check: clockfaces
	mkdir -p $(OUT)
	./clockfaces $(OUT)

.PHONY: all rotorknob-check clockfaces-check splash-check
