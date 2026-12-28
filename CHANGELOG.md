# Rotor-Knob Changelog

## v0.1.36 — PARK target reset and hardware acceptance

- Reset the yellow TARGET needle and numeric readout to 0° on the Knob and dashboard after successful PARK. ACTUAL and the amber PARK segments continue to follow position feedback.
- The operator confirmed installation and hardware acceptance in ORDER #046.1. ORDER #046 is **DONE**. v0.1.36 is the accepted primary baseline, with a verified private recovery copy alongside the previous v0.1.35 recovery. [Acceptance](STATUS.md#order-046--park-target-reset-and-hardware-acceptance)

## v0.1.35 — Clockwise physical progress arc and hardware acceptance

- Draw the red arc clockwise from measured ACTUAL to TARGET, including across north. Hide it when their geographic bearings coincide.
- Keep the angle readouts in whole degrees with the existing measurement precision. Leave the PARK text field blank at geographic north and retain the existing amber PARK segments. [ORDER #045](docs/rotor/order045-clockwise-arc.md)
- The operator confirmed installation, verification and hardware acceptance under ORDER #045.1. v0.1.35 is the accepted primary baseline.

## v0.1.34 — Accepted hardware baseline

- Draw the red azimuth arc and amber PARK segments at full opacity in a six-pixel band. Decorative ring settings apply to the inactive ring.
- Improve the contrast of the physical controls, labels and TARGET needle while retaining the Liquid Glass plate and measured progress behavior.
- Record the operator’s visual approval in ORDER #044.2. Preserve a verified private copy of the signed non-erase package. [Regression and memory results](docs/rotor/order0441-display-contrast.md#regression-results)
- The operator confirmed successful hardware acceptance in ORDER #044.3. v0.1.34 is the accepted primary baseline, and ORDER #044 and its supplements are complete. [Final hardware acceptance](docs/rotor/order0441-display-contrast.md#final-hardware-acceptance)

## v0.1.33 — Physical azimuth progress ring

- Show a red arc based on fresh ACTUAL feedback and selected TARGET. Identify geographic separation when the mechanical path is ambiguous.
- Show the measured lower bound of PARK travel on the existing outer-ring LEDs and leave the mechanical endpoint unverified at geographic north.

## v0.1.32 — Physical Liquid Glass accepted

- Add a petrol glass dial, native control gradients, faceted needles and a circular hub while retaining the dial layout and interaction behavior.
- Protect button captions where needles cross them and avoid invalidating ring segments whose color stays constant.

## v0.1.31 — Favorites appearance accepted

- Align all ten preset cards in a symmetric glass grid with two-digit labels, amber angles and integrated edit and add controls.

## v0.1.30 hardware acceptance under ORDER #042

- The operator confirmed both needles and GO, STOP and PARK. ORDER #040.3 is closed. The signed private baseline was archived and its recovery plan and checksums were verified.

## ORDER #041 — Copyright, licensing and credits

- Updated project origins, DK1AJ contribution credits, dependency and asset licensing, and the publication review. See the [license audit](docs/rotor/order041-license-audit.md).

## v0.1.30 — ACTUAL needle at startup

- Refresh the white needle once after the first valid measurement at startup or after loss of feedback, including a stationary 0° reading.
- Show an explicit position warning while waiting for valid controller measurements. Keep stale data distinct from a measured zero.

## v0.1.29 — Independent measured feedback and controller link

- The Knob keeps controller link, measured ACTUAL and external TARGET independent. The paired Yaesu application reports unavailable feedback without submitting a position. Stale ACTUAL is identified on the dial and dashboard.
- The existing one-second position query and external-target notification remain active through WSJT-X silence. GO and PARK require fresh measured feedback, and STOP remains available.

## v0.1.28 — External target validity and retention

- Show an unavailable target until the first valid external or explicit operator selection. An explicitly selected 0° remains valid on both displays.
- Keep the selected target and pending GO pulse independent of position and connection changes. Expose read-only target validity, revision and packet counts.

## v0.1.27 — External azimuth notification

- Show a distinct external target on the knob and dashboard and pulse GO green at 1 Hz until an explicit GO or STOP is successfully sent. Keep measured ACTUAL independent of target messages.
- Use a separate informational datagram from the Yaesu controller. Repeated targets leave the selection and indication unchanged. Retain the private DK1AJ Natural Earth map in the single signed non-erase Knob package.

## v0.1.26 — Full HD browser-window fix

- ORDER #039.3 confirmed that the installed v0.1.25 still served the original dashboard media query. Fit Full HD to the desktop browser window from 720 CSS pixels and keep the exact 800 × 480 and 1920 × 1080 presets at their reference sizes.
- Use a distinct firmware version for the corrected private DK1AJ package. Preserve the browser preference, the top-left origin and the existing station map and command paths.

## v0.1.25 candidate

- ORDER #039.2 designates a single private installation package and requires the verified DK1AJ QTH map for release builds. The public example remains a standalone SVG.
- Fit the Full HD grid to desktop browser windows with reduced viewport height. Verify windowed switching alongside the exact 800 × 480 and 1920 × 1080 presets in the signed private package.

- Add a browser-persisted 800 × 480 / 1920 × 1080 dashboard selector and an independent Full HD layout. Preserve Compact as the default and keep the controls available on smaller screens.
- Serve a gzipped Natural Earth SVG from primary flash. Add prefix and distance-ring controls, short and reciprocal bearing overlays, and an adjustable illustrative beam sector.
- Include the public example, redistributable source and a local QTH generator. The ORDER #039 supplement uses the Natural Earth land and boundary-line originals, with standalone dark and light SVG palettes. The operator's confirmed antenna coordinate pair is used for the private station variant. [Verification record](docs/rotor/beam-map-v025.md)

## v0.1.24 — Transparent Beam Map and display recovery

- Embed the operator's transparent PNG and preserve its colors and north-up projection. Show Map on first visit, remember the browser view and decode the image independently of the SVG layer. Report a missing file or transfer failure while keeping Compass available.
- Document the local map directory and verify both firmware configurations, production HTTP handling, signed image resources and the RSA-3072 non-erase package. See the [verification record](docs/rotor/beam-map-v024.md).

## ORDER #038 — v0.1.23 AFU Beam Map candidate

- Added Compass and Map in the existing Premium Liquid Glass dashboard. The north-up map is served from primary flash with credit to Tom (NS6T). Both themes share ACTUAL, TARGET and the existing controls. The map shows all ten favorites, including coincident headings.
- Verified the signed ESP32-S3 non-erase package, both themes, mobile layout and offline regressions. See the [verification and redistribution record](docs/rotor/order038-afu-beam-map.md).

## ORDER #037 — v0.1.22 Premium Liquid Glass primary candidate

- Embedded the Premium Liquid Glass Dashboard and CONFIG in the SD-free primary. The desktop dashboard is fixed at 800 × 480 at the viewport origin. Both themes, ten favorites and the 360 × 360 physical interface are preserved.
- Built with ESP-IDF 5.5.5 and verified the RSA-3072 signature and non-erase Flasher package. Companion v0.1.0 and the separate Yaesu controller firmware are preserved. Physical installation is pending. See the [build and package verification](docs/rotor/order037-firmware-build.md).

## ORDER #035 extension — v0.1.21 SD-free primary candidate

- Moved the Rotor-Knob build to its internal NVS settings path. Removed card startup, card management and obsolete SD warnings from the image. Existing NVS formats, WLAN profiles and rotor configuration carry forward.
- Documented the pre-upgrade transfer for units whose active settings are still on a legacy SD card. The v0.1.20 primary and v0.1.0 companion remain the accepted baseline. See the [SD-free verification record](docs/rotor/order035-sd-free.md).
- Verified the signed v0.1.21 non-erase package through the Windows Flasher simulator. The signed app was 64 KiB smaller and carried forward identical Liquid Glass resources. Later SD-free releases superseded this candidate.

## ORDER #035 — Dual-processor Windows Flasher

- Added explicit primary and companion selection to the existing Windows Flasher. The companion path uses the qualified SPI pads, signed factory app at `0x10000`, independent readback and preserved-region checks.
- Added device-specific 4 MiB backup and restore alongside the existing 16 MiB primary workflow. Preserved the previous executable and both accepted firmware packages. See the [offline verification](docs/rotor/order035-dual-processor-flasher.md).

## 2026-12-26 — ORDER #033, v0.1.20 accepted stable release

- Rotor-Knob starts networking from its WLAN profiles and keeps access point provisioning for missing or unavailable WLAN. The inherited transceiver address lookup and its retry messages are removed from the Rotor-Knob startup path.
- Serial and HTTP status distinguish WLAN association from fresh LIVE rotor feedback. DEMO remains independent. The signed release carries forward the v0.1.19 Liquid Glass pages and existing settings.
- The operator confirmed successful installation, hardware verification, startup without a transceiver, WLAN, rotor-controller connectivity, dashboard and rotor operation. ORDER #033 is closed and v0.1.20 is the stable primary baseline. See the [acceptance and test report](docs/rotor/order033-transceiver-independence.md).

## 2026-12-26 — ORDER #032, v0.1.19 Liquid Glass candidate

- Refined the production dashboard and CONFIG glass styling in both themes. Browser comparisons verified the v0.1.18 layout, fonts and controls. Captured both 800 × 480 dashboards, both CONFIG themes and a mobile dashboard using simulated data.
- Passed the browser and offline regressions and prepared the RSA-3072-signed primary non-erase package. Operator installation and visual acceptance are pending. See the [verification record](docs/rotor/order032-liquid-glass-v2.md).

## 2026-12-26 — ORDER #031, primary v0.1.18 and companion v0.1.0

- Installed the signed companion v0.1.0 application in the existing factory slot. Verified application readback, preserved flash regions, live HELLO/PING/PONG exchange with primary v0.1.18, automatic reconnection and 30 minutes of stable hardware operation. See the [implementation record](docs/rotor/order031-dual-processor.md).
- The operator accepted all 361/361 LIVE measurements, confirmed the deliberate GO and PARK commands with no unintended movement, and cancelled the original 60-minute test. ORDER #030 and ORDER #031 are closed.

## 2026-12-24 — ORDER #031, companion link investigation

- Identified the factory companion's distinct UART bit rate and framing from its verified flash backup. Confirmed the primary's expected pins and documented the signed v1.33.0 archive's compatibility and layout prerequisites. See the [investigation](docs/rotor/order031-companion-uart.md).

## 2026-12-24 — ORDER #030, v0.1.18 candidate

- Added asynchronous UART1 companion diagnostics for HELLO negotiation, heartbeat, version, latency, errors and reconnection. Read the status on the primary serial console or via the trusted-LAN JSON endpoint.
- Excluded legacy companion Bluetooth and update routes from the Rotor-Knob build. The primary retains rotor control and its existing interfaces.
- Installed the signed primary package with independent readback and matching settings storage. The dashboard, configuration, physical screen and LIVE feedback passed read-only checks. The companion handshake was not observed and reset investigation keeps hardware acceptance open. See [installation verification](docs/rotor/order030-installation.md).

## 2026-12-24 — ORDER #028, acceptance and publication of v0.1.17

- Recorded operator acceptance of Liquid Glass and integrated passwordless operation. Verified the signed package and non-erase manifest. Captured the production LVGL, web and Windows Flasher interfaces with simulated input.
- Recorded read-only heap, PSRAM and HTTP measurements from the installed release. Documented the companion UART and evaluated six offload candidates. Keep the ESP32-S3-only Rotor-Knob architecture.

## 2026-12-24 — ORDER #027, v0.1.17

- Integrated the approved Liquid Glass styling into the self-contained production dashboard and CONFIG pages. CONFIG follows the dashboard theme. The 800 × 480 layout and existing passwordless workflows carry forward from v0.1.16.
- Built and verified the signed ESP32-S3 non-erase package for operator installation and hardware acceptance.

## 2026-12-24 — ORDER #027, Liquid Glass Phase A

- Prepared an isolated web design prototype with a petrol-blue dark theme, a light theme, glass-style controls and a matching configuration page. The 800 × 480 dashboard captures and full configuration preview use simulated data. Visual approval is pending.

## 2026-12-24 — ORDER #027, Liquid Glass Phase A

- Prepared an isolated web design prototype with a petrol-blue dark theme, a light theme, glass-style controls and a matching configuration page. The 800 × 480 dashboard captures and full configuration preview use simulated data. Visual approval is pending.

## 2026-12-24 — ORDER #026, v0.1.16

- Dashboard, CONFIG, status, TARGET, GO/STOP/PARK, favorites and ordinary settings work without a web login. Critical settings, credentials, updates and recovery still require explicit administrator credentials. Refusals use HTTP 403 with an explanation.
- Preserved Wi-Fi credentials, command validation, STOP priority and replay checks. Rotor POSTs require the existing request header and the device IP or `rotor-knob.local` on the trusted LAN.
- Updated legacy discovery and diagnostics labels. Preserved DK1AJ artwork, the physical display, dashboard geometry, previous releases and credits. Prepared a signed non-erase package for operator acceptance.

## 2026-12-22 — ORDER #025.1, v0.1.15 installation and release documentation

- The operator confirmed installation of v0.1.15 and authorized GitHub release publication. Recorded the operator confirmation separately from the original signed-package build manifest and prior offline verification. Device CPU and actual heap remain NOT MEASURED.
- Updated the active README with current native 360 × 360 DK1AJ boot, rotor operating and CONFIG previews, the 800 × 480 production web dashboard with simulated telemetry, and an actual Windows Flasher GUI capture using the verified v0.1.15 package and offline simulator. The original source, accepted packages, signing reference and third-party credits are retained.
- Published the reviewed source and documentation in release commit `70450e821cc4dc51a48c9139ae8089d65c9275ac` with the annotated `v0.1.15` tag. Verified GitHub default `rotorknob`, preserved main and prior tags, exact remote artifact hashes and all five rendered README images in a fresh browser.

## 2026-12-22 — ORDER #025, v0.1.15 full-size DK1AJ boot logo

- Enlarged the original circular transparent artwork to fill the existing ring. The visible 312 × 316 contour is centered at (180,180), with a narrow gap to the ring. Removed both separate text labels as approved by the operator. Preserved original logo and ring animation timing and screen transition. The 322 × 322 generated image excludes unused transparent padding and saves 168,948 bytes compared with the full scaled canvas.
- Passed 66 native splash checks, including maximum zoom, both rotations and repeated cleanup. The native LVGL peak decreased by 712 bytes compared with v0.1.14. ESP-IDF 5.5.5 signed build passed. Only logo, splash and app descriptor objects differ. Relevant UDP/NVS, HTTP/browser, linked-resource and Flasher regressions passed. The signed `dist/Rotor-Knob-v0.1.15/` package awaits visual acceptance. See `docs/rotor/order025-logo.md`.

## 2026-12-22 — ORDER #024, v0.1.14 transparent circular DK1AJ boot logo

- Operator accepted firmware v0.1.13. Verified and preserved its source/build snapshot, all earlier release/recovery files and original opaque logo source.
- Replaced the active artwork with the complete original transparent circular DK1AJ image. Converted to 216 × 216 RGB565A8 while preserving alpha, proportions and existing splash geometry, animation, timing and screen transition. All 54 native splash checks passed, including normal/inverted preview and repeated cleanup. The host LVGL pool measurements are unchanged.
- Verified the signed ESP-IDF 5.5.5 v0.1.14 build. Only the logo and app descriptor object files changed, with 1,879 other objects byte-identical. Relevant UDP/NVS, HTTP/browser, linked-resource and Flasher regressions passed. Local signed package `dist/Rotor-Knob-v0.1.14/` awaits visual acceptance. See `docs/rotor/order024-logo.md`.

## 2026-12-22 — ORDER #023, v0.1.13 DK1AJ branding

- Preserved the operator-provided 1024 × 1024 source PNG and generated the centered 216 × 216 RGB565 DK1AJ image. Updated the boot palette and visible product names, retaining original animation, timing, transition, cleanup and hardware protections. All third-party credits and historical RF.Guru notices remain available.
- Native normal and inverted splash, full-pixel conversion, update interruption and repeat cleanup passed 48 checks. The host LVGL peak and after-transition pool usage match the previous splash. Compiled and signed v0.1.13 with the pinned ESP-IDF 5.5.5 environment. The accepted v0.1.12 package remains available. See `docs/rotor/order023-branding.md`.
- All 8,593 rotor and 11,665 clockface checks, ten component tests, six UDP tests, NVS/UDP and web regressions, 200 native CONFIG stress cycles, and 36 Flasher tests plus source and portable EXE simulation passed. Prepared `dist/Rotor-Knob-v0.1.13/` with the original layout binaries and verified all 167 baseline files. The new package awaits operator acceptance.

## 2026-12-22 — ORDER #022, Rotor-Knob project cleanup

- Verified a complete dated project backup and local/remote all-refs Git bundles before removing unused upstream components, variants, assets, test suites and old build outputs. Retained all linked Rotor-Knob code and shared dependencies, release and recovery packages, and third-party credits.
- Enabled workspace Git integration and verified the live Source Control view and diffs. The clean signed v0.1.12 build passed all retained regressions. Re-linking the retained objects in the accepted archive order reproduces the original application payload outside build metadata. The ordinary candidate has a different linker layout; the accepted release package remains unchanged. See `docs/rotor/order022-cleanup.md`.
- Published the named cleanup commit `8934d119bac9c04a552f8a4e0fca9c86e418c3b3` and verified GitHub default `rotorknob`, preserved `main` and all existing tags, and matched README, credits, preview and release metadata against GitHub.

## 2026-12-22 — v0.1.12 hardware acceptance and pre-ORDER #021 verification

- Operator confirmed installed v0.1.12 and physical acceptance. Authorized real-device read-only HTTP confirms passwordless access, exact production HTML, protected administrative routes, two independent 800 × 480 browser sessions and client-only reconnect. Internal heap returned to its pre-session value. CPU utilization is **NOT MEASURED**; the operator expressly approved Option 2 and accepted this limitation without additional instrumentation, credential access or firmware changes.
- Repeated the full affected offline test suites, corrected two asynchronous test-harness waits, and independently verified the original v0.1.11 and v0.1.12 signed release images. Updated README with native gallery and complete project attribution. The operator approved a dedicated `rotorknob` GitHub branch, v0.1.12 tag and default-branch setting while retaining the upstream main.
- Published the accepted v0.1.12 source, native previews and release metadata at the annotated `v0.1.12` tag on GitHub's new default `rotorknob` branch. Verified the remote main commit was retained and published README and release files match the local Git objects.

## 2026-12-22 — ORDER #020, Windows Flasher

- Simplified firmware installation by removing the automatic full backup and independent post-write readback. Retained the manual backup, verification, restart and complete restoration workflow. Added selectable 115200, 230400, 460800 (default) and 921600 baud. Device, manifest, layout, native esptool integrity and non-erase checks remain active.
- Rebuilt the portable Windows x64 EXE using the pinned environment. All 36 Flasher tests, source GUI and installed EXE simulation passed, including native MD5 and transfer failure handling. All 7,471 pre-existing firmware/config/release files retained their hashes.

## 2026-12-22 — ORDER #019, v0.1.12 integrated web interface

- Following operator visual approval, integrated the RotorControl-style 800 × 480 dashboard and retained the existing Rotor-Knob API, authentication boundary and physical UI. Passed native, UDP, HTTP, fresh-browser and signed-resource regressions. Prepared and verified the signed non-erase v0.1.12 package; see `docs/rotor/order019-integration.md` and its release manifest. Physical acceptance remains separately authorized.

## 2026-12-22 — ORDER #019, Phase A visual prototype

- Investigated the original Apache-2.0 RotorControl frontend, existing v0.1.11 API and controller speed semantics. Created the isolated, network-disabled HTML/CSS/SVG petrol-blue visual prototype in `docs/rotor/order019-phase-a/`. Verified seven native 800 × 480 state captures, touch targets, simulated target/favorites/commands, disconnected/stale feedback, two sessions and responsive layouts. Phase A is ready for visual approval; the production firmware version and signed images are retained.

## 2026-12-22 — ORDER #018, v0.1.11 passwordless web configuration

- Opened the dashboard, configuration page, nonsecret status, connection test, export and ordinary encoder/display/station/haptic saves without requiring web credentials. Retained Basic authentication for controller/network/mode changes, TARGET/favorites, GO/STOP/PARK, backup/restore and administration. Added explicit sign-in for protected actions and changed-field form saves. Preserved HTTP POST validation, existing Wi-Fi profiles and credential omission in downloaded configuration.
- Passed production HTTP access-boundary checks, fresh Edge profile access and anonymous save, 8,593 native LVGL checks, six UDP simulator tests and linked NVS/UDP regressions. Prepared the signed non-erase v0.1.11 release with the existing RSA key; all 110 prior distribution files, Flasher validator, 31 unit tests and frozen EXE simulation verified.

## 2026-12-21 — ORDER #016, v0.1.10 foreground needles

- Raised the ACTUAL and TARGET shafts above the existing button faces and labels, retaining the non-clickable needle geometry, colors, dynamic movement, compass/readout/pivot layering and all control callbacks and hit areas.
- Passed 4,297 native LVGL checks including foreground pixels, direct taps through needles and STOP at all 360 integer headings in both orientations; UDP and firmware/web mock tests passed. Created a native 360 × 360 foreground preview and signed non-erase v0.1.10 package. The existing Flasher validator, 31 unit tests and portable EXE simulator passed. Existing releases and the v0.1.9 tag remain intact.

## 2026-12-21 — ORDER #015, v0.1.9 baseline preservation

- Reviewed repository inputs and excluded private/local recovery and generated artifacts. Preserved the accepted manifest, checksums, XML, build scripts and documented source/SDK/lock configuration. Added byte-preserving Git EOL settings and external signature-reference selection to the build script.
- Completed a source-only rebuild in a separate candidate tree. Signed v0.1.9 reproduced all executable payload bytes, with differences only in build metadata and resulting validation/signature data. SDK, partition table, initial OTA data and dependency lock matched byte-for-byte. The existing accepted package remains the installation reference.
- Operator approved the reviewed 130-path source commit and local annotated `v0.1.9` tag. No firmware source change, hardware operation or backup deletion occurred. No remote push is included in this order.

## 2026-12-21 — ORDER #014, project consolidation

- Recorded operator-confirmed successful hardware acceptance of v0.1.9 as the current baseline. Independently revalidated all four package images and the 16 MiB device backup with its SHA-256 sidecar. Closed completed orders and historical installation/acceptance plans.
- Cancelled Antenna Bearing / DX locator functionality, Short Path, Long Path and Distance. Retained existing station metadata and controller behavior. Reconciled the project documents and scoped inherited TODOs to maintenance priorities for the accepted Rotor-Knob.
- No firmware, build, release binary, hardware or Git write was performed.

Earlier entries below record the state at their respective dates. Their installation and acceptance plans are closed by ORDER #014.

## 2026-12-21 — ORDER #012.2, v0.1.9 release package

- Prepared `dist/Rotor-Knob-v0.1.9/` from the existing signed app and byte-identical verified v0.1.8 layout binaries. Verified the manifest, SHA-256 checksums, RSA-3072 signature and non-erase flash plan. The existing Flasher validator, 31 unit tests and Windows EXE simulation passed. All previous releases were preserved.

## 2026-12-21 — ORDER #012.1, v0.1.9

- Integrated the operator's final LVGL Pro XML into the existing native LVGL 9.3 face. Applied the larger GO button, STOP/PARK/CONFIG geometry and live readout placement, retaining Montserrat typography, dynamic needles and encoder-only local TARGET. Resolved overlapping extended touch margins while preserving button callbacks.
- Passed 655/655 native LVGL checks and six UDP simulator tests. Created the native 360 × 360 approval preview and built the signed v0.1.9 firmware using ESP-IDF 5.5.5 and the existing key. No additional version increment or release-package overwrite.

## 2026-12-21 — ORDER #012, v0.1.8

- Centered GO and placed equal STOP/PARK buttons symmetrically underneath. Explicit LVGL button taps use disjoint touch areas inside the compass ring. Dragging, swiping or losing the press cancels command activation.
- Made the physical encoder the only local TARGET input. Compass, needles and background are display-only, and CONFIG favorites display the shared list for reference. Preserved CONFIG navigation and the existing web dashboard selection/editing, state, authentication and UDP protocol.
- Updated the vector reference and native previews. Passed 559/559 LVGL checks in both rotations, six UDP tests, production firmware/web mock checks, signed build and Flasher package verification. Prepared v0.1.8 with the existing non-erase plan.

## 2026-12-21 — ORDER #011.5, v0.1.7 build environment

- Recreated the pinned ESP-IDF 5.5.5 Rotor-Knob build directory and signing configuration. Preserved the complete verified SDK configuration in `sdkconfig.rotorknob` and aligned both VS Code configurations with `tools/build-rotorknob.ps1`.
- Rebuilt and verified v0.1.7 against the published image. All executable segments match the release, as do the partition table and initial OTA data. Build metadata and the resulting hashes/signature differ. The existing release packages retain their original SHA-256 values.

## 2026-12-21 — ORDER #011.4, v0.1.7

- Optimized the existing dashboard for an 800 × 480 viewport with the compass/readouts on the left, all ten favorites on the right, compact header and permanently visible manual target and GO/STOP/PARK. A responsive editor appears only when required. Compact controls retain native CSS pixel dimensions, keyboard/focus behavior and localized labels.
- Added actual browser geometry and hit-test regression for 800 × 480 and 1024 × 600, including both themes and languages, editor states and stale/offline states. Desktop 1920 × 1080 and phone portrait 390 × 844 screenshots cover both languages/themes. The old 800 × 480 page overflow was reproduced before correction.
- Existing authentication, production routes, shared state, NVS, UDP, Demo/Live and physical LVGL remain intact. Signed v0.1.7 and prepared the verified non-erase package. Physical installation requires separate authorization.

## 2026-12-21 — ORDER #011.3, v0.1.6

- Corrected production route selection for Rotor-Knob. The old `RADIO_PAGE` predicate admitted rotorknob, and its always-ready clock client caused the generic Icom resource to win at `/`. Excluded legacy radio routes and HTML resources from the rotor build and made the dedicated Rotor-Knob route authoritative.
- Verified the installed v0.1.5 identity and IP through a read-only native USB Serial/JTAG request. Added a regression of the actual page handlers, variant predicate, route registration, authentication and embedded resource bytes that fails against the old routing.
- Retained the v0.1.5 dashboard, password initialization, provisioning portal, existing configuration, display and controller semantics. Signed v0.1.6 with the existing key and prepared the non-erase package; separate installation authorization is required.

## 2026-12-21 — ORDER #011.2, v0.1.5

- Centered and enlarged Back with the CONFIG button's press-lock and extended hit-area pattern. Removed all conditional STOP controls and CONFIG STOP actions. Retained permanent dial STOP, hierarchical Back, and explicit Save/Cancel.
- Added a gzip-embedded graphical dashboard at /, retaining authenticated configuration at /config. White ACTUAL and amber TARGET needles, shortest geographic angle, manual/compass selection, ten persistent named favorites, English/German, light/dark and responsive layout. Added shared physical Rotor > Favorites selection.
- Reused the guarded rotor UDP service, NVS model and Basic authentication. Added CSRF protection, strict request validation, boot-session/command-revision replay guards and credential-free file export.
- Compiled and tested offline with pinned ESP-IDF 5.5.5. Detailed verification and installation package evidence are in STATUS.md and `dist/Rotor-Knob-v0.1.5/`. Physical installation is separately authorized.

## 2026-12-20 — CONFIG follow-up, v0.1.2

- Verified the currently running device reports v0.1.1 and the expected MAC via read-only USB serial console; operator confirmed failed CONFIG taps. Reproduced the release-coordinate defect and continuous idle redraw in the native host harness (four failed baseline assertions).
- Added a direct CONFIG LVGL click handler with an eight-pixel invisible touch margin, independent of ring gesture selection, and reduced the face redraw to changed state. Added raw/logical tap diagnostics. Preserved the approved dial geometry and all other controls.
- Displayed the compiled app descriptor version centered below connection status in muted blue-gray, layered above the needles. Updated the SVG reference and verified native 360×360 captures.
- Built and verified signed v0.1.2 (1,839,104 bytes), passed 158/158 LVGL checks, 5/5 UDP simulator regressions, NVS/UDP mock tests and unchanged frozen Windows flasher self-test. Prepared `dist/Rotor-Knob-v0.1.2/` with existing verified non-erase plan. No hardware installation, flash, commit or push.

## 2026-12-20 — ORDER #010 revision 2, v0.1.1

- Operator confirmed v0.1.0 display, touch and rotary ring. Added Rotor, Display, Station, Network and System CONFIG menus and the matching authenticated web page with shared validation, direct versioned NVS persistence, existing Wi-Fi profile reuse, DHCP/static IP selection, backup/restore and configuration file export/import.
- Added default 5° encoder step selection, configurable controller/local UDP ports, read-only AZ? test, documented controller tolerance (GO ±2.5°, PARK 0°), local Demo isolation, display options and optional haptic control. Retained the accepted dial and controller communication contract. Generation-guarded socket sends prevent queued actions being replayed after settings changes; Demo uses local simulation only.
- Passed 133/133 LVGL host checks, 5/5 UDP simulator regressions, actual firmware NVS/UDP mock tests and JavaScript syntax check. Generated 23 native simulator PNG screenshots. Built and verified RSA-3072 signed v0.1.1 (1,839,104 bytes); prepared `dist/Rotor-Knob-v0.1.1/` with the verified non-erase installation plan. Unchanged Windows flasher and simulated EXE test passed. No hardware installation, flash, commit or push.

## 2026-12-20 — ORDER #009.1 dedicated v0.1.0 installation package

- Created `dist/Rotor-Knob-v0.1.0/` from the final ORDER #008 images, regenerated the manifest with actual file sizes and hashes, and preserved the successful three-write non-erase installation plan. All four hashes match the source, including the 1,970,176-byte signed application.
- Passed the unchanged Windows flasher's package validator and complete simulated EXE GUI self-test. Updated the flasher README to identify the dedicated package. No hardware operation or change to the safety checks.

## 2026-12-20 — ORDER #009 portable Windows flasher

- Added `tools/Rotor-Knob-Flasher/` with Python/Tkinter GUI, native USB COM discovery, MAC/chip/flash/security preflight, folder and ZIP package validation, full verified backups, manifest-directed flashing, readback, full recovery, explicit device restart, progress, log export and persistent last directory.
- Retained the ORDER #008 least-destructive write plan; explicitly selectable compatible partition-table writes are supported. Blocked companion interfaces, wrong target identities, protected raw flash, unexpected offsets and full-erase manifests. Fresh backup and explicit confirmation are required before writes; disabled esptool automatic write reconnect.
- Corrected a trailing comma in `dist/rotorknob-v0.1.0-order008/manifest.json`; all four firmware image hashes remain verified.
- Built a portable PyInstaller one-file x64 Windows GUI EXE using Python 3.10.11, esptool 4.11.0 and pyserial 3.5. Passed 31/31 unit tests and the source/frozen GUI offline self-tests, including simulated actual esptool write commands. No hardware access, flash, commit or push.

## 2026-12-20 — ORDER #008 resumed, v0.1.0 installed

- Discovered the live USB Serial/JTAG port dynamically and verified the expected MAC with esptool. Confirmed ESP32-S3 rev 0.2, 16 MiB flash, 8 MiB PSRAM, security state, and matching installed partition layout.
- Saved and readback-verified a fresh 16 MiB flash backup without replacing the existing backup. Built and verified the v0.1.0 RSA-3072 signed application; installed only bootloader, initial OTA data, and application without full erase, then verified writes before reset.
- Corrected Rotor-Knob startup to exclude the companion link initializer. The first preliminary image had initialized the UART1 link; no companion update payload/write was initiated or observed. Final boot showed no companion-link startup.
- Captured and inspected `docs/rotor/previews/hardware-v0.1.0.png`; boot confirms 360×360 panel, touch, LVGL, encoder setup, and Wi-Fi connection. No rotor endpoint was configured and no rotor command was sent. Physical touch/encoder actions remain unverified.
- Existing boot-time SD/settings fault was observed and left untouched. No SD format, eFuse change, commit, or push.

## 2026-12-20 — ORDER #008 hardware preflight blocked

- PnP associated one COM12 interface with expected parent MAC `44:BD:8D:6E:43:E0`; a second COM12 entry belonged to another MAC and was not selected.
- Read-only esptool chip identification could not open COM12. Stopped before backup, firmware changes, installation, or device restart per the order's identity/recovery stop condition.
- Firmware v0.1.0 identity, update isolation, hardware verification, and fresh backup remain incomplete.

## 2026-12-19 — ORDER #006 geographic ACTUAL correction

- Fresh validated UDP AZ? geographic feedback drives the white ACTUAL value and dynamic needle; missing, invalid, or stale feedback displays `---` and hides the needle.
- TARGET remains the amber operator request; remaining angle is computed geographically. No mechanical turn count or controller/motor state is inferred.
- Installed ESP-IDF 5.5.5 alongside the preserved 6.0.3 installation and pinned this workspace to 5.5.5.
- Fixed the `rotorknob` no-radio build to omit Clock-only web alarm endpoints; the normal Clock variant remains on its original source list.
- Fixed Rotor UI compile errors by using the configured Montserrat 28 font and declaring shared text helpers before use.
- ESP-IDF 5.5.5 `esp32s3` build passed; all 5 UDP simulator tests passed. Native LVGL host rendering was unavailable because this environment lacks a host C compiler.
- Generated test-signed firmware artifacts with a temporary key scoped to `build_rotorknob`; this key is not for deployment. No flash, commit, or push.

## 2026-12-19 — ORDER #005 Rotor-Knob implementation

- Applied final `LINK OK` placement in `docs/rotor/01-face.svg`; the housing preview references the approved face.
- Added the gated `rotorknob` build variant, a dedicated UDP client on local port 12001, pure angle/freshness/parser helpers, and an LVGL face with compass scale, geographic convergence ring, target needle, geographic readout, encoder/ring target selection, and GO/STOP/PARK/CONFIG controls. ORDER #006 supersedes the initial mechanical-ACTUAL interpretation: fresh geographic AZ? is ACTUAL.
- Added a host simulator for the accepted controller's geographic query and command contract. Tests cover source-port authorization, absent/malformed position, and no movement on AZ? polling.
- Mechanical turn count, motor/controller state, and WSJT-X target source remain unavailable; the UI does not fabricate them. ORDER #006 later defines geographic UDP feedback as ACTUAL. No production controller or hardware driver was modified.
- Offline Python simulator tests pass. ESP-IDF build and LVGL host rendering could not run because their toolchain/dependencies are absent. No flash, commit, or push.

## 2026-12-19 — ORDER #004.2 face layout refinement

- Moved the 150° and 210° labels and the south cardinal at 180° inward to radius 96 while preserving their compass angles; other scale marks remain unchanged.
- Shifted GO and PARK 8 px toward centered STOP. Button dimensions remain 58 x 36 px and their touch targets remain 54 x 32 px.
- Removed the ACTUAL · GEO, TARGET · GEO, GEOGRAPHIC GAP, and BEARING · GEOGRAPHIC ONLY face text while retaining 072°, 128°, and 56° REMAINING.
- Increased both numeric values to 34 px and added clear horizontal separation between the LINK status dot and its text.
- Updated the housing preview description; its linked image displays the revised face.
- XML, unique-ID, compass-position, layer-order, control-size and housing-link checks passed. Pixel-rendered readability was unverified during this check because Inkscape was unavailable.

## 2026-12-19 — ORDER #004.1 face refinement

- Moved the LINK OK indicator fully inside the round display and removed the redundant DEMO / GEOGRAPHIC banner.
- Removed the empty station/DX locator row while retaining the geographic-only bearing note.
- Enlarged ACTUAL and TARGET values from 24 px to 30 px and adjusted their baselines for separation from the captions.
- Updated the linked housing preview description; its embedded face reference continues to use `01-face.svg`.
- Checked native-face coordinates, circle-safe bounds, XML structure, unique IDs, scale, needle, ring and control layers, and preservation of the specified controls. Raster readability was unverified during this check because Inkscape was unavailable.
- No firmware implementation, build, flash, or Git write operation was performed.

## 2026-12-19 — ORDER #004 analog rotor face design

- Added the editable 360 x 360 analog instrument concept at `docs/rotor/01-face.svg` and a Clock-style housing presentation at `docs/rotor/01-face-housing.svg`.
- Added a clockwise 5-degree scale with 30-degree majors, separate geographic ACTUAL/TARGET needles, the 072/128/56 demonstration values, explicit demo link status, a 60%-transparent blue geographic-gap arc, and GO/STOP/PARK/configuration controls.
- Kept geographic gap semantics explicit; green is reserved for verified tolerance and gray for unavailable feedback. No extra horizontal progress bar or later screen-state SVGs were added.
- Updated SPEC.md, PLAN.md, STATUS.md, and DECISIONS.md. Phase 2 remains IN_PROGRESS pending operator review; Edge headless capture exits on GPU process failure and Firefox cannot launch its sandboxed tab process, so raster visual inspection remains open.
- The external functional reference image could not be retrieved; the SVG design follows the supplied written requirements and local Clock reference.
- No production firmware, builds, hardware, production controller, or Git history was changed.

## 2026-12-19 — ORDER #003 architecture baseline

- Recorded the independent Rotor-Knob firmware goal and protection of the operator-accepted Yaesu-G1000DXC-Remote controller.
- Specified the verified UDP GO, STOP, PARK, AZ? and geographic reply formats, plus the controller-side 35-second WSJT-X priority.
- Recorded that the controller listens on UDP 12000, replies on UDP 12001, authorizes GO/PARK by source IP/port, and accepts STOP before that authorization check.
- Recorded the absence of a verified LAN source for mechanical position/movement telemetry; mechanical ACTUAL must remain unavailable until an approved source exists.
- Added an EpiBeam/Clock-informed architecture, phased acceptance plan, runbook, and project-specific development skill.
- Proposed station/DX Maidenhead locator and geographic antenna-bearing presentation with explicit unavailable states. ORDER #014 subsequently cancelled the DX/bearing functionality; existing station metadata remains supported.
- Preserved previous VFO-Knob migration documentation in docs/archive/vfo-knob-migration/.
- No firmware source, build, hardware, production controller, or Git history was changed.
## 2026-12-19 — ORDER #005 Rotor-Knob implementation (continued)

- Applied final `LINK OK` placement in `docs/rotor/01-face.svg`; the housing preview references the approved face.
- Added the gated `rotorknob` build variant, a dedicated UDP client on local port 12001, pure angle/freshness/parser helpers, and an LVGL face with compass scale, geographic convergence ring, actual/target needles, ring/encoder target selection, GO/STOP/PARK/CONFIG controls.
- Added a host simulator for the accepted controller's geographic query and command contract. Its tests cover source-port authorization, absent/malformed position, and no movement on AZ? polling.
- Mechanical ACTUAL, motor/controller state, and WSJT-X target source remain unavailable; the UI does not fabricate them. No production controller or hardware driver was modified.
- Offline Python simulator tests pass. ESP-IDF build and LVGL host rendering could not run because their toolchain/dependencies are absent. No flash, commit, or push.

## 2026-12-20 — ORDER #007 final verification and flash preparation

- Installed official MSYS2 UCRT64 native host tools (Make, POSIX utilities, GCC/G++ 16.2.0) without changing global PATH; added host compatibility shims for `gmtime_r` and `strlcpy`.
- Added Rotor-Knob LVGL host-renderer target and deterministic state/touch checks; produced seven 360 x 360 diagnostic PPM captures plus PNG conversions.
- Fixed rotor-face LVGL touch event dispatch and excluded Rotor-Knob controls from the generic PTT touch path. Wrap selection and GO/STOP/PARK/CONFIG dispatch now pass in the host harness.
- Fixed LVGL line-point lifetime by using persistent mutable arrays. Renderer now passes 51/51 checks, including translucent gray/blue/green ring segments and stale-age expiration at 3000 ms. Added approved 30° numeric labels, adjusted cardinal positions, and matched remaining-readout placement; rendered the approved SVG to 360 x 360 and generated eight native host captures.
- UDP simulator tests pass 5/5. Final ESP-IDF 5.5.5 `esp32s3` build succeeds; signed app is 2,232,320 bytes and fits the 3 MiB app partition with 29% free. Image metadata, checksum, validation hash and RSA-3072 signature block 0 verify.
- Prepared `dist/rotorknob-order007/` with bootloader, partition table, OTA data and signed app, SHA-256 manifest, and preview-only PowerShell flash/recovery procedures. Flash offsets were read from generated `flasher_args.json` and checked against the decoded partition table. Script preview/hash checks passed without any hardware write.
- Original 16 MiB full-image recovery binary was verified at its existing path and SHA-256 recorded. No eFuse/security configuration, hardware, production controller, flash, commit, or push operation occurred.

## 2026-12-20 — ORDER #011 revision 3 / v0.1.3

- Recorded operator hardware acceptance of v0.1.2 and current native USB identity, Wi-Fi IP and authenticated configuration. Corrected active repository and dynamic USB/approval rules.
- Fixed LIVE polling to send exact `<PST>AZ?</PST>` framing required by controller source. Invalid replies from the verified controller clear ACTUAL, wrong-source data is rejected, and reconnect remains query-only. Verified three read-only replies from the current real controller via PC.
- Hide STOP during ordinary CONFIG; latch it through every page of a CONFIG session entered after explicit GO/PARK, including stale/reached/lost feedback and local STOP. Add immediate Dial return; preserve approved face and explicit controls.
- Added direct uppercase Maidenhead keypad, digits, clear/backspace, Save/Cancel and validation feedback, continuing to use shared NVS settings. Existing authenticated web page now exposes password change and locator validation.
- Passed 253/253 native LVGL checks, 6/6 UDP simulator tests, linked firmware NVS/UDP tests, and embedded web-page mocks. Captured and inspected native menus. Signed v0.1.3 ESP-IDF 5.5.5 package prepared and verified for the existing flasher. Device remains at v0.1.2 pending separately authorized installation and physical v0.1.3 acceptance.

## 2026-12-20 — ORDER #011.1 revision 2 / v0.1.4

- Remove the separate Dial button; Back returns to the parent category, CONFIG, then the main dial. Keep its position, size and style stable with or without the conditional STOP button. Preserve locator Save/Cancel and slightly enlarge the entries viewport.
- Correct the two-point-only ACTUAL/TARGET line rendering with filled white and amber triangular arrowheads. Use the existing pivot, colors, nominal SVG radii and control positions. Adjust head geometry to provide clearance at scale labels and the lower button row, keep controls clickable, and make coincident needles distinguishable.
- Preserve the ACTUAL validity/staleness behavior, independently selected TARGET, both encoder increments and DEMO/LIVE behavior. Add native framebuffer geometry and navigation regression checks and 360 × 360 captures across the compass, overlapping/nearby bearings and rotations.
- Passed 358/358 actual LVGL host checks, 6/6 UDP simulator tests, linked firmware NVS/UDP and embedded web regressions. Produced and visually inspected native screenshots, updated the approved SVG and its 360 × 360 raster. Built and verified RSA-3072 signed v0.1.4 with the pinned ESP-IDF v5.5.5 and unchanged partition layout. The historical `dist/Rotor-Knob-v0.1.4/` package used the Windows Flasher non-erase plan.

