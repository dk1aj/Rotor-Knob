# Rotor-Knob Runbook

## Current Windows installation procedure — ORDER #020

Use the portable `tools/Rotor-Knob-Flasher/Rotor-Knob-Flasher.exe` after separate installation authorization. The current signed package is `dist/Rotor-Knob-v0.1.12/`; the operator confirmed its hardware acceptance on 2026-12-22. The following workflow supersedes the automatic backup and post-write readback steps in the historical installation sections:

1. Select the live native USB Serial/JTAG interface (VID/PID `303A:1001`). Confirm ESP32-S3, MAC `44:BD:8D:6E:43:E0`, 16 MiB flash and permitted security state. Select the approved package after manifest, SHA-256 and partition layout validation.
2. Select 115200, 230400, 460800 (default) or 921600 baud. Identification starts at 115200 baud. The selected rate applies to flash data transfers.
3. **Backup erstellen** is optional for firmware installation. It independently reads and verifies the entire 16 MiB image and saves the BIN/JSON pair when requested.
4. Confirm **Firmware flashen**. The Flasher repeats the live checks on one connection, compares the partition table at `0x8000` and uses the existing non-erase writes at `0x0`, `0xf000` and `0x20000`. Native esptool integrity checks and error handling remain active. A failed transfer stops the operation and is reported as failed. There is no automatic full-flash backup or independent post-write readback.
5. **Flash verifizieren** is an independent manual readback of the manifest segments. **Neu starten** is the explicit manual reset. **Backup wiederherstellen** retains its verified safety backup before the full restore and its full post-restore readback.

All existing recovery files must be retained. No full-chip erase, companion operation or eFuse change is part of firmware installation. A physical install and acceptance require separate approval.

## Accepted v0.1.9 operating baseline — ORDER #014

The operator confirms successful hardware acceptance of v0.1.9. The accepted package is `dist/Rotor-Knob-v0.1.9/`, generated under ORDER #012.2 from the existing signed ESP32-S3 / ESP-IDF 5.5.5 / LVGL 9.3.0 build. Its application SHA-256 is `E39D87C2E9051F7B59E97B295801B4619DCFDE132185538FCE0FE3F6FC320181`. All four package file sizes and hashes and the associated 16 MiB recovery backup were rechecked under ORDER #014. Keep the backup and JSON sidecar together. See STATUS.md for the recovery artifact and proof of integrity.

The operating dial uses the final XML layout and native preview in `docs/rotor/previews/v0.1.9/rotor-layout-preview.png`. The physical encoder changes TARGET through 0–450 degrees. Deliberate GO/STOP/PARK taps use disjoint effective hit areas. CONFIG navigation uses Back and the web dashboard retains target and favorites selection. ACTUAL continues to be fresh geographic AZ? feedback. Antenna Bearing, including the proposed DX locator, Short Path/Long Path and Distance functions, is CANCELLED / NOT PLANNED. The existing station metadata and controller-side WSJT-X behavior remain in the accepted baseline.

Earlier order-specific sections document the release history. Their acceptance plans are closed. Follow the current ORDER #020 workflow for any separately authorized future installation or recovery. A partition mismatch blocks the non-erase installation plan. Preserve all earlier release packages, both IDF installations, the persistent configuration and signing key. ORDER #015 authorizes source-baseline preparation and an isolated rebuild only, with separate approval for Git commit, tag or push.

## ORDER #008 resume — v0.1.0 installed (2026-12-20)

Discover the ESP32-S3 port at runtime with `python -c "from serial.tools import list_ports; print([(p.device,p.vid,p.pid,p.hwid) for p in list_ports.comports()])"`. Select the `303A:1001` USB Serial/JTAG interface whose hardware ID contains `44:BD:8D:6E:43:E0`; do not rely on a remembered COM number. `esptool read_mac` must independently match before any write.

The confirmed install used only bootloader 0x0, OTA data 0xf000 and application 0x20000. It did not erase the full flash or write the partition table. The corrected install script verifies the written regions before reset. Full recovery image and its SHA-256 are in STATUS.md and the package manifest. Keep both that image and the older backup unchanged.

Hardware startup evidence is `docs/rotor/previews/hardware-v0.1.0.png`; it is a 360×360 serial capture. At capture time the Wi-Fi interface had no configured rotor endpoint, so ACTUAL was unavailable (`---`) and the display showed NO LINK. No rotor commands were sent. Physical touch/encoder checks were pending at that time and were subsequently operator-confirmed in ORDER #010/#011. Boot reported an existing SD/settings fault; repair was outside that order.

The first preliminary build initialized the UART1 companion link. No companion update payload/write was initiated or observed. The final corrected build removes `bt_link_init` from the Rotor-Knob link and was boot-checked without that startup path. Do not select or access the companion interface.

Historical preflight note: the initial ORDER #008 attempt could not open COM12. That stop was cleared after USB enumeration became available; the results below supersede the old blocked summary.

## Historical initial preflight stop (superseded)

Windows PnP listed two unknown COM12 interfaces. One parent ID contained the expected ESP32-S3 MAC `44:BD:8D:6E:43:E0`; the other belonged to `68:EE:8F:4B:4D:A8` and was not selected. A read-only `esptool.py --chip esp32s3 --port COM12 --before no_reset chip_id` then failed with `Could not open COM12` / `FileNotFoundError` (port busy or absent). Stop here until the expected device exposes an openable serial port.

No backup or flash operation was run during that historical initial attempt. Later ORDER #008 resolved the connection. For any future authorized installation, follow the current ORDER #020 workflow. A layout mismatch blocks the non-erase plan. Keep companion, SD card, eFuses and the real rotor out of this installation procedure.

## Scope and safeguards

This runbook covers architecture, host-side development, and eventual operator-reviewed integration. The Yaesu-G1000DXC-Remote is the accepted production controller and must remain unchanged.

ORDER #006 covered its firmware correction, IDF installation and offline verification. ORDER #011.5 covered the completed build environment recovery. Current ORDER #014 closes earlier authorizations and confirms the accepted baseline. Any further firmware, build, hardware or Git work requires separate authorization.

## Verified network contract

- Controller UDP listener: port 12000 for PstRotator queries and Knob commands.
- GO and PARK: send to UDP destination port 12000 from the configured authorized Knob IPv4 address and source port 12001.
- STOP: send to UDP destination port 12000. The inspected controller accepts STOP before checking source authorization; do not assume the source is restricted.
- GO payload: <PST><AZIMUTH>degrees</AZIMUTH></PST>.
- STOP payload: <PST><STOP>1</STOP></PST>.
- PARK payload: <PST><PARK>1</PARK></PST>.
- Position query: send exactly `<PST>AZ?</PST>` (14 ASCII bytes) to UDP port 12000; reply `AZ:x.y` followed by carriage return on UDP port 12001. The controller normalizes rounding through 360°.
- The query reply is geographic modulo 360, not mechanical position.
- WSJT-X input is accepted by the controller on UDP 2236. Fresh target data takes priority for 35 seconds. The controller moves only after explicit GO/PARK.
- rotctld listens on TCP 4533, but its P position command currently returns not-available.

The UDP command interface has no documented acknowledgement. Record commands as sent/unconfirmed. Fresh validated AZ? geographic feedback drives the ACTUAL display; it does not identify mechanical turn count. Never infer movement from command send success.

## Development workflow

### Reproducible Rotor-Knob build (ORDER #011.5)

- Workspace profile: ESP-IDF 5.5.5 at `D:\Tools\Espressif\v5.5.5\esp-idf`; tool cache `C:\Espressif\tools`; Python environment `C:\Espressif\tools\python\v5.5.5\venv`.
- Target: `esp32s3`; application variant: `VFO_RADIO=rotorknob`.
- `sdkconfig.rotorknob` is the complete verified SDK configuration, reconstructed from the established shared template and explicit RSA-3072 signing settings. The Rotor-Knob build uses this file and `dependencies.rotorknob.lock`. Keep these inputs outside `build_rotorknob`; the generated `sdkconfig`, `CMakeCache.txt`, `build.ninja`, `compile_commands.json` and `project_description.json` belong in that build directory. Recreating the generated SDK configuration from the persistent file under the VS Code CMake settings produced the identical SHA-256 `0CB36C740AF02F2894D7648A5855D6538AB80C5D6CFC41E2E1C6112E256D3760`.
- The existing external RSA-3072 key must be available at `C:\Users\dl9oc\AppData\Local\Rotor-Knob\keys\ota_signing_key.pem`. The script verifies it against the published v0.1.9 image by default, with the established v0.1.7 reference as a fallback. Use `-ReferenceImage` to supply the path to a verified signed release image outside the checkout. Recover the original key from its protected backup if it is unavailable.
- From the repository root, run this PowerShell command.

  ```powershell
  .\tools\build-rotorknob.ps1
  ```

  Use `-ConfigureOnly` to recreate CMake and the generated SDK configuration without compiling. The script activates the pinned environment, explicitly supplies the target, variant, build directory and SDK configuration paths, and checks signing configuration, image information, signature and SHA-256. It also works when the entire build directory is absent. After an intentional SDK configuration change, review the generated `build_rotorknob/sdkconfig` and copy it to `sdkconfig.rotorknob` before cleaning the build directory. Keep local credentials out of the persistent file.
- The build script compiles the current source revision and takes the version from `CMakeLists.txt`. The historical v0.1.7 recovery was completed and is recorded in `build_rotorknob/order0115-build.log`, `order0115-rebuild.log` and `order0115-verification.log`. For a historical v0.1.7 rebuild, use the corresponding source revision in an isolated workspace. The published v0.1.7 image and its signature were independently rechecked on 2026-12-21.
- For an interactive PowerShell session, dot-source `. .\tools\activate-idf-5.5.5.ps1`. It reads the EIM 5.5.5 environment export, sets the process PATH and confines the component cache to `build_rotorknob/component_cache`. ESP-IDF 6.0.3 remains installed alongside it. The script leaves EIM's global selection and the Windows user/system PATH intact.
- Open `Rotor-Knob.code-workspace` in VS Code, or open the repository folder directly. Both settings files select the installed 5.5.5 setup, `esp32s3`, `VFO_RADIO=rotorknob`, the same persistent defaults and the same build directory. The ESP-IDF extension uses Ninja, with ccache disabled. Check the build directory, variant and SDK configuration in `build_rotorknob/project_description.json` and `CMakeCache.txt`. For routine rebuilds the PowerShell script is the complete verification entry point.
- Expected outputs are `build_rotorknob/vfo-knob-rotorknob.bin`, `.elf`, `.map`, unsigned app image, `bootloader/bootloader.bin`, `partition_table/partition-table.bin`, `ota_data_initial.bin` and `flasher_args.json`. CMake and Ninja write build-local artifacts and may recover missing locked components under `managed_components/`. Existing packages in `dist/` are reference artifacts; these commands only read them. Record sizes, SHA-256, image metadata and signature, and compare the layout images with the release manifest. No hardware or Git write command is part of this procedure.

1. Read SPEC.md, PLAN.md, STATUS.md, and the project skill before changing Rotor-Knob application code.
2. Use CodeGraph before source searches when the index exists; confirm the relevant build variant and callers.
3. Keep changes isolated to the Rotor-Knob variant, its test/simulator support, and necessary shared interfaces.
4. Start with pure host tests and deterministic network fixtures.
5. Exercise the LVGL host harness for screen layout and touch/encoder behavior.
6. Review diffs for unintended edits to existing drivers, released faces, controller sources, and license notices.
7. Update STATUS.md with evidence-backed values, DECISIONS.md when a decision changes, and CHANGELOG.md after approved implementation phases.
8. Stop if work requires an unapproved telemetry bridge, production-controller change, hardware access, or build.

## Host verification checklist

- Validate exact GO, STOP, PARK, and AZ? strings and UDP ports.
- Test geographic feedback 0 and 359 degrees separately from mechanical request bounds 0 and 450 degrees.
- Simulate absent, malformed, delayed, stale, and changing geographic replies.
- Verify missing, invalid, or stale AZ? renders `---` and hides the white ACTUAL needle; fresh feedback updates the value, needle, and remaining difference.
- Preserve the documented controller-side WS target priority, expiry after 35 seconds, and fallback on the next explicit GO. The existing host simulator verifies Rotor-Knob's UDP behavior; controller-side WS priority is established by the controller source contract.
- Verify WS receipt, boot, Wi-Fi connection, and Wi-Fi reconnection never initiate movement.
- Verify STOP remains visible and usable on the dial and dashboard in every relevant state. CONFIG retains Back navigation.
- Verify simulator state cannot be presented as real hardware feedback.
- Verify settings validation and persistence with a simulated restart.
- Verify existing optional station Maidenhead locator validation and persistence. The cancelled Antenna Bearing/DX calculation is outside the test roadmap.
- Capture UI screenshots for the 360 x 360 circular safe area.

### Current Rotor-Knob simulator

From the repository root, run `python -m unittest discover -s tools/rotorhost -v`. Start the stand-in with `python tools/rotorhost/rotor_sim.py --host 127.0.0.1 --port 12000 --azimuth 72.4`. To simulate absent replies use `--drop-position`; to simulate malformed replies use `--malformed-position`. The simulator only records explicit commands and returns a fixed geographic bearing. It does not simulate mechanics, movement, acknowledgement, or WSJT-X priority.

ORDER #006 verification result: all 5 tests in `tools/rotorhost/test_rotor_sim.py` passed. The firmware compiled with ESP-IDF v5.5.5, target `esp32s3`, variant `VFO_RADIO=rotorknob`, in `build_rotorknob`.

### ORDER #007 native LVGL host renderer

Install source: official MSYS2 (`https://www.msys2.org/`), UCRT64 environment. Required tools used here: `make`, `find`, POSIX shell utilities, GCC/G++ 16.2.0, and repository LVGL 9.3 sources. MSYS2 is installed in `C:\msys64`; no global PATH change was made.

From PowerShell:

```powershell
$env:MSYS2_ARG_CONV_EXCL='*'
& 'C:\msys64\usr\bin\bash.exe' -lc 'export PATH=/ucrt64/bin:/usr/bin:$PATH; export TMPDIR=/d/DOKU/GURU/Rotor-Knob/build_rotorknob/msys-tmp; export TMP=$TMPDIR; export TEMP=$TMPDIR; cd /d/DOKU/GURU/Rotor-Knob/tools/lvhost; make -j8 rotorknob-check OUT=/d/DOKU/GURU/Rotor-Knob/docs/rotor/previews/host'
```

Final ORDER #007 host result: 51/51 checks passed. Tests cover fresh/missing/invalid/stale feedback, the 2999/3000 ms freshness boundary, hidden ACTUAL needle, selected TARGET, needle placement, translucent gray/blue/green 36-segment ring, encoder 0..450 bounds, ring wrap across 359°/0°, GO/STOP/PARK/CONFIG, STOP accessibility, and reconnect with no queued movement. The LVGL host harness uses persistent mutable point arrays for line widgets and emits 360 x 360 PPM; PNGs are converted with Pillow. The approved SVG was rasterized with librsvg to `docs/rotor/previews/approved-svg-360.png`. Eight named native previews are stored in `docs/rotor/previews/host/`.

### Signing key and release package (historical ORDER #007 record)

The RSA-3072 OTA signing key is stored outside Git at `C:\Users\dl9oc\AppData\Local\Rotor-Knob\keys\ota_signing_key.pem`. The directory and key ACLs were checked with `icacls`; access is limited to the operator and isolated build identity. Never copy this private key into the repository or release package. Do not change eFuses or secure-boot settings.

Final build artifacts are under `build_rotorknob/`; package files are under `dist/rotorknob-order007/`. Manifest SHA-256 values were checked against packaged files. `espsecure.py verify_signature --version 2 --keyfile <private-key> <signed-app>` reports signature block 0 valid. `esptool.py image_info` reports image version 1, entry `0x403761f4`, seven segments, valid checksum and validation hash. ESP-IDF partition decoder reports OTA0 at `0x20000` and OTA1 at `0x320000`. Generated `flasher_args.json` gives bootloader `0x0`, partition `0x8000`, otadata `0xf000` and app `0x20000`, DIO/80 MHz.

The historical ORDER #007 scripts `flash-rotorknob.ps1` and `restore-original-firmware.ps1` were run in preview-only mode and verified hashes; neither ran esptool writes. That initial installation proposal used `--erase-all` and was superseded by ORDER #008 and the current non-erase package procedure. The existing original-image recovery source `D:\DOKU\GURU\Guition-Backup\original-firmware.bin` was checked at 16 MiB and SHA-256 `C6C9E7E3F79EC24692382CFB2F252FD5E44DA9C5275E5702E6BED5CBCE59C0B2`. A full-chip restore replaces current contents and requires separate authorization, target verification and backup.

The firmware sends queries on reconnect but has no automatic motion command path. A UDP command send is not confirmation from the controller. Do not use the simulator as evidence of actual rotor behavior.

## Hardware validation gate

Before a separate hardware-validation proposal, document the actual panel controller/revision, approved telemetry path, endpoint/source identities, command effects, test setup, stop/recovery behavior, and whether motor power is isolated. Do not test movement based solely on a successful build or simulator run.

## Troubleshooting interpretation

- No UDP reply: show geographic feedback unavailable; do not substitute 0 degrees.
- Old UDP reply: show geographic feedback stale; do not carry it forward as current.
- No fresh AZ? data: ACTUAL is unavailable (`---`) and the white needle is hidden. Mechanical turn count and controller movement state remain unavailable.
- GO/STOP/PARK sent without acknowledgement: show unconfirmed delivery.
- WS target source status unknown to Rotor-Knob: do not claim the manual target will be used; the production controller remains authoritative.
- Wi-Fi reconnect: restore query/configuration services only. Never resend a previous motion command.

## ORDER #011 revision 3 — LIVE and CONFIG

On 2026-12-20 the primary native USB `303A:1001`, MAC `44:BD:8D:6E:43:E0`, reported v0.1.2 and Wi-Fi IPv4 `192.168.1.182`. The operator authenticated at `http://192.168.1.182/api/rotor` and supplied the JSON: controller `192.168.1.161`, command/local 12000/12001, Demo enabled, position 72.0° simulated, zero queries/replies, locator JO42WQ, DK1AJ, DHCP, generation 2. A serial 360 × 360 capture corroborates Demo and v0.1.2. The web root is `http://192.168.1.182/`; discover IP afresh after reboot or network change. Shipped `admin`/`admin` is for first use; set a password of 8–32 characters when prompted over Wi-Fi. Authenticate with the active username/password thereafter. In v0.1.3 System > Change web login uses the existing `/api/config` POST and asks the browser to reload; sign in using the new credentials.

Read-only controller check: bind the PC's UDP socket to 12001 (without displacing another listener), send only `<PST>AZ?</PST>` to the verified controller IP on 12000, validate sender IP/port, CR and range. Three real replies were received from 192.168.1.161:12000: 0.0°, 0.2°, 0.0°. This establishes PC-to-controller position telemetry. Actual controller-side GO/PARK authorization is compiled from `KNOB_IPV4` and source UDP 12001; the operator reports the controller is open, but the effective compiled authorized IPv4 was not observed. For read-only validation after installation, the controller serial log can report Command source KNOB/OTHER for AZ? without issuing GO/PARK.

Select `dist/Rotor-Knob-v0.1.3/` in the Windows flasher after separate installation approval. Discover target by native USB VID/PID, MAC and chip, run security and layout checks, create a unique verified 16 MiB backup and confirm the three-write plan/readback. No full erase. After installation, verify v0.1.3, the saved settings and locator, then select Live on the device and observe the white needle/ACTUAL, LINK OK and increasing query/reply counters without requesting movement. Reboot only as part of the authorized acceptance step to verify persistence.

## ORDER #011.1 revision 2 — v0.1.4

The operator-provided baseline is v0.1.3. The missing arrowheads result from the prior LVGL implementation drawing only two-point line widgets. v0.1.4 uses filled arrowheads inside the scale with per-heading clearance for the existing control faces and labels. Both needles retain the common pivot and existing colors; overlapping bearings show white and amber. CONFIG uses one fixed Back button at each level, with STOP latched when required. Save/Cancel work as before.

The native host run generates 360 × 360 PPM/PNG captures in `docs/rotor/previews/v0.1.4/`, including the eight principal compass headings, lower-control clearance, 072°/128°, coincident and close bearings, unavailable/stale ACTUAL and the inverted logical display. Review the images and native regression logs before using the package.

After separate installation authorization select `dist/Rotor-Knob-v0.1.4/` in Rotor-Knob-Flasher. Apply its live chip/MAC/security/layout checks, fresh verified 16 MiB backup and byte readback; use the existing non-erase three-write plan. Verify Back from every menu level, Save/Cancel, ACTUAL/TARGET arrowheads under Demo and read-only LIVE position feedback, including 180° and both display orientations. Existing settings and production controller remain protected.

## ORDER #011.2 — CONFIG and web dashboard (v0.1.5)

- Open the verified current Rotor-Knob IP at `/` for the dashboard and `/config` for the existing configuration page. The previously confirmed addresses are 192.168.1.182 (Knob) and 192.168.1.161 (controller). Verify current IPs and the configured destination/source ports 12000/12001 before live use.
- Select TARGET on the compass, using the manual 0–450 input, or from a favorite. Only explicit GO/PARK requests movement. STOP is available on the main dial and fixed web command row. CONFIG requires hierarchical Back to reach dial STOP. Do not send real movement during this order.
- Use Demo for browser and physical command acceptance after separate installation approval. Check that selecting headings and favorites never moves the simulated rotor until GO or PARK, STOP halts the simulation, and multiple browser sessions follow shared TARGET. Use /config to switch mode when appropriate. For LIVE acceptance query only. Verify `<PST>AZ?</PST>`, stale feedback and current addresses. The geographic remaining angle does not establish a mechanical turn count.
- Validate API requests and offline tests. See tooling.md and docs/rotor/configuration.md. Obtain current RAM/PSRAM free and minimum free from authenticated /api/rotor, take response-time samples and time physical Back/encoder responsiveness with one and multiple web clients in Demo after approved installation. No hardware measurements were made under this development order.
- After separate installation authorization select `dist/Rotor-Knob-v0.1.5/` in Rotor-Knob-Flasher. Verify primary native USB VID/PID, chip/MAC/flash/security/layout, fresh full backup, non-erase writes at 0x0, 0xf000, 0x20000 and readback. The partition table at 0x8000 is compared. Verify reboot persistence in NVS and retain recovery backup.

## ORDER #011.3 — Web routing hotfix v0.1.6

The operator reported that installed v0.1.5 served the generic radio UI at the root URL. The read-only identity command `@wifi hello` on the dynamically identified primary native USB interface returned rotorknob v0.1.5, MAC 44:BD:8D:6E:43:E0, IP 192.168.1.182, hotspot false. Unauthenticated GET requests returned HTTP 401 Basic challenge. This is the actual device, and a production route regression reproduces the wrong page independent of browser cache.

After separately approved installation of `dist/Rotor-Knob-v0.1.6/` with the existing Flasher, verify the identity and current IP again. Sign in at `/`, check the dashboard (HTTP 200, `Content-Type: text/html; charset=utf-8`, `Content-Encoding: gzip`, `Cache-Control: no-store`) and visit `/config` for authenticated Rotor-Knob configuration HTML. `/radio`, `/api/radio` and `/api/radio/set` must return 404 on the normal network. Password setup and provisioning continue to work under their existing conditions. Exercise DEMO and read-only LIVE feedback without sending real movement commands. Retain the full backup and non-erase readback plan.

## ORDER #011.4 — Compact dashboard v0.1.7

The operator confirms v0.1.6 and its web interface work. The v0.1.7 desktop-landscape compact breakpoint uses native CSS layout. At a browser viewport of 800 × 480 CSS pixels, verify all ten named favorites, compass, compact readouts and the manual target/GO/STOP/PARK bar are in view without scrolling, including while editing a favorite. Test English/German and light/dark, then 1024 × 600, desktop and phone portrait. Use the existing explicit command semantics in Demo only and verify LIVE status read-only. The target resolution refers to the content viewport, not the physical panel resolution including browser chrome.

After separate installation authorization select `dist/Rotor-Knob-v0.1.7/` in the existing Flasher. Apply its primary device identity and layout checks, fresh verified backup, non-erase writes at 0x0, 0xf000, 0x20000, compare 0x8000 and readback. Verify the dashboard at the actual intended browser viewport and preserve NVS settings and recovery backup.

## ORDER #012 — Physical dial correction v0.1.8

Use the physical rotary encoder for local TARGET selection (0–450 degrees, configured 1° or 5° step). GO is centered at (180,180); STOP is on the left at (126,228), PARK on the right at (234,228). The compass, needles, readouts and background are display-only. Touch the required command deliberately and release within its touch area. A swipe or drag cancels that press. The operator confirmed that STOP stays visible on the dial and CONFIG retains its Back navigation. Rotor > Favorites displays the shared saved names and headings; edit and select favorites using the existing web dashboard.

Run the existing native LVGL harness with the MSYS2 UCRT64 environment and `make -j8 rotorknob-check OUT=../../docs/rotor/previews/v0.1.8` from `tools/lvhost`. The 559 checks include the actual 78 × 36 button faces and 86 × 44 pixel LVGL click rectangles, normal/inverted taps and swipes, encoder bounds and both arrowheads. Run `python -m unittest discover -s tools/rotorhost -v` and the existing linked firmware mock and web production image/route checks. The SVG is `docs/rotor/01-face.svg`, and the native and inverted panel captures are in `docs/rotor/previews/v0.1.8/`.

Build with `.\tools\build-rotorknob.ps1` using the persistent v5.5.5 SDK configuration, ESP32-S3, `VFO_RADIO=rotorknob` and existing RSA-3072 key. The verified `dist/Rotor-Knob-v0.1.8/` package uses the original v0.1.7 layout images and signed v0.1.8 app. After separate installation authorization follow the existing Flasher identity, backup, non-erase three-write and readback procedure. Verify deliberate commands in DEMO, both physical rotations, encoder step/bounds, inert compass and CONFIG favorites, STOP access, and read-only LIVE feedback. Actual hardware acceptance is a separate phase.

## ORDER #012.1 — LVGL Pro layout integration

1. Finish editing and save `D:/DOKU/GURU/Rotor-Knob-Layout/screens/rotor.xml` from LVGL Pro. Record its SHA-256 with `Get-FileHash` and keep a copy of that revision in the build directory. Compare the named widget attributes against `rotor_face_build` in `components/ui/ui.c` using CodeGraph and RTK. The editor uses LVGL 9.6, while the firmware and host harness use LVGL 9.3.0. Transfer the static attributes manually into the existing native widgets. The XML background asset is an editor reference; the firmware draws its compass and needles dynamically.
2. Transfer the buttons' top-left coordinates, dimensions, radius, border, shadow, label offset and colors into the existing `buttons` table. Transfer live-label positions, widths, alignment and colors into `rotor_layout_label` calls. Check explicit font attributes and retain existing Montserrat sizes when the XML omits a font. Keep dynamic label text, actual firmware version, LED state, needle exclusion geometry and callbacks. Only increase the version when a new layout revision requires it.
3. Check all expanded touch areas with `rotor_control_hit_test`. Visible button faces must remain touchable inside the 168-pixel compass radius. Where CONFIG's extended margin overlaps STOP/PARK, the CONFIG face receives priority and the command receives the remaining overlapping margin. Maintain the existing press lock, swipe cancellation and encoder-only local TARGET policy.
4. Update the geometry/style assertions in `tools/lvhost/slab.c` using the XML values. Verify pixel-level hit-area disjointness and touch dispatch in both rotations, live/stale feedback, all needle bearings, CONFIG, encoder bounds and no automatic commands. Keep the native arrowhead tests relative to the bearing so they remain valid as the available space changes.
5. In PowerShell, from the firmware repository root, run the existing offline tests and capture the native preview. Substitute the current source version for the output directory if it changes.

   ```powershell
   $env:PATH = 'C:\msys64\ucrt64\bin;C:\msys64\usr\bin;' + $env:PATH
   $env:TMPDIR = (Join-Path $PWD 'build_rotorknob/msys-tmp')
   Push-Location tools/lvhost
   make -j8 rotorknob-check OUT=../../docs/rotor/previews/v0.1.9
   Pop-Location
   python -m unittest discover -s tools/rotorhost -v
   python -c "from PIL import Image; from pathlib import Path; p=Path('docs/rotor/previews/v0.1.9'); Image.open(p/'rotor-layout-preview.ppm').save(p/'rotor-layout-preview.png')"
   ```

   Review the original 360 × 360 PNG from the native LVGL renderer and present it for operator approval.
6. When the firmware layout changed, run `.\tools\build-rotorknob.ps1`. The pinned ESP-IDF 5.5.5 / ESP32-S3 / rotorknob build produces the signed app, ELF, map and layout images in `build_rotorknob`. Verify image metadata, signature, SHA-256, stable layout images, and unchanged existing release files. Recheck the XML hash to ensure the preview and signed image correspond to the same saved revision. Keep hardware installation separately authorized.

The integrated XML SHA-256 is `9E3E94D2BF512152762585CFA7F7F776D2B7979366F485D5F92B607CAE8C74BA`. Its visible control rectangles (x, y, width, height) are GO (124, 200, 111, 40), STOP (72, 275, 60, 30), PARK (233, 274, 60, 30) and CONFIG (122, 307, 120, 30). The ACTUAL label begins at (73,115) and TARGET at (219,117). The source already declared v0.1.9 before integration. The native approval preview is `docs/rotor/previews/v0.1.9/rotor-layout-preview.png`.

## ORDER #012.2 — v0.1.9 release package

The verified package is `dist/Rotor-Knob-v0.1.9/`. It uses the unchanged signed application from ORDER #012.1 and the three original v0.1.8 layout images. The operator confirms successful hardware acceptance in ORDER #014 and the current installation order is closed. For any later separately authorized installation, select the same verified package in the existing Rotor-Knob-Flasher. Its manifest directs partition-table comparison at `0x8000`, a fresh verified device backup, and the established non-erase writes at `0x0`, `0xf000` and `0x20000` followed by readback. The existing Windows EXE and 31 Flasher unit tests passed with simulated devices. Verification records are `build_rotorknob/order0122-final-verification.log`, `order0122-flasher-unit.log` and `order0122-flasher-exe-smoke.txt`.

## ORDER #015 — Restore the accepted v0.1.9 source baseline

1. Retain the approved Git source revision and local `v0.1.9` tag once created. Preserve the existing release package, device backup and JSON sidecar, external private signing key and the verified Flasher executable in protected separate storage. The Git source includes the accepted release manifest, SHA-256 list and original XML under `docs/rotor/baseline-v0.1.9/`. The private key and device backups remain excluded by `.gitignore`. Confirm that independent recovery copies are available before relying on them.
2. On recovery, use a fresh checkout of the approved `v0.1.9` source tag from an available copy of the repository. Restore the accepted release directory from its separate archive and verify its four image sizes and hashes against `docs/rotor/baseline-v0.1.9/manifest.json` and `SHA256SUMS.txt`. Verify the original full 16 MiB device backup against its sidecar. Keep the backup private and retain its original filename. The accepted signed app hash is `E39D87C2E9051F7B59E97B295801B4619DCFDE132185538FCE0FE3F6FC320181`.
3. Use the existing ESP-IDF 5.5.5 EIM environment on Windows at the paths pinned by `tools/activate-idf-5.5.5.ps1`. The supported ESP32-S3 build uses `sdkconfig.rotorknob` and `dependencies.rotorknob.lock`. Restore the original RSA-3072 key to its documented protected location. On another workstation, configure equivalent local installation/key paths with the operator's authorization. The Git `.gitattributes` rules preserve the accepted CRLF embedded web inputs and SDK/lock files and original LF layout XML. The component manager reconstructs the managed components from the dependency lock.
4. From the recovered source root, identify the preserved signed application and run the verified build entry point. The reference may be outside the checkout. Use a disposable build directory and keep the original release package intact.

   ```powershell
   $reference = 'D:\DOKU\GURU\Rotor-Knob\dist\Rotor-Knob-v0.1.9\rotorknob.bin'
   .\tools\build-rotorknob.ps1 -ReferenceImage $reference
   ```

   The script checks the reference signature, regenerates the SDK and CMake configuration and compiles/signs the application in `build_rotorknob`. The new app must identify v0.1.9, ESP32-S3 and ESP-IDF 5.5.5 and pass checksum, validation hash and RSA-3072 signature verification. Check the generated SDK and layout hashes and compare the rebuilt image's segments with the accepted release. Build metadata and RSA-PSS signatures can change during compilation.

   ORDER #015 verified this workflow from `build_preserve/source/` containing only the reviewed source candidate. The rebuilt app is 1,773,568 bytes, SHA-256 `58A60AF976BBA9D83DAD5C895824FA204117B2BAE9B029A14225169A3557BA7D`. All executable payload bytes match the accepted app except 36 bytes of application descriptor metadata. The bootloader differs in seven timestamp bytes, while partition table, OTA data, SDK and dependency lock are byte-identical. Preserve the accepted release binary for installation. Evidence is in `build_preserve/clean-build.log`, `verification.log` and `web-image.log`.
5. To recover the installation tool, use the saved verified `Rotor-Knob-Flasher.exe` or the retained tool sources, `requirements.txt` and `build.ps1` in `tools/Rotor-Knob-Flasher/` with an approved local Python/Tk setup. Preserve the non-erase manifest. Any physical restore/install requires separate operator approval and the live checks in the current ORDER #020 workflow.

## ORDER #016 — v0.1.10 needle foreground

The v0.1.10 candidate uses the accepted v0.1.9 XML geometry with both non-clickable shafts now visible over the command faces. All other control positions, dimensions, callbacks, needle geometry/colors, compass/readout/pivot layers and encoder-only local TARGET remain as approved. The existing STOP touch area is accessible through the rendered needle. Review the native 360 × 360 `docs/rotor/previews/v0.1.10/rotor-needle-foreground.png` and its inverted logical capture using the simulated 215° ACTUAL / 145° TARGET example.

Run the existing native LVGL command from `tools/lvhost` with `make -j8 rotorknob-check OUT=../../docs/rotor/previews/v0.1.10`. The 4,297 checks include the foreground framebuffer pixels, transformed direct taps and STOP input search at three points for 360 coincident bearings in both rotations. The existing six UDP simulator and production NVS/UDP/web checks also passed. Build with `.\tools\build-rotorknob.ps1 -ReferenceImage 'dist/Rotor-Knob-v0.1.9/rotorknob.bin'`. The verified v0.1.10 package uses the original non-erase layout files and is available at `dist/Rotor-Knob-v0.1.10/`. Installation and hardware acceptance require separate authorization.
## ORDER #017 — Read-only stability measurements

Historical procedure. The operator cancelled further stability testing on 2026-12-22; the measurement is no longer an open task.

Use the established v0.1.10 signed image, ESP-IDF 5.5.5 Python environment and LVGL 9.3 native harness. For physical interactions, the operator selects DEMO and leaves the primary device, USB cable, Wi-Fi and monitoring PC powered. The monitor never sends a rotor command or changes settings.

1. Verify the currently installed version using the primary native USB VID/PID `303A:1001` and MAC `44:BD:8D:6E:43:E0`. The monitor opens only this matched interface, with DTR and RTS deasserted, and issues the existing read-only `@wifi hello` command.
2. From the repository root, activate the pinned Python environment or run its interpreter directly:

   ```powershell
   & 'C:/Espressif/tools/python/v5.5.5/venv/Scripts/python.exe' tools/rotorhost/stability_monitor.py --version v0.1.10 --output build_rotorknob/order017-stability-24h.jsonl --seconds 86400 --interval 30
   ```

   Use a new output filename for each run. Enter the existing Web UI username and password in the local dialog. Credentials are held in memory and omitted from the JSONL. The monitor uses only authenticated GET requests to the IP reported by the verified primary device. USB-only measurements begin independently of login, and the authenticated 24-hour interval begins on the first successful combined API sample.
3. Use `make -j8 rotorknob-check OUT=../../build_rotorknob/order017-previews` from `tools/lvhost` with the established MSYS2 UCRT64 environment. The native harness includes repeated CONFIG/editor/Back cycles, encoder detents, simulated feedback loss/recovery, `lv_mem_test()` and `lv_mem_monitor()`. Its simulated time is offline evidence. Repeat the UDP simulator and linked firmware NVS/UDP and web regressions.
4. Evaluate the JSONL only after the `complete` event. Check elapsed seconds, all identity, response timeout, disconnection, authentication, web error and serial fault events, uptime monotonicity and boot counter, DEMO flag, free/minimum free internal and PSRAM memory and UDP status. Compare initial, minimum, final and post-interaction values. Record any missing intervals and operator-confirmed CONFIG/BACK, encoder and display responsiveness. The existing API does not expose live per-task stack high-water marks or the largest free heap block. The native LVGL pool and ELF stack frames are complementary evidence.

Do not flash, reset, change network settings or send GO/PARK/STOP during this measurement. A real Wi-Fi interruption requires an operator-controlled test in the agreed safe setup. A firmware version change requires a confirmed source defect and a reproducible regression.

## ORDER #019 — Phase A browser prototype

Open `docs/rotor/order019-phase-a/prototype.html` as a local file. The settings dialog selects simulated scenarios, language and theme. All controls use in-memory fixtures; CSP forbids network connections. The reproducible offline capture/check command from the repository root is `python docs/rotor/order019-phase-a/capture.py` (existing Edge, websocket-client and Pillow). It creates seven 800 × 480 screenshots and `verification.json`; the German `report.md` records reference attribution, API mapping, resource baseline and limits. Obtain explicit operator visual approval before any production HTML integration; Phase C build/verification is separately authorized.
