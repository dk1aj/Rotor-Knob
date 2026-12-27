# Rotor-Knob v0.1.25 candidate

The installed v0.1.24 is the starting point. The v0.1.25 candidate has a separate Full HD grid at 1920 × 1080 and retains Compact at 800 × 480. Both start at the viewport origin. The resolution selector updates browser-local state in place. The existing controls, themes, target, favorites and Compass/Map selection share one application.

The dashboard fetches a gzipped SVG from primary application flash. It builds the map from its country, distance-ring and prefix geometry. The projection is azimuthal equidistant with a shared north-up center. The map uses geographic bearings for the needles and path overlays, with the original 0°–450° mechanical TARGET and command validation. Short Path follows the current geographic TARGET and Long Path points along its reciprocal. The beam sector is illustrative with an adjustment range of 10°–180°, defaulting to 60°.

## Station map

The ORDER #039 supplement replaces the ZIP prerequisite with the two upstream Natural Earth GeoJSON files. The generator projects coastlines from the land polygons and draws the administrative boundaries from the boundary-lines dataset. The existing country file supplies amateur prefix label positions. The standalone SVG can follow the system color scheme or use a fixed dark or light palette. [Map generator and source provenance](../../assets/maps/README.md)

The operator supplied the verified antenna latitude and longitude in the ignored local QTH file. The station SVG uses that pair as its projection center, and both standalone palettes share the same geometry. The public example continues to use 0°, 0°. Private source, package and screenshots stay local.

## Offline verification

| Area | Evidence |
| --- | --- |
| Projection | The generator uses the same SVG origin and radius at both resolutions. Cardinal bearings, the date line and antipodal handling passed offline. Natural Earth data, the generator and the generic example are included. |
| Browser | Playwright exercised all eight desktop combinations, persisted resolution, view and theme, mobile fallback, ten favorite markers, needle angles 0°, 90°, 180°, 270°, 360° and 450°, reciprocal bearing, visibility controls, sector width and missing SVG. Switching views, themes, overlays and resolution produced zero command POSTs. Select, GO, STOP and PARK passed against the loopback fixture. |
| HTTP | The production route sends the gzip bytes extracted from the signed app as `image/svg+xml` with `nosniff`. The no-map host fixture returns 404, and the captive portal remains available. The HTTP host tests covered authorization, stale data and priority STOP. |
| WLAN / NVS / UDP | Network supervisor with saved, provisioning and unreachable settings passed. The internal-storage fixture passed without SD, with a simulated unreadable SD and with an injected NVS failure. Six UDP simulator cases and 100 production fixture loss/recovery cycles passed. |
| Configuration and UART | Embedded CONFIG and the production UART diagnostics passed offline. The paired firmware fixture exchanged HELLO, PING and PONG and reconnected after a simulated peer reset. |
| Physical UI software | LVGL host checks passed with 8,593 Rotor-Knob, 66 splash and 11,665 clockface assertions. |
| Flasher | 43/43 unit tests and the portable EXE's offline GUI simulation passed. The primary and companion package manifests and transfer plans passed validation. |
| Physical checks | **NOT TESTED.** Physical firmware installation, the rotor and the new UI on the real device await operator authorization. Dynamic device heap and PSRAM were **NOT MEASURED**. |

## First v0.1.25 example package

The first example package used the historical path `dist/Rotor-Knob-v0.1.25-Example/`. It targeted ESP32-S3 with ESP-IDF 5.5.5 and LVGL 9.3.0. The v0.1.25 application image checksum, validation hash, RSA-3072 signature and all package SHA-256 values passed verification. The v0.1.24 package's qualified bootloader, initial OTA data and partition table were retained. The non-erase transfer plan uses addresses `0x0`, `0xF000` and `0x20000`. The partition table at `0x8000` is used for comparison. All 106 files in the prior distribution matched their recorded SHA-256 values.

The linked dashboard and SVG matched their source files byte for byte. CONFIG, provisioning and time-zone data matched v0.1.24. Playwright captures use the production resources with simulated rotor data under `build_map_v025/screenshots/`.

| Resource | Confirmed result |
| --- | --- |
| Signed application | 2,035,712 bytes, 196,608 bytes smaller than v0.1.24 |
| Application space remaining | 1,110,016 bytes |
| Embedded gzip SVG | 55,551 bytes |
| Static DRAM and PSRAM section deltas | 0 bytes |
| Application SHA-256 | `A4B99E9DDF1424AA4C9C44ABC3141D27CB03790008BFB067A4E2FB8CF1331516` |

## ORDER #039 supplement package

The requested Natural Earth land and boundary-line files matched the pinned upstream commit byte for byte. The generator produces the same public example on repeated runs. Chromium verified the standalone SVG's dark and light palettes. The public example uses the generic QTH at 0°, 0°.

The supplement example used the historical path `dist/Rotor-Knob-v0.1.25-NaturalEarth-Example/`. It used ESP-IDF 5.5.5, LVGL 9.3.0 and the established RSA-3072 key. The signed image contained the exact generated SVG and dashboard. All four package checksums passed independently. The approved v0.1.24 package bootloader and non-erase plan were used. All 117 previous distribution files matched their recorded SHA-256 values.

| Resource | Confirmed result |
| --- | --- |
| Signed application | 2,035,712 bytes, 196,608 bytes smaller than v0.1.24 |
| Application space remaining | 1,110,016 bytes |
| Embedded gzip SVG | 46,669 bytes, 8,882 bytes smaller than the first example |
| Static DRAM and PSRAM section deltas | 0 bytes versus v0.1.24 |
| Application SHA-256 | `F62A3D919A7C7E3297041D616CF7CD85F81AD2638823D5A8844C7FBE0A71D05F` |

The supplement uses `build_order039/` for verification, standalone previews and production screenshots. Hardware installation and acceptance are **NOT TESTED**. Device runtime heap and PSRAM are **NOT MEASURED**.

Playwright rendered all eight desktop combinations using the dashboard and SVG extracted from this signed build. The browser test checked layout, mobile fallback, bearings, all ten favorites, the map overlays and simulated commands. The separate browser regression and UI design audit passed. The linked HTTP handler delivered the full SVG gzip payload and passed the fallback and authorization regressions. WLAN startup, internal NVS, UDP simulation and the paired HELLO/PING/PONG UART fixture passed offline. The Windows Flasher passed 43 unit tests and its portable EXE's GUI simulation with the supplement package.

Native LVGL regressions passed with 8,593 Rotor-Knob checks, 66 splash checks and 11,665 clockface checks.

## Signed private DK1AJ station package

The operator supplied the exact coordinate pair. The generator placed the projection center on that pair and regenerated identical station SVGs on repeat checks. Chromium verified the local Dark and Light copies. The public example was verified byte for byte after generation of the local map.

The private package is `dist/Rotor-Knob-v0.1.25/`. The build embeds the station SVG and verifies the uncompressed resource against the private local file. Playwright rendered all eight desktop combinations using the signed dashboard and its extracted station SVG under `build_order039_station/screenshots/`. The firmware's SVG delivery and HTTP regressions passed. The portable Windows Flasher passed the offline GUI simulation with this exact package. The package checksum list, image integrity and RSA-3072 signature all passed verification. All 128 files from the prior distribution matched their recorded hashes.

The signed application uses 2,035,712 bytes. It has 1,110,016 bytes of free application partition space and contains a 46,409-byte gzip SVG. Linked static DRAM and PSRAM sizes match the v0.1.24 reference. Device runtime heap and PSRAM were **NOT MEASURED**. Hardware installation and acceptance are **NOT TESTED**. The private SVGs, package, coordinates and station screenshots remain in ignored local paths.

## ORDER #039.2 — Single private release verification

`dist/Rotor-Knob-v0.1.25/` was the sole package at inventory. The two historical example packages were absent in the checked local locations, so the archive received no packages. The historical example manifests and hashes above describe earlier builds. The public example SVG remains available as map data.

The existing station application matched the previously recorded SHA-256. Its RSA-3072 signature, all four package SHA-256 checksums, manifest and non-erase addresses passed verification. The signed application's embedded map matched a fresh projection from the private QTH, and the embedded dashboard matched the current HTML. Playwright passed all eight desktop combinations using the signed resources and verified both resolution modes. The production CMake resource gate passed a configuration fixture with the private map and rejected missing private inputs and a substituted public example. The local package assembly scripts now accept only the verified private data and the canonical release directory.

## ORDER #039.2 — Browser-window layout correction

The preceding signed application reproduced the defect at a 1920 × 950 CSS-pixel viewport. It kept the 800 × 480 frame with Full HD selected because the media query required 1920 × 1080. The corrected Full HD grid fits desktop viewports from 1200 × 640 and is capped at 1920 × 1080. Compact retains its exact 800 × 480 frame.

Playwright checked the application resources extracted from the newly signed firmware at both exact preset sizes and at 1920 × 950, 1536 × 780, 1280 × 656 and 1200 × 640. At each windowed size, switching kept the target, map and ten favorites available, and STOP remained visible and unobscured. View changes produced zero rotor-command POSTs. The browser regression, UI audit and production HTTP host suite passed.

The corrected application was the only active package under `dist` when ORDER #039.2 completed. Its RSA-3072 signature, manifest, offsets and four SHA-256 checksums passed. It retained the private map, bootloader, partition reference and OTA initialization files. The application was 2,035,712 bytes with 1,110,016 bytes free in its partition. The predecessor was stored outside `dist` as private recovery material. Hardware installation and acceptance were **NOT TESTED**.

## ORDER #039.3 — Installed dashboard diagnosis and v0.1.26

Read-only HTTP checks over the known hostname and IP both reported v0.1.25. The device sent the same gzipped dashboard with `Cache-Control: no-store` over both addresses. Its decoded HTML SHA-256 was `bf88dabe71e55431cbe7e9db6bc3f4730571d77f4e27d146b7a8d354f44ccb94`. This matched the original private station dashboard byte for byte. The later signed v0.1.25 installation package had different dashboard bytes. The device served the expected private map.

A fresh Edge session made allowlisted GET requests only. Keyboard switching emitted the `change` event, set `data-resolution=fullhd` and stored `rotor-resolution=fullhd`. The preset persisted through a reload and the console showed zero errors. The installed CSS applied Full HD only when the viewport was at least 1920 × 1080. The live frame stayed at 800 × 480 at viewports 1920 × 950, 1536 × 780 and 1024 × 650. At 1920 × 1080 it changed to 1920 × 1080. All measured frames started at X=0, Y=0.

v0.1.26 applies the Full HD desktop grid from 720 CSS pixels and fits it to the browser window up to 1920 × 1080. The larger desktop typography and controls still adapt when the viewport is at least 1200 × 640. Compact retains its 800 × 480 desktop frame and narrow screens retain the existing mobile layout.

Playwright tested the dashboard and station SVG extracted byte for byte from the signed v0.1.26 application. The selected desktop preset applied immediately and remained saved. The browser issued zero command POSTs while switching. These are representative measured body dimensions at X=0, Y=0.

| Browser viewport | Installed v0.1.25, Compact → Full HD | Signed v0.1.26 offline, Compact → Full HD |
| --- | --- | --- |
| 1920 × 1080 | 800 × 480 → 1920 × 1080 | 800 × 480 → 1920 × 1080 |
| 1920 × 950 | 800 × 480 → 800 × 480 | 800 × 480 → 1920 × 950 |
| 1536 × 780 | 800 × 480 → 800 × 480 | 800 × 480 → 1536 × 780 |
| 1024 × 650 | 800 × 480 → 800 × 480 | 800 × 480 → 1024 × 650 |

All nine tested desktop viewports passed. At 800 × 480 the frame stays within the viewport and the grid columns change with the preset. The mobile fallback, production HTTP regressions, loopback browser regression and UI design audit passed. The private SVG, CONFIG, provisioning and time-zone data matched the preceding private package.

`dist/Rotor-Knob-v0.1.26/` is the sole local non-erase installation package. Its RSA-3072 signature, ESP32-S3 image integrity, manifest, write addresses and all four SHA-256 checksums passed. The application SHA-256 is `140DE25F0398851F97D625F6823B27616A555552B5B4455102EBB0C019D1900A`. The previous local v0.1.25 package is archived with its manifest marked as a recovery reference. The live device still has v0.1.25 and installation of v0.1.26 awaits operator authorization.
