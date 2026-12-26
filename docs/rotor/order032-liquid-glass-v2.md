# ORDER #032 — Liquid Glass v0.1.19

The accepted baseline is primary v0.1.18 and companion v0.1.0. The order covers browser styling and local package preparation for the primary. Installation and operator visual acceptance follow as separate steps.

The production dashboard and CONFIG use inline CSS and local SVG paint. Existing layout, typography, form controls and compass coordinates provide the geometry baseline. Directional shadows create the glass edges without changing borders, padding or hit areas. The three dashboard panels and CONFIG cards filter the ambient backdrop at 24 px and 160% saturation. Compass and favorite surfaces tint the filtered panel background. Browsers without backdrop filtering use the same gradient and an opaque tinted surface.

## Build plan

Use the pinned ESP-IDF 5.5.5 environment with ESP32-S3, `VFO_RADIO=rotorknob`, LVGL 9.3.0 and `sdkconfig.rotorknob`. Generate the SDK configuration, build artifacts and local logs under `build_order032/`. Verify the established RSA-3072 key against `dist/Rotor-Knob-v0.1.18/rotorknob.bin`, then verify the new app signature and image integrity. Compare the generated partition table and initial OTA data with v0.1.18 and retain the accepted non-erase plan. Assemble only the new local `dist/Rotor-Knob-v0.1.19/` package.

## Production screenshots

Edge 159 rendered the production HTML against the existing simulated HTTP service on loopback. The screenshots display simulated azimuth and configuration values.

| View | Dimensions | Screenshot |
| --- | --- | --- |
| Dashboard dark | 800 × 480 | [PNG](previews/v0.1.19/dashboard-800x480-dark.png) |
| Dashboard light | 800 × 480 | [PNG](previews/v0.1.19/dashboard-800x480-light.png) |
| CONFIG dark | 800 × 2,156 | [PNG](previews/v0.1.19/config-800px-dark.png) |
| CONFIG light | 800 × 2,156 | [PNG](previews/v0.1.19/config-800px-light.png) |
| Mobile dashboard dark | 390 × 844 | [PNG](previews/v0.1.19/dashboard-390x844-dark.png) |

## Visual verification

- **CONFIRMED:** Fourteen comparisons matched the v0.1.18 box coordinates, document dimensions, fonts and type sizes. They covered dashboard layouts at 800 × 480, 1,024 × 600 and 390 × 844 in English and German, and both CONFIG themes at 800 px. The 800 × 480 dashboard fit without scrolling. The existing interaction suite located 27 normal hit targets and 12 in the open favorite editor.
- **CONFIRMED:** Minimum sampled text-and-background contrast was 4.61:1 in dashboard dark and 4.70:1 in dashboard light. The corresponding CONFIG results were 7.99:1 and 5.98:1. These are local screenshot samples. The static dashboard pixels matched across settled captures in each theme. The fallback retained the gradients and matching geometry with backdrop filtering disabled.
- **CONFIRMED:** The production website JavaScript and the HTML outside styles and decorative SVG gradient definitions match v0.1.18 byte for byte. Simulated mouse input chose the compass target and the mobile touch check chose the 210° favorite without requesting motion. Dual sessions, favorites, protected administration, stale feedback and reconnection passed the existing browser suite.

## Offline functional regressions

- **CONFIRMED:** The HTTP fixture used the production handlers and embedded page resources. It verified passwordless normal operation, protected routes, request validation, STOP priority and the read-only companion endpoint. It released every allocation after each of 4,000 repeated HTTP responses. The embedded CONFIG JavaScript test covered ordinary and administrator-only settings.
- **CONFIRMED:** Six UDP simulator cases and the production host fixture passed, including 100 simulated loss/recovery cycles without extra rotor commands. The NVS fixture passed migration, persistence, invalid input and failed commits. Both UART fixtures passed HELLO, correlated PING/PONG, framing errors, heartbeat timeout and reconnection.
- **CONFIRMED:** The Windows Flasher's 36 unit tests passed using the verified v0.1.12 package in the read-only ORDER #022 archive. The repository's local v0.1.12 fixture directory was unavailable.
- **CONFIRMED:** Both the source and retained portable Flasher GUI completed the simulator with the actual v0.1.19 package. The portable runner initially could not load Tcl from its default temporary directory. The same verified executable passed with a temporary directory inside the workspace. The simulations verified package selection, integrity, handling of the CH340 route, recovery actions and transfer failure handling.
- **CONFIRMED:** Native LVGL passed 8,593 rotor, 11,665 clockface and 66 splash checks. After 200 CONFIG/editor cycles and 12,800 encoder detents, free heap stayed at 981,864 bytes and the allocation count stayed at 937. The physical UI source and DK1AJ boot artwork match the accepted source.

## Browser and network measurements

Three runs of 120 forced production needle paints per theme used the same Edge build, 800 × 480 viewport and simulated service for both firmware versions. Edge reported GPU compositing enabled. Renderer task time is the median of the three runs. Frame interval is the median of the per-run 95th percentiles. Heap usage was read after explicit garbage collection at the end of the run.

| Browser measure | v0.1.18 dark | v0.1.19 dark | v0.1.18 light | v0.1.19 light |
| --- | ---: | ---: | ---: | ---: |
| Renderer task time per 120 paints | 619.1 ms | 665.7 ms | 636.5 ms | 618.6 ms |
| Frame interval | 16.9 ms | 16.9 ms | 16.9 ms | 16.9 ms |
| Frame intervals above 33.4 ms across all runs | 2 | 2 | 0 | 0 |
| Retained JavaScript heap | 734,528 B | 744,800 B | 744,800 B | 744,800 B |

The median interval was 16.7 ms in each run. Needle transforms remained present in every forced frame. The DOM node and listener counts returned to their starting levels after collection. The 25 extra DOM nodes in v0.1.19 are the inline SVG gradient definitions. No accumulating browser DOM objects or listeners were observed in the sampled runs. Long-duration browser memory behavior and GPU utilization are **NOT MEASURED**.

Each six-second idle sample recorded six `GET /api/rotor` requests and zero additional requests. The compressed initial dashboard response grew from 11,278 B to 12,067 B. CONFIG in the linked image grew from 21,767 B to 23,857 B, including its terminating byte. The linked portal remained 5,969 B. ESP32 CPU, heap, Wi-Fi load, watchdog events and rotor feedback continuity on installed v0.1.19 are **NOT MEASURED**. The unchanged simulated request cadence and the offline behavior tests provide the pre-installation evidence.

## Signed local package

**CONFIRMED:** The ESP-IDF 5.5.5 build linked the three exact web resources into the RSA-3072-signed ESP32-S3 application. Native image checksum, validation hash and signature verification passed. Static RAM, IRAM code and flash executable text sizes match the v0.1.18 reference ELF. Flash read-only data grew by 2,880 bytes. Image padding at the 64 KiB boundary accounts for the rest of the 65,536-byte signed image increase. The signed app is 2,101,248 bytes, leaving 1,044,480 bytes in the application slot.

The local package is `dist/Rotor-Knob-v0.1.19/`. Application SHA-256 is `707DD142FAB87D953633A2836B7C9B425CB6ED4682872F1C4F83BC50B255D569`. The manifest preserves the three approved writes at `0x0`, `0xf000` and `0x20000` and verifies the existing partition table at `0x8000`. The package reuses the accepted bootloader, partition table and initial OTA data byte for byte. Its manifest, checksums and instructions accompany the signed application. The companion package and the accepted primary recovery reference retain their recorded hashes.

Detailed logs and browser measurements are under `build_order032/`. The package is ready for operator installation and visual acceptance.
