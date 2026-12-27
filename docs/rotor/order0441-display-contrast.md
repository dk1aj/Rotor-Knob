# ORDER #044.1 — Physical display contrast

The operator confirmed the installed v0.1.33 version and reported that the red arc and PARK LEDs were not visible on the physical display. The installed package is archived at `release-archive/order0441-installed-v0.1.33/Rotor-Knob-v0.1.33/`.

## Confirmed findings

- In v0.1.33 the red core was three pixels wide. Its opacity came from the decorative ring setting and defaulted to 40%. The glow used 11% opacity with the default settings. PARK changed the existing segment colors while retaining decorative opacity and visibility. Turning the decorative ring off or setting its opacity to zero could suppress both functional indicators.
- The plate is the first child of the dial and the arc and PARK segments are drawn above it. The dial radius is 180 pixels and the active band has an outer radius of 172 pixels. LVGL's software arc renderer and RGB565 are enabled in the host and ESP32-S3 builds.
- The host test also exercised the port's RGB565 byte swap and 180° software rotation on partial flush buffers. That exercise verified the transfer transform and did not verify the installed display or its persisted settings.

## Correction

- Use one six-pixel, fully opaque `#FF3030` ring above the glass plate. The `GEO` text still identifies a geographic-only distance.
- Show active PARK segments at six pixels and full opacity in amber. The ring switch and opacity are applied to the inactive decoration. Missing, stale or ambiguous north feedback keeps the existing position and PARK semantics.
- Keep the white ACTUAL core, strengthen TARGET amber, saturate the command buttons and brighten the dial text. The baked glass plate, control geometry and GO pulse remain part of the dial.

## RGB565 evidence

At the same red-arc pixel the native preview changed from RGB (112, 36, 48) to (248, 48, 48). The sampled PARK pixel changed from (104, 84, 48) to (248, 172, 0). These values use the host preview's RGB565-to-RGB expansion.

The eight 360 × 360 PNGs under `build_order0441/previews/` show target selection, moving, reached and PARK in both panel orientations. Test cases include both a disabled decorative ring and an enabled decorative ring with 0% opacity. The simulated transfer preserves the red `0xF986` and amber `0xFD60` RGB565 words.

## Host resource comparison

| Same 360-position sweep | v0.1.33 | v0.1.34 |
|---|---:|---:|
| LVGL display flushes | 4,072 | 4,007 |
| Pixels flushed | 12,616,947 | 12,497,954 |
| LVGL free bytes after the sweep | 980,616 | 980,976 |
| LVGL peak used bytes | 64,496 | 63,184 |

These are host measurements. Live panel luminance, CPU load and runtime PSRAM usage remain unmeasured.

## Signed package

ESP-IDF 5.5.5 built the ESP32-S3 Rotor-Knob variant with LVGL 9.3.0 and the private Natural Earth map. The 2,297,856-byte application passed RSA-3072 verification with the existing key. Its SHA-256 is `CF249C4EF07B9201A7DD10607D1F5C4E65F1C981EC78DF67CDC7AAAFFB2A7587`.

The manifest and file checksums passed validation for the existing non-erase plan. The signed dashboard, CONFIG and private map match v0.1.33 byte for byte. The Yaesu and Companion images match their retained digests. The static PSRAM section is unchanged.

## Regression results

The native suite passed 8,726 dial checks, 107 startup checks and 11,665 clockface checks. The 200 CONFIG/editor repetitions retained 980,888 free LVGL bytes and 948 allocations. The targeted ring suite passed 59 checks with the RGB565 transfer transform. Both rotations retained the existing control hit areas. The nine loopback simulator tests, production HTTP/UDP fixture, companion UART diagnostic fixture, signed browser matrix, Edge audit and portable Flasher simulation also passed.

## Operator visual approval

The operator gave v0.1.34 visual approval in ORDER #044.2. This records the appearance of the physical display. The firmware regressions, RGB565 transfer results and memory figures above are offline evidence. Device runtime heap, PSRAM usage, CPU load and live station operation were outside this approval.

The sole active private package is `dist/Rotor-Knob-v0.1.34/`. ORDER #044.2 preserved an identical private copy of all eleven files and independently checked the RSA-3072 signature, manifests, checksums and non-erase plan of both copies. Compared with v0.1.33, the v0.1.34 linked image uses eight fewer bytes of internal DRAM BSS and 64 fewer bytes of flash code. The static PSRAM section remains 64,956 bytes. [Recovery references](../../RUNBOOK.md#order-0443--accepted-v0134-baseline-and-recovery)

## Final hardware acceptance

The operator confirmed successful hardware acceptance of Rotor-Knob v0.1.34 in ORDER #044.3. v0.1.34 is the officially accepted primary firmware baseline. ORDER #044 and supplements #044.1, #044.2 and #044.3 are **DONE**. The operator's confirmation is the hardware acceptance evidence. The test and memory figures above remain offline measurements.

The active installation package and the private ORDER #044.2 recovery copy passed a fresh comparison of all eleven archived SHA-256 checksums, RSA-3072 signature verification, ESP32-S3 image validation and offline Flasher non-erase preflight. The recovery record retains the existing package bytes and path. [Recovery procedure](../../RUNBOOK.md#order-0443--accepted-v0134-baseline-and-recovery)
