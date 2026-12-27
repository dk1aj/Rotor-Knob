# ORDER #044 — Dynamic azimuth progress ring

This record covers v0.1.33. ORDER #044.1 raised the indicator contrast in v0.1.34. The operator visually approved v0.1.34 in ORDER #044.2 and confirmed successful hardware acceptance in ORDER #044.3, closing ORDER #044 and all supplements. [Final hardware acceptance](order0441-display-contrast.md#final-hardware-acceptance)

The operator confirmed the physical Liquid Glass display in v0.1.32. The accepted private package is preserved at `release-archive/order044-accepted-v0.1.32/Rotor-Knob-v0.1.32/`. All eleven retained files match the accepted package.

## Physical display

- The red arc updates with the selected TARGET and fresh ACTUAL. Two native LVGL arcs provide the solid line and soft edge. Their geometry and styles are reapplied only when changed. Ring visibility and opacity follow the existing Display settings.
- The route estimate follows the Yaesu controller's 0–450° bounds and documented overlap selection rule. GO retains an identifiable mechanical endpoint for the selected target. A subsequent STOP preserves the remaining difference. The display suppresses the estimated route arc within the controller's 2.5° GO tolerance.
- The controller's `AZ?` reply exposes a rounded geographic bearing. Bearings from 0° to 90° can represent two mechanical positions, and feedback around the 330° overlap-selection threshold can leave the destination ambiguous. `GEO` labels a compass difference when the mechanical route cannot be determined. The controller may choose a fresh WSJT-X request and does not report its resolved motor target or acknowledge movement.
- PARK uses the existing amber LED segments for the shared final counterclockwise leg. `PARK MIN` shows the lower bound on remaining travel from measured feedback. At geographic north the segments go dark and `PARK UNVERIFIED` stays visible because an `AZ:000.0` reply can represent mechanical 0° or 360°. STOP or a new selection returns the ring to its ordinary difference display.
- Stale and unavailable feedback hide both progress indicators and retain the existing status message. A stationary sample produces no simulated progress. The dial remains a passive display of the existing operator commands and feedback.

## Native previews

The local 360 × 360 PNGs are under `build_order044/previews/`. They show TARGET selection, measured motion, target reached, PARK, and PARK in the opposite rotation. They were rendered by the production dial code using simulated input samples in the LVGL host harness.

## Host resource comparison

| Same 360-position sweep | v0.1.32 | v0.1.33 |
|---|---:|---:|
| LVGL display flushes | 4,408 | 4,072 |
| Pixels flushed | 15,548,895 | 12,616,947 |
| LVGL free bytes after the sweep | 981,456 | 980,616 |
| LVGL peak used bytes | 62,480 | 64,496 |

These are native-host measurements. Hardware CPU load, render latency and live PSRAM were not measured.

The signed build adds 32 bytes of static internal RAM, 1,296 bytes of flash code and 48 bytes of flash constants relative to the accepted v0.1.32 ELF. The static PSRAM section and signed application size are unchanged.

## Signed package

ESP-IDF 5.5.5 built the ESP32-S3 Rotor-Knob variant with LVGL 9.3.0 and the private Natural Earth map profile. The 2,297,856-byte application passed RSA-3072 verification with the existing key. Its SHA-256 is `7CBC1EF1B5F2E751DAD2E764E0D7C80DD1F442E110C16EB3261E006940B920BF`.

The manifest, file hashes and non-erase plan passed validation. The plan targets offsets `0x0`, `0xF000` and `0x20000`. The partition table is retained for comparison. The signed dashboard, CONFIG page and private map match v0.1.32 byte for byte. The Yaesu and Companion images also match their retained digests.

Production HTTP and UDP, including 100 loss and recovery cycles, the signed browser matrix and Edge audit, the UART diagnostic fixture and the portable Flasher simulation passed. Native LVGL passed 8,720 dial checks, 107 startup checks and 11,665 clockface checks. The 200 measured CONFIG/editor cycles retained 980,544 free LVGL bytes and 951 allocations. These checks used host fixtures and loopback. Installation and physical acceptance remain pending.
