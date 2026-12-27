# Rotor-Knob

Rotor-Knob v0.1.34 is the accepted firmware baseline after the operator confirmed successful hardware acceptance in ORDER #044.3. The six-pixel red arc shows the difference between fresh ACTUAL feedback and the selected TARGET. Amber PARK segments show the lower bound of remaining PARK travel. The saturated controls, brighter text and opaque indicators sit above the Liquid Glass plate. [Progress ring](docs/rotor/order044-progress-ring.md) · [Final hardware acceptance](docs/rotor/order0441-display-contrast.md#final-hardware-acceptance)

Rotor-Knob is an independent control head for the Yaesu-G1000DXC-Remote rotor controller. The accepted primary and the **Rotor-Knob-Companion v0.1.0** were built with ESP-IDF 5.5.5 and signed with RSA-3072. The primary uses LVGL 9.3.0. [Controller project](https://github.com/dk1aj/Yaesu-G1000DXC-Remote) · [Independent startup verification](docs/rotor/order033-transceiver-independence.md#final-operator-acceptance)

The **v0.1.22 installation candidate** combines the SD-free primary with Premium Liquid Glass. It uses internal NVS. A unit with active settings on a legacy SD card must transfer them before upgrading. See the [installation candidate and SD-free upgrade procedure](RUNBOOK.md#order-037--premium-liquid-glass-primary-v0122).

**v0.1.23** introduced the north-up AFU Beam Map to the Premium Liquid Glass dashboard. Compass and Map share ACTUAL, TARGET and the existing controls. The map is courtesy of [Tom (NS6T)](https://ns6t.net/azimuth/azimuth.html). See the [ORDER #038 verification record](docs/rotor/order038-afu-beam-map.md).

**v0.1.24** uses the transparent Beam Map PNG in its original colors. Map opens on first visit. The browser remembers the selected view and explains when its firmware has no embedded map. See the [local map file instructions](assets/maps/README.md) and [v0.1.24 verification record](docs/rotor/beam-map-v024.md).

**v0.1.30** refreshes the white ACTUAL needle after the first valid measurement, including a stationary 0° at PARK. The Knob and dashboard distinguish unavailable and stale positions. The dial and the Compact (800 × 480) and Full HD (1920 × 1080) dashboard layouts share the selected target and green 1 Hz GO indication. The v0.1.30 private recovery copy embeds the DK1AJ Natural Earth Beam Map. Keep firmware, station coordinates, maps and station screenshots in their ignored local paths. Made with Natural Earth. [ORDER #040.3 investigation](docs/rotor/order0403-actual-at-startup.md) · [Map generator and local QTH instructions](assets/maps/README.md)

Full HD fits the available space in a desktop browser window and reaches 1920 × 1080 when the viewport provides that space. The setting is stored in the browser.

## Physical knob

| DK1AJ boot screen | Normal operating screen | CONFIG menu |
| --- | --- | --- |
| ![DK1AJ boot, native 360 × 360](docs/rotor/previews/v0.1.17/boot-normal.png) | ![Rotor-Knob operating screen, simulated feedback, native 360 × 360](docs/rotor/previews/v0.1.17/rotor-operating.png) | ![Rotor-Knob CONFIG menu, native 360 × 360](docs/rotor/previews/v0.1.17/rotor-config-home.png) |

The images were rendered by the native v0.1.17 LVGL harness at the round display's 360 × 360 resolution. The operating screen uses simulated ACTUAL 072° and TARGET 128°. The DK1AJ artwork fills the animated boot ring. See the [original artwork](components/ui/assets/dk1aj_2_inverted.png).

The hardware uses a 360 × 360 round touch display and a rotary encoder. The encoder selects the mechanical TARGET request from 0 to 450 degrees. White ACTUAL is validated geographic feedback from the controller. GO and PARK require explicit action, and STOP stays accessible. The needles are display-only. Wi-Fi setup, persistent CONFIG settings, haptics, favorites and the existing diagnostics are available.

## Dual-processor architecture

| Processor | Accepted firmware | Responsibility |
| --- | --- | --- |
| Primary ESP32-S3 | Rotor-Knob v0.1.20 | Owns the display, inputs, settings, Wi-Fi, webserver and UDP controller communication. Retains sole rotor authority and continues operating if the companion is absent. |
| Secondary ESP32-U4WDH | Rotor-Knob-Companion v0.1.0 | Responds to UART diagnostics and reports its firmware and protocol version. |

The crossed UART1 nets connect primary GPIO38 TX to companion GPIO18 RX and companion GPIO23 TX to primary GPIO48 RX. Protocol 6 uses 2,000,000 baud, 8N1, no hardware flow control and `A5 5A` frames with CRC-16/CCITT-FALSE. The primary initiates **HELLO**, and the companion replies with its identity. The primary sends a sequenced **PING** about every five seconds, and the companion echoes the sequence in **PONG**. The primary clears presence after the 15-second timeout and automatically retries HELLO. Rotor commands use the primary's existing UDP path.

Use the read-only `GET /api/companion` endpoint from the trusted LAN or `@companion` on the primary serial console to inspect presence, identity, counters and round-trip time. Hardware verification confirmed traffic in both directions, automatic recovery after a companion-only interruption and 361/361 valid LIVE samples during the accepted 30-minute test. See the [verification record](docs/rotor/order031-dual-processor.md).

## Web interface

The local web interface follows the approved RotorControl layout at its native 800 × 480 landscape resolution. v0.1.20 carries forward the refined Liquid Glass dashboard and CONFIG in dark and light. The compass, yellow control buttons and ten favorites fit without scrolling. Target selection alone never starts a movement.

The v0.1.22 candidate keeps the 800 × 480 dashboard at the top-left on wider viewports and adds directional glass highlights, amber controls and both Premium Liquid Glass themes. See the [production screenshots](docs/rotor/order037-premium-liquid-glass.md#screenshots-der-produktionsseiten).

| Liquid Glass dark | Liquid Glass light |
| --- | --- |
| ![Production dark dashboard, simulated feedback, 800 × 480](docs/rotor/previews/v0.1.19/dashboard-800x480-dark.png) | ![Production light dashboard, simulated feedback, 800 × 480](docs/rotor/previews/v0.1.19/dashboard-800x480-light.png) |

![Production CONFIG in the light theme, simulated network settings](docs/rotor/previews/v0.1.19/config-800px-light.png)

The browser captures use the production HTML with simulated telemetry and settings. The dashboard, CONFIG, TARGET, GO, STOP, PARK, favorites and ordinary settings work without a web login. Use **Configuration → Administration** for sensitive operations. Open the device by IP address or as `rotor-knob.local`. Web and diagnostic access are intended for a trusted LAN. Keep HTTP and the existing TCP diagnostic stream off the public Internet. Wi-Fi authentication and controller-side authorization remain in force.

The device queries the existing controller protocol over UDP (local port 12001, controller port 12000). Geographic ACTUAL does not establish a mechanical turn count. UDP command delivery remains unconfirmed. Startup, page loading and reconnect are query-only. Antenna Bearing and unsupported speed or multi-user locking features are excluded.

## Installation and recovery

The signed packages are stored locally in `dist/Rotor-Knob-v0.1.20/` and `dist/Rotor-Knob-Companion-v0.1.0/`. The primary uses the verified non-erase installation plan. For primary recovery, identify the native ESP32-S3 USB Serial/JTAG interface, verify the live chip, MAC, flash capacity, security state and layout, then follow the approved package or same-device restore procedure in the [runbook](RUNBOOK.md#windows-installation-and-recovery).

Companion recovery uses the separate CH340 USB route. Identify the companion by USB topology and ROM chip and MAC, verify the 4 MiB flash and factory layout, and compare the bootloader and table against the two verified same-device backups. The accepted companion installation writes only the signed factory application starting at `0x10000`. Its rollback uses the original bytes for those same application sectors, followed by independent readback and normal boot verification. Full-device restoration requires its own authorization. See the [recovery qualification](docs/rotor/order029-companion-recovery.md) and [application recovery procedure](RUNBOOK.md#companion-recovery-qualification).

The v0.1.15 baseline has a recorded operator installation. v0.1.16 is the signing reference and functional basis for v0.1.17. Keep signed images and device recovery backups in private storage. See the [baseline manifest](docs/rotor/releases/v0.1.15/manifest.json), [SHA-256 checksums](docs/rotor/releases/v0.1.15/SHA256SUMS.txt), [verification report](docs/rotor/order025-logo.md) and [operator acceptance record](docs/rotor/releases/v0.1.15/acceptance.md).

Use the [portable Windows Rotor-Knob-Flasher](tools/Rotor-Knob-Flasher/README.md) with the approved package. Select the primary or companion before choosing its COM port and package. The Flasher verifies the selected processor, MAC, flash capacity, image hashes and layout. The primary retains its non-erase plan. The companion writes only its factory application and verifies the readback and preserved flash ranges. **Backup erstellen**, **Flash verifizieren**, **Backup wiederherstellen** and **Neu starten** are independent operator actions.

![Windows Rotor-Knob-Flasher with verified v0.1.17 package and simulated device](docs/rotor/previews/v0.1.17/flasher-windows.png)

The screenshot shows the Windows Flasher GUI with the verified v0.1.17 package and a simulated device. The existing portable EXE passed the offline package simulation.

Follow the [runbook](RUNBOOK.md) for the installation and recovery procedure. Physical installation requires separate authorization.

## Build and regression tests

Use the existing ESP-IDF 5.5.5 environment with target `esp32s3`, variant `rotorknob`, `sdkconfig.rotorknob` and `dependencies.rotorknob.lock`. The external original RSA signing key and a verified signed reference app must be available locally. Neither belongs in Git.

From the project directory in PowerShell:

```powershell
.\tools\build-rotorknob.ps1 -ReferenceImage 'dist/Rotor-Knob-v0.1.16/rotorknob.bin'
```

The script selects the pinned IDF, generates `build_rotorknob/sdkconfig`, builds the signed app, inspects the image and verifies the signature. See [RUNBOOK.md](RUNBOOK.md) for the full offline regression commands and build/verification requirements.

Relevant tests are in `tools/rotorhost` (UDP, NVS, HTTP, browser and embedded resources), `tools/lvhost` (native LVGL and clock screensaver), `test/host` (shared-component unit tests) and `tools/Rotor-Knob-Flasher` (offline Windows installation simulator).

## Documentation

- [Configuration guide](docs/rotor/configuration.md)
- [Web integration, visual approvals and hardware verification](docs/rotor/order019-integration.md)
- [Cleanup and dependency evidence](docs/rotor/order022-cleanup.md)
- [Specification](SPEC.md), [plan](PLAN.md), [status](STATUS.md) and [decisions](DECISIONS.md)
- [Change history](CHANGELOG.md) and [runbook](RUNBOOK.md)

Read-only LAN samples recorded heap, PSRAM and HTTP response times on v0.1.17. The v0.1.18 primary and v0.1.0 companion recorded UART heartbeat round-trip times from 454 to 2,170 µs with a median of 1,016 µs. Per-core CPU utilization, UDP round-trip latency and UART throughput remain **NOT MEASURED**. See the [earlier measurements](docs/rotor/order028-dual-processor.md#resource-measurements) and the [v0.1.18 stability results](docs/rotor/order031-dual-processor.md#30-minute-stability-verification).

## Third-party credits

- [VFO-Knob by Joeri Van Dooren / Guru-RF](https://github.com/Guru-RF/VFO-Knob), Apache-2.0, is the firmware foundation. Original author and contributor notices are preserved. The historical RF.Guru boot branding is credited in [NOTICE](NOTICE) and [THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES). The DK1AJ mark is supplied by the operator.
- [RotorControl by stefan-wr and contributors](https://github.com/stefan-wr/esp-rotor-control), Apache-2.0. Rotor-Knob adapts compass coordinate/cardinal methods, palette, panel arrangement, compass scale, needles and favorite markers from [revision 5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44](https://github.com/stefan-wr/esp-rotor-control/tree/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44). The [original screenshot](docs/rotor/order019-phase-a/reference-controller.png), [prototype](docs/rotor/order019-phase-a/prototype.html), [upstream review and attribution](docs/rotor/web-upstream.md) and [Apache-2.0 license](docs/rotor/order019-phase-a/LICENSE) document its origin.
- Espressif ESP-IDF, LVGL, FreeRTOS, lwIP, Mbed TLS, TinyUSB, Waveshare's display initialization sequence, Hack and Noto Sans font sources, and the remaining firmware components are credited in the [third-party inventory](THIRD_PARTY_LICENSES).
- Python, Tcl/Tk, esptool, IntelHex, pyserial and PyInstaller provide the portable Windows Flasher runtime. Their versions and credits are in [THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES) and the [Flasher documentation](tools/Rotor-Knob-Flasher/README.md).

The project is licensed under [Apache-2.0](LICENSE). Retain the [NOTICE](NOTICE), applicable third-party license texts and modification notices with redistribution.

## Project Origin

Rotor-Knob is an independent amateur radio project developed by DK1AJ from the original VFO-Knob firmware by Joeri Van Dooren / Guru-RF. It uses the Waveshare ESP32-S3-Knob-Touch-LCD-1.8. [VFO-Knob](https://github.com/Guru-RF/VFO-Knob) · [Waveshare board and demos](https://www.waveshare.com/wiki/ESP32-S3-Knob-Touch-LCD-1.8)

## Development by DK1AJ

DK1AJ developed the rotor dial, Yaesu client, independent ACTUAL and TARGET state, external azimuth handling and GO notification. The separate Yaesu controller reads WSJT-X Status. DK1AJ also developed the dedicated Companion and UART diagnostics, Premium Liquid Glass, resolution presets, Natural Earth SVG generator, Short Path/Long Path display, Windows Flasher integration, recovery workflow and automated rotor tests. [Yaesu controller](https://github.com/dk1aj/Yaesu-G1000DXC-Remote) · [WSJT-X](https://wsjtx.github.io/wsjtx/) · [Development and provenance](docs/rotor/order041-license-audit.md)

## Third-Party Components

The firmware uses ESP-IDF and LVGL. Its web dashboard adapts algorithms and design elements from RotorControl. The Windows Flasher uses esptool and pyserial. The inventory includes exact pins, fonts and other assets. [ESP-IDF](https://github.com/espressif/esp-idf) · [LVGL](https://github.com/lvgl/lvgl) · [RotorControl](https://github.com/stefan-wr/esp-rotor-control) · [esptool](https://github.com/espressif/esptool) · [Inventory](THIRD_PARTY_LICENSES)

## Credits and Acknowledgements

Thanks to Guru-RF for VFO-Knob, Waveshare for the board demo, stefan-wr and contributors for RotorControl, and Tom (NS6T) for the historical map. Made with Natural Earth. The operator supplied the DK1AJ artwork. [NS6T](https://ns6t.net/azimuth/azimuth.html) · [Natural Earth](https://www.naturalearthdata.com/) · [NOTICE](NOTICE)

## Licensing

The project software uses Apache License 2.0. Preserve original notices and the licenses for incorporated software, fonts and other assets. Keep private maps, coordinates, firmware, credentials, signing keys, backups and station screenshots local. [LICENSE](LICENSE) · [License audit](docs/rotor/order041-license-audit.md)
