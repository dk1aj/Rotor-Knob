# Rotor-Knob

Rotor-Knob is the independent ESP32-S3 control head for the [Yaesu-G1000DXC-Remote](https://github.com/dk1aj/Yaesu-G1000DXC-Remote) rotor controller. The accepted firmware baseline is **v0.1.12**, with ESP-IDF 5.5.5, LVGL 9.3.0 and RSA-3072 application signing. The controller remains authoritative.

## Physical knob and web interface

The hardware uses a 360 × 360 round touch display and a rotary encoder. The encoder selects the mechanical TARGET request from 0 to 450 degrees. White ACTUAL is validated geographic feedback from the controller. GO and PARK require explicit action, and STOP stays accessible. The needles are display-only. Wi-Fi setup, persistent CONFIG settings, haptics, favorites and the existing diagnostics are available.

![Native 360 × 360 Rotor-Knob v0.1.12 host preview](docs/rotor/previews/v0.1.12/rotor-needle-foreground.png)

The local web interface follows the approved RotorControl design at its native 800 × 480 landscape resolution. It uses lightweight HTML/CSS/SVG and the existing HTTP API. The compass, yellow control buttons and ten favorites fit without scrolling. Target selection alone never starts a movement.

![Rotor-Knob v0.1.12 dashboard at native 800 × 480 pixels](docs/rotor/previews/v0.1.12/web-800x480-de-dark.png)

| Light-theme favorite editor | Stale controller feedback |
| --- | --- |
| ![Favorite editor at 800 × 480](docs/rotor/previews/v0.1.12/web-800x480-de-light-editor.png) | ![Stale feedback at 800 × 480](docs/rotor/previews/v0.1.12/web-state-stale.png) |

These web screenshots use the integrated production HTML with simulated telemetry. Further previews show [azimuth change](docs/rotor/previews/v0.1.12/web-state-azimuth-change.png), [geographic target match](docs/rotor/previews/v0.1.12/web-state-geographic-target.png), [missing telemetry](docs/rotor/previews/v0.1.12/web-state-missing.png), [disconnection](docs/rotor/previews/v0.1.12/web-state-disconnected.png) and the [passwordless configuration page](docs/rotor/previews/v0.1.12/web-config-passwordless.png). Ordinary configuration opens without a web login. Network and controller settings, protected administration and rotor command requests require authorization.

The device queries the existing controller protocol over UDP (local port 12001, controller port 12000). Geographic ACTUAL does not establish a mechanical turn count. UDP command delivery remains unconfirmed. Startup, page loading and reconnect are query-only. Antenna Bearing and unsupported speed or multi-user locking features are excluded.

## Installation and recovery

The operator-accepted signed package is stored locally in `dist/Rotor-Knob-v0.1.12/`. The GitHub source distribution includes the [release manifest](docs/rotor/releases/v0.1.12/manifest.json) and [SHA-256 checksums](docs/rotor/releases/v0.1.12/SHA256SUMS.txt). Keep the original signed image and device recovery backups in private storage.

Use the [portable Windows Rotor-Knob-Flasher](tools/Rotor-Knob-Flasher/README.md) with the approved package. The Flasher verifies the live ESP32-S3 identity, MAC, flash capacity, manifest, selected image hashes and partition layout. It uses non-erase installation and offers 115200, 230400, 460800 (default) and 921600 baud. **Backup erstellen**, **Flash verifizieren**, **Backup wiederherstellen** and **Neu starten** are independent operator actions. Native esptool integrity checks remain active during firmware installation.

Follow the [runbook](RUNBOOK.md) for the installation and recovery procedure. Physical installation requires separate authorization.

## Build and regression tests

Use the existing ESP-IDF 5.5.5 environment with target `esp32s3`, variant `rotorknob`, `sdkconfig.rotorknob` and `dependencies.rotorknob.lock`. The external original RSA signing key and a verified signed reference app must be available locally. Neither belongs in Git.

From the project directory in PowerShell:

```powershell
.\tools\build-rotorknob.ps1
```

The script selects the pinned IDF, generates `build_rotorknob/sdkconfig`, builds the signed app, inspects the image and verifies the signature. See [RUNBOOK.md](RUNBOOK.md) for the full offline regression commands and build/verification requirements.

Relevant tests are in `tools/rotorhost` (UDP, NVS, HTTP, browser and embedded resources), `tools/lvhost` (native LVGL and clock screensaver), `test/host` (shared-component unit tests) and `tools/Rotor-Knob-Flasher` (offline Windows installation simulator).

## Documentation

- [Configuration guide](docs/rotor/configuration.md)
- [Web integration, visual approvals and hardware verification](docs/rotor/order019-integration.md)
- [Cleanup and dependency evidence](docs/rotor/order022-cleanup.md)
- [Specification](SPEC.md), [plan](PLAN.md), [status](STATUS.md) and [decisions](DECISIONS.md)
- [Change history](CHANGELOG.md) and [runbook](RUNBOOK.md)

CPU utilization is **NOT MEASURED**. The operator accepted this measurement limitation with the v0.1.12 hardware acceptance.

## Third-party credits

- [VFO-Knob by Joeri Van Dooren / Guru-RF](https://github.com/Guru-RF/VFO-Knob), Apache-2.0, is the firmware foundation. Original author and contributor notices are preserved. RF.Guru boot branding is credited in its generated source.
- [RotorControl by stefan-wr and contributors](https://github.com/stefan-wr/esp-rotor-control), Apache-2.0. Rotor-Knob adapts compass coordinate/cardinal methods, palette, panel arrangement, compass scale, needles and favorite markers from [revision 5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44](https://github.com/stefan-wr/esp-rotor-control/tree/5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44). The [original screenshot](docs/rotor/order019-phase-a/reference-controller.png), [prototype](docs/rotor/order019-phase-a/prototype.html), [upstream review and attribution](docs/rotor/web-upstream.md) and [Apache-2.0 license](docs/rotor/order019-phase-a/LICENSE) document its origin.
- Espressif ESP-IDF, LVGL, FreeRTOS, lwIP, Mbed TLS, TinyUSB, Waveshare's display initialization sequence, Hack and Noto Sans font sources, and the remaining firmware components are credited in the [third-party inventory](THIRD_PARTY_LICENSES).
- Python, Tcl/Tk, esptool, IntelHex, pyserial and PyInstaller provide the portable Windows Flasher runtime. Their versions and credits are in [THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES) and the [Flasher documentation](tools/Rotor-Knob-Flasher/README.md).

The project is licensed under [Apache-2.0](LICENSE). Retain the [NOTICE](NOTICE), applicable third-party license texts and modification notices with redistribution.
