# ORDER #042 — Hardware acceptance and Favorites

## Final operator acceptance

The operator accepted v0.1.31 after the offline qualification. ORDER #042 is **DONE**. The private v0.1.31 recovery copy in `release-archive/order043-accepted-v0.1.31/` matches the accepted package file for file and passed signature and non-erase validation. The acceptance unlocks the private ORDER #043 release.

## Accepted v0.1.30

The operator confirmed the white ACTUAL and yellow TARGET needles and working GO, STOP and PARK controls. ORDER #040.3 is **DONE**. The private v0.1.30 package was copied byte for byte to `release-archive/order042-accepted-v0.1.30/`. The copy passed RSA-3072 verification, manifest and checksums, and the Flasher's non-erase package loader. This verifies the recovery package offline. [Acceptance](order0403-actual-at-startup.md#final-operator-acceptance)

ORDER #041 is **DONE**. Its audit was published in `0ee87c6`. The accepted source and hardware acceptance record were published in `11460e3` on `rotorknob`. Remote HEAD, main and existing tags were compared after the push. [Accepted source commit](https://github.com/dk1aj/Rotor-Knob/commit/11460e3b532d1d8a2f64f5d097a93d5bee6e4e9f) · [License audit](order041-license-audit.md)

## Favorites candidate v0.1.31

Two equal columns and five equal rows share the same horizontal and vertical gap. Each glass card uses a numbered slot, amber azimuth and wrapped name with a distinct edit hit area. An empty slot exposes a plus and disables selection. A selected favorite uses an amber rim and `aria-pressed`. Keyboard focus remains visible inside the card. The UI uses the existing target, favorites and editor handlers.

The private build uses ESP-IDF 5.5.5, target ESP32-S3, the `rotorknob` variant, `sdkconfig.rotorknob`, LVGL 9.3.0 and the existing RSA-3072 key. Build outputs, logs and before/after screenshots are local under `build_order042/`. The comparison screenshots use a public example map and simulated telemetry. Signed-image regression captures are also kept local.

The operator's current authorization ends at offline qualification of v0.1.31. Separate approval governs installation and publication.

## Offline evidence

- Playwright on the installed Edge channel produced eight before and eight after images with the same public example map and simulated telemetry. The candidate passed the Compact and Full HD matrix in both themes and views. The grid assertions checked equal card widths and heights, equal gaps, aligned edit icons, readable text, visible hit areas and containment in the Favorites panel.
- The browser saved all ten entries and exercised a 30-character name, a one-character name, an empty slot, an active slot, narrow viewports and stored display preferences. Only explicit simulated GO, STOP or PARK interactions requested motion. UDP and browser checks also cover external targets and the GO pulse.
- The shared host suite passed 10 tests. The Python rotor and map suite passed 9. Native LVGL passed 8,659 dial, 107 splash and 11,665 clockface checks. The 24 startup cases include measured zero and both rotations. The native LVGL pool held 981,864 bytes free across 80 external-alert cycles and 200 configuration cycles. The Flasher unit suite passed 43 tests. Startup and simulated NVS storage tests passed.
- HTTP and UDP production fixtures passed against the signed build, including 100 simulated link loss and recovery cycles with no extra rotor commands.

## Resources

The v0.1.31 signed image contains 2,035,712 bytes. It leaves 1,110,016 bytes free in its application partition. The linked flash code, DRAM data, DRAM BSS, PSRAM BSS and IRAM sizes match v0.1.30. The dashboard gzip grew from 16,980 to 17,076 bytes and accounts for 96 extra flash read-only bytes. The other web resources and the embedded private map match the accepted image. SHA-256 `55C43934D9BE73886F9A0302CE9C29CACF9D535D533E273B7BF73EA4F46DB01B`. Device runtime heap was not measured for this uninstalled candidate.

The signed resources passed all eight desktop combinations, all ten save operations, the Edge audit and production HTTP/UDP checks. Both source and portable Windows Flasher self-tests passed against the staged package. `dist/Rotor-Knob-v0.1.31/` is the sole active private package. The final path passed RSA-3072 verification, manifest and checksums, and non-erase validation. All 11 files of the prior active package match the v0.1.30 recovery copy.
