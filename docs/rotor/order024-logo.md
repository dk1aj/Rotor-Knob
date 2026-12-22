# ORDER #024 — Transparent circular DK1AJ boot logo (v0.1.14)

## Baseline and preservation

The operator explicitly accepted firmware v0.1.13. Before altering the artwork, the complete working source and build were copied into the private local `build_order024_v013_accepted` directory. All 314 source file hashes, 2,348 build file hashes and 170 existing release/recovery file hashes were verified before modification and again after the new build. The accepted v0.1.13 app still has SHA-256 `10A1A67E1B2E15B7F1A22B0F54213C593DE75C2C0F403210E97583462363FB19`. The old PNG is retained at `components/ui/assets/dk1aj_2_inverted-v0.1.13.png` with its original SHA-256 `07D86AB25CD3E4D528BAB66697503039B0F296CB50B2A6924DC454BB29CDCC4F`.

## Artwork and native previews

The new operator-provided `Freigestelltes rundes DK1AJ-Logo.png` is a 1254 × 1254 RGBA PNG, stored byte-for-byte at `components/ui/assets/dk1aj_2_inverted.png` with SHA-256 `A99580A5AA18FD07243E259FF0C462BE9503118D1841EBC436E538C4E8BC6FD3`. The retained `tools/mklogo.py` workflow uses aspect-preserving Lanczos reduction of the entire canvas. It emits 93,312 little-endian RGB565 color bytes and 46,656 alpha bytes in LVGL RGB565A8 format. No crop, distortion, color treatment or additional graphical effect is applied. The accepted 216 × 216 image extent is centered at (180,180). The production `splash.c` is byte-identical to the accepted v0.1.13 source, including the 2,900 ms splash, 320 ms transition, arc, zoom, labels and cleanup.

| Native 360 × 360 capture | Result |
| --- | --- |
| [Normal](previews/v0.1.14/boot-normal.png) | Round logo with transparent exterior |
| [Inverted](previews/v0.1.14/boot-inverted.png) | Upright logical render in inverted display orientation |
| [Normal transition](previews/v0.1.14/boot-transition-normal.png) | Existing rotor screen showing v0.1.14 |
| [Inverted transition](previews/v0.1.14/boot-transition-inverted.png) | Same rotor screen in inverted orientation |

All 54 native splash checks passed across the two rotations and update-screen interruption. Every generated color and alpha sample matches the source conversion. The 23,315 fully transparent pixels match the actual captured backdrop exactly, the 378 fully opaque pixels match the converted colors exactly, and 22,963 partially transparent pixels blend within RGB565 rounding tolerance. The original colors, textured circle and complete image canvas are retained. The host LVGL peak remains 68,208 bytes and repeat free pool space remains 982,152 bytes before and after the second splash, matching v0.1.13. Device heap and CPU remain NOT MEASURED.

## Signed build and tests

ESP-IDF 5.5.5 / LVGL 9.3.0, ESP32-S3, `VFO_RADIO=rotorknob`, accepted SDK and partition layout. The affected-source incremental build completed successfully. Native ESP image checksum, validation hash and RSA-3072 verification with the original project signing reference passed. The 1,904,640-byte signed app has SHA-256 `D4381CF94053CBC300839DBAD315B5C639300A0F4BA7CAE70D4CD5CDA3F2A408`. The 3 MiB app slot has 1,241,088 bytes remaining. The generated transparent logo data occur exactly once in the signed image. Of 1,881 compiled object files, only `dk1aj_logo.c.obj` and `esp_app_desc.c.obj` changed. All 1,879 other objects are byte-identical to the accepted baseline. No object files were added or removed. The production dashboard, settings and captive portal resources, hardware, controller, authentication, SDK and layout remain unchanged.

| Affected regression | Result |
| --- | --- |
| Native splash | 54/54 |
| Native color/alpha and transparency | PASS in both orientations |
| UDP simulator and production NVS/UDP | 6/6 and 100 loss/recovery cycles without extra commands |
| HTTP and web JavaScript | PASS |
| Fresh 800 × 480 loopback browser | PASS |
| Signed linked resources | PASS |
| Flasher | 36/36 unit tests, v0.1.14 manifest, source and portable EXE offline GUI simulation PASS |

The full accepted v0.1.13 operating UI and clockface regressions remain prior evidence. Their production objects are byte-identical. This order specifically reruns the real splash path, transition and affected regressions. Logs and hash inventories are stored in `build_order024/`.

The verified local package `dist/Rotor-Knob-v0.1.14/` retains the three original v0.1.13 layout binaries, the signed new app, manifest, SHA-256 list and applicable notices. The Flasher validated the non-erase plan and exercised independent backup, verify, install simulation, restore and restart. No firmware upload, Git commit or push occurred. Operator visual acceptance is pending.
