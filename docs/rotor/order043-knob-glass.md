# ORDER #043 — Physical Liquid Glass

The source overlay was developed against the private v0.1.31 candidate from ORDER #042. The archive `build_order043/order043-source-overlay.zip` contains the replacement UI and tests, its asset and generator, and the original and updated source hashes. The operator accepted ORDER #042 and unlocked the v0.1.32 private build. The v0.1.31 package is preserved as the recovery baseline. [ORDER #042 acceptance](order042-favorites.md#final-operator-acceptance)

## Design and rendering

The native LVGL previews are in `build_order043/previews/` at 360 × 360 pixels. Both rotations use the same logical coordinates. `inverted-panel-orientation.png` shows the orientation of the inverted frame on the panel. PARK zero and a coincident 180° bearing have their own captures.

The petrol plate uses a radial highlight and directional rim baked into a static RGB565 image. The asset adds 259,204 read-only bytes to the ESP32-S3 object including alignment. The renderer uses the existing LVGL screen and partial buffers. Tapered needle heads have white and amber cores with a translucent facet and thin colored edge. The two shafts leave a gap through any intersected control caption. A small graduated hub shares their original (180,180) pivot. Button backgrounds use native vertical gradients. The renderer updates only ring segments whose color changes.

The task targets visual behavior. The existing hit boxes, label fonts, alignment, draw order, commands, target input, external GO pulse and startup validity behavior remain in the native regression. The production dashboard continues to match the signed v0.1.31 resource.

## Verification

The isolated UI translation unit compiled with the ESP32-S3 flags from the pinned ESP-IDF 5.5.5 build. The IDF asset embed script produced the expected symbol and read-only section. The 720-angle host sweep checked visible white and amber pixels for all integer headings in both rotations and checked that a heading update generated no action. The UART, HTTP, UDP and Flasher regressions exercised the preserved production paths against the v0.1.31 baseline. The test logs are under `build_order043/`.

The benchmark used the existing native LVGL renderer and a 360-angle sweep with visible telemetry. The candidate reduced flush calls from 10,440 to 4,408 and flushed pixels from 43,597,440 to 15,548,895. Recorded host elapsed time went from 33.868 to 11.388 seconds. Host timing and pool usage do not measure actual device latency, heap, PSRAM or CPU load. A signed installation image and its final memory map belong to the separate release phase.

The isolated native run passed 8,667 rotor checks, 107 splash checks and 11,665 clockface checks. Touch counts for GO, STOP, PARK and CONFIG match the baseline in both rotations. The optics sweep passed all 720 checks. The host LVGL pool held 981,368 bytes free across 80 external-alert cycles, with 496 bytes more in use than v0.1.31 at that checkpoint. The production HTTP/UDP fixture, Edge audit, UART fixture and both Flasher simulations passed during the checks of the preserved v0.1.31 paths.

## v0.1.32 signed build

The pinned ESP-IDF 5.5.5 ESP32-S3 build produced a 2,297,856-byte application with RSA-3072 signature and SHA-256 `B80B64CF6D6A14C05EB77447C6A1ED6297FDF3C5FAC233F6C322B765C0E16701`. The app slot has 847,872 bytes free. Relative to v0.1.31, linked internal DRAM BSS increased by 184 bytes, flash text by 1,520 bytes and flash read-only data by 259,200 bytes. Static PSRAM, IRAM and initialized internal DRAM sizes matched the baseline. The signed image contains the exact plate bytes. The local web resources, private Natural Earth map, partition table and initial OTA data match v0.1.31. Device runtime measurements remain open for hardware acceptance.

The final native build passed 8,667 rotor, 107 splash and 11,665 clockface assertions. Updated 360 × 360 images are in `build_order043/previews-v032/`. The signed dashboard passed eight desktop combinations and the Edge audit. Production HTTP/UDP and both Flasher simulations passed. The sole private non-erase package at `dist/Rotor-Knob-v0.1.32/` passed signature and manifest checks after activation. All eleven archived files of the accepted v0.1.31 package match their original hashes.
