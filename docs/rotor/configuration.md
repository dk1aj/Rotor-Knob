# Rotor-Knob configuration

ORDER #014 records the operator's successful hardware acceptance of v0.1.9. The accepted layout preview is shown below; the older CONFIG screenshots illustrate the retained menu interaction. ORDER #018 describes the passwordless web configuration in v0.1.11.

Tap CONFIG on the dial. Select Rotor, Display, Station, Network or System. Scroll the list for additional entries. Tap a value to edit it, using the numeric keyboard or choices as appropriate. Back always returns to the parent page, and from CONFIG it returns to the rotor dial. Back is centered, 120 × 36 pixels, with an eight-pixel extended click area and LVGL press lock on every page. STOP is permanently visible on the main dial and the web dashboard. CONFIG contains no STOP, even after GO or PARK. Direct physical STOP access requires Back through the menu hierarchy. Save and Cancel remain available in input editors.

![CONFIG menu](previews/v0.1.8/rotor-config-home.png)

## Physical dial

The operator's final v0.1.9 XML places the larger GO button below the common needle pivot, STOP at lower left, PARK at lower right and CONFIG at the bottom. Effective touch areas are separate and inside the compass ring. Use the physical encoder to change the selected TARGET through 0–450 degrees in the configured 1° or 5° steps. The compass, needles and background show the values and heading only. A deliberate tap issues the corresponding command; a swipe or drag cancels a command press. The left STOP control remains visible throughout the dial's available, unavailable, stale and Demo states. Use Back from CONFIG to return to the dial.

![Native v0.1.9 dial](previews/v0.1.9/rotor-layout-preview.png)

The v0.1.9 host verifies touch handling with both LVGL rotations. The [inverted-orientation logical capture](previews/v0.1.9/rotor-controls-inverted.png) is from the native test.

## Settings

| Category | Values and defaults |
| --- | --- |
| Rotor | Controller IPv4 (empty until set), UDP command port 12000, local port 12001, encoder 1° or 5° (default 5°). Connection test sends the exact `<PST>AZ?</PST>` read-only query only. |
| Display | Brightness 10–100% (80% default), rotation 0°/180°, screensaver Off/Analog/Digital, idle 1–1440 min (5 default), progress ring On, opacity 40% default. |
| Station | Callsign DK1AJ, validated optional 4/6/8-character Maidenhead locator, stored Short Path or Long Path preference (Short Path default). Retained as existing station settings. Antenna Bearing and the proposed DX locator, bearing and distance calculations are CANCELLED / NOT PLANNED under ORDER #014. |
| Network | Preferred Wi-Fi SSID/passphrase, DHCP default or Static, IPv4/netmask/gateway/optional DNS. Set static addresses before selecting Static. Current IP is shown; network changes take effect after reboot. |
| System | Live default or Demo, haptic On default when driver is available, version, connection/position/query diagnostics, configuration backup/restore, reboot. |

The accepted controller's source defines GO tolerance ±2.5° and PARK tolerance 0°. These are read-only documented values, and the UDP AZ? response provides position only. The geographic remaining-angle ring retains its independent 2° local display threshold. See [controller source](https://github.com/dk1aj/Yaesu-G1000DXC-Remote/blob/main/include/virtual_rotor.h#L11) and [PARK handling](https://github.com/dk1aj/Yaesu-G1000DXC-Remote/blob/main/include/virtual_rotor.h#L149).

![Connection test and tolerance](previews/v0.1.8/rotor-config-tolerance.png)

The encoder changes the requested target. GO/STOP/PARK remain explicit controls. Live GO/PARK require fresh validated feedback; an acknowledged controller move is unavailable over the protocol. Demo is visibly labeled, simulates feedback locally and does not send UDP requests or commands to the real controller. A configuration change discards pending commands and starts a fresh read-only session when appropriate. Keep the standard UDP ports for the accepted production controller; alternate ports require a compatible controller configuration.

## Web configuration and backup

Starting with v0.1.11, open the device's current IP address in a browser and select **Configuration**, or open `http://<device>/config` directly. Both pages and the Rotor status JSON at `/api/rotor` load without a web username or password, including on devices that still have the shipped web login. Encoder step, display, station and haptic settings can be edited and saved immediately. The read-only connection test and configuration download also work without login. The firmware rejects invalid values and stale settings generations. Only changed fields are submitted when saving the form.

For controller IP/UDP ports, Wi-Fi and IP addressing, Live/Demo mode, TARGET and favorite changes, GO/STOP/PARK, device-local backup/restore, reboot, credential changes and other administrative operations, select **Sign in for protected actions** at `/config?login=1`. Use the existing web login. If the device still uses the shipped default login, the existing initialization rule requires choosing an individual 8–32-character web password before protected LAN operations. The **Change web login** button remains available under System. This login is independent of the Wi-Fi passphrase. The existing HTTP Basic protection is intended for a trusted local network. The Wi-Fi provisioning portal and saved Wi-Fi profiles continue to use their existing network authentication.

**Backup configuration** stores a complete settings snapshot including the Wi-Fi profile list in NVS. **Restore device backup** restores that snapshot after authentication and confirmation. **Download configuration** exports only nonsecret fields, including the network name and IP settings. Wi-Fi and web passwords never appear in downloads or anonymous API responses. The empty Wi-Fi password input preserves the stored passphrase unless a new passphrase or explicit clearing is submitted with authentication. **Import configuration** uses the same server-side field permissions as a manual save, so importing a complete export requires authentication. Ordinary saves cannot update the Wi-Fi profile list, even if a different profile has been selected since the settings snapshot was read.

The active Rotor-Knob settings are one versioned NVS record independent of the SD card. Older v0.1.0 endpoint/display values migrate from KV on the first new firmware boot. The existing Wi-Fi profile list remains in NVS. Display/mode/rotor changes apply live, while Wi-Fi and IP addressing are applied after an explicit reboot. During CONFIG or after a requested move, the face stays awake. Use Back to return to dial STOP, or use web STOP. An explicit STOP permits the idle screensaver again.

The operator reported that CONFIG did not respond on the installed v0.1.1. The v0.1.2 correction uses a dedicated LVGL button event with an extended invisible hit area and avoids repeated redraws of the unchanged face. Its version is shown below connection status from the compiled application descriptor. The operator now confirms v0.1.2 physical display, touch, encoder, CONFIG, version label, both encoder steps and DEMO (including both needles).

## Station locator entry

Tap Station > Maidenhead. The keypad shows A–X and 0–9 together, with CLR and backspace. Enter a 4-, 6- or 8-character locator such as JO42, JO42WQ or JO42WQ12. Save commits only a valid locator (or clears the optional unset value); Cancel discards the edit. Invalid entries show validation feedback. Web and touchscreen values share NVS and settings generation; reload a dirty web form if another editor has changed the settings.

![Station editor](previews/v0.1.8/rotor-config-locator-editor.png)
![Invalid locator](previews/v0.1.8/rotor-config-locator-invalid.png)
![CONFIG after GO](previews/v0.1.8/rotor-config-active-home.png)
![Station editor after GO](previews/v0.1.8/rotor-config-active-locator.png)

## LIVE connectivity

During ORDER #011 the controller at 192.168.1.161 answered three PC-originated wrapped AZ? requests (0.0°, 0.2°, 0.0°); bare AZ? in v0.1.2 was a protocol mismatch. v0.1.3 corrected the query, and the accepted v0.1.9 retains it. The historical v0.1.2 observation was Demo with zero UDP queries/replies. Operator hardware acceptance of v0.1.9 is recorded in ORDER #014. A read-only position reply provides geographic feedback, with controller movement authorization and mechanical state outside this reply contract.

## Dial needle verification

The white ACTUAL and amber TARGET retain the filled triangular arrowheads introduced in v0.1.4, their common pivot and existing colors. The v0.1.9 layout shows the pivot above GO, and the renderer adapts arrowhead clearance to the final control and label positions. At 180° the coincident needles remain visible between STOP and PARK and clear of CONFIG. The heads are above the control shadows and their widgets pass touch through. Coincident or nearly coincident headings can show the amber head nested within the white head, with each tip remaining on its own bearing. Missing or stale ACTUAL hides the white shaft and arrowhead.

[Native compass at 072°/128°](previews/v0.1.9/rotor-layout-preview.png) · [Coincident at 180°](previews/v0.1.9/rotor-needles-coincident-180.png)

[Stale feedback](previews/v0.1.9/rotor-stale-feedback.png) · [Inverted display capture](previews/v0.1.9/rotor-controls-inverted.png)

[CONFIG navigation](previews/v0.1.8/rotor-config-home.png)

The host renderer captures logical 360 × 360 pixels; the inverted panel preview is the logical screenshot rotated 180° to represent the panel orientation. The actual LVGL display rotation flag and transformed CONFIG touch input are exercised by the host tests.

## Graphical web dashboard

The HTTP server serves the signed app's gzip-compressed single HTML/CSS/JavaScript resource at `/` without login. The graphical compass has a white geographic ACTUAL arrow and amber TARGET arrow. Geographic remaining angle is the shortest absolute angular separation. Numeric TARGET is a mechanical request from 0 to 450 degrees, and the compass wraps it geographically. Sign in for protected actions, click the compass or enter a manual target, then press GO to request movement. PARK and STOP are explicit authenticated actions. Connection status distinguishes browser disconnect, unavailable controller feedback, and simulated feedback. The command row remains visible during scrolling. Use English/Deutsch and the theme control for browser-local preferences. Open Configuration or `/config` for the five existing CONFIG categories and diagnostics.

The ten favorite slots accept names up to 30 UTF-8 bytes and targets 0–450 degrees. Select a favorite on the dashboard to change TARGET only, and use the existing editor to edit or delete it. The physical Rotor > Favorites submenu displays the same persisted list, including browser edits, as a read-only reference. Use the encoder to set the local TARGET. Back returns to Rotor, then CONFIG and then the main dial. The separate `rotorcfg/favorites` NVS record preserves compatibility with old active/backup records. On-device CONFIG backup and portable configuration export/import retain their existing settings scope. Favorites persist separately. An empty name deletes a slot.

![Physical favorites reference](previews/v0.1.8/rotor-config-favorites.png)

On 2026-12-21, a read-only primary USB Serial/JTAG identity request confirmed installed rotorknob v0.1.5, MAC 44:BD:8D:6E:43:E0, IP 192.168.1.182 and hotspot false. The v0.1.6 routing hotfix serves the authenticated Rotor dashboard at `http://192.168.1.182/` and configuration at `http://192.168.1.182/config` after separately authorized installation and IP verification. The existing initial-password and hotspot setup exceptions remain. The v0.1.5 generic Icom fallback was caused by the unexcluded `RADIO_PAGE` condition and the clock client's always-ready radio interface. The v0.1.6 build excludes both legacy HTML resources and the legacy radio routes.

### Local API

The v0.1.11 permission boundary is enforced in the firmware handlers. All `POST /api/rotor` requests and protected POST routes require `X-Rotor-Request: 1` (browser same-origin custom header, no CORS). The body for `POST /api/rotor` is JSON with an explicit action. Both read and action responses use the server's authoritative JSON. Browser disconnect/reconnect performs GET only and hides the white needle when the feedback age reaches three seconds (including estimated request transit time).

| Method / path | Access | Fields / behavior |
| --- | --- | --- |
| GET `/`, `/config` | Public | Embedded dashboard/configuration HTML. `GET /config?login=1` explicitly requests the protected login. |
| GET `/api/rotor` | Public | Nonsecret settings, generation, TARGET, nullable position, feedback age/link/mode, queried/replied/invalid counts, version, IP, favorite names/targets and revision, command replay values, heap/PSRAM diagnostics. |
| POST `/api/rotor` `test`, `export` | Public | Read-only AZ? query request or confirmed nonsecret configuration download. |
| POST `/api/rotor` `save` | Public for allowlisted fields only | Generation and values checked. `encoder_step`, `brightness`, `rotation`, `saver`, `idle_minutes`, `ring`, `opacity`, `callsign`, `locator`, `long_path`, `haptic`. |
| POST `/api/rotor` `save` | Authenticated for every other field | Controller IP and UDP ports; network (including password); operating mode. A mixed save requires authentication before any field is changed. |
| POST `/api/rotor` `target`, `favorite` | Authenticated | Integer TARGET 0–450; favorite slot 0–9, name, target and observed revision. Empty favorite name deletes. |
| POST `/api/rotor` `go`, `park`, `stop` | Authenticated | Explicit queued requests. GO/PARK require observed generation, web_session and command_revision; GO must also match current TARGET. STOP retains priority. |
| POST `/api/rotor` `backup`, `restore` | Authenticated | Confirmation required; restore requires current generation. Complete backup remains in NVS. |
| GET/POST `/api/config`, `/api/ota`, `/api/wifi`, `/api/radios`, `/api/bt` | Authenticated | Existing credential, update, stored-network, legacy radio-list and Bluetooth administration. |
| POST `/api/ota/upload`, `/api/reboot`, `/api/card`, `/api/radios/switch`, `/api/bt/update` | Authenticated | Existing sensitive operations. |
| GET `/api/status`, `/api/report`, `/api/coredump`, `/api/screenshot`, `/tz.txt` | Authenticated | Existing diagnostics and shared resources. |
| GET `/api/scan`, `/api/join`; POST `/api/join` | Provisioning hotspot only | Existing Wi-Fi onboarding. |

Invalid values return HTTP 400. Missing authentication on a protected operation receives 401. Missing request header or mandatory password setup for protected operations receives 403. Stale revision/generation, conflicting TARGET, unavailable Live link and busy movement queue receive 409. GO/PARK consume the observed command revision. A delayed request with an old revision or boot session is rejected. No movement retries are made. UDP command acceptance by the controller remains unknown.

The dashboard is adapted under Apache-2.0. See [upstream review and notices](web-upstream.md) and the [v0.1.5 previews](previews/v0.1.5/) for simulated web and round-display captures.

### Compact layout (v0.1.7)

At 800 × 480 browser content pixels the dashboard uses a 288 × 288 compass on the left, compact readouts beneath it and two columns of five favorites on the right. The header includes firmware and connection/mode, with the configuration, language and theme controls. The lower control bar keeps the manual target and GO, STOP, PARK visible. Use the pencil control to open the existing inline favorite editor and Save, Delete or Cancel. All ten slots remain visible with the editor open. The editor retains the full favorite name. On small portrait screens, scroll the instrument/favorites while the lower control bar remains visible. Wider desktop screens use their larger instrument and one-column favorite list. The responsive layout is independent of rotor state and HTTP/UDP logic.

[800 × 480 German dark](previews/v0.1.7/web-800x480-de-dark.png) · [800 × 480 German light editor](previews/v0.1.7/web-800x480-de-light-editor.png) · [1024 × 600](previews/v0.1.7/web-1024x600-en-dark.png) · [1920 × 1080](previews/v0.1.7/web-1920x1080-en-dark.png) · [Phone portrait](previews/v0.1.7/web-390x844-de-light.png)

### RotorControl dashboard (v0.1.12, ORDER #019)

The operator-approved petrol-blue RotorControl-inspired dashboard supersedes the earlier compact visual layout. Open the public home page at `/`. The 800 × 480 viewport contains a 322-pixel compass on the left and the yellow GO, STOP, PARK, numeric TARGET selection and ten named favorite slots on the right. The header includes firmware version, the actual connection/feedback status, LIVE/DEMO, Controller, Settings, language and theme. Settings still opens the existing `/config`; Diagnostics still opens `/api/rotor`. The ORDER #018 authentication permissions remain in effect. Sign in through Settings > Sign in for protected actions before issuing protected selections, edits or commands.

Tap a compass scale position or select a favorite to update TARGET; enter any integer from 0 to 450 in the manual target field and select it. Press GO or PARK deliberately to request movement. STOP is visible on the command card while editing favorites and in unavailable/stale/disconnected states. Selecting a bearing never sends a movement command. The ten-slot favorite editor temporarily replaces the list inside the same card and exposes Save/Delete/Cancel. Full favorite names remain available in the editor even when the compact row abbreviates them. On small portrait screens the command card remains accessible at the top during scrolling.

White ACTUAL denotes fresh geographic feedback, yellow TARGET the selected request, and the difference is the geographic angular separation. In the alternate light theme the darker ACTUAL color preserves legibility. The `AZ-ÄNDERUNG` / `AZ CHANGING` badge reflects a difference between two fresh geographic samples from one configuration and boot session. `GEO. ZIEL` / `GEO. TARGET` indicates geographic coincidence within the existing display tolerance after a reported GO send. Neither badge reports measured mechanical position, motor state, or an acknowledgement by the controller. Missing or stale ACTUAL is dashed with the needle hidden, GO/PARK are disabled, and disconnect retains the last known TARGET as such. DEMO is visibly identified. Speed, multi-user locking and overlap indicators are absent because the required API/telemetry is unavailable.

[German dark 800 × 480](previews/v0.1.12/web-800x480-de-dark.png) · [Favorite editor](previews/v0.1.12/web-800x480-de-light-editor.png) · [Azimuth change](previews/v0.1.12/web-state-azimuth-change.png) · [Geographic match](previews/v0.1.12/web-state-geographic-target.png) · [Stale feedback](previews/v0.1.12/web-state-stale.png) · [Disconnected](previews/v0.1.12/web-state-disconnected.png)

The captures use the actual integrated HTML against a local simulated backend. Separately authorized physical installation and device-specific acceptance remain pending. See the [German integration report](order019-integration.md) for evidence and resource figures.
