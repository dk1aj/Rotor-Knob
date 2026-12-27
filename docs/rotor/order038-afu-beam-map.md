# ORDER #038 — AFU Beam Map

The v0.1.23 primary adds Compass and Map to the Premium Liquid Glass dashboard from the installed v0.1.22 baseline. Both modes use the existing compass SVG origin and the same ACTUAL and TARGET needles. The 892 × 892 operator PNG is square, centered and north-up. Rendering uses uniform scaling and browser-only theme coloring. The desktop dashboard stays at X=0, Y=0 with an 800 × 480 CSS pixel frame. The mobile dashboard preserves its responsive layout.

Map draws all ten named favorites. Bearings that coincide, including 0°/360° and 90°/450°, use separate marker distances on the same geographic ray. A target retains its full 0–450° mechanical value, while the dial uses its geographic bearing. The view toggle sends no command or configuration request. GO, STOP, PARK, target selection and favorites use the existing routes. No new NVS key or motor-control change is required.

## Asset and redistribution

Map courtesy of Tom (NS6T). The operator provided `assets/maps/DK1AJ-NS6T-Beam-Map.png`. The root asset is ignored by Git. The ESP32-S3 serves the original PNG from application flash through `GET /beam-map.png`. The browser does not need external map services or SD storage. [NS6T Azimuthal Map generator](https://ns6t.net/azimuth/azimuth.html)

NS6T expressly allows generated maps on personal and commercial websites. That statement does not explicitly address redistribution of the raw PNG in a public source repository or of a firmware package containing it. These release files and screenshots with the map are local artifacts pending a redistribution basis for those uses. [NS6T permission statement](https://ns6t.net/word/?page_id=2)

## Production screenshots

Playwright rendered the production dashboard and original PNG from the loopback fixture with simulated rotor data. The local images are in `build_order038/screenshots/`.

| View | Dark | Light |
| --- | --- | --- |
| Map, 800 × 480 | `map-dark.png` | `map-light.png` |
| Compass, 800 × 480 | `compass-dark.png` | `compass-light.png` |
| Map, 390 px mobile viewport | `map-mobile-dark.png` | Verified in the 320 px Playwright case |

## Offline verification

| Area | Result |
| --- | --- |
| Playwright | PASS. Both themes, English and German, 800 × 480 and 1440 × 900 desktop viewports and 390 px, 320 px and 300 px mobile viewports. Existing dashboard geometry and typography match v0.1.22. The toggle leaves the degree labels visible. Runtime checks covered the north-up axes, uniform scale, boundary values 0°, 90°, 180°, 270°, 360° and 450°, ten coincident favorite markers, repeated view switching, Select, GO, STOP and PARK. No external traffic or action POST was associated with switching views. |
| Browser and CONFIG regressions | PASS. Existing loopback browser tests covered two sessions, normal and administrative CONFIG, explicit commands, favorites and stale-link recovery. The CONFIG JavaScript check passed. |
| HTTP | PASS. Production handlers served the exact local PNG with the expected content type and same-origin policy, and rejected map requests on the provisioning hotspot and via POST. The existing suite passed 4,000 repeated HTTP responses, checks for administrative access and STOP priority. |
| WLAN, NVS and UART | PASS. Saved WLAN, provisioning and unreachable network cases. NVS-only boot with absent or unreadable SD and with an internal-storage fault. Both companion UART fixtures passed HELLO, correlated PING/PONG and reconnect. |
| UDP | PASS. Six existing simulator tests covered framing, authorization, invalid feedback and explicit movement requests. The production UDP fixture passed 100 loss and recovery cycles without command replay. |
| Physical UI and old packages | PASS. All 23 physical UI source hashes and 84 previous distribution file hashes matched. The Companion and Yaesu controller source were preserved. |
| Build, signature and Windows Flasher | PASS. Isolated ESP-IDF 5.5.5, ESP32-S3, `VFO_RADIO=rotorknob`, LVGL 9.3.0 and `sdkconfig.rotorknob`. Native image checks and RSA-3072 verification with the established key passed. The portable Windows Flasher passed the offline simulator with v0.1.23 and companion v0.1.0. |

## Signed local package and memory

The verified package is `dist/Rotor-Knob-v0.1.23/`. Its manifest and `SHA256SUMS.txt` cover all four installation files. The non-erase plan writes the retained bootloader at `0x0`, initial OTA data at `0xF000` and signed primary app at `0x20000`. The partition table at `0x8000` is a comparison reference, so the existing NVS and partition layout are preserved. The clean build's generated bootloader differs from the previous isolated build. The package retains the bootloader bytes from the verified v0.1.22 package.

| Metric | v0.1.23 result |
| --- | --- |
| Signed application | 2,166,784 bytes, 196,608 bytes above v0.1.22 |
| Remaining app partition space | 978,944 bytes (31%) |
| Embedded PNG | 208,950 bytes, matched byte for byte with the operator file |
| Flash code and read-only data | +132 bytes of `.flash.text` and +210,368 bytes of `.flash.rodata` |
| Linked DRAM and PSRAM | No change in `.dram0.data`, `.dram0.bss` or `.ext_ram.bss` |
| Live heap and PSRAM | NOT MEASURED on hardware |

Application SHA-256 `8C8ABA0AC4363B535E3760912728824E3702F7594ED246E5A8871F94E469FAF0`. The 17 compiler warnings match the v0.1.22 build. Local build, verification and Flasher logs are in `build_order038/`. Hardware installation and acceptance require separate operator authorization.
