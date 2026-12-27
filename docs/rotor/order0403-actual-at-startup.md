# ORDER #040.3 — ACTUAL needle at startup

## Final operator acceptance

**CONFIRMED — DONE.** In ORDER #042 the operator accepted v0.1.30 and confirmed the white ACTUAL needle, yellow TARGET needle, GO, STOP and PARK on the hardware. The accepted signed package is preserved byte for byte in the private `release-archive/order042-accepted-v0.1.30/` directory. Its signature, manifest, file hashes and non-erase recovery plan passed verification. The original manifest records the earlier offline qualification.

## Installed firmware

**CONFIRMED.** The operator installed Rotor-Knob v0.1.29 with Yaesu ORDER #040.2. On 2026-12-27 the passive COM14 capture recorded 25 periodic ADC readings at PARK. Eighteen raw readings were 304 and seven were 320. The ten-sample filter reported measured position, and all 17 complete Knob request records contained `AZ:0.0<CR>`. Thirteen independent read-only UDP probes also received `AZ:0.0<CR>` from the controller. Direction stayed STOP. Private evidence is in `build_order0403/com14.bin` and `build_order0403/live.jsonl`.

**CONFIRMED.** After three initial HTTP timeouts, the first available Knob snapshot showed one query, one reply, a valid measured zero and no selected target. All 16 successful snapshots reported a fresh zero. The final snapshot showed 15 queries and 15 replies. The UDP parser and the API accept a measured zero independently of TARGET.

**CONFIRMED.** The controller's `include/position_calibration.h` qualifies raw counts 240 through 304 as the measured lower endpoint. Higher readings go through the existing filter and calibration. The previous raw 224 in ORDER #040.2 was below the lower bound. It did not occur in this capture. The current controller, ADC limits, movement checks and protection times are retained.

## Display investigation

**CONFIRMED.** A native v0.1.29 startup with valid zero and no selected target drew the white needle. An additional controlled test simulated a missed initial transfer of the north arrow by restoring the prior pixels in the host framebuffer. Repeating the same measurement left that area blank until a new invalidation. In `components/ui/ui.c`, `rotor_face_draw` caches the rendered position and validity. An identical measurement returns early. This explains why a missed update can persist during stationary operation.

**UNKNOWN.** The capture establishes the live measurements and controller replies. It contains no recording of the physical pixels or panel transfers. The cause of the originally reported missing pixels remains unconfirmed. Startup order and lost panel pixels were simulated offline. No hardware reset, movement or firmware installation was performed.

## Knob correction

v0.1.30 draws a valid first bearing immediately. It schedules a single additional invalidation of the ACTUAL shaft and head after 120 ms on the existing dial tick. Invalid feedback cancels the pending refresh. The next fresh sample rearms it. Feedback loss hides the white needle. The dial shows `NO POSITION` without a measurement and `ACTUAL STALE` for expired data. The dashboard identifies unavailable measurements while preserving its link and freshness indicators. TARGET, 1 Hz GO and explicit commands retain their existing handling.

## Verification

The host matrix started a new LVGL process for each combination of 0°, 90°, 180° and 270°, both display rotations, and three feedback sequences. They covered immediate valid feedback, a delayed first answer, and controller startup with invalid feedback before the filtered position became available. All 24 runs also simulated a controller restart and recovery. No rotor commands were generated. The nine Yaesu host checks included lower-endpoint qualification, invalid ADC data, filter startup, mechanical limits and PARK. No controller firmware rebuild was required.

The native suite passed 8,659 dial checks, 107 splash checks and 11,665 clockface checks. The simulated missed-pixel assertion runs before any screenshot refresh. The initial measured splash comparison found eight fewer free bytes on its first repeat. Four subsequent repeats were stable. The final regression preserves the original no-feedback cleanup check, supplies a measured zero during the next splash, and compares four more repeats at that fixed state. Both rotations held 982,112 free bytes. The 80 alert and 200 configuration cycles held 981,864 bytes free. These measurements describe the host LVGL pool.

The production HTTP and UDP fixtures passed, including unavailable feedback, valid zero, stale data, target deduplication, explicit GO, STOP and PARK and 100 network loss/recovery cycles without extra movement commands. Private results are under `build_order0403/` in `matrix.log`, `native.log` (dial), `splash2.log` (final splash and clockface), `controller.log` and `http-signed.log`.

## Release

The sole active private package is `dist/Rotor-Knob-v0.1.30/`. The embedded dashboard passed the browser checks for the four cardinal angles, missing feedback, external GO pulse and explicit commands. At measured zero, Compass and Map passed in both themes at 800 × 480 and 1920 × 1080. The Edge audit covered five loopback views. Both Flasher GUI self-tests passed with simulated devices. The final package signature, manifest and checksums were verified after activation. All 11 previous files matched their original hashes in `release-archive/order0403-v0.1.29/`. The Yaesu and Companion images retained their recorded digests.

The private ESP-IDF 5.5.5 ESP32-S3 application is 2,035,712 bytes with 35% free in its slot. Its SHA-256 is `9F4DBFC1DE34AFB7E537D62B05954DB8AAA5F419F7A520CCD8AB4DCD71518432`. The RSA-3072 signature, checksums, application identity and private Natural Earth map passed verification. The linked DRAM data, DRAM BSS and PSRAM BSS sizes match v0.1.29. The non-erase plan retains the bootloader at 0x0, initial OTA data at 0xF000 and the application at 0x20000. The partition table is a reference for comparison.
