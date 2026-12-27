# Rotor-Knob v0.1.24 — Beam Map display

## Installed v0.1.23 diagnosis

Read-only checks on the installed v0.1.23 identified the version and downloaded the live dashboard and map via the device's hostname and IP. `GET /beam-map.png` returned HTTP 200, MIME type `image/png`, and precisely the 208,950 original PNG bytes. A fresh Playwright Edge session opened in Compass. One click on Map showed the image in Dark and Light over both device addresses. A live failure after selecting Map could not be reproduced in that browser.

The v0.1.23 dashboard starts in Compass and waits for a `load` event from the SVG image in its hidden map layer. It does not show progress while waiting. The controlled regression suppresses just that event while delivering HTTP 200 and verifies that the v0.1.23 page remains in Compass with no explanation. The reported failure on the operator's browser has no independent event trace.

## Correction

On a first visit, v0.1.24 requests Map and shows loading progress while Compass remains visible. It fetches the same-origin PNG, validates the response, decodes it independently of the SVG layer and then reveals the map. Compass and Map selections are remembered in browser storage. A missing resource and a failed transfer have separate messages. View selection never sends a rotor-command POST.

The 892 × 892 operator PNG uses the same SVG origin and uniform scaling. Original colors and transparency are rendered in both themes. Physical UI, companion and rotor-control logic are preserved. The directory marker and [asset instructions](../../assets/maps/README.md) are ready for a future publication. Git excludes both PNGs. Map courtesy of [Tom (NS6T)](https://ns6t.net/azimuth/azimuth.html).

## Verification

| Area | Result |
| --- | --- |
| Signed firmware resources | The HTML and exact 218,975-byte transparent PNG were extracted from the linked ELF and checked for presence in the signed app. The PNG is byte-identical to the operator file. CONFIG, provisioning and timezones are byte-identical to v0.1.23. |
| HTTP and absent asset | The production handlers executed in the offline host fixture with the binary-extracted PNG. They returned HTTP 200, `image/png`, the full payload, `nosniff` and `no-store`. The no-map firmware built successfully with the map symbol and handler absent. Its host routes return HTTP 404 for the PNG on the normal network and retain the provisioning redirect. |
| Playwright | Verified Dark and Light with signed-image assets over a loopback HTTP service. At 800 × 480 and in a wider viewport the frame is at X=0, Y=0. Verified mobile widths 300, 320 and 390, original transparent and opaque pixels, north-up geometry, unchanged bearing transforms, all ten favorites, default Map and restored view, load progress, bad MIME, missing file and switching without command POSTs. |
| Rotor commands and connectivity | PASS for Select, GO, STOP, PARK, revision checks, STOP priority, two browser sessions, stale feedback and reconnection. Six UDP simulator tests and 100 production UDP loss/recovery cycles passed. WLAN startup, provisioning, NVS, CONFIG and paired UART tests passed. |
| Physical interface | Native LVGL passed 8,593 rotor, 66 splash and 11,665 clockface checks. |
| Flasher | 43 unit tests and the portable Windows Flasher simulator passed. The v0.1.24 primary package and the unchanged companion package passed target and image validation. |

Production dashboard captures using simulated rotor data are in `build_map_v024/screenshots/`. Logs are in `build_map_v024/`. Hardware acceptance remains pending.

## Read-only check after installation

The live primary reports v0.1.24. Both device addresses returned HTTP 200 and the complete 218,975-byte transparent PNG with the release SHA-256. A fresh Playwright Edge session displayed Map directly on both addresses. `build_map_v024/v024-live-map.png` records the installed dashboard. The check used read-only requests. The operator confirmed that the Beam Map is also visible in their browser.

## Read-only check after installation

The live primary reports v0.1.24. Both device addresses returned HTTP 200 and the complete 218,975-byte transparent PNG with the release SHA-256. A fresh Playwright Edge session displayed Map directly on both addresses. `build_map_v024/v024-live-map.png` records the installed dashboard. The check used read-only requests. The operator confirmed that the Beam Map is also visible in their browser.

## Local signed installation package

The ESP32-S3 build uses ESP-IDF 5.5.5, LVGL 9.3.0 and the original RSA-3072 signing key. Its image checksum, validation hash and RSA signature passed. The signed app is 2,232,320 bytes, leaving 913,408 bytes in the app partition. Linked DRAM and PSRAM sections retained their sizes. Runtime heap was not measured on hardware. All 95 previous distribution files matched their recorded SHA-256 values.

The package is `dist/Rotor-Knob-v0.1.24/`. The retained non-erase plan writes the v0.1.23 package bootloader at `0x0`, initial OTA data at `0xF000` and signed primary app at `0x20000`. The package uses the partition table at `0x8000` as a comparison reference, preserving existing NVS and the partition layout. The manifest and `SHA256SUMS.txt` cover all four firmware files.

- Application SHA-256 `362102B4209677AAD0AB833DDD10C4C321978BB290DC12E43F04516A949F8B41`.
- Transparent PNG SHA-256 `7720F9EBD006F8681062707111153EA9A0A981DD959720C85564546238A81AF0`.
