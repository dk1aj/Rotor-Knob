# Rotor-Knob Runbook

## License notices and distribution

Use the [license inventory](THIRD_PARTY_LICENSES) and [audit](docs/rotor/order041-license-audit.md) when preparing a distribution. Include applicable original license texts and notices. Check the contents of the frozen Flasher and its GPL-covered dependencies before distributing it. Inspect the candidate Git diff and tree for private station data, firmware packages, backups, credentials, signing keys and location-specific captures.

## Stable baseline v0.1.20

Use the signed primary package in `dist/Rotor-Knob-v0.1.20/` with the existing [Windows installation procedure](#windows-installation-and-recovery). The operator accepted installation, startup without a transceiver, WLAN, controller connectivity, dashboard and rotor operation. For future authorized installations, check WLAN association and dashboard access with the transceiver switched off, then check live rotor feedback separately. An absent rotor controller should leave Dashboard and CONFIG available when WLAN is up. GO/PARK require fresh live feedback, and STOP retains its existing priority. See the [ORDER #033 acceptance](docs/rotor/order033-transceiver-independence.md#final-operator-acceptance).

For offline verification, run `python tools/rotorhost/startup_offline.py` from the repository root with the approved host GCC on `PATH`. Set `ROTOR_BUILD_DIR` to the isolated firmware build before running `python tools/rotorhost/web_api_check.py` against its linked web resources. Both fixtures are local simulations.

## Historical Liquid Glass v0.1.19 reference

ORDER #032 uses `dist/Rotor-Knob-v0.1.19/` for the signed primary package. Use the existing [Windows installation procedure](#windows-installation-and-recovery) with the verified primary identity, live partition table, hashes and non-erase plan. Keep v0.1.18 as the primary recovery reference and v0.1.0 on the companion. The [verification record](docs/rotor/order032-liquid-glass-v2.md) describes the production screenshots, browser measurements and limits. Installation and operator visual acceptance are separate from local package verification.

## Historical v0.1.18 and companion v0.1.0 acceptance

ORDER #031 closed the hardware acceptance of this pair. The ESP32-S3 remains the rotor control head. The ESP32-U4WDH companion responds to UART1 HELLO and sequenced PING requests on diagnostic protocol 6. The operator accepted automatic reconnection and the 30-minute test with 361/361 valid LIVE samples. See the [acceptance record](docs/rotor/order031-dual-processor.md#final-operator-acceptance).

## Historical primary baselines

The operator accepted Rotor-Knob v0.1.12 in hardware on 2026-12-22. Build environment: ESP-IDF 5.5.5, ESP32-S3, `VFO_RADIO=rotorknob`, LVGL 9.3.0 and the original RSA-3072 key. The verified installation package in `dist/Rotor-Knob-v0.1.12/` is the accepted reference. Its application SHA-256 is `5693D8D74E3E36FEE6F4A35301A4686C63F8362D6EC96C172EBB3A78B74B7B68`. Preserve all previous packages and device backups.

ORDER #022 retains the earlier visual, firmware and hardware acceptance. CPU utilization remains **NOT MEASURED**. No real movement or installation is included in cleanup.

The operator accepted v0.1.13 in ORDER #024. Its prior signed reference in `dist/Rotor-Knob-v0.1.13/` has SHA-256 `10A1A67E1B2E15B7F1A22B0F54213C593DE75C2C0F403210E97583462363FB19`. The source and build snapshot is preserved in `build_order024_v013_accepted`.

The operator confirmed installation and authorized publication of v0.1.15 in ORDER #025.1. The current signed application in `dist/Rotor-Knob-v0.1.15/` has SHA-256 `1D8DC9C6278B4A0B55C399D13CA763BE7BEF942E7111DD839E8F580C0E1D3359`. Its original offline manifest and subsequent [acceptance record](docs/rotor/releases/v0.1.15/acceptance.md) are preserved separately.

## Accepted v0.1.17

The operator accepted v0.1.17 in ORDER #028. Select `dist/Rotor-Knob-v0.1.17/` in Rotor-Knob-Flasher. Its manifest retains the non-erase plan. CONFIG follows the dashboard theme. Keep web and TCP diagnostic access on the trusted LAN. Treat an unverified USB bridge as an unknown device. A companion backup or restore requires a separately verified device identity and recovery path. See the [acceptance record](docs/rotor/releases/v0.1.17/acceptance.md).

## Companion recovery qualification

The control head has one USB-C socket. The archived upstream guide describes native ESP32-S3 USB in one orientation and the companion's CH340 in the other. ORDER #029 requires a confirmed device-side orientation change, matching Windows USB topology and the expected ROM chip and MAC before a companion flash read. Keep full device backups outside Git. Follow the [qualification record and recovery procedure](docs/rotor/order029-companion-recovery.md). Restoration requires a separate order.

The accepted signed primary package is in `dist/Rotor-Knob-v0.1.18/`. Use the primary's native USB orientation and the [Windows installation procedure](#windows-installation-and-recovery) for an authorized installation or recovery. Verify the partition table and use the signed non-erase plan. For post-installation diagnosis, use `GET /api/companion` on the trusted LAN or `@companion` on the primary console. Check `uart_running`, presence, version, protocol, round-trip latency and communication counters.

The accepted signed companion package is in `dist/Rotor-Knob-Companion-v0.1.0/`. For a separately authorized companion recovery, select the CH340 route by its USB topology and independently verify the ESP32-U4WDH ROM MAC, 4 MiB flash, protection state, bootloader and factory partition table against the same-device backups. Verify the signed package and its SHA-256 before using the factory application range `0x10000`–`0x38fff`. Preserve all regions outside that range. For an application rollback, use the original bytes from the verified same-device backup within the same range. Verify the independent readback and normal SPI flash boot before checking HELLO and the PING/PONG counters again. Use the private device recovery record for a separately authorized full restoration.

## ORDER #026 historical build

The v0.1.16 package is local in `dist/Rotor-Knob-v0.1.16/`. Use the device IP or `rotor-knob.local`. Dashboard, CONFIG, normal rotor actions and ordinary settings open without a web login. Use **Configuration → Administration** for protected settings, diagnostic logs, credentials and recovery. If the device still uses the shipped login, choose a custom administrator password there before using protected operations. Keep HTTP on the trusted LAN. Block Internet exposure, including port forwarding and public proxies. Actual WLAN recovery, device heap and resets are hardware acceptance checks.

## Local build

Use the existing pinned IDF environment. The workspace settings keep `build_rotorknob`, `sdkconfig.rotorknob`, the locked managed components and the ESP32-S3 variant. The original external RSA signing key must be available at `C:\Users\dl9oc\AppData\Local\Rotor-Knob\keys\ota_signing_key.pem`. Keep that key private and independently backed up.

From the project directory:

```powershell
.\tools\build-rotorknob.ps1 -ReferenceImage 'dist/Rotor-Knob-v0.1.16/rotorknob.bin'
```

The script activates ESP-IDF 5.5.5, verifies the reference signature, regenerates the SDK configuration, builds the signed image, inspects it with esptool and verifies the RSA signature. Expected outputs are `build_rotorknob/vfo-knob-rotorknob.bin`, its ELF/map, bootloader, partition table, initial OTA data and `flasher_args.json`. Previous packages in `dist` serve as read-only references. ORDER #027 authorizes a local v0.1.17 package. Publication requires separate approval.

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

Physical installation needs separate operator authorization. Use `tools/Rotor-Knob-Flasher/Rotor-Knob-Flasher.exe` and the approved package. Identify the primary native USB Serial/JTAG interface (VID/PID `303A:1001`), ESP32-S3 MAC `44:BD:8D:6E:43:E0`, 16 MiB flash and permitted security state. COM numbers are dynamic. Never select the companion or a CH340 bridge.

1. Choose the verified package folder or ZIP. The manifest, file sizes, SHA-256 hashes and expected partition layout must validate.
2. Select 115200, 230400, 460800 (default), or 921600 baud. Identification begins at 115200.
3. **Backup erstellen** is an independent optional action for firmware installation. Save the verified 16 MiB BIN and JSON pair together.
4. Confirm **Firmware flashen**. The Flasher verifies the live target and compares the existing partition table at `0x8000`. Use the non-erase manifest writes at `0x0`, `0xf000` and `0x20000`. Native esptool integrity checks are active. A layout mismatch or transfer error blocks success. There is no automatic new full backup or independent post-flash readback.
5. **Flash verifizieren** is an independent readback of the manifest segments. **Neu starten** is the explicit restart.
6. **Backup wiederherstellen** retains its verified safety backup before full restore and its full post-restore readback.

No full-chip erase, eFuse change, companion operation or SD formatting is part of firmware installation. Keep the original recovery images and external signing key private. The original project recovery packages in `windows-install` and existing device backups remain available.

## Repository recovery and diagnostics

The verified full ORDER #022 project backup is stored outside the active repository at `D:\DOKU\GURU\Rotor-Knob-Backup-ORDER022-20261222-145017\`. The copy includes complete Git data, all local modifications, original project history, firmware and device backup files, previous build evidence and a verified all-refs Git bundle. Restore into an empty directory and follow its `RESTORE.txt` and `verification.json`. The supplementary `github-mirror.git` and verified `Rotor-Knob-GitHub-all.bundle` preserve the complete original remote branches and tags. Historic build logs named by earlier plans and decisions are available in the backup's `project/build_rotorknob` directory.

Use `tools/RF-Guru-Serial-Monitor`, `tools/snap.py` or the retained SD repair utility only for specifically authorized device diagnostics or recovery. These tools are not part of offline verification. Preserve the existing controller and its configuration.

The GitHub default branch is `rotorknob`. Keep `main` and existing annotated release tags. Source, documentation and curated screenshots belong in Git; local binaries, device backups, build directories, private keys and credentials do not. No force-push or upstream merge is approved.
