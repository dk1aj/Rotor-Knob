# Rotor-Knob Firmware Specification

## Accepted firmware baseline — primary v0.1.36 and companion v0.1.0

The operator confirmed the successful installation and hardware acceptance of primary v0.1.36 under ORDER #046.1. The primary ESP32-S3 remains the sole rotor authority for physical controls, configuration, Wi-Fi, webserver and UDP. The ESP32-U4WDH companion provides UART diagnostics. [Primary hardware acceptance](STATUS.md#order-046--park-target-reset-and-hardware-acceptance) · [Companion acceptance](docs/rotor/order031-dual-processor.md#final-operator-acceptance)

## ORDER #046 — PARK target reset in v0.1.36

- After a successful local PARK send in LIVE or execution in DEMO, set the shared TARGET to a valid 0°. Both interfaces use it for the yellow needle and numeric readout. A failed or rejected PARK preserves the previous selection.
- In LIVE, the white ACTUAL needle and the amber PARK segments continue to follow fresh measured feedback. The existing UDP send status reports local delivery to the socket as sent and unconfirmed by the controller.

## Earlier firmware requirements

The versioned sections below record when features were introduced. The latest accepted baseline and subsequent approved specifications govern current operation.

## v0.1.30 — Measured position at startup

- Display a fresh measured 0° position immediately, including when TARGET is unavailable. The white needle must recover after a missed initial panel update while the rotor remains stationary.
- Hide ACTUAL when invalid. Identify an unavailable measurement separately from a stale one. Preserve controller contact, target selection, GO notification and all existing command guards.

## v0.1.29 — Independent controller contact and measured feedback

- Continue the existing `AZ?` position query independently of WSJT-X. A valid measured `AZ:x.y<CR>` establishes controller contact and refreshes ACTUAL. The paired controller sends `AZ:NA<CR>` from UDP 12000 to the configured Knob on UDP 12001 when measured feedback is unavailable. This establishes contact and leaves ACTUAL invalid. A prior measurement is identified as stale. Only recognized replies from the configured controller endpoint establish contact.
- The separate `TARGET:ddd<CR>` feed renews neither contact nor ACTUAL. The last valid selection and its pending alert survive WSJT-X silence, transport failure and reconnect. Identical repeated targets leave the alert unchanged.
- GO and PARK require fresh measured feedback. STOP remains available. The approved ADC calibration, motor protections, controller command framing and Companion UART stay in effect.

## v0.1.28 — External target selection validity

- A target remains unavailable until a valid external packet or an explicit selection. The physical and web readouts show `---` and hide the target needle while the selection is unavailable. A deliberate zero or a validated `TARGET:000<CR>` establishes a valid 0° selection. GO requires a selection, while PARK and STOP retain their independent command paths.
- Position feedback, missed packets and endpoint reconfiguration preserve an established target and pending alert. A new distinct external value replaces the target. Existing local target selection and explicit successful GO or STOP retain their established roles.
- `/api/rotor` includes `target_valid`, `external_target_revision`, `external_target_packets` and `invalid_external_target_packets`. Position and target diagnostics can be read independently. The ORDER #040 controller and its UDP wire format are retained.

## v0.1.27 — External azimuth notification

- The controller sends informational `TARGET:ddd<CR>` from UDP source port 12002 to the configured Knob on UDP 12001. The Knob validates the configured controller's IPv4 address, port and a three-digit mechanical request from 000° to 450°. The controller's existing WSJT-X input supplies a geographic value rounded to the nearest whole degree and normalized to 000°–359°. It pushes changes and repeats fresh targets at one-second intervals to recover packet loss. `AZ?` position traffic retains the original ports and framing.
- A distinct external value changes the shared selection and starts a green 1 Hz indication on GO. A duplicate leaves both selection and alert untouched, including after a reconnect, a manual selection or a successful command. The physical display and both dashboard views use the same selected TARGET. ACTUAL continues to use measured position feedback in LIVE. The dashboard receives notification state through its existing status poll and shows steady green when reduced motion is enabled.
- A successful local GO or STOP send dismisses the matching alert. A newer alert survives acknowledgement of an older one. PARK and command-send failures leave the alert pending. The controller's existing unacknowledged GO, STOP and PARK behavior and WSJT-X GO priority still apply. Target reception has no movement path.
- ORDER #040 established the v0.1.27 private station package. ORDER #040.1 supplies the v0.1.28 successor. The separate Yaesu controller update remains private and outside the Knob distribution directory.

## v0.1.26 — Natural Earth Beam Map and dual-resolution dashboard

- Start with Compact at 800 × 480. Full HD uses the available width from 720 CSS pixels and fits desktop window height with a Full HD cap of 1920 × 1080. Apply the saved preset immediately, anchor both layouts at X=0, Y=0, retain mobile fallback, and keep STOP accessible.
- Use a north-up azimuthal equidistant SVG served from primary flash. Generate coastlines from the Natural Earth 1:110m land polygons and country borders from its 1:110m land boundary lines. Share the geographic needle center, both themes, all ten favorites and the existing dashboard controls. Provide independent prefix and 5,000 km ring visibility, reciprocal path directions and an illustrative 10°–180° sector with a 60° default.
- Keep the resolution and map display controls in the browser. Preserve mechanical TARGET handling from 0° to 450°, the physical display, the existing rotor and companion interfaces, and the passwordless dashboard.
- ORDER #039.3 designates `dist/Rotor-Knob-v0.1.26/` as the sole private installation package under the single private release policy. Verify the embedded station SVG against the confirmed local QTH before building or packaging. Keep firmware, exact operator coordinates, projected station maps and location-specific screenshots local. Provide the generic Natural Earth example as a standalone public SVG with the source generator. [Verification and package](docs/rotor/beam-map-v025.md)

## ORDER #038 — AFU Beam Map

### v0.1.24 display and local PNG

- First visits request Map. Later visits restore the browser's selected view. The primary serves the transparent PNG on the same origin. The page decodes it before switching and keeps Compass accessible with a specific message if the PNG is missing or the transfer fails.
- Preserve the source PNG colors and alpha in both themes. The image uses the existing north-up projection, center and uniform scale. Source builds with no local PNG omit the resource without affecting the rotor controls.

### Established map and compass behavior

- The dashboard offers Compass and Map in the existing instrument position. The 800 × 480 desktop frame stays at the viewport origin. The map uses the operator's north-up azimuthal projection and the same SVG pivot as the compass in either theme.
- ACTUAL remains geographic. TARGET retains its full 0–450° mechanical request and renders modulo 360 on the dial. The map displays all named favorites and separates colliding markers along their true bearings. Switching views changes only browser presentation. Target selection and explicit GO, STOP and PARK retain their existing behavior.
- The primary stores the local operator PNG in application flash and serves it upon entering Map from the same origin. Compass remains usable if the map is absent. The display, Companion and controller use their existing paths and configuration.

## ORDER #035 extension — Internal flash settings

- The SD-free primary starts and operates using internal NVS. A card's presence or condition has no role in startup, network provisioning, settings, diagnostics or firmware installation.
- The signed non-erase upgrade preserves the NVS partition and existing `vfo` and `rotorcfg` formats. WLAN profiles stay in `vfo`. Rotor IP and controller settings, display and encoder settings, station data, favorites and the configuration backup remain in `rotorcfg`. Existing web administrator credentials and shared preferences stay in their `vfo` keys.
- Transfer authoritative card settings to NVS with the previous firmware before upgrading. An NVS read or write failure is reported as an internal storage problem. A boot-time failure to read shared settings blocks admin authentication and preserves the existing partition for recovery.

## ORDER #033 — v0.1.20 independent startup

- The primary's WLAN supervisor starts from the saved WLAN profiles and runs the existing provisioning flow when necessary. The transceiver address, discovery, handshake and connection state are outside the Rotor-Knob startup path.
- The production dashboard and CONFIG are served independently of live rotor feedback. The rotor task opens its UDP socket only when WLAN and the configured rotor-controller IPv4 address are available. Fresh, validated `AZ?` replies establish live controller status. GO and PARK retain their fresh-feedback requirement. STOP retains its existing priority and delivery rules.
- WLAN association, live controller feedback and DEMO are separate diagnostic states. The physical `NO LINK` indicator denotes missing fresh rotor-controller feedback. `/api/status` retains its existing fields and uses real live rotor feedback for `link`. `/api/rotor` retains `wifi_connected`, `position_valid`, `link_ok` and `simulated`.

## ORDER #032 — v0.1.19 Liquid Glass web refinement

- The dashboard and CONFIG use theme-specific ambient lighting, translucent glass cards and static directional highlights. The browser renders the backdrop filter locally. The fallback uses the same visual geometry and tinted surfaces without requiring filter support.
- Preserve the v0.1.18 dashboard's 800 × 480 layout, existing typography, compass hit area and scale, needles, favorite values and positions, language switching, theme inheritance and responsive behavior. Retain the current HTTP, UDP, settings and companion behavior.
- The signed v0.1.19 package was the web resource reference for v0.1.20. ORDER #033 carries those resources forward byte for byte.

## ORDER #030 — v0.1.18 diagnostic UART

- The ESP32-S3 starts companion diagnostics asynchronously in normal mode. UART1 uses the existing GPIO38 TX and GPIO48 RX, 2,000,000 baud, 8N1 and CRC-16/CCITT-FALSE framing. The primary retries HELLO every second while the peer is absent. It sends a sequenced PING every five seconds when connected and clears presence after 15 seconds without a valid exchange.
- The serial console command `@companion` and trusted-LAN `GET /api/companion` report presence, advertised firmware and protocol, correlated round-trip latency, communication counters and sampled UART-driver heap deltas. The provisioning hotspot excludes this endpoint. The dashboard makes no diagnostic requests.
- The primary handles only HELLO, PING and PONG on this link. Bluetooth audio, PTT, updates, OTA KEEP, rollback control, settings, reset and rotor forwarding are excluded. The primary remains operational with an absent or unresponsive companion. Installation follows ORDER #029 and requires explicit approval.

## ORDER #031 — Dedicated companion and accepted UART exchange

- Protocol 6 uses `A5 5A` framed messages over the crossed UART1 nets. Primary GPIO38 TX feeds companion GPIO18 RX, and companion GPIO23 TX feeds primary GPIO48 RX. Companion v0.1.0 replies to HELLO with protocol and firmware version and echoes the four-byte PING sequence in PONG.
- The companion application uses the existing factory slot at `0x10000` with its qualified bootloader and partition table. Keep the same-device recovery backups private and follow the [recovery runbook](RUNBOOK.md#companion-recovery-qualification).
- The live link, automatic reconnection and 361/361 valid LIVE samples passed. The operator confirmed the observed GO and PARK commands were intentional and confirmed no unintended movement. The accepted observation lasted 30 minutes. The original 60-minute requirement was cancelled.

## ORDER #026 — v0.1.16 trusted-LAN web operation

- The dashboard, CONFIG, nonsecret status and diagnostics, TARGET, GO/STOP/PARK, favorites, ordinary settings, AZ? test and nonsecret export are passwordless on the trusted LAN. This supersedes earlier web login requirements for these workflows.
- Require administrator credentials for controller and UDP settings, Live/Demo, Wi-Fi/IP settings, saved Wi-Fi profiles, credential changes, OTA, backup/restore, reboot, card recovery, diagnostic logs, raw display captures and core dumps. Retain the Wi-Fi setup portal. Rotor POSTs and web administration are disabled while the open provisioning hotspot is active.
- Use the existing credential store and explicit Administration form. Deny missing or rejected credentials with HTTP 403 and an explanation. The shipped login can enroll a custom password for administration. Normal pages issue zero credential probes and no browser challenges.
- Preserve `X-Rotor-Request: 1`, validation, generation and revision checks, explicit GO/PARK, STOP priority, controller authorization and no replay. Rotor POSTs accept the device IP address or `rotor-knob.local`. Keep HTTP on the trusted LAN and block Internet exposure.
- Preserve the DK1AJ boot, 360 × 360 physical display, 800 × 480 dashboard geometry, NVS keys, build identifiers and historical credits. Package the pinned ESP-IDF 5.5.5 / ESP32-S3 / LVGL 9.3.0 build with the existing RSA-3072 key and non-erase layout.

## Accepted product baseline — ORDER #019

The operator confirmed hardware acceptance of Rotor-Knob v0.1.12 on 2026-12-22, accepted firmware v0.1.13 in ORDER #024 and confirmed installation and authorized release publication of v0.1.15 in ORDER #025.1. The accepted ORDER #025.1 package was `dist/Rotor-Knob-v0.1.15/`, with ESP-IDF 5.5.5, ESP32-S3, `VFO_RADIO=rotorknob`, LVGL 9.3.0 and the established RSA-3072 signing key. The accepted v0.1.9 LVGL Pro XML defines the physical layout, with the approved needle-foreground update from ORDER #016. ORDER #018 provides passwordless ordinary web configuration with protected commands and sensitive operations. ORDER #019 provides the approved 800 × 480 web dashboard. See `docs/rotor/releases/v0.1.15/acceptance.md` for the current operator confirmation and `docs/rotor/order019-integration.md` for earlier direct device observations and measurement limits. Earlier order-specific sections preserve release history.

ORDER #022 confines the active project and build entry point to `VFO_RADIO=rotorknob`. The accepted board, settings schema, diagnostic interfaces, protocol and application behavior are retained. The shared no-radio interface and common code used by the accepted firmware remain dependencies. Previous firmware packages, Git tags and original recovery files are preserved. Cleanup verification compares the executable application segments against the accepted signed v0.1.12 image. See `docs/rotor/order022-cleanup.md`.

ORDER #023 specifies the accepted v0.1.13 DK1AJ boot screen. The full original grayscale image, centered with its proportions and lighting preserved, is retained as historical artwork. The existing animated arc, zoom, label fades, 2,900 ms splash and 320 ms fade into the already constructed rotor screen are retained. Visible product names use Rotor-Knob.

ORDER #024 replaced the boot artwork in v0.1.14 with the original transparent circular DK1AJ PNG. The 216 × 216 centered RGB565A8 artwork retained its alpha plane and source proportions. ORDER #025 used v0.1.14 as its baseline and enlarged the artwork for the subsequently accepted v0.1.15.

ORDER #025 uses the signed v0.1.14 build as its baseline. The v0.1.15 artwork fills the animated ring while preserving the original PNG, aspect ratio, alpha and a narrow gap to the ring at maximum zoom. The operator approved removal of both separate splash labels. The original timing and transition, ring geometry and normal rotor operating screen remain specified as before.

**Antenna Bearing — CANCELLED / NOT PLANNED.** The proposed DX locator feed, geographic bearing calculation, Short Path, Long Path and Distance functionality are removed from the development roadmap by ORDER #014. Existing station callsign, optional Maidenhead locator and stored path preference remain part of the accepted configuration schema. The controller's existing independent WSJT-X behavior remains in force.



## Purpose and scope



Develop an independent Rotor-Knob firmware for the existing Waveshare ESP32-S3 Knob Touch LCD 1.8-inch hardware. Preserve working hardware drivers and reuse the existing LVGL, touch, encoder, Wi-Fi provisioning, web configuration, persistent settings, diagnostics, and host UI facilities where they fit.



The Yaesu-G1000DXC-Remote at https://github.com/dk1aj/Yaesu-G1000DXC-Remote is the operator-accepted production controller. This project may communicate with it using its existing network protocol. It must not modify that controller.



## Product behavior



- Present an original round rotor interface on the 360 x 360 display.

- Show ACTUAL, TARGET, GO, STOP, and PARK.

- Keep the configured station callsign and optional validated Maidenhead locator available in CONFIG. Antenna Bearing and the proposed DX locator display/calculation are cancelled under ORDER #014.

- Keep STOP permanently visible on the main dial and graphical web dashboard. In CONFIG use Back to return to the dial (ORDER #011.2).

- Under ORDER #012 the physical rotary encoder is the sole local TARGET input, with the controller's mechanical request range of 0 through 450 degrees. The compass ring, both needles and the background are display-only. The physical CONFIG favorites list is read-only; the existing web selection and editing remain available. ACTUAL is exclusively the fresh geographic UDP position. Keep the approved face free of additional labels.

- Make GO and PARK explicit operator actions. Boot, Wi-Fi association, reconnection, receipt of WSJT-X data, and stale-data recovery must never initiate movement.

- Show unavailable and stale position data as such. Never infer mechanical position from a geographic heading or from command success.

- Preserve the production controller's fresh WSJT-X target priority. The controller remains authoritative for choosing a fresh WS target over the manual Knob target.

- Preserve the validated station locator and existing stored path preference in configuration. Rotor-Knob continues to use the verified geographic AZ? feedback and the explicit operator TARGET.

- The initial concept is documented in `docs/rotor/01-face.svg` and `docs/rotor/01-face-housing.svg`. The accepted layout is the native v0.1.9 preview at `docs/rotor/previews/v0.1.9/rotor-layout-preview.png`, derived from the operator's final XML. These are design artifacts, not live telemetry.

- The instrument face uses clockwise geographic azimuth, a 5-degree minor / 30-degree major compass scale and a display-only 360-degree compass ring. ACTUAL is the verified UDP geographic position; the common-pivot ACTUAL needle/value are white and the selected TARGET needle/value are amber. The mechanical 0–450 request range does not turn geographic feedback into mechanical-position telemetry.

- A blue segmented arc may show the shortest geographic angular difference only. It must not be described as mechanical travel or controller progress. Green is allowed only after fresh verified geographic tolerance data; gray represents unavailable feedback. Each state must be driven by validated data, never by a command send.

- Native-face demonstration values are ACTUAL 072 degrees, TARGET 128 degrees, and remaining geographic difference 56 degrees. Demonstration/preview status must be clear and must never be confused with live rotor state.

- Persist configuration through existing project settings facilities. Keep credentials out of logs and diagnostics.



## Existing controller network contract



Evidence reviewed from the accepted controller source and README:



### Knob command channel



- The PstRotator UDP listener is on controller port 12000. The controller sends AZ? replies to UDP port 12001.

- GO and PARK require datagrams from the configured authorized Knob IPv4 address and UDP source port 12001.

- STOP is accepted before the controller's source authorization check; do not assume STOP is source-restricted.

- GO: XML payload with a decimal target, formatted as <PST><AZIMUTH>ddd</AZIMUTH></PST>. The controller accepts a mechanical target from 0 to 450 degrees. Fresh WSJT-X target data can supersede this requested value.

- STOP: <PST><STOP>1</STOP></PST>.

- PARK: <PST><PARK>1</PARK></PST>.

- All three command payloads are sent to UDP destination port 12000. GO and PARK are authorized by source IP and source port; STOP has no such source check in the inspected implementation.

- The commands are datagrams; there is no documented command acknowledgement in this interface. The UI must report command sent/unconfirmed unless another verified status channel supplies acknowledgement.



### Position query



- Send the exact ASCII datagram `<PST>AZ?</PST>` (14 bytes, no terminator) to UDP port 12000.

- A measured reply is `AZ:x.y<CR>`, sent to UDP port 12001. See v0.1.29 for the paired controller's explicit `AZ:NA<CR>` status.

- This reply is geographic azimuth only, normalized modulo 360 degrees. Under ORDER #006 it is the UI's ACTUAL geographic azimuth. It must not be used to claim a specific mechanical position or overlap turn.

- Missing replies are not a zero-degree position.



### WSJT-X target input



- The controller listens on UDP port 2236 for the documented binary WS protocol.

- Status messages can contain DE and DX Maidenhead locators; the controller calculates the short-path target.

- A valid WS target is preferred for 35 seconds. If it expires, the controller uses the manual Knob target on the next explicit GO. WS reception alone does not move the rotor.

- Rotor-Knob preserves this controller-side priority. ORDER #040 displays the informational bearing in v0.1.27. Other WS target metadata remains outside the UI scope.



### Other protocol



The controller's TCP rotctld endpoint listens on port 4533. The inspected P command currently returns not-available for position. Do not treat it as a position source.



Protocol source files reviewed in the accepted controller repository: README.md, include/azimuth_control.h, src/azimuth_control.cpp, src/pstrotator.cpp, src/rotctld.cpp, and src/ws_protocol.cpp.



## Position telemetry limitation



The controller internally measures calibrated mechanical position from its ADS1115 and prints mechanical position, geographic position, validity, direction, movement, target, and fault details on its USB serial diagnostics. The PstRotator UDP query exposes only geographic position. The inspected rotctld position query is unavailable. No verified LAN endpoint for the controller's mechanical position or movement state was found.



Under ORDER #006, the first Rotor-Knob implementation must:

- Use fresh, valid UDP AZ? geographic feedback as ACTUAL, with a white numeric readout and dynamic white needle.

- Show ACTUAL as `---` and hide its needle only when feedback is missing, invalid, or stale.

- Calculate remaining geographic angular difference from ACTUAL and selected TARGET.

- Show the requested target as a request, not as confirmed controller state.

- Show GO, STOP, and PARK as sent/unconfirmed unless a verified acknowledgement path is later approved.

- Never edit the production controller to add telemetry.



A read-only PC gateway consuming the controller USB serial diagnostics is a possible future design, subject to separate approval and a documented serial format, ownership, and network interface. An independent sensor/bridge is another option. Neither is included in the approved implementation baseline.



## Reusable project architecture



- Hardware abstraction: preserve components/board, components/panel, components/hal_touch, and components/hal_encoder.

- UI: add a rotor face that follows the existing LVGL lifecycle and host rendering conventions. Keep drawing and touch handling separate from network control.

- Rotor core: use a small state model for requested geographic target, optional explicit mechanical target, feedback freshness, command result, and external target-source indication.

- Station configuration: persist the validated optional locator and existing path preference. The proposed Antenna Bearing feature and related DX data interface are CANCELLED / NOT PLANNED.

- Network: implement a narrow UDP client/adapter for the verified command and geographic query formats. Avoid changing the existing web configuration server's responsibilities.

- Settings: add rotor-specific settings through the existing KV/NVS and web configuration patterns, with range validation and safe defaults.

- Diagnostics: expose Wi-Fi state, controller endpoint, last command and timestamp, query age, geographic feedback age, mechanical feedback availability, and parse/error counts. Never log passwords.

- PC validation: provide a deterministic controller simulator and protocol tests, plus LVGL host screenshots and interaction checks. Simulator output must not be confused with real measured position.



## Hardware and compatibility constraints



The board pin map and panel documentation are inconsistent: board_pins.h comments identify ST77916, while the panel header, driver, and initialization sequence identify SH8601. The resolution is consistently 360 x 360. The existing display path is operator accepted with v0.1.9. Resolve exact controller identity against the board revision before any future board or display-driver change. Preserve all driver source and vendor copyright/license notices.



No motor driver, ADC position sensor, or rotor feedback wiring is identified on the Rotor-Knob board pin map. Do not assume the Rotor-Knob can independently read the controller's analog position.



## Validation requirements



- Unit tests for command formatting, target bounds, coordinate conversion labels, stale thresholds, malformed packets, and explicit-action/no-auto-start invariants.

- Host simulator tests for controller command reception, authorized-source behavior where modeled, geographic AZ? replies, packet loss, stale feedback, and reconnects.

- LVGL host tests for inert ring/needle/background touches, command button geometry, swipe cancellation and explicit taps in both orientations, 0/450-degree encoder selection, ACTUAL unavailable/stale states, visible dial STOP and UI behavior when command delivery is unconfirmed.

- WS priority cases: fresh WS target takes precedence on explicit GO; expired/missing WS target allows the selected Knob target; receiving WS data never starts motion.

- Before any future hardware test, separately confirm display revision, network addresses, command effects, controller stop behavior, actual telemetry source, and recovery procedure.



## Acceptance boundary



A UI prototype and simulator can validate interaction and the known UDP contract. They cannot establish mechanical turn count, electrical compatibility, real controller acknowledgement, motor safety, or hardware compatibility. These require separate evidence and approval.



## ORDER #006 implementation note



ORDER #006 defines ACTUAL as the validated, fresh geographic position received over AZ?. Display it directly in white and move the white needle with it. When data is missing, invalid, or older than the freshness limit, show `---` and hide that needle. This gives geographic heading, not a mechanical-turn count; no separate mechanical telemetry is required. The amber target is the operator's selected request. GO, STOP, and PARK sends remain unconfirmed. Startup and reconnect perform only position queries.



The verified controller interface exposes geographic AZ? feedback. Controller movement/fault state, mechanical turn count and WSJT-X target metadata remain outside the current UI. The round face shows the accepted ACTUAL, TARGET, remaining-angle and connection readouts. Antenna Bearing and any related DX-feed work are cancelled under ORDER #014.



## ORDER #010 revision 2 — Configuration



- Rotor: editable controller IPv4, UDP command and local ports (12000 and 12001 by default), encoder increments of 1° or 5° (default 5°). A connection test sends only AZ?. The accepted controller's documented GO tolerance is ±2.5° and PARK target tolerance is 0° (`include/virtual_rotor.h`, blob `1714a11c2b96af992140fe5e426f73465d0ee9b1`, lines 11 and 149–150). Display those as read-only documented constants; AZ? has no tolerance field. The independent geographic ring tolerance remains 2°.

- Display: brightness 10–100%, normal/inverted 0°/180°, Off/Analog/Digital screensaver and idle time in minutes, progress ring enable and opacity 0–100%. Preserve the approved face and wake-only first input on the screensaver. Keep STOP permanently accessible on the dial and throughout a CONFIG session opened with an outstanding explicit local GO/PARK request.

- Station: DK1AJ default callsign, optional validated 4/6/8-character Maidenhead locator and short/long-path preference. These are existing persistent station metadata fields. ORDER #014 cancels future antenna-bearing calculations, and the accepted configuration schema retains both fields.

- Network: edit preferred Wi-Fi credentials through the existing NVS Wi-Fi profile store. DHCP is default; static IPv4, mask, gateway and optional DNS are validated and take effect on reboot. Report current IP and connection status.

- System: Live/Demo mode, hardware-available haptics, version, diagnostic counters and unconfirmed send status, explicit reboot, local configuration backup/restore and authenticated file export/import. Demo simulates geographic feedback locally, clearly marked DEMO, and opens no real rotor connection.

- Both CONFIG and the authenticated Rotor-Knob web page use the same validated, versioned NVS configuration and generation. Existing Wi-Fi profiles remain in their NVS store. The dedicated active configuration and local recovery snapshot are independent of SD card availability. The previous firmware's KV endpoint and display settings are migrated on first boot when available.

- The configured UDP ports may be changed for compatible controllers. The accepted production controller's existing documented command/source constraints remain 12000/12001; changing the Knob does not reconfigure the controller. No queued command survives configuration change or reconnect. Only explicit GO/STOP/PARK can act in Live, and all sends remain unconfirmed. Guard each send against the current configuration generation and mode.



## CONFIG follow-up — Firmware version and input



- Display the compiled ESP-IDF app descriptor version centered immediately below the connection status, in small muted blue-gray type. The foreground version label must remain legible for all needle headings. `docs/rotor/01-face.svg` contains a design example; the actual firmware supplies the version at runtime.

- CONFIG is an independent LVGL button. Preserve its visible geometry, extend the invisible hit area to the curved bottom edge while keeping STOP separate, and retain button identity throughout a touch. A CONFIG tap never changes TARGET. The dial redraws only when its display state changes, and waits while the configuration screen is active.



## ORDER #011 revision 3 — LIVE interoperability and configuration



- Controller source `src/pstrotator.cpp` (blob `9f996b7a6beeff05750dfa73ea4d59824be27892`, lines 143–153 and 267–280) requires `<PST>AZ?</PST>` and replies to the requester's IP on UDP 12001 from UDP 12000. Bare AZ? was an implementation defect through v0.1.2. The response is a geographic angle in [0,360), rounded and normalized, with CR. An invalid reply from the configured controller invalidates ACTUAL immediately; wrong-source data is ignored and feedback expires after 3000 ms. Only queries are automatic, including after Wi-Fi reconnection.

- GO/PARK are authorized by configured source IPv4 (KNOB_IPV4) and UDP 12001; see `include/azimuth_control.h` and `src/azimuth_control.cpp`. Preserve controller-side WSJT-X priority and mechanical 0–450 requests, GO ±2.5°, PARK 0°. No motor state or acknowledgement is inferred from feedback.

- Keep the approved dial and all three main controls. Hide STOP in ordinary CONFIG. When explicit GO/PARK is outstanding at CONFIG entry, latch STOP for that session across every page, even after reaching the requested geographic angle, losing/staling feedback or explicitly requesting STOP. Dial is an immediate return and Back retains hierarchical navigation. No menu navigation sends a movement command. Demo never sends rotor UDP.

- Station editor provides direct uppercase letters A–X, digits 0–9, clear/backspace, explicit Save and Cancel. Optional unset locator remains supported; a nonempty value must have 4, 6 or 8 valid characters under shared validation. Preserve DK1AJ. Web and touch use the same NVS record and generation; web login initialization/change use the existing authenticated route. No bearing calculation is in this order.

## ORDER #011.1 revision 2 — CONFIG navigation and needles (v0.1.4)

- Supersede the separate Dial button from ORDER #011. Back has one fixed size, style and position throughout CONFIG. Back from an editor returns to the category, Back from a category returns to CONFIG, and Back from CONFIG returns to the dial. Keep explicit Save/Cancel where provided and the session-latched STOP when an explicit movement request was outstanding. Navigation must never emit a movement command.
- The white ACTUAL and amber TARGET needles have filled triangular arrowheads and the common center (180,180). Preserve the approved instrument face, colors, compass scale, progress ring, control geometry and ACTUAL freshness rules. Nominal tip radii match the SVG at 160 and 153 pixels. Choose clear arrowhead geometry along the exact bearing when a label or rounded control occupies that space, with tip radius beyond the 119-pixel inner circle and within the outer 172-pixel ring. Leave a visible margin to the circular glass. The narrow strip below the command row may use a compact triangle with a horizontal base and radial tip.
- Draw shafts and heads above the inner circle; keep compass glyphs legible and controls touch-accessible. The needle draw objects encompass all vertices and stroke margins and are non-clickable. Coincident headings use a white outer needle and amber inner triangle so both colors remain visible.
- Verify actual LVGL framebuffer arrowheads and native 360 × 360 views at 0°, 45°, 90°, 135°, 180°, 225°, 270°, 315°, closely spaced and coincident headings, 072°/128°, missing/stale ACTUAL and both rotations. Run the existing UDP, configuration, NVS and web regressions before generating the signed v0.1.4 non-erase package.



## ORDER #011.2 — CONFIG correction and local graphical dashboard (v0.1.5)

- Use a single centered 120 × 36 Back button with an 8-pixel invisible click extension, LVGL press lock and independent click event on every CONFIG page. Keep hierarchical Back, explicit Save/Cancel and the approved 360 × 360 dial. Remove all CONFIG STOP controls and conditional menu command paths. Direct physical STOP access in CONFIG now requires Back through the hierarchy to the main dial. Web STOP remains visible throughout the dashboard.
- The authenticated HTTP root serves a single locally embedded gzip page. /config retains all five validated configuration categories and password initialization/change. Use local browser preferences for English/German and light/dark theme.
- One shared atomic mechanical TARGET (0–450 degrees) feeds both interfaces. Compass selection maps to geographic 0–359 degrees. Selecting a bearing, rotary encoder adjustment or favorite modifies TARGET only. Explicit GO/PARK act through the existing guarded UDP service. STOP takes priority over pending commands. Use generation, observed TARGET, boot session and command revision for browser GO/PARK. Requests are never automatically retried or replayed. A requested UDP send is unconfirmed.
- Geographic ACTUAL remains white and TARGET amber with arrowheads. Show numeric values and the shortest geographic remaining angle. Hide ACTUAL upon invalid, missing, stale or disconnected feedback. Include sample age in browser freshness calculation. Display connection, live/Demo mode and compiled firmware version.
- Ten named favorite slots with 0–450-degree targets persist in a separate versioned NVS record in the existing namespace. Use revision-checked writes with one server-authoritative list. Edit favorites on the web dashboard, select them from either the web dashboard or the Rotor > Favorites submenu. On-device CONFIG backup retains its original layout. Favorites persist independently. Existing configuration and credentials remain intact on upgrade.
- Reuse Basic authentication and forced password setup. Require X-Rotor-Request: 1 on all authenticated POST endpoints. Cross-origin browser requests cannot set it without a successful CORS preflight. The server grants no CORS access. Frame protection applies to authenticated pages. File exports omit Wi-Fi and web passwords. Existing on-device backup retains Wi-Fi profiles. Validate JSON, integers, bounds, favorite names, generations and command revisions on firmware.
- Build ESP-IDF 5.5.5 / esp32s3 / rotorknob using the established RSA-3072 signing key and unchanged non-erase plan. Verify simulated UI, HTTP and UDP behavior, resource budgets and browser captures. Physical runtime heap, Wi-Fi latency, touch responsiveness and current addresses require separately authorized v0.1.5 acceptance.

The historic conditional STOP and credential-export decisions above are superseded by this order.

## ORDER #011.3 — Web dashboard routing hotfix (v0.1.6)

- With the configured device on its normal network, the authenticated GET `/` must serve the embedded gzip Rotor-Knob dashboard. Authenticated GET `/config` must serve the existing rotor configuration HTML. Preserve the existing password-initialization flow and Wi-Fi provisioning portal when the hotspot is active.
- The `rotorknob` variant excludes the shared legacy radio page, its `/radio`, `/api/radio` and `/api/radio/set` routes, and both legacy radio/index HTML resources from its build. The independent Rotor-Knob route is selected before any generic radio readiness test. The dashboard content, dial, NVS settings, CSRF/authentication rules and rotor service remain as in v0.1.5.
- Verify the actual production HTTP page handlers, the variant predicate, route registration, authentication, response headers, exact embedded binary resources and resulting ELF/signed image. The regression must fail on v0.1.5's legacy radio fallback with an always-ready clock client and pass on v0.1.6.
- Build ESP-IDF 5.5.5, ESP32-S3, `VFO_RADIO=rotorknob`, established RSA-3072 signing key and non-erase installation plan. Installation and physical acceptance remain separately authorized.

## ORDER #011.4 — Compact dashboard (v0.1.7)

- The operator confirms v0.1.6 firmware and web interface are operational. At an 800 × 480 CSS-pixel viewport, render the whole dashboard without horizontal or vertical page scroll, including ten favorites and while the favorite editor is open. Use a compact header with connection and firmware version, an approximately 300-pixel square compass on the left, three geographic/target readouts, a two-column five-row favorite list on the right, and an always-visible manual target and GO/STOP/PARK control row.
- Use a responsive CSS grid and flexible favorite rows. The compact landscape breakpoint covers 720px and wider viewports with heights 440–700px. Preserve responsive stacked phone layouts and the larger desktop layout. Use a localized accessible edit control in compact mode, preserve Save/Delete/Cancel and maintain the existing full-name edit field. No CSS zoom or whole-page scaling.
- Preserve English/German and both themes, all existing dashboard actions and command feedback, authentication/CSRF, installed firmware routes, the shared rotor service and state, NVS favorites, DEMO/LIVE, UDP semantics and physical 360 × 360 LVGL dial.
- Test 800 × 480 and 1024 × 600 in both languages and both themes with exact viewport/scroll, control-size, hit-test and clipping assertions. Test the 800 × 480 editor open and closed, stale/reconnect and explicit motion behavior in simulation. Capture all four language/theme combinations at 800 × 480, 1024 × 600, 1920 × 1080 and 390 × 844 phone portrait. Build signed v0.1.7 with the existing ESP-IDF 5.5.5/ESP32-S3/rotorknob configuration and unchanged non-erase installation plan.

## ORDER #012 — Physical dial correction (v0.1.8)

- GO is centered at (180,180). STOP and PARK are symmetric at (126,228) and (234,228), respectively. Each visible control is 78 × 36 pixels, with an 86 × 44 pixel LVGL touch rectangle. Keep the touch rectangles disjoint and inside the compass ring. The needle pivot remains at the display center beneath GO; preserve existing colors, typography, compass scale, needle and readout semantics.
- Only a deliberate touch originating on a command button may issue its explicit action. Cancel the press if it leaves the hitbox, wanders more than 12 pixels on either axis, becomes a gesture, or loses the input device. A cancelled press stays cancelled until a new press. Touching or swiping the compass, needles or background never changes TARGET or initiates a command. Verify normal and inverted display orientation.
- The operator clarified that permanently visible STOP applies to the dial. CONFIG retains the original Back navigation and settings. The local encoder is the sole local TARGET input (0–450 degrees, selectable 1° or 5° steps). Physical favorites remain visible as a read-only list and may be edited or selected in the unchanged web dashboard. This supersedes the earlier physical ring and CONFIG favorite selection behavior.
- Build v0.1.8 using the recovered ESP-IDF 5.5.5 environment and persistent RSA-3072 key. Verify native SVG/LVGL geometry, gesture and encoder regressions, UDP behavior, embedded web resources and the non-erase package. Keep drivers, GPIOs, controller and existing HTTP routes, authentication and CSRF intact. Physical installation remains separately authorized.

## ORDER #012.1 — Operator LVGL Pro layout (v0.1.9)

- The operator's `D:/DOKU/GURU/Rotor-Knob-Layout/screens/rotor.xml` supersedes the earlier visible control positions and dimensions. GO is at (124,200) with size 111 × 40, STOP at (72,275) with size 60 × 30, PARK at (233,274) with size 60 × 30 and CONFIG at (122,307) with size 120 × 30. Coordinates refer to the top-left corner. Use the XML label positions, colors and other visual attributes. When no font is specified, retain native Montserrat fonts.
- Preserve live compass, dynamic needles, ACTUAL/TARGET/remaining values, link status, compiled firmware version, command callbacks, CONFIG navigation and encoder-only local TARGET. Keep all visible controls accessible with disjoint effective hit areas inside the compass ring and existing gesture cancellation. Confirm both display rotations in native LVGL 9.3.0 and complete UDP regressions.
- Use ESP-IDF 5.5.5 with the persistent SDK configuration and signing key. Generate a native 360 × 360 approval preview. The current layout integration inherits the already selected v0.1.9 version. Installation remains separately authorized.

## ORDER #016 — Foreground needles (v0.1.10)

- The operator-accepted v0.1.9 remains the baseline. For v0.1.10 bring both white ACTUAL and amber TARGET shafts into the foreground above the existing button faces and labels, retaining the already foreground arrowheads. Preserve their exact rendering geometry, colors, movement, freshness and overlap handling. Maintain compass/readout and pivot legibility as before.
- All four needle draw objects remain non-clickable and transparent to touch. Preserve every control's geometry, extended hit area, callbacks and gesture handling. The physical encoder remains the sole local TARGET input. STOP must remain accessible at all bearings, including when a needle crosses the button.
- Verify native pixel rendering over GO/STOP/PARK, actual touch dispatch in both rotations and STOP input search at every integer heading. Run the existing native/UDP regressions and build signed v0.1.10 using the approved ESP-IDF 5.5.5 and LVGL 9.3.0 configuration. Deliver a 360 × 360 preview and verified non-erase release package. Hardware installation is separately authorized.

## ORDER #018 — Passwordless web configuration (v0.1.11)

- Starting from v0.1.10, normal GET `/` and `/config`, GET `/api/rotor`, the read-only connection test, nonsecret export and ordinary settings saves must work in a fresh browser without HTTP Basic authentication or forced password setup. This supersedes the blanket web-login requirement in earlier orders for the Rotor-Knob variant.
- Permit anonymous saves only for encoder step, display, station and haptic fields. Require existing authentication for every other save field, including controller endpoint, ports, network settings and Live/Demo mode. A mixed save is rejected before mutation without valid authentication. Default-password setup is required only for the existing protected LAN operations; `/config?login=1` explicitly initiates sign-in.
- Preserve authentication for TARGET and favorites, GO/STOP/PARK, internal backup/restore, credential changes, diagnostics downloads, OTA, reboot and shared administrative routes. Require `X-Rotor-Request: 1` for every Rotor configuration/command POST and protected POST route. Keep validation, generation/revision checks, explicit command intent, no automatic movement/replay, and Wi-Fi provisioning behavior. Omit all password fields from status and portable exports, and ensure ordinary saves never write Wi-Fi profiles.
- Preserve the v0.1.10 physical display, input and controller behavior, other firmware variants and existing signed packages. Verify real handler permissions, fresh Edge profile access, protected controls and native/UDP/NVS regressions. Build signed v0.1.11 with the existing ESP-IDF 5.5.5 SDK and RSA key, and prepare a local non-erase package. Hardware installation remains separately authorized.

## ORDER #019 — RotorControl web interface at 800 × 480, Phase A

- Use the Apache-2.0 RotorControl reference `stefan-wr/esp-rotor-control` (main revision `5fc365141f3f5ec8ea12c8b2213d6e7a8246ce44`), its petrol-blue palette, white ring, yellow controls, rounded panels and compact two-column layout. At 800 × 480 the complete home page must fit without scroll, clipped or overlapping controls. Render functional HTML/CSS/SVG locally without framework/CDN dependencies or screenshot backgrounds. Keep ACTUAL white, TARGET visually distinguishable and the geographic angular difference explicit.
- Preserve the ORDER #018 public home/configuration and nonsecret read/export access, existing protected actions, request validation, favorites model, command semantics, controller-side WSJT-X priority and the physical dial. No new speed control, manual rotation command, locking system, mechanical overlap telemetry or Antenna Bearing calculation is approved. A changing geographic heading is an observation; mechanical position/motor state cannot be inferred. No real command is permitted in Phase A.
- Phase A consists of reference/source investigation, capability and resource baseline, an isolated simulated prototype, native 800 × 480 captures for normal/different/moving/reached/disconnected/stale/missing feedback, and operator visual review. Stop at this boundary. Phase B integration and Phase C regression/build/package preparation require separately approved phases. The production dashboard, signed v0.1.11 package, ESP-IDF 5.5.5, LVGL 9.3 and physical display remain the baseline for later authorized work.
