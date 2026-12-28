# Rotor-Knob Decisions

Decision status: PROPOSED, APPROVED, REJECTED, SUPERSEDED. ORDER #014 closes earlier acceptance plans and establishes DEC-032 and DEC-033 as the current baseline and scope decisions. Earlier order approvals are historical.

## DEC-013 — Independent Rotor-Knob firmware and accepted production controller

- Status: APPROVED; reaffirmed by ORDER #014.
- Context: The Rotor-Knob project is a separate firmware effort using existing ESP32-S3 knob hardware. The existing Yaesu-G1000DXC-Remote is the operator-accepted production controller.
- Options: Modify the production controller; replace it; build an independent Rotor-Knob UI and communicate through its existing network interface.
- Decision: Develop an independent Rotor-Knob firmware and preserve the existing controller and its verified UDP protocol. Preserve the existing working hardware drivers and applicable license notices.
- Rationale: Reuse the display, touch, encoder, Wi-Fi, web configuration, persistent settings, diagnostics, and host testing facilities while keeping the production control system intact.
- Risks: Existing UDP commands are unacknowledged, and the UDP position response is geographic only.
- Approval: Approved by ORDER #003 for architecture and documentation. Implementation remains subject to later phase approval.

## DEC-014 — Mechanical position must have an explicit source

- Status: SUPERSEDED
- Context: The production controller internally measures mechanical position and emits it in USB serial diagnostics. PstRotator UDP AZ? replies only with geographic azimuth modulo 360. The inspected rotctld P command returns not-available. No verified LAN mechanical telemetry endpoint was found.
- Options: Add a separately approved read-only PC serial-to-LAN gateway; keep mechanical ACTUAL and movement/fault state unavailable; identify another independent approved telemetry source.
- Decision: Do not derive mechanical position from geographic azimuth. Do not modify the production controller. Keep mechanical ACTUAL unavailable/stale until timestamped, validated mechanical telemetry is provided by an approved source.
- Rationale: Geographic 0 degrees cannot distinguish mechanical 0, 360, or other overlap positions; command delivery also does not establish movement or controller acceptance.
- Risks: The ACTUAL and controller-state requirements cannot be fully met over the currently verified UDP contract alone.
- Approval: Approved by ORDER #005 requirement to never infer mechanical position from geographic feedback. A future alternative telemetry source requires separate verification.

## DEC-015 — Initial analog rotor face design

- Status: APPROVED
- Context: ORDER #004 requests an original 360 x 360 SVG face before LVGL work, using the Shack Clock visual language and a Clock-style housing preview.
- Options: Adapt the functional bearing screenshot; reuse the Clock face; create a dedicated instrument face with independent SVG layers.
- Decision: Prepare an original SVG instrument face with clockwise geographic scale, shared ACTUAL/TARGET pivot, and a segmented arc explicitly limited to geographic angular difference. Use the Clock palette and housing treatment as visual references. Mark sample values and network status as demonstration data.
- Rationale: A dedicated editable drawing meets the rotor controls and round-display constraints while retaining Clock's familiar visual language and avoiding a false claim that the UDP geographic bearing is mechanical feedback.
- Risks: At the initial design stage the external reference image and raster tools were unavailable. SVG geometry was checked, and subsequent ORDER #005 operator approval and ORDER #007 native rendering closed that initial visual-review limitation. DEC-030 defines the current layout.
- Approval: Main face design approved by the operator in ORDER #005. Additional SVG screens remain outside current scope.

## DEC-016 — Implement the approved face with geographic-only feedback

- Status: SUPERSEDED by DEC-017
- Context: ORDER #005 approves the main face and authorizes Rotor-Knob firmware implementation and offline testing. UDP AZ? remains geographic-only; commands have no verified acknowledgement.
- Options: Delay all UI work pending mechanical telemetry; display geographic position as mechanical; implement geographic UI while keeping mechanical/controller state unavailable.
- Decision: Implement the standalone `rotorknob` variant, show fresh AZ? data only as a separate GEO bearing, and leave mechanical ACTUAL unavailable. Never infer mechanical position, motor motion, or command acceptance. GO, STOP, and PARK remain explicit actions; startup/reconnect sends only AZ? queries.
- Rationale: This preserves the accepted controller and follows the verified protocol while delivering explicit operator controls.
- Risks: Mechanical ACTUAL, movement/fault state, Maidenhead/DX data, and WS target presentation are unavailable from the verified UDP LAN contract.
- Approval: Approved by ORDER #005 for implementation and offline testing; no flash, commit, or push.

## DEC-017 — Geographic UDP position is the ACTUAL display value

- Status: APPROVED
- Context: ORDER #006 corrects the interpretation of ACTUAL. The verified controller AZ? response is geographic azimuth modulo 360, not mechanical position or turn count.
- Options: Keep ACTUAL unavailable pending mechanical telemetry; display the fresh validated geographic feedback as ACTUAL without claiming a mechanical turn count.
- Decision: Use fresh valid AZ? feedback for the white ACTUAL number and needle. Show `---` and hide the needle when feedback is missing, invalid, or stale. Compute remaining geographic difference from this value and the selected target. Do not require mechanical telemetry or fabricate motor/controller state.
- Rationale: This matches the explicitly approved geographic telemetry decision and preserves the 0–450 target request distinction.
- Risks: The geographic value cannot identify overlap turns; controller movement/fault and command acknowledgement remain unknown.
- Approval: Approved by ORDER #006. Existing rotor controller remains unchanged.

## DEC-018 — Project-specific OTA signing key and offline package

- Status: APPROVED. The project key and verified package procedure remain in use for the operator-accepted v0.1.9 baseline.
- Context: ORDER #007 requires a persistent RSA-3072 signing key using the existing Secure Boot v2 app-signature verification path, with the private key excluded from Git and no eFuse/security-setting changes.
- Options: Reuse the temporary ORDER #006 test key; store the dedicated private key in the repository; store it outside the repository with restricted ACLs and sign the build using its path.
- Decision: Generate a persistent project-specific RSA-3072 key in the operator's LocalAppData key directory, grant ACL access only to the operator and isolated build identity, and record only the image signature verification result and public build metadata in the package. Keep eFuses and hardware security settings unchanged.
- Rationale: A stable key permits future signed OTA images while keeping private key material out of Git and package artifacts; the existing full-chip original image remains the recovery method if the project signing chain is not usable on hardware.
- Risks: Losing the private key prevents future updates signed by this project key. The initial build identified itself as `v1.34.2-dirty`; the accepted release is v0.1.9. Hardware acceptance is recorded from the operator; separate live recovery evidence is not established by that confirmation.
- Approval: ORDER #007 authorizes key creation, build and package preparation. Flashing remains prohibited pending a separate hardware approval.

## DEC-019 — Guarded portable Rotor-Knob Windows flasher

- Status: APPROVED under ORDER #009 for implementation and offline verification.
- Context: ORDER #008 confirmed the S3 USB Serial/JTAG interface, MAC, 16 MiB flash, matching partition table and verified full recovery image. The separate CH340 companion must be protected.
- Options: invoke independent PowerShell/esptool processes for each action; embed the pinned esptool Python API and retain a single verified serial connection per operation.
- Decision: embed esptool 4.11.0, pyserial 3.5 and Tkinter in a PyInstaller Windows x64 one-file GUI. Require native USB VID/PID, live MAC/chip/flash/security checks, immutable manifest-verified image bytes and a uniquely named verified full backup before each confirmed flash/restore. Disable esptool automatic write reconnect. Support exact ORDER #008 partition layout and selectable manifest table write; block legacy full-erase plans. Preserve image headers for byte-exact readback.
- Rationale: reuse the proven least-destructive installation and verified full recovery workflow while minimizing the interval between identity checks and writing and preserving recovery data.
- Risks: simulated tests do not establish real serial/reset behavior. A disconnected or interrupted write can leave partial firmware; the verified full backup is the recovery path. Manifest SHA-256 checks rely on a trusted package source.
- Approval: ORDER #009 authorizes software, tool installation, compilation and offline testing; live hardware use requires separate authorization.

## DEC-020 — Shared persistent configuration and guarded UDP session

- Status: APPROVED by ORDER #010 revision 2 for implementation and offline verification.
- Context: operator confirmed v0.1.0 touch/display/encoder. The existing SD/KV path can report a card fault; Wi-Fi already uses NVS. User requires shared CONFIG/web settings and reliable fallback.
- Options: separate settings in each UI; add individual KV keys; store a versioned rotor configuration in the existing NVS subsystem and use the existing Wi-Fi profiles directly.
- Decision: validate one configuration model shared by LVGL and authenticated web routes. Store the active rotor settings and device backup in a dedicated NVS namespace; migrate old KV endpoint/display values. Reuse the NVS Wi-Fi profile list, LVGL brightness/rotation/saver, and existing haptic driver. Wi-Fi/IP changes apply on reboot. Protect a generation-scoped UDP send with the settings mutex, drop stale pending commands, simulate Demo locally. Expose read-only documented controller tolerance (GO ±2.5°, PARK 0°) and local 2° ring tolerance.
- Rationale: persistent settings are independent of card health, accepted controller and board drivers are preserved, and a single validation path prevents divergent settings. Authenticated file export includes preferred Wi-Fi credentials only after explicit confirmation; on-device backup retains all profiles.
- Risks: no live v0.1.1 hardware validation; connection test relies on existing AZ? geographic replies, and incompatible custom command/source ports require operator correction. The local backup shares the device NVS medium; file export is the portable configuration copy.
- Approval: ORDER #010 revision 2 permitted build, source and offline tests. Its historical installation plan is closed by the current operator-accepted v0.1.9 baseline.

## DEC-021 — CONFIG click target and displayed application version

- Status: APPROVED for correction/build/offline package preparation by the CONFIG follow-up request.
- Context: installed v0.1.1 reports expected identity but operator reports no CONFIG response. LVGL host reproduced a 17px release drift misrouted from the CONFIG button to the bearing selector and continuous unchanged dial redraws. Exact physical touch coordinates were unavailable from old serial diagnostics.
- Decision: keep the visible button, use its own LVGL click event and press lock, extend its invisible touch margin by 8px without overlapping STOP, suppress its bubble to the coordinate handler, and log sampled touch coordinates. Update the dial only on changed visible state. Show the compiled version via `esp_app_get_description()->version` as a centered foreground label beneath connection status, with a matching SVG design example.
- Rationale: maintain the approved face and the native LVGL control's identity when a finger rolls; prevent unnecessary panel transfers and protect the text from needle overlap. Baseline regressions failed, corrected actual LVGL host tests passed.
- Risks and approval: operator-device coordinates were unavailable during the follow-up. The operator subsequently confirmed v0.1.2 operation under ORDER #011. The historical follow-up authorized no controller movement or hardware write.

## DEC-022 — Exact LIVE framing and CONFIG session safety

- Status: APPROVED and implemented under ORDER #011 revision 3. The CONFIG STOP portion is superseded by DEC-024.
- Context: operator accepted v0.1.2 display/touch/encoder/CONFIG/DEMO and reported the Station locator editor is unusable. Actual controller source requires framed position queries; the old client and its simulator incorrectly used bare AZ?.
- Options: change the accepted production controller; correct the client and simulator against the existing contract. Keep permanent CONFIG STOP; or keep it for a session entered with a local GO/PARK request and provide direct Dial navigation. Retain the small generic keyboard; or use a direct alphanumeric locator keypad with Save/Cancel.
- Decision: send exact framed query, clear invalid controller data and retain the independent TARGET and freshness rule. Latch CONFIG STOP for the session, keep all main controls and guard Demo. Use uppercase direct keypad, shared validation/NVS and existing authenticated web credential route.
- Rationale: match verified source and successful read-only controller replies, keep STOP reachable regardless of UDP status, make locator digits and letters accessible and avoid duplicated settings/authentication infrastructure.
- Risks: v0.1.3-specific physical interaction, LIVE polling, reboot persistence and effective controller compiled GO/PARK source authorization were not independently measured under this order. The earlier acceptance plan is closed by the accepted v0.1.9 baseline. The old host editor had 12 px-wide letter keys and required numeric-mode switching; ideal center taps still saved JO42WQ. The old physical locator failure could not be independently reproduced exactly.

## DEC-023 — Single Back and visible rotor needle arrowheads

- Status: APPROVED under ORDER #011.1 revision 2. The CONFIG STOP portion and Back geometry are superseded by DEC-024.
- Context: operator reports absent arrowheads in v0.1.3. Actual LVGL `rotor_line` supplied only two points per needle with a 3 px stroke, while the approved SVG specified arrowheads. The lower control row and CONFIG occupy some radial positions.
- Alternatives: use LVGL lines alone with a V-shaped outline; use filled LVGL triangle draw tasks with correctly bounded non-clickable draw widgets. Move the controls to create an unobstructed annulus; instead find clear tip positions along the same bearing with measured label/control bounds.
- Decision: keep the main face, use the existing white and amber colors, render a shaft and filled head from the common pivot, nominal radii 160/153, adapt to control and label clearance along the heading. Compact triangles may use a base parallel to the lower command row. Heads are drawn above button shadows in the measured free area; shafts remain beneath the controls. Show coincident bearings with nested white/amber shapes. Replace Dial by hierarchical Back with fixed geometry, preserve explicit Save/Cancel and session-latched STOP.
- Rationale: the filled head restores the approved instrument style, prevents tip clipping by parent bounds and shadows, protects button hit targets and preserves the single shared configuration workflow.
- Risks: lower headings have limited free area; native screenshots and framebuffer checks must include those angles and both rotations. Physical v0.1.4 verification requires separately authorized installation; no changes to controller protocol, GPIO or drivers.

## DEC-024 — Reliable Back and explicit removal of CONFIG STOP

- Status: APPROVED by ORDER #011.2.
- Context: The operator reports v0.1.4 Back is extremely difficult to activate. CONFIRMED in `components/ui/rotor_menu.c`, the prior 72 × 32 control was centered at (137,323), near the curved bezel, and used the generic click callback without the extended click area and explicit press lock of the proven CONFIG button.
- Alternatives: enlarge the old left-side Back while retaining conditional STOP, or use the freed menu space for a centered, extended, dedicated Back. The operator explicitly chooses removal of all CONFIG STOP.
- Decision: one 120 × 36 centered Back at (180,322), 8-pixel extension, press lock, no event/gesture bubbling. Keep Back outside the scrolling content and preserve explicit Save/Cancel. Remove RM_STOP and the session conditional button. STOP remains on the main dial and visible dashboard.
- Rationale: more reachable glass area, separation from adjacent scroll/editor controls and consistent parent navigation. Existing face redraw suppression is preserved.
- Risks: CONFIG requires navigating Back to the physical dial for STOP. Physical press/release coordinates, bezel sensitivity and actual touch reliability are UNKNOWN until separate acceptance. The source-level geometry and input differences and native host behavior are CONFIRMED.

## DEC-025 — Local compressed dashboard and shared authoritative state

- Status: APPROVED by ORDER #011.2.
- Context: The user requested the Apache-2.0 esp-rotor-control web functions with the existing controller and Rotor-Knob architecture.
- Alternatives: import Vue/Pinia/Vite bundle plus WebSocket, or adapt the upstream polar-coordinate, cardinal and single-file gzip concepts into the existing authenticated HTTP server with a compact native browser application.
- Decision: adopt the latter, pinned upstream revision `5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44`. See `docs/rotor/web-upstream.md`. Use the same TARGET as LVGL, one versioned NVS favorites record and per-slot revision-protected edit, the existing settings generation and rotor service. Preserve the authenticated configuration page at /config. GO/PARK compare current selection (GO), settings generation, boot session and command revision. STOP overwrites pending motion. Protect every authenticated POST with a custom non-simple HTTP header. Browser reconnect polls state only. Explicit export excludes all passwords, superseding the password-export part of DEC-020.
- Rationale: no additional PC server, external scripts, foreign motor firmware, partition or hardware dependencies. Separate favorites storage preserves old configuration/backup layout and avoids restarting the UDP session on favorite changes.
- Risks: HTTP Basic remains the existing LAN authentication over HTTP. Hardware acceptance of the v0.1.9 system is complete by operator confirmation. Long-duration resource and latency measurements remain optional maintenance. Concurrent target changes cause stale GO to be rejected. Settings/favorite revisions require reloading after conflict. UDP sends are unconfirmed and only geographic feedback is available.
- Approval: development, offline testing, signing and package preparation approved. Installation and physical measurement remain separately authorized.

## DEC-026 — Rotor variant owns its HTTP routes and resources

- Status: APPROVED by ORDER #011.3.
- Context: Operator confirmed v0.1.5 shows the Icom UI at `http://192.168.1.182/`, including after Ctrl+F5. Read-only device identity confirmed rotorknob v0.1.5, expected MAC, reported IP and hotspot false. The production `RADIO_PAGE` macro omitted the rotor variant and `root_get` checked it before the rotor branch. `CMakeLists.txt` selects `clock_client` for rotorknob, whose `radio_is_ready()` always returns true. The v0.1.5 linked ELF includes both dashboard and legacy radio HTML; root-handler disassembly calls `radio_is_ready`. A new regression using exact production code returned the old 40,545-byte `radio.html` and failed its dashboard assertion.
- Alternatives: move the rotor branch first while leaving radio routes and embedded assets, or explicitly exclude the legacy radio page from the variant, select its own root branch first and remove unreachable legacy resources from the rotor image.
- Decision: implement explicit variant exclusion and root ownership, retain hotspot provisioning and mandatory credential change. Compile and test actual `root_get`, `config_page` and `webcfg_start` together with the production `RADIO_PAGE` predicate. Confirm linked dashboard/configuration/portal bytes and absence of legacy page resources and handlers.
- Rationale: prevents the ready clock interface from taking over the dashboard and prevents legacy direct routes from being served. The previous browser simulator implemented a separate root handler and the production API host test extracted only authentication and `/api/rotor`; neither tested the registered production root route. Both missing layers are now covered.
- Risks: authenticated physical v0.1.6 routing remains to be verified after authorized installation. The existing Wi-Fi hotspot and mandatory password workflow intentionally select their setup pages. The original controller and NVS data are unaffected by the route selection change.
- Approval: source, offline tests, build, signing and package preparation under ORDER #011.3. Physical installation remains separately authorized.

## DEC-027 — Compact native-size web layout

- Status: APPROVED by ORDER #011.4.
- Context: The operator confirms v0.1.6 operation and requests a complete 800 × 480 browser viewport. The baseline breakpoint stacked the instrument above favorites and the measured document height was 1,410px at 800 × 480 (`order0114-baseline-viewport.log`).
- Alternatives: scale the previous page, reduce ten favorite rows to small touch targets, or use a genuine two-column landscape layout and a dedicated control bar. The order requires native-size responsive geometry.
- Decision: move connection/version into a compact header and place manual target and all three existing motion buttons in the control bar. The compass remains square at 288 × 288 pixels at the target viewport. Three compact readings are below it. On the right, favorites form a two-column/five-row grid with flexible heights and 44px-wide edit buttons; the existing editor appears inline only on demand. Header and control bar remain in view. Retain the stacked portrait and larger desktop layouts, all state and command semantics, and both languages/themes. Use accessible localized titles for compact edit icons and full name entry in the editor.
- Rationale: all ten positions, motion controls and the editor remain visible without scroll at 800 × 480. The closed editor leaves space for larger favorite touch targets. Media-query layout uses native CSS pixel dimensions and scales the square SVG by its assigned dimensions, preserving coordinate selection.
- Risks: viewport/language/theme geometry verified in actual Edge against loopback simulation. Physical touch feel and device/browser display configuration require separately authorized acceptance. Extremely long favorite names retain the full name in the edit form and title if the compact label wraps/truncates. Device firmware HTTP/authentication and rotor semantics are unchanged.
- Approval: ORDER #011.4 authorizes layout, offline tests, compilation, signing and package preparation. Installation remains separately authorized.

## DEC-028 — Persistent Rotor-Knob build inputs and project-local activation

- Status: APPROVED by ORDER #011.5.
- Context: `build_rotorknob`, its CMake cache and generated SDK configuration were missing. The fallback `build/log/idf_py_stdout_output_22124` and stderr log show an unqualified CMake invocation, default variant selection and a failed write to the global component cache. The existing v0.1.7 package identifies IDF 5.5.5, ESP32-S3, rotorknob and RSA-3072 signing; its signature verifies with the existing external key.
- Alternatives: restore just the generated files, or preserve the project's SDK input and explicit build parameters outside the disposable directory. Continue the EIM profile activation as before, or consume its environment export in the project process.
- Decision: establish `sdkconfig.rotorknob` as the complete generated and verified SDK configuration, explicit target/variant/configuration paths in the PowerShell build and both VS Code configurations, and a build-local component cache. Use the existing EIM 5.5.5 environment export without selecting the global IDF installation. Verify the existing key against the release image and check the rebuilt image's signature and metadata. The recreated SDK configuration matches its persistent source byte for byte.
- Rationale: removing the build directory can now be recovered from persistent project inputs and the existing toolchain. The IDE and command line share the same build location, target, variant and SDK configuration. Both installed IDF versions remain available.
- Risks: the original generated SDK configuration is missing, so its historical byte identity cannot be established. Compare the reconstructed build against the release's recorded metadata, layout, linked resources and signing key. Build timestamps and RSA-PSS signatures can differ across rebuilds. Preserve the published packages as verified references.
- Approval: all necessary build-environment recovery and offline verification authorized. Firmware version/functionality changes, new signing keys, package overwrites, toolchain reinstall, global PATH changes, flashing and Git writes are outside this order.

## DEC-029 — Centered physical command controls and encoder-only local TARGET

- Status: APPROVED by ORDER #012 and operator clarification. Visible geometry is superseded by DEC-030. Encoder-only TARGET and intentional command handling remain in force.
- Context: v0.1.7 used `rotor_release_cb` to dispatch the finger's release coordinate directly to `tap`, which could select a ring heading or trigger a command even after swiping. The operator requires a centered GO, symmetric STOP/PARK and encoder-only local TARGET. The operator clarified that permanently visible STOP applies to the dial and CONFIG retains Back navigation. The existing physical favorites menu selected TARGET; editing already occurred in the web dashboard.
- Alternatives: update the old coordinate tests and add gesture checks, or attach each command to the actual existing LVGL button's touch events and hitbox. Remove the physical favorites menu entirely, or retain it as a read-only reference.
- Decision: center GO at (180,180), STOP/PARK at (126,228)/(234,228), with equal 78 × 36 faces and 86 × 44 touch rectangles inside the compass ring. Lock the original touch target and cancel a command press when it leaves the hitbox, travels more than 12 pixels on either axis, becomes a gesture or is lost. Preserve the needle pivot beneath GO and existing colors, typography, CONFIG and web state. Remove ring TARGET selection and make physical favorites read-only; the existing encoder and web selection APIs remain.
- Rationale: rendering and hit testing use the same LVGL objects, the background retains its initial touch during swipes, and a cancelled press cannot be rearmed by returning to the button. The encoder continues to support 0–450 mechanical requests and the browser remains able to use shared TARGET and favorites. The 559 native checks include actual click rectangles, tap and swipe paths and both rotations.
- Risks: physical touch feel and hardware orientation acceptance remain unverified until a separately approved device test. The on-device CONFIG favorite list no longer selects TARGET; the existing web editor remains available. The approved non-erase plan, security and controller protocol remain in use.
- Approval: UI/source correction, SVG/native rendering, offline tests, v0.1.8 signed build and release-package preparation authorized. Flashing, real rotor movement, controller changes and Git writes require separate authorization.

## DEC-030 — LVGL Pro XML layout as the static dial reference

- Status: APPROVED by ORDER #012.1 and accepted on hardware by the operator under ORDER #014.
- Context: The operator revised the XML in the separate LVGL Pro 9.6 project. The firmware already used LVGL 9.3 and had an incomplete v0.1.9 layout integration. The new CONFIG rectangle overlaps the expanded STOP/PARK rectangles.
- Alternatives: import generated C or transfer the static XML properties to the existing native widgets. Reduce touch margins or retain them with explicit overlap resolution.
- Decision: transcribe the named XML widget attributes into `rotor_face_build`, retain the existing Montserrat 28/14 fonts where unspecified, retain the native rendering and callbacks, and use the CONFIG face as the boundary for overlapping touch margins. Clip all effective areas to radius 168. Keep the existing v0.1.9 version declaration.
- Rationale: visible positions and styles match the operator's XML. Full visible faces remain touchable, and every accepted pixel belongs to exactly one control. The existing command press and encoder policies remain in force.
- Risks: the native preview and regression tests establish software geometry and behavior. Physical touch performance and operator visual acceptance are separate.
- Approval: layout integration, offline tests, preview and signed compilation authorized. Flashing, rotor movement and Git writes require separate approval.

## DEC-031 — v0.1.9 release package layout preservation

- Status: APPROVED by ORDER #012.2.
- Context: The signed v0.1.9 application already exists and the verified v0.1.8 package defines the installation plan. The generated partition and OTA data are identical to the earlier package. The generated bootloader differs from the earlier verified bootloader in six build-time metadata bytes and its footer.
- Alternatives: package the generated layout binaries or reuse the verified v0.1.8 layout binaries with the already signed app.
- Decision: reuse all three verified layout binaries and copy the signed v0.1.9 application byte-for-byte. Preserve the three non-erase write regions and partition comparison. Independently validate the package image and signature, manifest and checksums, and existing Flasher simulation.
- Rationale: this is consistent with the earlier successful package structure and keeps the known layout binaries and installation regions identical. Every previous package retains its original hash.
- Risks and approval: all verification under this packaging order was offline. Physical installation remains separately authorized. No source edits, build, hardware operations or Git writes are authorized by ORDER #012.2.

## DEC-032 — Operator-accepted v0.1.9 baseline and closure of previous orders

- Status: APPROVED by ORDER #014.
- Context: The operator reports successful hardware acceptance of v0.1.9. ORDER #012.1 produced the final operator XML integration and signed build; ORDER #012.2 produced the verified release package. The package now also contains a matching 16 MiB device backup and SHA-256 metadata.
- Alternatives: keep earlier version-specific acceptance plans open or close them using the operator's current accepted baseline.
- Decision: establish `dist/Rotor-Knob-v0.1.9/` as the accepted release, retain all earlier artifacts and record the earlier orders as DONE. Preserve ESP-IDF 5.5.5, LVGL 9.3.0, ESP32-S3, `rotorknob`, the existing RSA-3072 key, the final physical XML layout, web behavior and verified non-erase procedure.
- Rationale: the current package and backup hashes verify, and the operator explicitly confirms hardware acceptance. This closes the release goal without requiring obsolete versions to be reinstalled.
- Risks: the operator confirms acceptance; individual physical measurements and new live readback traces were not independently collected during consolidation. The current source working tree contains modified/untracked project inputs, which makes versioned preservation a maintenance priority. Any future hardware or source-control action needs separate authorization.
- Approval: ORDER #014 covers documentation consolidation and review of existing evidence. No firmware changes, rebuild, hardware operations or Git writes.

## DEC-033 — Cancellation of Antenna Bearing and remaining maintenance scope

- Status: APPROVED by ORDER #014.
- Context: The planned Antenna Bearing, DX locator acquisition, Short Path/Long Path and Distance functions were never required for the implemented and accepted geographic ACTUAL/TARGET operation. The old TODO document predominantly concerns inherited VFO-Knob radio/SDR variants.
- Alternatives: continue the proposed bearing feature and inherited roadmap, or retain the accepted Rotor-Knob product and a scoped maintenance list.
- Decision: Antenna Bearing is CANCELLED / NOT PLANNED, including the proposed DX locator feed and bearing/distance calculations. Preserve the existing station metadata and preference fields, NVS schema and controller-side WSJT-X behavior. Keep the inherited TODO as historical reference. Prioritize recoverable source baseline preservation, Flasher fixture reproducibility and optional long-duration reliability monitoring.
- Rationale: the operator accepted the implemented release with explicit commands and geographic feedback. The cancelled feature and unrelated radio variants add no requirement to that baseline. The documented maintenance items address concrete reproducibility and measurement gaps.
- Risks: do not treat absent mechanical or WS metadata as a defect in the accepted protocol. Any future change to product scope needs a new operator order.
- Approval: ORDER #014 directs cancellation and TODO review. Maintenance implementation requires separate authorization.

## DEC-034 — Source-only preservation of the accepted v0.1.9 baseline

- Status: APPROVED by ORDER #015 for preparation and verification, with subsequent explicit approval for the local commit and annotated `v0.1.9` tag.
- Context: The accepted Rotor-Knob sources are modified/untracked over the inherited repository HEAD. Device-specific flash backups and release binaries coexist with the source workspace. The pinned Windows build embeds text resources byte-for-byte, and the previous build script depended on an external historical release image at a fixed relative location.
- Alternatives: version all workspace files together, or version the reviewed sources, build inputs, documentation and curated evidence while preserving installation/recovery artifacts separately.
- Decision: preserve the reviewed source, SDK, dependency lock, IDE settings, build scripts, tool source, documentation and referenced previews. Keep local release binaries, recovery backups, external private signing key, credentials and generated output out of Git. Version copies of the accepted manifest, SHA-256 list and operator XML. Set EOL attributes for byte-exact build inputs and make the existing build script's signature-reference path configurable. Verify the source-only candidate in a disposable build.
- Rationale: the independent clean build resolved the pinned components, verified the established key and produced the same application executable/data segments and layout. Its 36 metadata-byte differences and RSA signature variation preserve the original accepted package as the installation reference. All existing backups remain untouched.
- Risks: protected independent archive copies of the accepted package, device backup and private key still require confirmation. The verified rebuild is software evidence; physical recovery remains separately authorized.
- Approval: ORDER #015 covers the repository review, versioning preparation and isolated build verification. The operator separately approved the reviewed paths, named local commit and annotated tag. A remote push requires separate approval.

## DEC-035 — Place both needles above the command controls

- Status: APPROVED by ORDER #016 for implementation, offline verification and release preparation.
- Context: The accepted v0.1.9 placed ACTUAL/TARGET shafts beneath the command button faces while the arrowheads were already above their shadows. The operator requests continuous foreground needles crossing the controls without altering touch behavior.
- Alternatives: recreate the needle drawing or adjust the existing LVGL sibling order. The latter preserves the exact geometry and event objects.
- Decision: raise both existing shafts above the controls immediately after constructing the buttons, then retain the compass/readout/pivot layering over the shafts and existing arrowheads. Keep all four needle widgets non-clickable and preserve every button hitbox and callback.
- Rationale: this is a rendering-order change only. The native tests verify colored pixels on GO/STOP/PARK, direct touch dispatch through visible needles, and STOP search at every integer heading in both rotations.
- Risks and approval: physical appearance and touch response require separate operator acceptance. The v0.1.9 hardware baseline remains accepted. ORDER #016 permits the signed v0.1.10 release package and offline tests, with no flash or Git write.

## DEC-036 — Evidence-based stability measurement of v0.1.10

- Status: APPROVED by ORDER #017 for reliability investigation, read-only diagnostics and a 24-hour stability test without physical rotor movement. Further stability testing was cancelled by the operator on 2026-12-22; retain the partial records and completed offline checks without claiming 24-hour completion.
- Context: The operator designates v0.1.10 as the stability baseline. The running primary USB device reports that version. Existing native and linked host tests cover functional paths, while a continuous runtime measurement is needed for memory and restart evidence.
- Alternatives: modify firmware to emit new diagnostics immediately, or first use the signed baseline, existing read-only endpoints and repeated native LVGL tests.
- Decision: retain the firmware and its version until a defect is reproduced. Monitor the verified USB identity and fault messages, plus authenticated `GET /api/status` and `GET /api/rotor` when local login is supplied. Exercise navigation, encoder, feedback and allocation behavior using the existing native harness. Record both positive results and gaps, including the limits of host heap and direct ELF stack-frame measurements. The device is to remain powered and the operator selects DEMO for physical interaction.
- Rationale: this preserves the approved layout and control paths, keeps task watchdog, interrupt watchdog, brownout detection and stack checks active, and collects evidence with minimal new code.
- Risks and approval: loss of USB, network, host power or authentication can create measurement gaps. Read-only diagnostics require no flash or restart, and authenticated HTTP samples use the existing access control. Controller movement, installation and Git writes remain outside the authorization. The 24-hour interval is measured in real elapsed time; accelerated native cycles are additional offline evidence.

## DEC-037 — Public ordinary configuration with protected rotor and administrative actions

- Status: APPROVED by ORDER #018 for Rotor-Knob v0.1.11 implementation, offline verification and release preparation.
- Context: `authorized()` and `deny()` in `components/webcfg/webcfg.c` issue the HTTP Basic challenge. `pw_forced()` blocks the initial default-login workflow and the configuration HTML previously fetched `/api/config` on every load. Both the page navigation and periodic status requests required login.
- Alternatives: remove Basic authentication across the server, or retain it selectively for sensitive operations. The latter preserves the original authority boundary around network/controller changes, movement, and administrative endpoints.
- Decision: serve `/`, `/config` and nonsecret `/api/rotor` without login. Permit anonymous `test`, `export` and saves restricted to the explicit encoder/display/station/haptic allowlist. Authenticate all other actions and reject mixed saves before mutation. Keep the existing credential setup for protected operations, reached explicitly through `/config?login=1`. All Rotor POSTs continue to require the custom request header. Public saves preserve Wi-Fi profiles even if the preferred profile changes during editing; repeated no-op ordinary saves do not change the settings generation. Password-kind fields are excluded from JSON and export.
- Rationale: ordinary configuration works from a fresh browser. Existing web credentials, Wi-Fi authentication, protected movement controls, settings and replay validation remain supported. Other firmware variants retain the existing authentication policy. The shared administrative routes, including diagnostic downloads and network/OTA operations, remain protected.
- Risks and approval: ordinary allowed settings and nonsecret status are available to clients that can reach the device. Existing Basic login and default-password initialization are a trusted-LAN access control. Real-device verification requires separately authorized installation. No hardware writes or Git writes are included in ORDER #018.

## DEC-038 — Isolated visual RotorControl prototype at 800 × 480

- Status: APPROVED by ORDER #019 for Phase A. On 2026-12-22 the operator explicitly approved the visual prototype (“freigabe”), enabling Phase B integration and the subsequent offline verification/package preparation specified in Phase C.
- Context: operator requests the original RotorControl petrol-blue interface and compact two-column landscape arrangement. Reviewed upstream main revision `5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44`, screenshot, Apache-2.0 license, MainView, Compass, header, cards, favorites, speed, lock and font/CSS sources. Current signed local firmware is v0.1.11 from ORDER #018. The hardware-accepted baseline in ORDER #014 is v0.1.9.
- Alternatives: import the original Vue application or adapt its visual design with lightweight local HTML/CSS/SVG. The latter preserves the existing embedded single-file delivery and avoids an incompatible WebSocket/motor-control stack and extra dependencies.
- Decision: isolate the design as `docs/rotor/order019-phase-a/prototype.html` with in-memory fixtures, local controls and CSP `connect-src 'none'`. Preserve the reference palette and compass visual structure. Use a white ACTUAL needle and translucent yellow TARGET needle, numeric geographic difference, a 321.6-pixel compass, 434.5/341.5-pixel column widths, yellow GO/STOP/PARK and existing ten-slot favorites. Keep the 0–450 mechanical TARGET separate from geographic feedback. Show an azimuth-change observation based on successive simulated samples and geographic target match only. Omit unsupported speed, multi-user lock, OL and manual CW/CCW commands. Use local system font fallback and preserve existing settings/authentication model for later integration.
- Rationale: the verified production controller's `moveCommand()` validates the speed argument but calls `requestManual` with direction/time only; the operative motor code drives digital CW/CCW outputs. Rotor-Knob's existing authorized HTTP API exposes target, go, stop, park and favorite functions without a speed or lock action. The prototype retains visual relationships while adapting controls to the verified API and 800 × 480 geometry.
- Risks and approval: actual ESP32 heap/CPU/load responsiveness and HTTP performance require separately authorized device verification after integration. The 7 native screenshots and browser checks are simulated evidence. No firmware source, release, version, hardware or Git write was performed under Phase A before explicit visual approval.

## DEC-039 — Integrate the operator-approved web instrument without altering the API

- Status: APPROVED by the operator's 2026-12-22 visual approval of ORDER #019 Phase A and the specified subsequent offline checks/release preparation.
- Context: Phase A screenshot showed the approved petrol two-column design; v0.1.11 already has passwordless reads, protected commands and favorite editing, freshness and replay checks. Production settings, physical LVGL, UDP state and controller remain authoritative.
- Alternatives: introduce an independent frontend/state or adapt only the existing embedded HTML using the approved CSS/SVG and proven v0.1.11 transport/action functions. Selected the latter. In production the status/version/mode use the actual API fields, language/theme use the existing browser-local settings, and Settings/Diagnostics navigate to their existing routes. No simulation fixtures are linked into the production page.
- Decision: adopt the approved 800 × 480 geometry and ten favorite slots, retain both observable geographic ACTUAL and selected mechanical TARGET. Indicate observed azimuth change only when consecutive fresh, valid feedback samples share the same configuration generation and boot session. A geographic target coincidence indicator is conditional on the displayed geographic difference and the sent GO status; UDP delivery remains unconfirmed. Keep explicit GO/STOP/PARK and protected target/favorite writes, no speed/lock/overlap control. Maintain visible STOP in portrait by placing the control card first and keeping it sticky on smaller screens. Use v0.1.12 for the signed release.
- Rationale: this confines the implementation to `components/webcfg/www/dashboard.html` and the variant version. The browser test is adapted to approved editor geometry and SVG coordinate mapping, and tests the existing functional and authentication contract. The unchanged backend and original settings/setup resources remain the verified v0.1.11 baseline.
- Risks and approval: the local loopback browser fixtures and native host tests establish offline behavior. A current device-specific heap/CPU measurement, real HTTP timing and physical acceptance remain separately authorized. No real movement, flash or Git write is approved in ORDER #019.

## DEC-040 — Make firmware-installation backup and independent readback manual

- Status: APPROVED by revised ORDER #020.
- Context: `Operations.flash` previously required a backup destination, read and independently verified a 16 MiB backup, wrote the manifest and read back every segment. `EspDevice.prepare_flash` selected a fixed 921600 baud.
- Alternatives: keep the repeated backup/readback workflow or allow each existing manual operation to run independently. The operator selected independent operations and four selectable transfer rates.
- Decision: firmware installation confirms the plan, verifies the live device, security and layout, and executes the existing non-erase esptool writer with native integrity checks. Default transfer rate is 460800 baud; all four accepted rates apply to raw transfers on an identified connection. Manual backup and verification remain independent. A full backup restoration retains its safety backup and independent readback. Use the already verified v0.1.12 package in the regressions and generate a temporary historical manifest fixture from its four images.
- Rationale: this removes the unwanted complete backup and separate readback from routine installation while retaining the existing native writer, target checks, non-erase behavior and explicit controls. Exceptions propagate and prevent a success result.
- Risks and verification: a new recovery backup and independent comparison require the corresponding manual action for firmware installation. Native esptool MD5 failure, transfer errors, wrong target, layout mismatch, manual operations and selected rates passed offline tests. All 36 tests and packaged GUI self-test passed. Real-device transfer and physical installation require separate approval.

## DEC-041 — Accepted v0.1.12 and GitHub branch preservation

- Status: APPROVED on 2026-12-22 by explicit operator confirmations.
- Context: Phase A visual approval and Phase B/C integration/signing were already documented. The operator confirmed v0.1.12 is installed and hardware-accepted, authorized only read-only HTTP checks, and expressly approved Option 2. CPU utilization is **NOT MEASURED**. The operator accepted the measurement limitation and excluded additional CPU instrumentation, credential access and firmware changes. Repeated regressions and direct-device observations are recorded in `docs/rotor/order019-integration.md`. The current GitHub `main` points at `c9337ea51a8f6313bc167c52fb056c573422aca3` with unrelated newer upstream work.
- Alternatives: merge the upstream changes into the accepted firmware, replace the remote main history, or publish the accepted release as a dedicated branch. The operator selected the dedicated `rotorknob` branch, v0.1.12 tag and default-branch setting while preserving main.
- Rationale: this publishes the exact accepted source without introducing unverified firmware changes or overwriting upstream history. Preserve the original release manifest/checksums and record subsequent operator acceptance separately. Retain the private signing key, recovery images and device diagnostics locally.
- Approval: publish the reviewed branch and v0.1.12 tag and set the GitHub default branch to `rotorknob`; preserve `main`. No new firmware build, flash, movement or hardware writes are required.
- Result: the accepted release tag resolves to `625a4752f89a1ded23f8724ec56314f6d158a6cf` on the published branch. Remote main remains at `c9337ea51a8f6313bc167c52fb056c573422aca3` and GitHub reports `rotorknob` as its default branch.

## DEC-042 — Rotor-Knob-only source and build consolidation

- Status: APPROVED by ORDER #022. Full project backup and Git bundle were verified before cleanup.
- Context: v0.1.12 is the accepted firmware. Its dependency graph contained excluded application clients, six compiled but unlinked SDR/transport components, non-Rotor assets and unrelated build/test configurations. The accepted image also retains common audio, Bluetooth and PTT diagnostic and state helpers.
- Alternatives: replace the shared application code with a new Rotor-only implementation, or remove verified unused components and build inputs while keeping existing functional code. The latter follows the accepted image and reduces regression risk.
- Decision: restrict the CMake product variant to `rotorknob`, remove unused component directories and unlinked source objects, retain shared headers and linked code, preserve SDK configuration and lock, and retain relevant host tests. Archive original documents and old build outputs in the verified complete local backup. Keep all existing firmware and recovery packages. The original signed app and accepted ELF/map remain comparison references.
- Verification: the ordinary clean signed image has a different archive order. The retained compiled objects and allocated symbol set were checked, and the audit using the accepted archive order reproduced every application segment byte except known build descriptor metadata. All retained tests passed and the removed files matched the complete backup. This supports functional equivalence of the cleanup; the original signed package remains the hardware-accepted reference. Publish only on `rotorknob`, preserving all tags and remote main.
- Result: the named cleanup commit `8934d119bac9c04a552f8a4e0fca9c86e418c3b3` is published on `rotorknob`. GitHub default branch, main and all existing tag references were verified, with all other remote ref entries unchanged. The follow-up records the evidence in project documentation.

## DEC-043 — DK1AJ boot mark and product name

- Status: APPROVED within ORDER #023. Visual and physical acceptance remain separate from the offline build.
- Context: The operator supplied an opaque 1024 × 1024 grayscale logo. The existing RF.Guru image animates during boot, then frees the entire splash while the already built rotor face becomes visible.
- Decision: Preserve the original PNG as a source asset and convert the full image to 216 × 216 RGB565 using the existing workflow adapted to Pillow. Center the complete square, keep the 332 px arc and original timing, use charcoal and silver, replace the two visible branding labels and update the surviving screensaver, portal and diagnostic product names. Retain the technical image project name, HTTP authentication realm, mDNS hostname and network identifiers for compatibility.
- Rationale: A 216 px square fits inside the circular sweep even at animation overshoot. Its 93,312 bytes are static flash data. The source and historical copyright notices remain available. Native host rendering demonstrates exact quantized logo pixels and identical LVGL memory use to the prior splash.
- Risks and verification: Native host results establish geometry, transitions and allocator cleanup. Actual device measurements and physical installation require separate approval. The operating rotor face, protocol, hardware and protection settings are unchanged.

The operator confirmed acceptance of firmware v0.1.13 in ORDER #024.

## DEC-044 — Preserve original transparency in the DK1AJ boot artwork

- Status: Scope approved by ORDER #024. Visual acceptance of v0.1.14 is pending.
- Context: The replacement image is the operator's 1254 × 1254 RGBA artwork. The accepted v0.1.13 converter removes alpha because its previous source was opaque.
- Decision: Preserve the old PNG under its versioned filename and the new PNG at the active asset path. Use the existing 216 × 216 image extent with little-endian RGB565 color and an 8-bit alpha plane. Retain the complete source canvas and production splash source byte-for-byte. Archive the accepted source/build before any changes.
- Verification: Exact source and alpha-plane comparison, native normal and inverted captures, transition and repeat cleanup passed. The host allocator measurements match v0.1.13. The original source and build snapshot remain exact. The only changed compiled objects are the generated logo and version descriptor. Signed package and compatibility checks passed. No upload or publication is authorized before acceptance.

## DEC-045 — Full-size circular logo within the existing animated ring

- Status: Scope approved by ORDER #025. The operator explicitly approved removing both separate splash text labels in response to the layout question. Visual acceptance of v0.1.15 is pending.
- Context: The source PNG has a broad transparent margin. The previous version retained the entire canvas at 216 × 216, resulting in a much smaller visible disk than the ring's 324 px inner diameter.
- Decision: Compute the scale from source alpha greater than LVGL's transparent threshold, then resize the complete image proportionally with Lanczos. Center on the solid contour and trim only visually transparent padding from the generated RGB565A8 image. Retain the unchanged source PNG. Draw the existing ring above the enlarged logo to protect its visibility through the measured zoom overshoot. Remove the two label objects and their own fades as approved. Maintain the logo zoom and opacity, ring animation, splash timer and handover unchanged.
- Verification: The generated 322 × 322 color/alpha image and native 360 × 360 captures reproduce the scaled source. Measured visible radius at maximum overshoot is 161.60 px, below the 162 px inner ring radius. The 4,104 native ring-region pixels match the backdrop in each orientation at rest and maximum zoom. Native host peak decreases to 67,496 bytes and repeated cleanup is exact. The signed package, affected regressions and original v0.1.14 source/build archive passed verification.

## DEC-046 — Publish the installed v0.1.15 release

- Status: APPROVED by ORDER #025.1. The operator explicitly confirmed installation of v0.1.15 and authorized commit, annotated tag and push.
- Context: The verified signed v0.1.15 image is preserved locally. The previous offline manifest records the build-time test status. Later operator confirmation is recorded separately in `docs/rotor/releases/v0.1.15/acceptance.md`.
- Decision: Publish the reviewed v0.1.15 source and documentation, including the original supplied PNG and verified current README images, on `rotorknob`. Create annotated tag `v0.1.15`, preserve `main` and all existing tags, and verify the remote README and references. Keep private signing keys, local firmware packages, build outputs and device backups outside Git.
- Acceptance boundary: The operator provided an installation confirmation and publication approval. No additional live device measurement or functional acceptance checklist was supplied. No firmware change, flash or device operation is authorized in ORDER #025.1.
- Result: Published release commit `70450e821cc4dc51a48c9139ae8089d65c9275ac` and annotated tag `v0.1.15`. Confirmed remote branch/tag and all 169 prior non-target ref entries, default `rotorknob`, and real GitHub browser rendering of all five README images. A documentation-only follow-up records the verification without moving the release tag.

## DEC-047 — Passwordless operation and explicit administration

- Status: APPROVED within ORDER #026. Hardware acceptance remains pending.
- Context: v0.1.15 served the pages publicly, while normal command handlers and some diagnostic routes still sent Basic challenges. The default password blocked the protected requests until setup.
- Options: Keep all operation behind Basic, remove authentication entirely, or use the existing credentials for protected administration.
- Decision: Allow normal rotor actions and nonsecret diagnostics on the trusted LAN. Submit administrator credentials from the explicit Configuration form and return a plain HTTP 403 on refusal. Retain the credentials only in the current page. Limit the shipped login to administrator enrollment. Rotor POSTs accept the device IP or `rotor-knob.local`. The open setup hotspot serves provisioning with rotor POSTs and administration disabled.
- Rationale and verification: This uses the existing credential store, controller behavior and request validation. Restrict HTTP to the trusted LAN. The hostname changes and direct IP access remains available. Offline tests cover access, concurrent browser sessions and replay. Device heap, reconnect and reset behavior require hardware acceptance.

## DEC-048 — Liquid Glass visual prototype

- Status: The operator granted visual approval and authorized the signed v0.1.17 package in ORDER #027.
- Context: v0.1.15 is the latest documented operator-accepted firmware. The Phase A dashboard uses its layout and compass. The configuration mockup depicts the explicit Administration workflow from ORDER #026 while v0.1.16 awaits hardware acceptance.
- Decision: Apply the glass treatment to local copies of the web pages with CSS gradients, translucent colors and inset shadows. Render simulated feedback and rotor commands locally. Keep the 800 × 480 control rectangles, compass geometry and responsive rules.
- Alternatives: Live backdrop blur would add rendering cost on small browsers. Layout changes would prevent a direct comparison with the accepted dashboard.
- Verification: Headless Edge confirmed equal dashboard control rectangles with the style layer enabled and disabled, no scroll or clipping at 800 × 480 in either language or theme, visible STOP in portrait, and sampled text contrast above 4.5:1. The capture requested local prototype files only. Phase A files and previews are in `docs/rotor/previews/order027/`.
- Integration: Embed the approved CSS in both existing pages to retain the single-response resources. CONFIG reads the existing dashboard theme setting. Use the signed v0.1.16 build as the functional and signing baseline so the package retains the passwordless operation required by ORDER #026.

## DEC-049 — Keep the ESP32-S3 as the sole Rotor-Knob processor

- Status: ORDER #028 investigation complete. Implementation requires a new authorization.
- Context: The operator accepted v0.1.17. Existing measurements show working web control and available memory during the observed live workload. The installed companion firmware, recovery access, RF behavior, UART load and CPU utilization were not verified.
- Options: Keep all Rotor-Knob functions on the S3, add peer diagnostics, or move the webserver to the companion.
- Decision: Retain the current S3-only architecture. A separately authorized read-only monitoring experiment is the lowest-risk future option after confirming the companion recovery path and a measurable objective.
- Rationale: Keep one control authority, one existing controller-facing IP/port and reliable physical controls. Splitting the webserver adds RF, security, versioning and recovery dependencies. See the [evaluation](docs/rotor/order028-dual-processor.md).

## DEC-050 — Qualify the companion through the documented USB-C orientation

- Status: ORDER #029 authorizes read-only qualification after explicit hardware confirmation. A restoration test remains separately authorized.
- Context: The operator has one USB-C cable. The original source documents the second chip behind a CH340 in the opposite device-side orientation. The visible CP210x bridge did not follow disconnection of the primary USB route.
- Decision: Correlate a controlled device-side orientation change with Windows USB topology, then require the expected ROM chip and MAC before inspecting flash contents. Preserve the existing signed vendor application as a recovery reference and verify a separately acquired full dump where supported.
- Rationale: The bridge and COM number alone cannot identify the flash device. The staged evidence prevents attaching esptool to an unrelated bridge or to the main ESP32-S3.
- Result: The chip and MAC matched and two full reads were identical. The deployed factory layout uses `TAIJI_KNOB_32` version `1`, with no OTA slots. The archived update procedure cannot restore that layout. Keep the device-specific direct recovery reference with the verified backup. The passive capture confirms normal SPI boot and Bluetooth startup by the factory app. Direct restoration remains experimentally unverified.

## DEC-051 — Separate diagnostic UART traffic from the legacy companion feature task

- Status: ORDER #030 is closed. ORDER #029 supplied the recovery qualification, and the operator accepted the installed v0.1.18 primary with the v0.1.0 companion in ORDER #031.
- Context: The primary needs peer detection and latency without taking a dependency for display, networking or rotor control. The installed companion firmware differs from the archived OTA image.
- Options: Reuse the complete legacy task with feature flags or share its UART initialization and framing with a dedicated low-priority worker.
- Decision: Use a dedicated UART worker with HELLO, PING and PONG and a bounded snapshot for HTTP and serial reads. Exclude the legacy Bluetooth and companion update endpoints in the Rotor-Knob build. Keep all existing primary firmware protections.
- Verification and risks: Host tests cover missing and delayed peers, invalid frames, timeout and reconnection. ELF inspection confirms the legacy task and updater are absent. Protocol compatibility and memory pressure on the actual device require live acceptance.
- Installation result: Verified non-erase installation under separate operator approval. The initial peer was incompatible and the initial run contained unexpected primary resets. The three-minute LAN-only follow-up recorded no further reset. ORDER #031 confirmed the live exchange with the dedicated companion, automatic reconnection and stable operation for the accepted 30 minutes.

## DEC-052 — Preserve the original companion and qualify a matching peer separately

- Status: Historical troubleshooting decision. The operator separately approved the dedicated factory-slot responder recorded in DEC-053.
- Context: The installed companion factory image uses 921,600 baud and a separate packet protocol. The signed archived v1.33.0 uses the primary's 2 Mbaud and CRC frame format, with a different flash table and bootloader.
- Decision: Preserve the verified factory backups and the installed firmware. Recommend qualifying the complete matched archived bench package on spare equivalent hardware before considering migration of the installed companion.
- Alternatives and risk: A baud-only change still leaves incompatible framing. An app-only replacement leaves the OTA-layout mismatch. A factory-protocol implementation requires a separately approved scope and passive capture before sending commands. See the [investigation](docs/rotor/order031-companion-uart.md).

## DEC-053 — Use a dedicated responder in the existing factory slot

- Status: ORDER #031 is closed. The factory-slot installation, bidirectional UART exchange and companion-only reconnection passed. The operator accepted the 30-minute run with 361/361 LIVE measurements, confirmed the deliberate GO and PARK commands and no unintended movement, and cancelled the original 60-minute test.
- Context: The approved primary protocol works with a matching responder. The original signed v1.33.0 distribution uses another OTA layout. The existing factory image, both recovery backups and the physical UART nets are identified.
- Decision: Retain the primary's verified signed v0.1.18 application. Build a minimal v0.1.0 companion using the existing link codec. Use the existing factory slot and preserve the original bootloader, table and device data. Verify hardware startup before testing reconnection and the operator-approved 30-minute observation.
- Recovery boundary: Preserve both verified backups. Limit any same-device rollback to the application sectors touched by this install. Bootloader and partition-table updates require separate authorization.

## DEC-054 — Render Liquid Glass on the existing web surfaces

- Status: Approved by ORDER #032 for local implementation, offline verification and signed package preparation. Operator installation and visual acceptance are pending.
- Context: The accepted v0.1.18 dashboard already defines the compass geometry, responsive layout, hit areas and amber/cyan accents. Both browser pages are self-contained resources served by the primary.
- Decision: Use inline gradients, inset rims and backdrop filtering on card surfaces. The compass uses SVG paint on its existing shapes. Favorite slots use the filtered card backdrop with individual lens tints to limit compositing work. Browsers without backdrop filters use tinted gradient fills.
- Alternatives and risk: Individual filters on every small control multiply the number of compositing surfaces. Compare renderer measurements with v0.1.18 and validate geometry, contrast, pointer hit areas and both themes in the production-page fixture.

## DEC-055 — Start Rotor-Knob networking from WLAN profiles

- Status: The operator accepted the installed v0.1.20 primary as the stable baseline and authorized publication of the reviewed source and documentation on `rotorknob`. See the [final acceptance](docs/rotor/order033-transceiver-independence.md#final-operator-acceptance).
- Context: The v0.1.19 ELF reached the inherited radio address resolver from its supervisor. HTTP and rotor UDP already had independent startup paths. The shared Clock client supplied misleading readiness in diagnostics.
- Decision: Select the dedicated WLAN supervisor for the Rotor-Knob build. Retain the shared no-radio compatibility component where common code still needs its interfaces. Report real rotor feedback separately from WLAN and DEMO.
- Alternatives and risk: A dummy address would satisfy only one legacy condition and leave unnecessary name resolution. Replacing the complete network stack would risk provisioning and persistence. The targeted supervisor reuses the established WLAN setup and joined-network behavior. Offline fixtures verify both paths. The operator confirmed hardware operation with no transceiver.

## DEC-056 — Reserve project approval to the operator

- Status: Approved by the operator in ORDER #034. Applies to every current and future agent.
- Context: The operator set explicit boundaries for project decisions, scope, tests, accepted functionality and hardware requests.
- Decision: [AGENTS.md](AGENTS.md#operator-authority-and-agent-working-rules) requires operator approval, a pause and clarification when requirements are unclear, and inclusion of the rules in every delegation. Existing approved procedures apply within their authorized scope.
- Alternatives and risk: Treating a recommendation or a past authorization as approval for new work could change the accepted baseline or initiate unapproved testing. The operator cancelled the proposed 24-hour endurance test and retained v0.1.20 as the accepted baseline.

## DEC-057 — Select a processor before selecting its Flasher package

- Status: Approved by ORDER #035 for the Windows executable and offline acceptance through AC-13. Physical hardware work requires separate approval.
- Context: The accepted primary and companion use different USB interfaces, chips, flash capacities and layouts. ORDER #031 proved the companion factory-slot procedure with its eFuse-defined SPI pads.
- Decision: Select the processor explicitly and bind each operation to one COM port and target. Reuse the existing worker, native esptool and backup procedures. Keep the primary flash plan and require the independently signed companion image by its qualified SHA-256. Limit companion installation to the factory application with independent readback and preserved-region checks.
- Alternatives and risk: Automatic target switching could select a different processor after a COM reassignment. Applying the primary plan to the companion could overwrite its bootloader or settings. Identity, package and layout checks stop these paths before writing.

## DEC-058 — Keep Rotor-Knob settings in existing internal NVS

- Status: Approved by the ORDER #035 SD-free extension for implementation, offline verification and a signed non-erase package. Physical acceptance follows an authorized installation.
- Context: The v0.1.20 boot called the shared KV card loader even though WLAN profiles and rotor-specific settings were already in internal flash. The observed legacy `card fault` state falls back to NVS. On a healthy older card, shared `vfo` settings such as the administrator credentials may be newer than their frozen internal copy.
- Decision: Use the existing NVS-only writer and unchanged key layouts. The SD-free image never opens the card hardware. Use the previous firmware's existing transfer to NVS and verify persistence before upgrading if card-backed settings are authoritative. Preserve the card and backups for recovery.
- Alternatives and risk: An automatic card import in the new image would keep its driver and make startup depend on an external medium. Ignoring authoritative card values could restore outdated credentials. The pre-installation migration check separates those cases without introducing a new runtime SD dependency.

## DEC-059 — Reuse Edge for local Rotor-Knob UI verification

- Status: Approved by ORDER #037 and verified with the production web sources and the loopback simulator.
- Context: Playwright was absent. The Windows installation already had an Edge Chromium runtime, built-in ImageGen, CodeGraph and RTK.
- Decision: Pin Playwright under the repository tooling directory and select the supported Edge channel. Consolidate the project-specific CSS and UI/UX requirements in one discoverable local skill.
- Alternatives and risk: A separately downloaded browser or remote design service would duplicate installed capability and increase the setup surface. Keep device traffic out of browser review by limiting the audit to GET requests on its loopback fixture.

## DEC-060 — Anchor the fixed dashboard at the viewport origin

- Status: The ORDER #037 continuation authorizes the fixed desktop dashboard and offline web verification, recorded in the [verification report](docs/rotor/order037-premium-liquid-glass.md).
- Decision: Dashboard viewports from 800 CSS pixels wide use the existing 800 × 480 dashboard geometry at X=0, Y=0. Narrower viewports retain their existing layouts. CONFIG uses the same glass styling and retains its scrollable form.
- Verification: Compare control geometry, computed typography and pointer targets with the preceding production sources. Check both themes and verify the opaque fallback for browsers without backdrop filtering.

## DEC-061 — Serve the beam map from primary application flash

- Status. Approved by ORDER #038 for the local v0.1.23 build.
- Decision. Embed the operator's PNG in the primary app and serve it through a same-origin GET when the browser switches to Map. Use the existing compass SVG origin, geographic orientation, target-selection route and needle transforms. The browser applies theme coloring and separates coincident markers along their existing bearings.
- Scope. The asset remains local pending confirmation of public redistribution for the raw PNG and firmware bundle. Compass remains available in source builds without the local map.

## DEC-062 — Decode the Beam Map before displaying the SVG layer

- Context. The installed v0.1.23 serves its map correctly. The dashboard starts in Compass and waits silently for the hidden SVG image's load notification after a Map click.
- Decision. Start in Map on a first visit, remember the view in browser storage, fetch and decode the transparent PNG independently of the SVG layer, and distinguish missing files from load failures. Keep the existing same-origin route and Compass fallback.
- Verification. Compare HTTP bytes with the signed application, exercise the absent map and missing-notification cases, and preserve the existing motor command and layout checks.

## DEC-063 — Serve the Natural Earth map and store layout in the browser

- Status. Approved for v0.1.25 software changes and offline verification. DEC-064 records the station-map source decision for the supplement.
- Context. The approved dashboard needs two desktop sizes and a north-up vector map with independent overlays. Private maps can reveal the antenna location through their projected geometry.
- Decision. Serve one compressed SVG from primary flash and interpret the allowlisted geometry in the browser. Use one dashboard with two CSS grid layouts and store the selected size in browser-local preferences. Give the public example a generic center and keep all station-specific output local.
- Verification. Compare the signed app's resources with source. Check the eight desktop combinations, mobile fallback, bearings and overlays. Verify the lack of command traffic on view changes.

## DEC-064 — Generate the ORDER #039 map from pinned upstream geometry

- The operator's supplement authorizes replacing the unavailable ZIP with the Natural Earth land and land-boundary GeoJSON. Store the original data locally with its source revision and hashes so builds can run offline.
- Derive the coastlines and borders from those sources. Reuse the supplementary country label positions for amateur prefixes. Keep one projected geometry for both dashboard themes and support standalone SVG palettes.
- Use the generic example for public distribution. A station-specific build requires the confirmed local coordinate pair and keeps its projected map and package local.

## DEC-065 — Single private installation package

- ORDER #039.2 authorizes only the private `Rotor-Knob-v0.1.25` package for the active installation workflow. Preserve the existing verified application and the 800 × 480 and 1920 × 1080 layouts.
- The release configuration and local package assembly verify the station SVG against the operator's confirmed private QTH. The public example is standalone SVG data. Store superseded example packages in the ignored local release archive.

## DEC-066 — Fit Full HD to the desktop browser window

- The signed v0.1.25 image reproduced a Compact frame at 1920 × 950 when Full HD was selected. The old rule required at least 1920 × 1080 CSS pixels before applying the desktop grid.
- Fit the Full HD grid to desktop viewports from 1200 × 640 and cap it at 1920 × 1080. Preserve the exact Compact frame, browser preferences, mobile fallback and rotor command paths. Build the dashboard correction into the single private v0.1.25 package.

## DEC-067 — Distinguish the live dashboard fix by firmware version

- ORDER #039.3 identified the original v0.1.25 dashboard on the live device by byte comparison. The resource dispatcher returned that embedded page with `Cache-Control: no-store`; the resolution event and `localStorage` worked against it.
- Activate the Full HD desktop grid from the existing 720-pixel desktop breakpoint, with a frame capped at 1920 × 1080. Keep the larger control styles for larger desktop viewports. Sign the sole private package as v0.1.26 so the corrected build is distinguishable on the device.

## DEC-068 — Identify a distinct source for external azimuth targets

- Context. ORDER #040 preserves UDP and UART while requiring an external TARGET indication. The production controller constructs `AZ:x.y\r` from measured position only. The WSJT-X path caches a distinct target for explicit GO. [Position reply](https://github.com/dk1aj/Yaesu-G1000DXC-Remote/blob/main/src/pstrotator.cpp#L139-L154) · [WS target handling](https://github.com/dk1aj/Yaesu-G1000DXC-Remote/blob/main/src/azimuth_control.cpp#L32-L91)
- Alternatives and risk. An existing independently identified target packet would satisfy the transport constraint. Interpreting movement feedback as a target would make position changes overwrite the selected destination. A new controller message would require authorization for a protocol change.
- Approval. The initial ORDER #040 retained existing UDP and UART. The revised order explicitly authorizes adding a separate informational controller transmission. DEC-069 records the selected interface.

## DEC-069 — Export fresh WS targets independently of position feedback

- Context. The Yaesu controller caches WSJT-X bearings for explicit GO and sends measured geographic feedback from UDP 12000. The revised ORDER #040 authorizes the missing informational link.
- Decision. Send `TARGET:ddd<CR>` from UDP 12002 to the configured Knob on UDP 12001. Keep the existing position socket and command parsing. A separate sender port keeps older Knob firmware from interpreting the frame as a malformed position reply. The existing Knob receive socket validates the new frame separately. Retain the current browser poll and use a shared atomic selection and alert revision for both displays.
- Alternatives and risk. Mixing target and position on the original sender port could invalidate ACTUAL on older Knob firmware. A target query would require another polling path. UDP loss can delay the indication until the next fresh repeat. Existing controller commands remain unacknowledged, so clear the matching alert after a successful local GO or STOP send.
- Approval. The operator approved the minimal informational integration, offline verification and separate private controller package in revised ORDER #040. Physical installation remains pending separate approval.

## DEC-070 — Distinguish an unavailable TARGET from an explicit zero

- Context. The live v0.1.27 Knob showed 0° and no pending alert while the Yaesu returned measured `AZ:0.0<CR>` and the observed WSJT-X Status packets contained no DX locator. The initial selection state displayed zero. An endpoint change could clear the pending flag without a command.
- Decision. Store target validity with the existing atomic selection. Show an unavailable readout and hide the target needle before the first genuine selection. Reject GO while the selection is unavailable and preserve PARK and STOP. Keep the last valid target, duplicate comparison and pending state when the transport restarts. Add read-only target packet counters and a revision for live diagnosis.
- Alternatives and risk. Ignoring a zero on the target channel would suppress a valid north target. Treating the measured azimuth as a selection would mix position and command state. The live source still requires a valid WSJT-X Status and the separate Yaesu ORDER #040 firmware.
- Approval. ORDER #040.1 authorizes the scoped fixes, offline verification and signed private v0.1.28 candidate. Device writes require separate approval.

## DEC-071 — Acknowledge the position query when feedback is unavailable

- The live Yaesu received 21 `AZ?` requests and suppressed each numeric reply. Its ADC repeatedly read 224 below the calibrated minimum of 240. The v0.1.28 Knob inferred a link failure from the silence.
- Return `AZ:NA<CR>` to the configured Knob on the current UDP position endpoint. Treat this as valid controller contact with an unavailable measurement. Retain the prior sample age for the stale label. GO and PARK require fresh numeric measurements. The target feed and query cadence remain independent.
- Sending an old angle as current would hide feedback loss. Changing the calibration would admit a value outside the approved range. Both updated packages are required for an independent link indication during unavailable feedback.
- ORDER #040.2 authorizes the scoped changes and offline verification. Device installation requires separate operator approval.

## DEC-072 — Refresh the first measured needle independently of bearing changes

- The installed Knob reported a valid zero with its first position reply. The passive controller log and independent UDP replies confirmed measured zero. The normal native v0.1.29 drawing path also displayed north. The exact physical cause of the missed indication remains unknown.
- Issue one extra invalidation of the ACTUAL shaft and head after the first valid sample reaches the visible dial. The existing face tick performs it at least 120 ms after the sample. Invalidate the pending refresh on feedback loss. The draw cache then avoids repeated updates at a stationary bearing.
- A fabricated startup position would conceal sensor failure. The measured samples support retaining the lower bound. Keep the Yaesu firmware and existing measurement and motion gates.
- ORDER #040.3 authorizes the Knob changes, stationary diagnosis, offline regressions and signed private package. Hardware installation requires operator approval.

## DEC-073 — One glass surface per favorite

- ORDER #042 requires symmetrical cards and integrated edit controls within the existing dashboard.
- Use the existing two-button card structure as a single visual surface. Keep their hit areas separate. Align the number and amber azimuth on the first line and wrap the name beneath. Compact spacing fits the five rows within the 800 × 480 card.
- Verify identical size and spacing and the complete editor flow through the offline browser fixture. The v0.1.30 publication precedes the v0.1.31 redesign.

## DEC-074 — Static glass plate and native needle rendering

- ORDER #043 requests premium glass on the physical dial while retaining the display geometry and controls. The isolated overlay preserves v0.1.31 for its ORDER #042 acceptance.
- Use a read-only RGB565 plate for the radial light and perimeter bevel. Use native LVGL gradients, short strokes and small triangular facets for the moving elements. Compute protected caption gaps only when a bearing is rendered. Avoid invalidating unchanged ring colors.
- Compare both rotations and host draw work against v0.1.31. Reserve selection of the next release version, full signed installation build and packaging until the ORDER #042 acceptance.

## DEC-075 — Dynamic ring with geographic-only telemetry

- ORDER #044 authorizes the dynamic native dial and v0.1.33 package. The accepted v0.1.32 release is the rollback baseline.
- Use a visible geographic qualifier whenever there is insufficient evidence to resolve the requested mechanical route. Keep PARK conservative by drawing only the measured geographic portion shared by possible mechanical paths. The endpoint remains unverified at geographic north.
- Reuse the existing position, selection and command state. Adding mechanical turn or park acknowledgment to the protocol would require a separately approved controller and protocol change.

## DEC-076 — Separate active indicators from decorative opacity

- ORDER #044.1 corrects the weak visibility reported on the installed v0.1.33 dial.
- The ring switch and opacity govern the inactive decoration. The red arc and active PARK segments have their own fixed widths, saturated colors and full opacity. Their visibility continues to depend on valid telemetry and existing display state.
- Verify real RGB565 pixel values and the partial transfer transform in both rotations. Live panel acceptance is pending an authorized installation.

## DEC-077 — Clockwise geographic angle on the red arc

- ORDER #045 defines the red arc as the clockwise geographic angle from measured ACTUAL to TARGET in every motion state.
- Derive the arc directly from the two needle bearings. Check exact equality before rounding the span for LVGL. Keep whole-degree readouts and the existing PARK segments. Leave the PARK status field blank at geographic north.
- Verify the affected LVGL paths in both rotations and validate the signed non-erase package.

## DEC-078 — Reset the shared target when PARK is sent

- ORDER #046 specifies a 0° TARGET after successful PARK on either interface.
- Select zero at the existing send result in the rotor client. Both interfaces already render the shared selection. The physical dial adopts zero as the reference for its existing PARK indication. The ACTUAL bearing continues to come from position telemetry.
- A reset when PARK enters the queue could take effect even if the request later fails or STOP supersedes it. The controller provides no acknowledgment for the UDP command.
- ORDER #046 authorizes focused offline verification and the signed private v0.1.36 package. The hardware-accepted v0.1.35 remains the recovery baseline.

## DEC-079 — Adopt main for the accepted Rotor-Knob history

- ORDER #047 authorizes a single branch named `main`, starting from the hardware-accepted v0.1.36 history on the former `rotorknob` branch.
- Preserve pre-cleanup GitHub and local refs in a complete private bundle and verify recovery in an empty repository before deleting branches. The prior local and GitHub `main` tips differed and both are recoverable from the bundle.
- Publish the accepted history as `main`, confirm the GitHub default, and then remove the remaining former GitHub branches. The existing tag objects retain their original release commits. [Recovery and ref namespaces](RUNBOOK.md#order-047--branch-backup-and-recovery)
