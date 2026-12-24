# Rotor-Knob

Rotor-Knob is the independent ESP32-S3 control head for the Yaesu-G1000DXC-Remote rotor controller. The operator accepted **v0.1.17**, built with ESP-IDF 5.5.5, LVGL 9.3.0 and RSA-3072 application signing. See the [controller project](https://github.com/dk1aj/Yaesu-G1000DXC-Remote) and the [v0.1.17 acceptance record](docs/rotor/releases/v0.1.17/acceptance.md).

## Physical knob

| DK1AJ boot screen | Normal operating screen | CONFIG menu |
| --- | --- | --- |
| ![DK1AJ boot, native 360 × 360](docs/rotor/previews/v0.1.17/boot-normal.png) | ![Rotor-Knob operating screen, simulated feedback, native 360 × 360](docs/rotor/previews/v0.1.17/rotor-operating.png) | ![Rotor-Knob CONFIG menu, native 360 × 360](docs/rotor/previews/v0.1.17/rotor-config-home.png) |

The images were rendered by the native v0.1.17 LVGL harness at the round display's 360 × 360 resolution. The operating screen uses simulated ACTUAL 072° and TARGET 128°. The DK1AJ artwork fills the animated boot ring. See the [original artwork](components/ui/assets/dk1aj_2_inverted.png).

The hardware uses a 360 × 360 round touch display and a rotary encoder. The encoder selects the mechanical TARGET request from 0 to 450 degrees. White ACTUAL is validated geographic feedback from the controller. GO and PARK require explicit action, and STOP stays accessible. The needles are display-only. Wi-Fi setup, persistent CONFIG settings, haptics, favorites and the existing diagnostics are available.

The dual-core ESP32-S3 owns the display, inputs, configuration, Wi-Fi, webserver and rotor state. The board also has a secondary ESP32-U4WDH used by the original firmware for Classic Bluetooth over UART. Rotor-Knob v0.1.17 operates independently of that companion link. See the [dual-processor investigation](docs/rotor/order028-dual-processor.md).

## Web interface

The local web interface follows the approved RotorControl layout at its native 800 × 480 landscape resolution. v0.1.17 adds the operator-approved Liquid Glass styling in dark and light, including CONFIG. The compass, yellow control buttons and ten favorites fit without scrolling. Target selection alone never starts a movement.

| Liquid Glass dark | Liquid Glass light |
| --- | --- |
| ![Production dark dashboard, simulated feedback, 800 × 480](docs/rotor/previews/v0.1.17/web-800x480-en-dark.png) | ![Production light dashboard, simulated feedback, 800 × 480](docs/rotor/previews/v0.1.17/web-800x480-en-light.png) |

![Production CONFIG in the light theme, simulated network settings](docs/rotor/previews/v0.1.17/web-config-passwordless.png)

The browser captures use the production HTML with simulated telemetry and settings. The dashboard, CONFIG, TARGET, GO, STOP, PARK, favorites and ordinary settings work without a web login. Use **Configuration → Administration** for sensitive operations. Open the device by IP address or as `rotor-knob.local`. Web and diagnostic access are intended for a trusted LAN. Keep HTTP and the existing TCP diagnostic stream off the public Internet. Wi-Fi authentication and controller-side authorization remain in force.

The device queries the existing controller protocol over UDP (local port 12001, controller port 12000). Geographic ACTUAL does not establish a mechanical turn count. UDP command delivery remains unconfirmed. Startup, page loading and reconnect are query-only. Antenna Bearing and unsupported speed or multi-user locking features are excluded.

## Installation and recovery

The accepted signed package is stored locally in `dist/Rotor-Knob-v0.1.17/`. The existing partition table is verified before installation. The installation uses the non-erase plan and preserves NVS, storage and the alternate OTA slot. See the [manifest](docs/rotor/releases/v0.1.17/manifest.json), [SHA-256 checksums](docs/rotor/releases/v0.1.17/SHA256SUMS.txt) and [installation runbook](RUNBOOK.md).

The v0.1.15 baseline has a recorded operator installation. v0.1.16 is the signing reference and functional basis for v0.1.17. Keep signed images and device recovery backups in private storage. See the [baseline manifest](docs/rotor/releases/v0.1.15/manifest.json), [SHA-256 checksums](docs/rotor/releases/v0.1.15/SHA256SUMS.txt), [verification report](docs/rotor/order025-logo.md) and [operator acceptance record](docs/rotor/releases/v0.1.15/acceptance.md).

Use the [portable Windows Rotor-Knob-Flasher](tools/Rotor-Knob-Flasher/README.md) with the approved package. The Flasher verifies the live ESP32-S3 identity, MAC, flash capacity, manifest, selected image hashes and partition layout. It uses non-erase installation and offers 115200, 230400, 460800 (default) and 921600 baud. **Backup erstellen**, **Flash verifizieren**, **Backup wiederherstellen** and **Neu starten** are independent operator actions. Native esptool integrity checks remain active during firmware installation.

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

READ-ONLY LAN samples recorded heap, PSRAM and HTTP response times on the installed v0.1.17. Per-core CPU utilization, UDP round-trip latency and live UART throughput remain **NOT MEASURED**. See the [measurements and limitations](docs/rotor/order028-dual-processor.md#resource-measurements).

## Third-party credits

- [VFO-Knob by Joeri Van Dooren / Guru-RF](https://github.com/Guru-RF/VFO-Knob), Apache-2.0, is the firmware foundation. Original author and contributor notices are preserved. The historical RF.Guru boot branding is credited in [NOTICE](NOTICE) and [THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES). The DK1AJ mark is supplied by the operator.
- [RotorControl by stefan-wr and contributors](https://github.com/stefan-wr/esp-rotor-control), Apache-2.0. Rotor-Knob adapts compass coordinate/cardinal methods, palette, panel arrangement, compass scale, needles and favorite markers from [revision 5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44](https://github.com/stefan-wr/esp-rotor-control/tree/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44). The [original screenshot](docs/rotor/order019-phase-a/reference-controller.png), [prototype](docs/rotor/order019-phase-a/prototype.html), [upstream review and attribution](docs/rotor/web-upstream.md) and [Apache-2.0 license](docs/rotor/order019-phase-a/LICENSE) document its origin.
- Espressif ESP-IDF, LVGL, FreeRTOS, lwIP, Mbed TLS, TinyUSB, Waveshare's display initialization sequence, Hack and Noto Sans font sources, and the remaining firmware components are credited in the [third-party inventory](THIRD_PARTY_LICENSES).
- Python, Tcl/Tk, esptool, IntelHex, pyserial and PyInstaller provide the portable Windows Flasher runtime. Their versions and credits are in [THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES) and the [Flasher documentation](tools/Rotor-Knob-Flasher/README.md).

The project is licensed under [Apache-2.0](LICENSE). Retain the [NOTICE](NOTICE), applicable third-party license texts and modification notices with redistribution.
