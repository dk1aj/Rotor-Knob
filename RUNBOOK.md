# Rotor-Knob Runbook

## License notices and distribution

Use the [license inventory](THIRD_PARTY_LICENSES) and [audit](docs/rotor/order041-license-audit.md) when preparing a distribution. Include applicable original license texts and notices. Check the contents of the frozen Flasher and its GPL-covered dependencies before distributing it. Inspect the candidate Git diff and tree for private station data, firmware packages, backups, credentials, signing keys and location-specific captures.

## ORDER #046.1 — Accepted v0.1.36 baseline and recovery

The operator confirmed the successful installation and hardware acceptance of Rotor-Knob v0.1.36. The private primary installation package is `dist/Rotor-Knob-v0.1.36/`. Its eleven files match the private recovery copy at `release-archive/order0461-accepted-v0.1.36/Rotor-Knob-v0.1.36/`. The adjacent `SHA256-ALL-FILES.txt` records the copy's checksums. The signed application SHA-256 is `229DD2B41B68106227CDF34D13BAF08C17675FA33951178A7D02F7155ECD2887`. [Acceptance](STATUS.md#order-046--park-target-reset-and-hardware-acceptance)

The recovery copy retains the original package manifest and offline verification record. Use the accepted archive if the installation copy is missing or damaged. For an authorized installation or recovery, use the primary non-erase procedure below. [Windows installation and recovery](#windows-installation-and-recovery) · [Previous v0.1.35 recovery](#order-0451--accepted-v0135-baseline-and-recovery)

## Historical installation and recovery records

These records refer to their named firmware versions. Use the current primary and companion packages in the Windows installation procedure for separately authorized work on the accepted baseline.

## Accepted v0.1.30 recovery reference

The operator accepted v0.1.30 in ORDER #042. The byte-verified private recovery copy is in `release-archive/order042-accepted-v0.1.30/Rotor-Knob-v0.1.30/`. Use the same non-erase preflight, application signature and manifest comparisons before any separately authorized recovery.

## ORDER #042 — Accepted v0.1.31 recovery reference

The accepted Favorites firmware is available at `release-archive/order043-accepted-v0.1.31/Rotor-Knob-v0.1.31/`. Verify the original non-erase plan, RSA-3072 signature and manifest before any authorized recovery. [Acceptance](docs/rotor/order042-favorites.md#final-operator-acceptance)

## ORDER #043 — Accepted v0.1.32 recovery reference

The verified private recovery copy is at `release-archive/order044-accepted-v0.1.32/Rotor-Knob-v0.1.32/`. [Release verification](docs/rotor/order043-knob-glass.md#v0132-signed-build)

## ORDER #044 — Installed v0.1.33 recovery reference

The operator confirmed the installed version and reported insufficient ring visibility. The preserved private image is at `release-archive/order0441-installed-v0.1.33/Rotor-Knob-v0.1.33/`. [Progress ring and verification](docs/rotor/order044-progress-ring.md)

## ORDER #044.3 — Accepted v0.1.34 baseline and recovery

The operator confirmed successful hardware acceptance of v0.1.34. The recovery copy retains its original ORDER #044.2 path, `release-archive/order0442-visually-approved-v0.1.34/Rotor-Knob-v0.1.34/`. The adjacent `SHA256-ALL-FILES.txt` records all eleven hashes. The archive passed RSA-3072 validation, image validation and the Flasher's offline non-erase package check. [Final hardware acceptance](docs/rotor/order0441-display-contrast.md#final-hardware-acceptance)

- For an authorized v0.1.34 recovery, use the archived package if the active copy is missing or damaged. Compare the package manifest and `SHA256SUMS.txt`, then verify the signed application with the existing RSA-3072 verification key. The expected application SHA-256 is `CF249C4EF07B9201A7DD10607D1F5C4E65F1C981EC78DF67CDC7AAAFFB2A7587`.
- For an authorized rollback, select the intact signed archive for the intended version. The v0.1.33 installed baseline and the v0.1.32 accepted display baseline are listed above. Use the chosen package’s own manifest and hashes.
- Before a write, confirm the primary ESP32-S3 identity, flash parameters, security state, live partition table at `0x8000` and the selected app slot. The verified v0.1.34 plan writes at `0x0`, `0xF000` and `0x20000`. The table is a comparison reference. Keep full-backup restoration as a separately authorized procedure. [Windows installation and recovery](#windows-installation-and-recovery)

## ORDER #045.1 — Accepted v0.1.35 baseline and recovery

The operator confirmed installation, verification and hardware acceptance of v0.1.35. The previous installation copy at `dist/Rotor-Knob-v0.1.35/` matches all eleven files of the recovery package at `release-archive/order0451-accepted-v0.1.35/Rotor-Knob-v0.1.35/`. The adjacent `SHA256-ALL-FILES.txt` records the archive hashes. [Hardware acceptance](docs/rotor/order045-clockwise-arc.md#hardware-acceptance)

For an authorized recovery, use the accepted archive and verify the manifest, RSA-3072 signature and checksums. The expected application SHA-256 is `83A9078035E7AA6A5ECFEAA472EB680B61AE0F2972416C440F12DDB943758AD2`. Follow the existing primary [non-erase installation procedure](#windows-installation-and-recovery).

## ORDER #040.3 — v0.1.30 installation record

v0.1.30 contains the RSA-3072-signed ESP32-S3 application with the verified DK1AJ station map. Before an authorized recovery, confirm the signature, compare all four files with the manifest and `SHA256SUMS.txt`, and use the [non-erase installation procedure](#windows-installation-and-recovery). The installed Yaesu ORDER #040.2 supplies measured positions and explicit unavailable-position status. The [ORDER #040.3 record](docs/rotor/order0403-actual-at-startup.md) describes the startup readings and display behavior.

For future package builds, generate the station SVG from the confirmed coordinates in the ignored `assets/maps/private/qth.json` file. The signed build requires the exact generated private SVG. Verify that the signed application embeds that SVG before assembly. Keep the public example as SVG data for source and previews. A compass-only diagnostics build may use `-DROTOR_BEAM_MAP=OFF` and is ineligible for packaging. Archive any superseded example packages in the ignored `release-archive/` directory, outside the active installation directory. Keep firmware, private SVGs, coordinates and station screenshots local. [Map source and generator](assets/maps/README.md) · [v0.1.25 verification](docs/rotor/beam-map-v025.md)

Set `ROTOR_TEST_DASHBOARD` and `ROTOR_TEST_BEAM_MAP` to the verified resources extracted from the signed app. Set `ROTOR_EXPECT_MAP_PROFILE=local` and point `ROTOR_WEB_PREVIEWS` to an ignored `build_*/` directory. Run `node tools/rotorhost/browser-tools/beam-map-layout.cjs` for the eight desktop combinations, mobile fallback and controls against the loopback fixture. The browser exchanges simulated rotor data with the loopback fixture.

The Full HD preset uses the available width starting at 720 CSS pixels and is capped at 1920 × 1080. Desktop heights of 440 CSS pixels or more use a 480-to-1080-pixel frame fitted to the viewport. Browser chrome, zoom and display scaling affect these dimensions. Verify switching in a browser window and at the exact 1920 × 1080 viewport. Compact retains its 800 × 480 desktop frame.

## AFU Beam Map primary v0.1.24

For a local map build, use `assets/maps/DK1AJ-NS6T-Beam-Map-transparent.png` and reconfigure ESP-IDF after adding or removing it. Builds without the file retain Compass and explain the missing map in the dashboard. Use `-DROTOR_BEAM_MAP=OFF` to obtain the same build configuration with the file present. See the [asset README](assets/maps/README.md).

The historical `dist/Rotor-Knob-v0.1.24/` package embedded the PNG and used the existing non-erase plan. The companion used v0.1.0. [v0.1.24 verification record](docs/rotor/beam-map-v024.md)

## ORDER #038 — AFU Beam Map primary v0.1.23

The historical `dist/Rotor-Knob-v0.1.23/` package used the established ESP32-S3 non-erase plan and companion v0.1.0. Its manifest and hashes document that release.

For a local build with the operator map, place the original `DK1AJ-NS6T-Beam-Map.png` in `assets/maps/` before configuring ESP-IDF 5.5.5. Reconfigure after adding the file to an existing build. Compass is the default view. Map loads the asset from the primary over the same connection. See the [map credit, redistribution record and offline checks](docs/rotor/order038-afu-beam-map.md).

## ORDER #037 — Premium Liquid Glass primary v0.1.22

For an authorized upgrade to v0.1.22, select the primary package in `dist/Rotor-Knob-v0.1.22/`. Follow the SD-free settings check below and the existing [Windows installation procedure](#windows-installation-and-recovery). Confirm the primary device identity and compare the existing partition table at `0x8000` with the package reference. The manifest writes the retained bootloader at `0x0`, initial OTA data at `0xF000` and signed primary app at `0x20000`. The operation preserves NVS, the partition table, LittleFS storage, the coredump partition and OTA1.

The companion remains on v0.1.0. The Yaesu-G1000DXC-Remote controller keeps its own firmware and the ORDER #036 endpoint and PARK corrections. See the [build and package verification](docs/rotor/order037-firmware-build.md) and the [production screenshots](docs/rotor/order037-premium-liquid-glass.md).

## ORDER #035 extension — SD-free upgrade

Check `/api/status` on the installed v0.1.20 before an authorized upgrade. On the observed unit the legacy status `card fault` with reason `the settings have gone from this card` runs on internal NVS. Verify the current administrator login, WLAN profiles, active CONFIG, favorites and the internal backup before upgrading. The new firmware keeps the existing NVS partition.

If a previous firmware uses a healthy card as the settings authority, transfer the current values to internal NVS before upgrading. Retain a private recovery backup. Use the existing protected v0.1.20 `POST /api/card` action `do=forget` with the existing administrator and request protections. This action detaches the card and queues the active settings for internal NVS. A successful response only confirms the action was accepted. Wait for `settings_pending=0`, confirm `nvs_full=false` and verify the saved credentials and settings survive an authorized restart before flashing the SD-free candidate. Stop on any mismatch or write failure and retain the original card. Avoid the legacy card preparation, reinitialization and adoption actions during conversion.

If authoritative data is only on a disconnected card or in a recovery copy, stop the upgrade until that data is recovered and verified through an approved read-only workflow. Reconnecting such a card to the old firmware can activate its background card writer.

The SD-free extension preserved the internal settings format. Its historical v0.1.21 acceptance record leaves comparable post-installation heap, PSRAM and cold-start timing **NOT MEASURED**. [SD-free evidence](STATUS.md#order-035-extension--sd-free-operation)

## Stable baseline v0.1.20

The operator accepted v0.1.20 installation, startup without a transceiver, WLAN, controller connectivity, dashboard and rotor operation. The historical signed primary package was `dist/Rotor-Knob-v0.1.20/`. [ORDER #033 acceptance](docs/rotor/order033-transceiver-independence.md#final-operator-acceptance)

For offline verification, run `python tools/rotorhost/startup_offline.py` from the repository root with the approved host GCC on `PATH`. Set `ROTOR_BUILD_DIR` to the isolated firmware build before running `python tools/rotorhost/web_api_check.py` against its linked web resources. Both fixtures are local simulations.

## Historical Liquid Glass v0.1.19 reference

ORDER #032 uses `dist/Rotor-Knob-v0.1.19/` for the signed primary package. Use the existing [Windows installation procedure](#windows-installation-and-recovery) with the verified primary identity, live partition table, hashes and non-erase plan. Keep v0.1.18 as the primary recovery reference and v0.1.0 on the companion. The [verification record](docs/rotor/order032-liquid-glass-v2.md) describes the production screenshots, browser measurements and limits. Installation and operator visual acceptance are separate from local package verification.

## Historical v0.1.18 and companion v0.1.0 acceptance

ORDER #031 closed the hardware acceptance of this pair. The ESP32-S3 remains the rotor control head. The ESP32-U4WDH companion responds to UART1 HELLO and sequenced PING requests on diagnostic protocol 6. The operator accepted automatic reconnection and the 30-minute test with 361/361 valid LIVE samples. See the [acceptance record](docs/rotor/order031-dual-processor.md#final-operator-acceptance).

## Historical primary baselines

The operator accepted Rotor-Knob v0.1.12 in hardware on 2026-12-22. Build environment: ESP-IDF 5.5.5, ESP32-S3, `VFO_RADIO=rotorknob`, LVGL 9.3.0 and the original RSA-3072 key. The verified installation package in `dist/Rotor-Knob-v0.1.12/` is the accepted reference. Its application SHA-256 is `5693D8D74E3E36FEE6F4A35301A4686C63F8362D6EC96C172EBB3A78B74B7B68`. Preserve all previous packages and device backups.

ORDER #022 retains the earlier visual, firmware and hardware acceptance. CPU utilization remains **NOT MEASURED**. No real movement or installation is included in cleanup.

The operator accepted v0.1.13 in ORDER #024. Its prior signed reference in `dist/Rotor-Knob-v0.1.13/` has SHA-256 `10A1A67E1B2E15B7F1A22B0F54213C593DE75C2C0F403210E97583462363FB19`. The source and build snapshot is preserved in `build_order024_v013_accepted`.

The operator confirmed installation and authorized publication of v0.1.15 in ORDER #025.1. The historical signed application had SHA-256 `1D8DC9C6278B4A0B55C399D13CA763BE7BEF942E7111DD839E8F580C0E1D3359`. Its original offline manifest and subsequent [acceptance record](docs/rotor/releases/v0.1.15/acceptance.md) are preserved separately.

## Accepted v0.1.17

The operator accepted v0.1.17 in ORDER #028. The historical package used the non-erase plan, and CONFIG followed the dashboard theme. [Acceptance](docs/rotor/releases/v0.1.17/acceptance.md)

## Companion recovery qualification

The control head has one USB-C socket. The archived upstream guide describes native ESP32-S3 USB in one orientation and the companion's CH340 in the other. ORDER #029 requires a confirmed device-side orientation change, matching Windows USB topology and the expected ROM chip and MAC before a companion flash read. Keep full device backups outside Git. Follow the [qualification record and recovery procedure](docs/rotor/order029-companion-recovery.md). Restoration requires a separate order.

ORDER #031 used primary v0.1.18 for companion qualification. For separately authorized diagnostics on the current primary, use `GET /api/companion` on the trusted LAN or `@companion` on the primary console to inspect `uart_running`, presence, version, protocol, round-trip latency and communication counters. [Current primary recovery](#order-0461--accepted-v0136-baseline-and-recovery)

The accepted signed companion package is in `dist/Rotor-Knob-Companion-v0.1.0/`. For a separately authorized companion recovery, select the CH340 route by its USB topology and independently verify the ESP32-U4WDH ROM MAC, 4 MiB flash, protection state, bootloader and factory partition table against the same-device backups. Verify the signed package and its SHA-256 before using the factory application range `0x10000`–`0x38fff`. Preserve all regions outside that range. For an application rollback, use the original bytes from the verified same-device backup within the same range. Verify the independent readback and normal SPI flash boot before checking HELLO and the PING/PONG counters again. Use the private device recovery record for a separately authorized full restoration.

## ORDER #026 historical build

The v0.1.16 package is local in `dist/Rotor-Knob-v0.1.16/`. Use the device IP or `rotor-knob.local`. Dashboard, CONFIG, normal rotor actions and ordinary settings open without a web login. Use **Configuration → Administration** for protected settings, diagnostic logs, credentials and recovery. If the device still uses the shipped login, choose a custom administrator password there before using protected operations. Keep HTTP on the trusted LAN. Block Internet exposure, including port forwarding and public proxies. Actual WLAN recovery, device heap and resets are hardware acceptance checks.

## Local build

Use the existing pinned IDF environment. The workspace settings keep `build_rotorknob`, `sdkconfig.rotorknob`, the locked managed components and the ESP32-S3 variant. The original external RSA signing key must be available at `C:\Users\dl9oc\AppData\Local\Rotor-Knob\keys\ota_signing_key.pem`. Keep that key private and independently backed up.

From the project directory:

```powershell
.\tools\build-rotorknob.ps1 -ReferenceImage 'release-archive/order0461-accepted-v0.1.36/Rotor-Knob-v0.1.36/rotorknob.bin'
```

The script activates ESP-IDF 5.5.5, verifies the reference signature and generates the SDK configuration with the verified station map. It builds the signed image, inspects it with esptool and verifies its RSA signature. Build outputs are `build_rotorknob/vfo-knob-rotorknob.bin`, its ELF/map, bootloader, partition table, initial OTA data and `flasher_args.json`. Use the private package as a read-only reference for a separately authorized build.

For a clean build preserve the prior build outputs in a verified backup, then start with an empty build directory. Never erase device flash as a build-cleaning step. The root CMake configuration rejects other firmware variants.

## Regression procedure

Use the existing MSYS2 UCRT64 tools and pinned IDF environment. The commands below run offline; the browser fixture binds only loopback.

```powershell
$env:PATH = 'C:\msys64\ucrt64\bin;C:\msys64\usr\bin;' + $env:PATH
python -m unittest discover -s tools/rotorhost -v
python tools/rotorhost/web_api_check.py
node tools/rotorhost/test_web_config.js
python tools/rotorhost/web_dashboard_browser.py
Push-Location tools/lvhost
make -j4 rotorknob-check OUT=../../build_rotorknob/host-previews
make clockfaces-check OUT=../../build_rotorknob/clockface-previews
make splash-check OUT=../../build_rotorknob/splash-previews
Pop-Location
```

The DK1AJ source image is `components/ui/assets/dk1aj_2_inverted.png`. Use `python tools/mklogo.py` with Pillow to regenerate the 322 × 322 RGB565A8 image, scaled according to the visible alpha boundary and trimmed of transparent padding. The splash check links the production startup and update screens and exercises both rotations, the normal transition, screen replacement during boot and repeat cleanup. It also captures the backdrop and the ring at maximum zoom. Host allocator measurements are PC results.

Run the production companion protocol against the host UART fixture:

```powershell
gcc -std=c11 -O1 -Wall -Wextra -Werror -Icomponents/bt_link -Icomponents/bt_link/include tools/rotorhost/companion_diag_offline.c components/bt_link/bt_diag_protocol.c -o build_rotorknob/companion-diag-offline.exe
.\build_rotorknob\companion-diag-offline.exe
```

Run the linked production NVS and UDP host fixture:

```powershell
gcc -std=c11 -O1 -DVFO_RADIO_ROTORKNOB=1 -Itools/rotorhost/stub -Icomponents/net_prov/include -Icomponents/vfo_core/include -Icomponents/rotor_client/include tools/rotorhost/firmware_offline.c components/net_prov/rotor_settings.c components/vfo_core/src/rotor_config.c components/vfo_core/src/rotor.c components/rotor_client/rotor_client.c -o build_rotorknob/rotor-firmware-offline.exe
.\build_rotorknob\rotor-firmware-offline.exe
```

Run the shared-component host suite with the existing Windows toolchain:

```powershell
& 'C:\Espressif\tools\cmake\3.30.2\bin\cmake.exe' -S test/host -B build_host -G Ninja '-DCMAKE_MAKE_PROGRAM=C:/Espressif/tools/ninja/1.12.1/ninja.exe' '-DCMAKE_C_COMPILER=C:/msys64/ucrt64/bin/gcc.exe' -DVFO_SANITIZE=OFF
& 'C:\Espressif\tools\cmake\3.30.2\bin\cmake.exe' --build build_host
& 'C:\Espressif\tools\cmake\3.30.2\bin\ctest.exe' --test-dir build_host --output-on-failure
```

After the signed build, activate the pinned IDF environment and verify the actual linked web resources with its Python dependencies:

```powershell
. .\tools\activate-idf-5.5.5.ps1
& (Join-Path $env:IDF_PYTHON_ENV_PATH 'Scripts/python.exe') tools/rotorhost/web_image_check.py
```

For ORDER #022 the direct payload comparison of the ordinary build reports an expected layout difference from removing unused archives. Compare retained object files and allocated symbols with the accepted build first. Reproduce the original linker archive order using the verified backup's Ninja link data, omitting only the six proven unlinked archives. The audit response file and procedure are recorded in [the cleanup report](docs/rotor/order022-cleanup.md). Convert the audit ELF using the accepted image settings, and compare its payload:

```powershell
python tools/rotorhost/compare_release.py dist/Rotor-Knob-v0.1.12/rotorknob.bin build_order022/reference-order-relink-unsigned.bin
```

This strict comparison permits only the known app descriptor build date/time and ELF hash differences. The ordinary signed candidate must also independently pass the native image checksum, validation hash and RSA checks. Keep the original signed installation package.

The [Flasher README](tools/Rotor-Knob-Flasher/README.md) contains the 36 unit tests, source GUI and portable EXE simulator tests. Use the existing verified v0.1.12 package as fixture. All device operations in these tests are simulated.

## Windows installation and recovery

Physical device access and installation need separate operator authorization. Use [Rotor-Knob-Flasher](tools/Rotor-Knob-Flasher/README.md) with the approved package. Select the processor, then the correct COM port. COM assignments are dynamic. Identify the selected chip, MAC, flash capacity, security state and layout before writing.

### Primary MCU

Select **Primary MCU — ESP32-S3** and its native USB Serial/JTAG interface (VID/PID `303A:1001`, MAC `44:BD:8D:6E:43:E0`, 16 MiB). For an authorized installation of the accepted release, use `dist/Rotor-Knob-v0.1.36/` or its verified recovery copy.

1. Choose the verified package folder or ZIP. The manifest, file sizes, SHA-256 hashes and expected partition layout must validate.
2. Select 115200, 230400, 460800 (default), or 921600 baud. Identification begins at 115200.
3. **Backup erstellen** is an independent optional action for firmware installation. Save the verified 16 MiB BIN and JSON pair together.
4. Confirm **Firmware flashen**. The Flasher verifies the live target and compares the existing partition table at `0x8000`. Use the non-erase manifest writes at `0x0`, `0xf000` and `0x20000`. Native esptool integrity checks are active. A layout mismatch or transfer error blocks success. There is no automatic new full backup or independent post-flash readback.
5. **Flash verifizieren** is an independent readback of the manifest segments. **Neu starten** is the explicit restart.
6. **Backup wiederherstellen** retains its verified safety backup before full restore and its full post-restore readback.

### Secondary MCU

Select **Secondary MCU — ESP32-U4WDH** and the qualified CH340 interface (VID/PID `1A86:7523`, ESP32-U4WDH v3.1, MAC `48:3F:DA:D2:AA:30`, 4 MiB). Follow the physical orientation and isolation steps in [companion recovery qualification](#companion-recovery-qualification) before connecting. Use `dist/Rotor-Knob-Companion-v0.1.0/`.

1. **Gerät lesen** identifies the selected device. The adapter verifies its recorded ROM security state and attaches flash using the qualified eFuse-defined SPI pads. The Flasher retains the original security settings.
2. Select the signed companion package. The SHA-256 must match the exact image independently signature-verified in ORDER #031. Confirm **Firmware flashen** to use the factory slot starting at `0x10000`. The Flasher checks the qualified bootloader and partition sector and accepts the original or already-installed application bytes.
3. The Flasher independently reads back the companion application and checks the flash ranges outside its write. A mismatch stops the operation. **Flash verifizieren** and **Neu starten** remain independent actions.
4. **Backup erstellen** produces a verified 4 MiB BIN and matching JSON. **Backup wiederherstellen** requires a verified same-device backup with the qualified layout and the operator's confirmation. A new verified full backup precedes the full restore, followed by full readback. Keep both backups private.

Firmware installation uses sector writes under the selected manifest. Keep the original recovery images and external signing key private. The unchanged previous EXE is in `dist/Rotor-Knob-Flasher-Recovery/Rotor-Knob-Flasher-ORDER020.exe`.

## Repository recovery and diagnostics

The verified full ORDER #022 project backup is stored outside the active repository at `D:\DOKU\GURU\Rotor-Knob-Backup-ORDER022-20261222-145017\`. The copy includes complete Git data, all local modifications, original project history, firmware and device backup files, previous build evidence and a verified all-refs Git bundle. Restore into an empty directory and follow its `RESTORE.txt` and `verification.json`. The supplementary `github-mirror.git` and verified `Rotor-Knob-GitHub-all.bundle` preserve the complete original remote branches and tags. Historic build logs named by earlier plans and decisions are available in the backup's `project/build_rotorknob` directory.

Use `tools/RF-Guru-Serial-Monitor`, `tools/snap.py` or the retained SD repair utility only for specifically authorized device diagnostics or recovery. These tools are not part of offline verification. Preserve the existing controller and its configuration.

## ORDER #047 — Branch backup and recovery

`main` is the sole local and GitHub branch and the GitHub default. The local branch tracks `origin/main`. The firmware baseline is the tagged v0.1.36 release.

The private bundle at `release-archive/order047-branch-cleanup/Rotor-Knob-before-ORDER047.bundle` contains the complete history of the 14 former GitHub branches and both former local branches. `refs-before.json` records the original tips. `SHA256SUMS.txt` records the bundle checksum. Git verified the bundle, and importing it into a separate empty repository recovered all 186 refs and passed strict Git object validation.

For recovery, verify the checksum and import the bundle into a separate repository. The former GitHub branch and tag refs keep their original names. The original local branches, remote-tracking refs and tags are under `refs/archive/local/heads/`, `refs/archive/local/remotes/` and `refs/archive/local/tags/`. Preserve the existing release tags and keep the bundle, device backups, local builds, private keys and credentials in private storage.
