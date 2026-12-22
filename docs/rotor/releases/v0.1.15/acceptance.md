# Rotor-Knob v0.1.15 operator acceptance

## Operator confirmation on 2026-12-22

In ORDER #025.1 the operator confirmed installation of Rotor-Knob v0.1.15 and authorized commit and push to GitHub plus annotated tag `v0.1.15`. This records the actual installation confirmation and acceptance for publication. The operator did not provide a separate detailed visual or hardware-functional test checklist beyond the installation confirmation. No additional live device tests or firmware upload were conducted in this order.

The verified signed application remains SHA-256 `1D8DC9C6278B4A0B55C399D13CA763BE7BEF942E7111DD839E8F580C0E1D3359`, 2,035,712 bytes. The original [manifest](manifest.json) and [checksums](SHA256SUMS.txt) preserve the release's offline build-time evidence. The manifest's build-time pending acceptance and hardware testing fields are historical. The subsequent installation confirmation is this separate record. Current device CPU utilization and actual heap usage are **NOT MEASURED**.

## Current README views

| View | Capture and evidence |
| --- | --- |
| DK1AJ boot | [Native 360 × 360 LVGL](../../previews/v0.1.15/boot-normal.png), ORDER #025 native splash regression 66/66 |
| Operating screen | [Native 360 × 360 LVGL](../../previews/v0.1.15/rotor-operating.png), current v0.1.15 rendering with simulated ACTUAL 072° and TARGET 128° |
| CONFIG menu | [Native 360 × 360 LVGL](../../previews/v0.1.15/rotor-config-home.png), actual CONFIG touch navigation in the same host run, 44/44 checks across operating and CONFIG |
| Web dashboard | [Native 800 × 480 browser](../../previews/v0.1.15/web-800x480-en-dark.png), production HTML with simulated telemetry from the verified ORDER #025 browser regression |
| Windows Flasher | [940 × 750 actual Windows GUI](../../previews/v0.1.15/flasher-windows.png), verified v0.1.15 package with offline simulated target and no hardware access |

The capture logs are `build_order0251/native-capture.log` and `flasher-capture.log`. The screenshot harness linked the current production UI and real splash using the existing LVGL 9.3 host build. The Windows capture used the actual Tkinter Flasher GUI and existing simulator. The portable EXE had already passed the v0.1.15 package simulator test. The captures are identified as native renders or simulation in README.

## Publication scope

Publish the verified source, documentation and curated previews on the existing `rotorknob` branch with annotated tag `v0.1.15`. Preserve the remote `main`, every prior tag, the current signed package, original source artwork, recovery files and private signing key. GitHub synchronization evidence follows the remote verification.
