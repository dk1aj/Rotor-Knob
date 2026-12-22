#pragma once

/* Retained shared power-bar color from the original RF.Guru palette. */
#define RFG_GOLD_HEX 0xE9B61D

/* Shows the DK1AJ boot splash over the already-built main screen and fades
 * through to it after a few seconds. Call with the LVGL port lock held. */
void ui_splash_start(void);
