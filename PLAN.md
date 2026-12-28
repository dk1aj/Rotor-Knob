# Rotor-Knob Development Plan

## Current baseline and approval

Maintain hardware-accepted Rotor-Knob v0.1.36 and companion v0.1.0 with the accepted Yaesu-G1000DXC-Remote controller. [Current status](STATUS.md#overall-status) · [Maintenance priorities](TODO.md)

ORDER #046.1 closed the release on the former `rotorknob` branch with the annotated `v0.1.36` tag. ORDER #047 established `main` as the sole branch and GitHub default after verifying a local Git bundle of the former branches and tags. Further maintenance, builds and hardware operations require a separate order. [Branch backup](RUNBOOK.md#order-047--branch-backup-and-recovery)

## ORDER #046 — PARK target reset

- **DONE.** Reset the shared TARGET on successful PARK and retained the measured ACTUAL and physical PARK indication. Focused firmware, native LVGL and loopback dashboard checks passed.
- **DONE.** Built and verified the signed v0.1.36 non-erase package. ORDER #046.1 records the operator's installation and hardware acceptance, the verified private v0.1.36 recovery copy and the retained v0.1.35 recovery package. [Acceptance](STATUS.md#order-046--park-target-reset-and-hardware-acceptance)

## Historical order plans

The following plans preserve the scope and procedures of earlier orders. The completed order register and historical evidence in STATUS.md record their disposition.

## ORDER #040.3 — Measured ACTUAL at startup

- Correlate passive Yaesu ADC reports, position queries and the first Knob responses at PARK. Verify endpoint qualification and retain the accepted calibration.
- Show an explicit unavailable position on both interfaces and recover a missed initial needle update at a stationary bearing. Verify startup, handover, reconnect, both rotations and the full dashboard matrix with simulated commands.
- Build the ESP32-S3 Knob with the pinned ESP-IDF 5.5.5 environment, `sdkconfig.rotorknob`, the private map and RSA-3072 signing. Verify and stage one private v0.1.30 non-erase candidate. Retain the installed controller and Companion.

## ORDER #040.2 — Independent Rotor Feedback & WSJT-X

- Compare the live one-second `AZ?` request cadence with the controller's passive UART log. Identify feedback loss at the controller and preserve the calibrated measurement requirements.
- Separate controller contact, position freshness and external target selection. Keep the existing poll and protect movement through WSJT-X silence and transport reconnect.
- Verify both projects offline and prepare the signed private Knob candidate and separate Yaesu application. Physical acceptance follows separately authorized installation.

## ORDER #040.1 — External azimuth bugfix

- Compare the live Knob state with actual controller position datagrams and WSJT-X inputs. Record whether the separate target feed is observable and distinguish verified packet flow from missing evidence.
- Keep an unselected target distinct from zero. Preserve a valid selection and its alert through missing or invalid position data and network reconfiguration. Keep explicit GO, STOP and PARK behavior and the measured ACTUAL path.
- Repeat native LVGL, UDP, HTTP and browser regressions. Build and verify the sole RSA-3072 v0.1.28 non-erase candidate with the private QTH map. Preserve the previous package, the Yaesu package and companion firmware.

## ORDER #040 — External azimuth notification

- Deliver a distinct informational controller UDP message, a shared mechanical TARGET and a 1 Hz GO indication on the native dial and dashboard. Preserve position feedback, explicit command paths, motor protections, the station map and companion firmware.
- Run native display, signed web resource, target transport, command, authorization, disconnection, controller safety, storage, UART and Windows Flasher checks offline.
- Build the RSA-3072 ESP32-S3 primary with ESP-IDF 5.5.5, `rotorknob`, `sdkconfig.rotorknob` and the confirmed private station SVG. Verify the single private non-erase package and archive v0.1.26. Build and verify the separate `esp32dev` controller application with its established PlatformIO environment.
- Stop after offline installation-package verification. Device installation requires operator approval.

## ORDER #035 — Dual-processor Windows Flasher

- Preserve the existing portable EXE as the recovery reference. Reuse the package, GUI, serial adapter and simulator for both explicitly selected targets.
- Keep the v0.1.20 primary non-erase plan. Implement the qualified ORDER #031 companion application-only write, ROM SPI-pad selection and readback. Verify the selected target, security state, approved layout and same-device backups.
- Build the Windows x64 EXE using the pinned Flasher dependencies. Verify AC-01 through AC-13 with the existing simulation workflows and the accepted packages. Stop for hardware authorization.

## ORDER #035 extension — SD-free operation

- Audit the internal and card-backed setting paths, legacy SD provisioning and caching, and the linked ELF. Preserve the current NVS keys and verify migration prerequisites before installing.
- Compile out card startup, card management and SD write/repair support. Retain the internal KV worker for persistent settings from LVGL, web and provisioning. Protect administration when credential storage cannot be read.
- Build and sign the next primary firmware with ESP-IDF 5.5.5 and verify the existing non-erase plan. Run the authorized offline regressions. Confirm actual startup time and runtime memory only after installation.
- Verify the original companion flash using existing evidence. Keep untested hardware operations separate from offline verification and preserve the private backups.

## ORDER #033 — Independent rotor startup and v0.1.20 (DONE)

- Confirm the v0.1.19 startup path and distinguish the legacy transceiver gate from the WLAN join and Rotor-Knob UDP feedback path. Replace only the obsolete supervisor path and misleading diagnostics.
- Verify saved-network startup with empty and obsolete radio settings, provisioning and independent dashboard and UDP behavior. Run HTTP, browser, UDP, paired UART, NVS, LVGL and Flasher regressions. Use the v0.1.19 signed web resources as the visual baseline.
- Build the ESP32-S3 `rotorknob` target with ESP-IDF 5.5.5, LVGL 9.3.0 and `sdkconfig.rotorknob` in `build_order033/idf/`. Verify the original RSA-3072 signing reference, linked resources, image integrity and non-erase package. Record physical acceptance criteria as NOT TESTED until installation.
- The operator accepted the installed firmware and hardware operation. See the [final acceptance](docs/rotor/order033-transceiver-independence.md#final-operator-acceptance).

## ORDER #032 — Liquid Glass v0.1.19

- Refine the production dashboard and CONFIG glass styling while preserving the original layout, typography, theme inheritance and event handling. Compare both themes and desktop and mobile layouts with v0.1.18 using the loopback browser fixture.
- Run browser, HTTP, UDP, UART, LVGL, NVS and Flasher regressions. Capture the five requested production views. Record timed browser work and the measurement limits separately from hardware behavior.
- Build the ESP32-S3 `rotorknob` target with ESP-IDF 5.5.5, LVGL 9.3.0 and `sdkconfig.rotorknob` in `build_order032/idf/`. Match the established RSA-3072 signing reference. Verify the signed app, embedded web resources and retained partition layout before assembling the local non-erase package. Stop at installation and visual acceptance.

## ORDER #031 — Final acceptance and publication

- Record the verified bidirectional HELLO/PING/PONG exchange, automatic reconnection and 361/361 LIVE measurements. The operator accepted the 30-minute test and cancelled the 60-minute test. Close ORDER #030 and ORDER #031.
- Document both processor roles, the UART protocol and device-specific recovery. Publish the reviewed source and documentation to `rotorknob` with the annotated `v0.1.18` and `companion-v0.1.0` tags. Verify the default branch, GitHub README, both tag targets and preserved refs.

## ORDER #030 — Diagnostic UART and signed v0.1.18 (completed)

- Reuse UART1 and the shared CRC-framed codec with a low-priority worker. Keep the three diagnostic messages and leave the existing rotor and display paths independent.
- Verify framing, absence, delayed startup, timeout, reconnection, restricted UART and HTTP operations, and affected host regressions. Compare linker resources against v0.1.17 and measure runtime memory after approved installation.
- Prepare the signed primary non-erase package. Gate installation on ORDER #029 qualification and operator approval, then check live peer identity, latency, resource deltas and stability.

## ORDER #028 — Accepted release and dual-processor investigation

- Verify the installed and signed v0.1.17 release, its non-erase plan, credits and current production previews. Record operator acceptance and close ORDERS #026 and #027.
- Publish the reviewed release commit and annotated tag on `rotorknob`. Verify the default branch, preserved refs, commit, tag and rendered README.
- Examine the companion from passive discovery and the verified archive. Use existing read-only diagnostics for available resource measurements. Evaluate offload candidates and preserve option 1 unless a measurable benefit justifies a separate order.

## Goal

ORDER #014 closed all six original development phases. Antenna Bearing, including the proposed DX locator, Short Path, Long Path and Distance functions, remains CANCELLED / NOT PLANNED. Existing station metadata remains supported.

## Principles

- Preserve the existing working hardware drivers and all applicable license notices.
- Keep the production rotor controller unchanged.
- Prefer the existing UI, settings, network provisioning, web configuration, diagnostics, and PC host harness.
- Keep control and rendering independently testable.
- Never move automatically on boot, Wi-Fi connection, reconnection, or receipt of an external target.
- Do not claim mechanical position from geographic telemetry.
- Keep scope to the accepted rotor face, known UDP interoperability, a simulator, and essential configuration. Preserve existing validated station metadata and its storage schema.

## ORDER #008 — v0.1.0 first installation

| Phase | Status | Acceptance criteria |
|---|---|---|
| 1 — Independent release identity and update isolation | DONE | Build and boot metadata report `v0.1.0`; Rotor OTA and companion update paths are excluded; RSA-3072 signature verifies; license notices retained. Final ELF has no `bt_link_init` symbol. |
| 2 — Device preflight and recovery | DONE | Dynamic USB Serial/JTAG enumeration and esptool identify MAC `44:BD:8D:6E:43:E0`, ESP32-S3 rev 0.2, 16 MiB flash, 8 MiB PSRAM and security state. Installed partition table matches package; fresh full backup is 16 MiB and readback-verified. |
| 3 — Least-destructive installation | DONE | Wrote only bootloader 0x0, OTA data 0xf000 and app 0x20000; preserved partition table, NVS, storage, coredump and OTA1. Readback verification passed before restart; no full erase. |
| 4 — Hardware acceptance | DONE | Historical v0.1.0 boot/display evidence and subsequent operator confirmations. ORDER #014 closes the system acceptance on the v0.1.9 baseline. |

Earlier in the order COM12 was unavailable. On resume, USB Serial/JTAG was enumerated by VID/PID and MAC rather than assumed by port number, then esptool verified the chip identity. A preliminary image briefly initialized the UART1 companion link; no update payload or companion write was issued. The final image excludes the link initializer and was boot-checked without a companion-link startup message. Startup also reported an existing SD/settings fault; no SD repair, format, or explicit card write was performed.

## Architecture findings

EpiBeam provides the closest interaction pattern: a compact compass face, ring selection by touch, encoder selection, and a small application state model. Its beam geometry and step/angle conversion live in vfo_core, while LVGL rendering and event handling remain in ui.c. The host LVGL harness exercises face states and touch/encoder behavior.

Clock demonstrates a stronger separation for complex drawing: clockface logic is separate from the LVGL wrapper, periodic updates are timer-driven, and its behavior has extensive host-side simulation. Rotor-Knob should follow the EpiBeam lightweight face pattern and extract only angle/target logic that benefits from pure host tests; a raster canvas like Clock is unnecessary for the initial rotor face.

The existing project also has reusable panel, touch, encoder, net_prov, webcfg, kvstore, netlog, and lvhost components. Preserve their behavior; gate Rotor-Knob-specific application code by its firmware variant rather than changing the released radio faces.

Protocol evidence: accepted controller README.md, include/azimuth_control.h, src/azimuth_control.cpp, src/pstrotator.cpp, src/rotctld.cpp, and src/ws_protocol.cpp. Reusable UI evidence: components/vfo_core/src/beam.c, components/ui/ui.c, components/ui/clockface.c, and tools/lvhost/slab.c.

## Phases and acceptance criteria

### Phase 1 — Architecture and documentation

Status: DONE.

- Record requirements, protocol, reusable components, constraints, architecture, development phases, and decision history.
- Create the project-specific skill and operator runbook.
- Acceptance: SPEC.md, PLAN.md, RUNBOOK.md, STATUS.md, DECISIONS.md, CHANGELOG.md, and .agents/skills/dk1aj-rotor-knob/SKILL.md exist in English; prior migration documents remain preserved in docs/archive/vfo-knob-migration/.

### Phase 2 — SVG face design and operator approval

Status: DONE.

- Produce an editable, original 360 x 360 face and a Clock-style housing presentation. Preserve the Shack Clock palette and license notices.
- Keep face layers independently addressable; expose full clockwise compass scale, demonstration bearings, geographic-only difference ring, labeled readouts, and GO/STOP/PARK/configuration controls.
- Acceptance: SVG files parse as XML; IDs are unique; 72 five-degree ticks include major marks at 30-degree intervals; geographic demo geometry agrees with 072/128/56; ring is behind the scale and has 40% opacity (60% transparency); needles are foreground and share the pivot; STOP is visible; no content calls the arc mechanical travel. Native and housing previews are rendered and visually checked at the target sizes. Operator approves `docs/rotor/01-face.svg` before any additional screen states are designed.

### Phase 3 — Host protocol model and simulator

Status: DONE for the protocol simulator and current test set.

- Define deterministic simulator states and fixtures for the accepted controller's UDP interface.
- Implement and test GO, STOP, PARK, AZ? request/reply, packet loss, invalid payloads, and target priority scenarios without a physical controller.
- Model command delivery as unconfirmed because the existing UDP contract has no acknowledgement.
- Verified: `python -m unittest discover -s tools/rotorhost -v` now passes all 6 simulator tests (5 in the ORDER #007 baseline), including exact query framing, malformed/missing position and source authorization. The controller's 35-second WSJT-X priority is preserved by sending only explicit GO/PARK; no verified target feed exists for a Rotor-Knob-side WS-priority simulation.

### Phase 4 — Rotor core and LVGL host face

Status: DONE. Native host rendering became available under ORDER #007. The accepted v0.1.9 build passed 655/655 LVGL checks under ORDER #012.1.

- Implement a small pure rotor presentation/state layer and the 360 x 360 face using the existing LVGL host harness.
- The accepted physical encoder alone selects 0 through 450 degrees. Ring, needles and background are display-only, superseding the earlier ring-touch selection. The authenticated web controls retain TARGET and favorites selection.
- Keep STOP visible throughout motion states. Show fresh UDP geographic feedback as ACTUAL; use `---` and hide its needle on missing, invalid, or stale data. Do not imply mechanical turn count or motor/controller state.
- Historical: the initial firmware build preceded the native host compiler installation. Subsequent ORDER #007 native rendering, ORDER #011 host regression and v0.1.2 operator hardware acceptance supersede that limitation.

### Phase 5 — Firmware integration and configuration

Status: DONE. ESP-IDF 5.5.5 integration, signed builds, shared persistent configuration and native host/UDP regressions are verified. Physical acceptance of the current v0.1.9 baseline is complete.

- Add the Rotor-Knob firmware variant and integrate the new face and UDP client with the existing persistent controller endpoint, web configuration, and diagnostics patterns.
- Keep GO/STOP/PARK explicit and preserve controller-side WS target priority.
- Use fresh AZ? geographic feedback as ACTUAL; do not claim mechanical turn count or controller/motor state from that value.
- The ST77916/SH8601 documentation conflict remains a historical hardware-identification issue. Resolve it if a future board or driver change requires exact panel identification. The existing display path is operator accepted.
- Verified: `VFO_RADIO=rotorknob`, target `esp32s3`, build directory `build_rotorknob`; fresh feedback updates white ACTUAL and its needle, while unavailable/stale feedback clears and hides them. This is source/build evidence, not hardware evidence.
- v0.1.3 verified persistence, diagnostics, reconnection and stale handling offline. Subsequent versions culminated in the operator-accepted v0.1.9 baseline. The production controller and hardware drivers were preserved.

### Phase 6 — System verification and operator acceptance

Status: DONE under ORDER #014. The operator confirms successful v0.1.9 hardware acceptance. ORDER #012.1 and #012.2 verify the signed image, 655 native LVGL checks, six UDP simulator tests and 31 Flasher unit tests plus the frozen executable simulation. Earlier version-specific verification records below are historical.

- Verified: ESP-IDF 5.5.5 build succeeds; 5 UDP simulator tests pass; firmware artifacts and byte sizes are recorded in STATUS.md/tooling.md.
- Native host requirements: POSIX shell, make, findutils, coreutils, GCC/G++, and the checked-out LVGL 9.3 sources. These are installed project-host tools in MSYS2 UCRT64. Capture output is 360 x 360 PPM, converted to PNG for review.
- ORDER #007 host run: 51/51 checks pass, covering the 072°/128° needles, translucent gray/blue/green 36-segment indicator, 0..450 encoder bounds, explicit controls, unavailable/stale states, exact 3-second freshness expiry, angle wrap, reconnect query-only behavior and STOP accessibility. Native captures are 360 x 360 PPM/PNG. `approved-svg-360.png` provides a rendered 360 x 360 comparison reference.
- Persistent RSA-3072 OTA signing key is stored outside Git under user LocalAppData; only the operator and isolated build account have ACL access. The final image has one valid v2 signature block.
- Final build succeeds. Metadata identifies image v1, entry point `0x403761f4`, seven segments and valid checksum/hash. `flasher_args.json` and decoded binary partition table agree on bootloader 0x0, partition 0x8000, otadata 0xf000, app 0x20000.
- Package `dist/rotorknob-order007/` contains required binaries, manifest, and preview-only PowerShell flash and full-image recovery scripts. Both scripts verified hashes and printed commands without executing them.
- Test with the production controller in a non-moving or otherwise operator-approved setup before any live movement.
- Acceptance is complete for v0.1.9. Historical version-specific installations and acceptance tests are superseded by this baseline. Individual measurements and live-device readback logs not present in the record remain unverified details rather than release blockers.

## Dependencies and risks

- Mechanical turn count and controller state are not available in the verified UDP response, but ORDER #006 defines ACTUAL as its geographic azimuth. Controller-side WS locator/target data is also not verified as available to Rotor-Knob.
- The accepted controller reports its mechanical value over USB serial diagnostics, but a network bridge is not currently part of either project's verified interface.
- The existing board pin map comment conflicts with the SH8601 panel implementation.
- Encoder selection of the mechanical overlap must remain explicit and understandable; geographic 0 degrees and mechanical 360 degrees are not interchangeable values.
- UDP send success does not prove command receipt or acceptance.
- A PC simulator cannot prove real electrical compatibility or movement safety.

## Historical ORDER #015 approval boundary

ORDER #015 authorized inventory, source-baseline preparation, documentation and an isolated build verification. The operator separately approved the reviewed local commit and v0.1.9 tag.

## ORDER #009 — Standalone Windows flasher

Status: DONE. Delivered and tested offline; the accepted v0.1.9 package and matching device backup are recorded under ORDER #014.

- Goal: portable Windows x64 `tools/Rotor-Knob-Flasher/Rotor-Knob-Flasher.exe`, Python/Tkinter, pyserial, esptool, source, README, repeatable build and offline tests.
- Prerequisites: Windows x64 Python 3.10/Tkinter, project-local virtual environment, pinned esptool 4.11.0, pyserial 3.5 and PyInstaller 6.19.0; use the verified ORDER #008 manifest, target MAC and recovery hashes. Build writes only the tool directory and temporary files. No ESP-IDF firmware build is required.
- Tasks: implement dynamic port selection and live identity/security preflight, safe directory/ZIP validation, full backup and restore, manifest-scoped writes and readback, explicit reset, asynchronous progress/logging and persistent directory; package one-file EXE; run simulated success and failure tests plus frozen GUI smoke test.
- Risks and acceptance: reject the companion USB interface, wrong MAC/chip/flash size, protected raw flash, unexpected offsets and invalid hashes; preserve existing backups and independently verify a new full backup before destructive writes. Verify all GUI operations offline and the final PE x64 artifact. Full-erase manifests are blocked; the verified v0.1.0 installation preserves the matching partition table. Any real-device test requires separate approval.
- Approval: ORDER #009 approves implementation, tool installation, application compilation and offline testing. No development hardware access, automatic flashing, Git commit or push.

## ORDER #009.1 — Dedicated v0.1.0 installation package

Status: DONE. Historical package delivery and verification are recorded in STATUS.md.

- Create `dist/Rotor-Knob-v0.1.0/` from the exact final ORDER #008 binaries. Recompute file sizes and SHA-256 digests and retain the successful non-erase three-write installation plan. Verify with the unchanged Windows flasher offline. Preserve the earlier packages and existing safety checks. No hardware installation or firmware build is authorized.

## ORDER #010 revision 2 — Persistent configuration and v0.1.1

Status: DONE. The implemented configuration and subsequent CONFIG correction are recorded in STATUS.md and CHANGELOG.md.

- Operator confirmed v0.1.0 display, touch and rotary-ring operation. Implement five CONFIG categories and the authenticated matching web settings with validated shared state and persistent backup/restore. Reuse existing brightness, rotation, screensaver, Wi-Fi, NVS and haptic components.
- Preserve the approved face, read-only AZ? queries, explicit GO/STOP/PARK, default ports and local ring tolerance. Document the controller's actual published tolerance. Isolate Demo at the socket send guard and invalidate pending commands when settings change.
- Build environment: pinned ESP-IDF 5.5.5, ESP32-S3, `VFO_RADIO=rotorknob`, existing isolated `build_rotorknob/sdkconfig`, persistent ORDER #007 RSA-3072 signing key. Build with `tools/activate-idf-5.5.5.ps1` and `ninja -C build_rotorknob -j8`; output signed application, bootloader, partition table, OTA data and build logs. Generate `dist/Rotor-Knob-v0.1.1/` with the verified ORDER #008 three-write plan and four image digests.
- Acceptance: simulate NVS persistence, invalid values, backup/restore and commit failure; exercise actual UDP task with simulated socket responses and no real communication; run UDP regressions and LVGL menu/face/saver checks with native captures. Verify image metadata, signature, partition layout, package and frozen Windows flasher offline.
- Approval: implementation, build, offline testing and package preparation only. Hardware flash, production controller modification, commit and push remain outside this order.

## CONFIG follow-up — v0.1.2

Status: DONE. Operator acceptance of the corrected CONFIG baseline was recorded in ORDER #011.

- Read installed version/MAC and collect serial diagnostics during requested CONFIG interaction. Investigate actual hitbox, LVGL event routing, rotation and needle layering. Reproduce failures offline before correction. Add the actual compiled version label below connection status without redesigning the main face, update SVG, verify at 360×360.
- Build the pinned ESP-IDF 5.5.5 ESP32-S3 `rotorknob` variant in the existing isolated `build_rotorknob/sdkconfig` using the persistent signing key and new patch release v0.1.2. Produce an independently hashed and signature-verified package with the existing non-erase layout and pass the Windows flasher offline validator.
- Approval: read-only native USB serial diagnostics, source correction, build, offline testing and package preparation. Physical installation remains separately authorized; no real rotor commands.

## ORDER #011 revision 3 — v0.1.3

- DONE: Record v0.1.2 operator acceptance; identify current device by native USB VID/PID, MAC and firmware; verify current web address, user-authenticated configuration and read-only controller connectivity; reconcile active project rules.
- DONE: Compare exact controller implementation and reproduce the old query mismatch in the linked actual UDP host test. Correct query framing and invalid-response handling. Retain all explicit control and Demo guards.
- DONE: Correct CONFIG session STOP visibility, direct Dial navigation, dedicated locator editor, and authenticated web password change. Reuse shared validated NVS generation.
- DONE: Native 360 × 360 host checks and screenshots, UDP simulator, linked NVS/UDP tests and embedded web mock. Inspect captures for readable labels and control accessibility.
- DONE: Compile signed v0.1.3 using ESP-IDF 5.5.5, ESP32-S3, VFO_RADIO=rotorknob, existing build_rotorknob/sdkconfig and established external key. Expected and delivered outputs: signed application, bootloader, partition table, OTA data, build/test logs, manifest and verified non-erase package.
- DONE: The historical v0.1.3 acceptance plan is closed by the operator-accepted v0.1.9 baseline.
- Feature disposition under ORDER #014: Antenna Bearing is CANCELLED / NOT PLANNED.

## ORDER #011.1 revision 2 — v0.1.4

- DONE: Inspect actual LVGL geometry against the approved SVG and confirm the missing-arrowhead defect. Keep the approved dial, touch controls and the existing 1°/5° encoder behavior.
- DONE: Remove Dial and keep fixed-position Back throughout CONFIG; preserve Save/Cancel and session-latched STOP. Increase configuration viewport by six pixels.
- DONE: Add filled white/amber arrowheads with bounded drawing areas, shared pivot, label/control clearance and readable coincident bearings. Capture the eight specified compass headings, difficult lower-control angles, 072°/128°, coincident/nearby headings, missing ACTUAL and the inverted display configuration at 360 × 360.
- DONE: Native LVGL host 358/358, UDP simulator 6/6, linked configuration/NVS/UDP and web regressions pass. ESP-IDF 5.5.5, ESP32-S3, rotorknob, existing build_rotorknob/sdkconfig and established external RSA-3072 key build and signature verified. Deliver signed image, metadata, checksums, 44 native screenshots and `dist/Rotor-Knob-v0.1.4/` with the verified non-erase plan.
- DONE: Historical v0.1.4 installation and acceptance planning is closed by acceptance of v0.1.9.
- Approval: all scoped source, rendering, build/signing, document and offline test activities. Installation and physical acceptance are separately authorized.

## ORDER #011.2 — v0.1.5

- DONE: Inspect v0.1.4 source, CONFIG hit testing, accepted protocol and upstream Apache-2.0 revision. Center and enlarge Back using the proven CONFIG event pattern. Remove conditional CONFIG STOP and preserve the main dial, Save/Cancel and hierarchical navigation.
- DONE: Add the compressed local dashboard and authenticated, CSRF-protected API with one TARGET, shared validated configuration, ten persistent favorites, explicit motion actions and stale/reconnect protection. Add the physical Rotor > Favorites selector.
- DONE: LVGL 364/364, UDP 6/6, NVS, production HTTP handler and dual-session Edge tests passed. Reviewed 14 CONFIG captures, 45 native captures in total, seven browser captures. Measured compressed payload, image and linker resource usage. ESP-IDF 5.5.5 signed build, signature and checksums, unchanged layout and Windows flasher offline package validator and GUI simulation passed. The original historical flasher fixture directories are absent; all 31 unchanged unit tests passed using isolated synthetic plan fixtures derived from the verified v0.1.5 images.
- DONE: Historical v0.1.5 acceptance is closed by the accepted v0.1.9 baseline. Long-duration resource/latency measurements remain a separate optional maintenance task.
- Feature disposition under ORDER #014: Antenna Bearing, DX locator functionality, Short Path, Long Path and Distance are CANCELLED / NOT PLANNED. Existing station settings remain supported.

## ORDER #011.3 — v0.1.6 routing hotfix

- DONE: Verify installed Rotor-Knob v0.1.5 identity with read-only native USB Serial/JTAG and authentication challenge at its reported IP. Inspect the actual v0.1.5 compile flags, production routing, clock-client readiness, ELF resource symbols and root-handler disassembly.
- DONE: Reproduce the old root response in the host harness using the actual production page handlers, route registration and web resource bytes. Fix variant selection, remove legacy page resources and bump version to v0.1.6. Preserve password initialization and captive portal.
- DONE: Corrected production route/auth/resource regression, linked ELF and signed image verification, LVGL 364/364, UDP simulator 6/6, NVS/UDP, HTTP/API/configuration and browser regressions pass. Windows Flasher validator and frozen GUI simulator pass, with 31/31 unit tests using reconstructed isolated plan fixtures. Signed ESP-IDF 5.5.5 target esp32s3, rotorknob, existing sdkconfig and persistent RSA-3072 key. Signed image, unchanged layout files, manifest and checksums delivered in `dist/Rotor-Knob-v0.1.6/`.
- DONE: Operator subsequently confirmed v0.1.6 firmware and web interface operation in ORDER #011.4. Current acceptance is v0.1.9.

## ORDER #011.4 — v0.1.7 compact 800 × 480 dashboard

- DONE: Record operator confirmation of installed and operational v0.1.6. Reproduce old layout overflow at 800 × 480 (document height 1,410px), inspect current dashboard and preserve its existing JS/state/API pathways.
- DONE: Responsive header and controls, 288px compass at 800 × 480, three compact readouts, two columns × five favorites with flexible rows, localized compact edit control and inline editor. Verify four language/theme combinations with editor open/closed at 800 × 480, 1024 × 600, 1920 × 1080 and 390 × 844 portrait. Capture screenshots and inspect.
- DONE: Offline Rotor-Knob regressions and production HTTP/ELF resource checks, signed build with ESP-IDF 5.5.5/ESP32-S3/rotorknob and established key, non-erase package and Flasher compatibility. Evidence is retained in `dist/Rotor-Knob-v0.1.7/manifest.json` and its checksums.
- DONE: The historical v0.1.7 target-browser/device acceptance plan is closed under the operator-accepted v0.1.9 baseline. The compact dashboard remains in the accepted firmware.

## ORDER #011.5 — Build environment recovery (v0.1.7)

- DONE: Inspect the existing ESP-IDF installations, build configuration and published release metadata; verify the established signing key against v0.1.7.
- DONE: Recovered a reproducible ESP-IDF 5.5.5 / ESP32-S3 / rotorknob environment, full persistent `sdkconfig.rotorknob`, PowerShell activation and build script, and matching VS Code settings. Regenerated CMake and SDK configuration in `build_rotorknob`. Recreating SDK configuration using the IDE-equivalent command yielded identical bytes.
- DONE: Clean compilation and second signed build of v0.1.7 passed. Executable segments and application payload match the published image except build metadata, partition/OTA images match byte for byte, and all 71 existing package files retain their original SHA-256. Evidence in `STATUS.md` and `build_rotorknob/order0115-verification.log`. Both installed toolchains and existing releases remain available.

## ORDER #012 — Physical dial correction (v0.1.8)

- DONE: Inspect release v0.1.7 and the existing LVGL dial, command dispatch, CONFIG favorites and host harness. Operator clarified STOP visibility on the main dial and the encoder-only local TARGET policy, with CONFIG navigation retained.
- DONE: Center GO and place symmetric STOP/PARK below it. Use the actual disjoint LVGL command click rectangles and cancel swiped, wandering or lost presses. Remove local compass and favorite touch selection. Update SVG and native rendering. Preserve shared web state, routes, controller protocol and hardware drivers.
- DONE: Run 559/559 native LVGL checks, six UDP simulator regressions, linked production firmware NVS/UDP and web handler mock checks, inspect captures in both display orientations, and verify exact web resource equality. Build v0.1.8 with the recovered ESP-IDF 5.5.5 / ESP32-S3 / rotorknob configuration and established signing key. Signed image and new non-erase package verified, including existing Flasher validator and simulator.
- DONE: Historical v0.1.8 dial acceptance planning is superseded by the operator-accepted v0.1.9 final layout.

## ORDER #012.1 — LVGL Pro layout integration (v0.1.9)

- DONE: Compare the operator-confirmed final XML against the existing native LVGL widgets. Transfer static layout properties while preserving the dynamic rendering and callbacks. Validate effective touch-area disjointness with overlapping margins near CONFIG.
- DONE: Run 655 native LVGL checks and six UDP simulator tests, generate the 360 × 360 approval preview, build and verify signed v0.1.9 with retained LVGL 9.3.0 and ESP-IDF 5.5.5. Verify the SDK, partition table, OTA data and existing release files are preserved. Record the workflow in RUNBOOK.md.
- DONE: The operator confirms v0.1.9 hardware acceptance in ORDER #014; no separate preview approval remains outstanding.

## ORDER #012.2 — Release package v0.1.9

- DONE: Package the existing signed v0.1.9 application and verified v0.1.8 layout images with the established manifest, SHA-256 checksums and licensing files. Verify signature, version, layout, all existing release file hashes and non-erase Flasher compatibility using 31 unit tests and the existing EXE simulation. No source changes or rebuild.
- DONE: The operator confirms successful physical v0.1.9 acceptance under ORDER #014. The matching device backup is independently hash-verified.

## ORDER #014 — Project consolidation

- DONE: Establish v0.1.9 as the accepted baseline, close the completed implementation, packaging and acceptance orders, and cancel Antenna Bearing / DX bearing functionality.
- DONE: Reconcile the current requirements, release history, runbook, decision history and TODO review. All four package images and the 16 MiB device backup match their recorded SHA-256 values.
- Current maintenance priorities and their evidence are in `TODO.md`. No firmware feature or defect is blocking the accepted baseline. Further work requires a separately approved order.

## ORDER #015 — Baseline preservation

- DONE: Inventory tracked, untracked and ignored paths. Preserve required Rotor-Knob sources and build scripts, project configuration and documentation, plus the accepted metadata/XML reference. Exclude credentials, device backups, release binaries and disposable artifacts through repository ignore rules.
- DONE: Independent source-only rebuild with ESP-IDF 5.5.5, locked components and existing RSA-3072 key passed. Generated SDK, layout images and executable payload reproduce the accepted release. Differences are confined to build metadata and resulting checksum/hash/signature. Production web image verification passed.
- DONE: Operator explicitly approved the reviewed 130-path local source commit and annotated tag `v0.1.9`. No push is included in this order.

## ORDER #016 — Foreground needles (v0.1.10)

- DONE: Reorder the ACTUAL/TARGET shafts above existing controls, preserving all other geometry, styling, movement, button hitboxes/callbacks and display-only needle input behavior. Bump only the independent Rotor-Knob release version to v0.1.10.
- DONE: Pass 4,297 native LVGL checks, six UDP simulator tests and linked firmware NVS/UDP/web regressions. Confirm drawn foreground pixels and actual STOP input search for all integer coincident bearings in both rotations. Generate the 360 × 360 foreground preview.
- DONE: Build and verify signed v0.1.10 with ESP-IDF 5.5.5 and LVGL 9.3.0. Prepare the verified non-erase release using prior layout binaries. Existing Flasher validator, 31 unit tests and frozen EXE simulation pass. Preserve all earlier release files and the v0.1.9 tag.
- The standalone v0.1.10 acceptance gate was superseded by v0.1.12 hardware acceptance. ORDER #018 records the cancellation of the outstanding v0.1.10 stability measurement.

## ORDER #018 — Passwordless web configuration (v0.1.11)

- DONE: Investigate `authorized()`, `deny()`, `pw_forced()`, `REQUIRE_AUTH`, route registration and both embedded pages. Identify the Basic challenge and the forced default-password gate. Preserve the v0.1.10 signed package and hash all previous distribution files.
- DONE: Gate changes by `VFO_RADIO_ROTORKNOB`; open ordinary page/read/test/export saves and keep a server-side allowlist for anonymous field edits. Preserve protected actions and reject mixed unauthenticated writes atomically. Keep Wi-Fi data in its existing store. Make browser sign-in explicit for protected operations and document the permission boundary.
- DONE: Linked production HTTP, fresh Edge browser and dashboard regressions, 8,593 native LVGL checks, six UDP simulator tests, NVS/UDP and signed-resource verification passed with the existing ESP-IDF 5.5.5 configuration and persistent key. Prepared and independently verified `dist/Rotor-Knob-v0.1.11/` with the non-erase plan. All 110 previous distribution-file hashes, the Flasher validator, 31 unit tests and frozen EXE simulation passed.
- DONE: The operator accepted v0.1.12, which includes v0.1.11's passwordless behavior. Real and fresh-browser GET checks verify that behavior. The standalone v0.1.11 package remains signed and verified. The operator cancelled the outstanding v0.1.10 stability measurement on 2026-12-22.

## ORDER #019 — RotorControl web interface, 800 × 480

- DONE: Phase A investigation. Review the current v0.1.11 signed offline baseline and operator-accepted v0.1.9 hardware baseline, actual HTTP/UDP APIs, upstream original screenshot/frontend/CSS/license, and existing resource evidence. Determine that speed and multi-user locking have no supported web command, while ten favorites are already implemented. Preserve geographic ACTUAL semantics.
- DONE: Phase A isolated prototype in `docs/rotor/order019-phase-a/prototype.html`. Compare the petrol panels, compass SVG and yellow controls with the licensed reference. Test all seven simulated states at native 800 × 480, touch targets, stale feedback, explicit local commands, target/favorite edits, reconnect without replay, repeated loads and independent tabs. Capture screenshots and document design, resource estimates and limitations in `report.md`. Verify all 134 sampled production source/build-input and distribution file hashes matched.
- DONE: Phase B. Operator explicitly approved the visual prototype on 2026-12-22. Integrated the approved style and SVG geometry into the existing embedded dashboard, reusing the v0.1.11 same-origin GET/POST flow, selection, authorization, command and favorite revision checks. The production config/portal, network and physical UI source remain the previous baseline.
- DONE: Phase C passed the LVGL, UDP, HTTP, browser, memory and Flasher regressions. Signed and independently verified the v0.1.12 non-erase package using ESP-IDF 5.5.5, LVGL 9.3 and the existing RSA-3072 key. The operator subsequently confirmed physical acceptance. Authorized read-only real-device HTTP, heap, two independent browser sessions and client-only recovery passed. CPU utilization is **NOT MEASURED**; the operator approved acceptance with this measurement limitation (Option 2). Additional instrumentation, credential access and firmware changes are excluded. See `docs/rotor/order019-integration.md`.

## ORDER #020 — Windows Flasher simplification

- DONE: Examine the current `Operations.flash`, GUI, backend, pinned esptool writer and regression tests using CodeGraph and RTK. Preserve the existing EXE and hash the firmware/release baseline.
- DONE: Remove automatic installation backup and post-write independent readback. Retain the manual actions, full restore and restart, target and manifest validation, native integrity checks and non-erase plan. Add the four selectable transfer rates and default 460800 baud.
- DONE: Run 36 unit tests, source GUI and portable Windows EXE self-tests with simulated devices, including transfer failure and no false success. Build with the installed pinned PyInstaller environment and verify the installed executable. Confirm all 7,471 pre-existing firmware/config/release files retain their hashes.
- DONE: Update README, RUNBOOK and project evidence. Physical installation remains separately authorized.

## Pre-ORDER #021 — review and GitHub publication

- DONE: Check original order requirements and all operator approvals; repeat offline regressions and explicitly authorized read-only real-device checks. All agreed implementation and acceptance gates for #018, #019 and #020 are complete. Preserve the signed v0.1.11/v0.1.12 packages, accepted v0.1.12 source, preview images and third-party credits.
- DONE: Published the accepted source, tests, curated previews and release metadata on the separately approved GitHub `rotorknob` branch with the v0.1.12 annotated tag at `625a4752f89a1ded23f8724ec56314f6d158a6cf`. Verified remote `main` remains at `c9337ea51a8f6313bc167c52fb056c573422aca3`, GitHub default is `rotorknob`, and the remote README, native dashboard image and release metadata match the local Git objects. Excluded local keys, device backups, build artifacts and the uncompleted stability-monitor tool.

## ORDER #022 — project cleanup and synchronization

- DONE: Complete dated project backup and all-refs Git bundle outside the active repository, independently verified before any deletion. Preserve original release and recovery artifacts.
- DONE: Analyze CMake, Kconfig, SDK lock, compiler depfiles and allocated sections in the accepted ELF/map. Remove excluded clients and unlinked components, unused assets and obsolete variant configurations, tests and docs. Preserve the actual linked and shared source, relevant regressions and recovery tooling.
- DONE: Clean ESP-IDF 5.5.5 signed build, retained regression suites, and exact normalized payload comparison using the accepted archive order. Investigated the ordinary linker layout change. VS Code Source Control and diffs verified. Preserve v0.1.12 version, original package and hardware acceptance.
- DONE: Reviewed all changed paths, verified recovery inventory and credential exclusion, and published the named cleanup commit `8934d119bac9c04a552f8a4e0fca9c86e418c3b3` on `rotorknob`. Verified remote default branch, main, all other refs and selected documentation/preview blob hashes. Record evidence in the documentation-only follow-up.

## ORDER #023 — DK1AJ branding (v0.1.13)

- DONE: Inspect the original splash call path, rotation, animation, memory ownership, conversion and visible branding. Preserve source PNG and earlier release/recovery hashes.
- DONE: Generate centered RGB565 artwork, update the splash palette and names, retain the original timing and transitions. Capture native previews and verify the full decoded image, both rotations, update interruption and repeated cleanup.
- DONE: Retained regression suites passed, signed ESP-IDF 5.5.5 build checked, embedded resources and 167 original files verified, v0.1.13 non-erase package prepared and source/portable Flasher verified with the candidate.
- DONE: The operator expressly accepted firmware v0.1.13 in ORDER #024. Publication requires separate approval.

## ORDER #024 — transparent circular DK1AJ logo (v0.1.14)

- DONE: Locate the provided PNG, verify the v0.1.13 source/build snapshot, preserve prior release/recovery files and retain the previous logo source.
- DONE: Convert the complete original RGBA image at the accepted centered 216 × 216 size, preserving alpha, proportions and colors within RGB565 quantization. Preserve the existing splash, animation and timing exactly. Generate normal and inverted native previews and verify transparent pixels, transitions and allocator cleanup.
- DONE: Verify signed build, exact scope and compatibility, finalize local v0.1.14 package, verify the existing Flasher and document results.
- DONE: The operator requested the enlarged artwork in ORDER #025 using the signed v0.1.14 build as its baseline. The v0.1.14 package and source are preserved.

## ORDER #025 — full-size DK1AJ boot logo (v0.1.15)

- DONE: Verify and preserve the v0.1.14 source, build and existing packages. Determine the real alpha boundary and inner sweep radius. The operator explicitly approved removal of the two prior text labels.
- DONE: Fit the complete visible circular artwork using its alpha extent, center it on the sweep, trim only visually transparent padding from the generated RGB565A8 image, and keep the original animation and transition. Capture both native orientations and verify ring pixels at rest and maximum zoom. Verify allocator cleanup.
- DONE: Signed v0.1.15, ran affected regressions, verified unchanged firmware objects and previous packages, finalized installation package and documentation.
- DONE: The operator confirmed installation of v0.1.15 and authorized release publication in ORDER #025.1.

## ORDER #026 — Passwordless local rotor operation (v0.1.16)

- Review the v0.1.15 routes with CodeGraph. Update the rotor action permissions, administrative entry guard, CONFIG form, dashboard requests and legacy discovery labels. Keep the existing NVS and controller interfaces.
- Verify the actual HTTP handlers, a fresh Edge profile, multiple browser sessions, invalid requests and replay. Exercise native LVGL, production UDP/NVS, and host memory ownership.
- Build ESP-IDF 5.5.5 for ESP32-S3 with `VFO_RADIO=rotorknob`, `sdkconfig.rotorknob` and the existing RSA-3072 key in `build_rotorknob`. Verify the app, ELF, linked HTML, non-erase layout and local package in `dist/Rotor-Knob-v0.1.16/` with the Flasher simulator.
- DONE: ORDERS #026 and #027 were closed by the operator's v0.1.17 hardware acceptance in ORDER #028. [Closure](STATUS.md#order-027--v0117-signed-liquid-glass-package)

## ORDER #025.1 — v0.1.15 GitHub release and README

- DONE: Document operator installation confirmation and publication approval. Capture verified current native boot, operating screen and CONFIG previews, 800 × 480 dashboard and actual Windows Flasher GUI in simulation. Update README and affected records in English.
- DONE: Reviewed source and documentation, verified existing signed package and five README images, published release commit `70450e821cc4dc51a48c9139ae8089d65c9275ac` and annotated `v0.1.15`, verified remote refs, GitHub-rendered README and all five actual image loads in a fresh browser. All previous refs and remote main are preserved. Record the evidence in a documentation-only follow-up.
