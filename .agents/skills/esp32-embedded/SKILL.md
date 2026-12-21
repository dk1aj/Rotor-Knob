---
name: esp32-embedded
description: Project-local guidance for ESP32-S3 development with pinned ESP-IDF, LVGL round-display UI, UDP telemetry, embedded diagnostics, and offline testing.
---

# ESP32 Embedded Development

Use alongside `dk1aj-rotor-knob` for this repository. Read current `SPEC.md`, `PLAN.md`, and `STATUS.md` first.

## ESP-IDF and hardware

- Rotor-Knob's approved build environment is ESP-IDF 5.5.5, target `esp32s3`; keep other installed versions intact.
- Activate the project-selected environment explicitly. Record IDF version, target, variant, sdkconfig, build directory, outputs, and writes before compiling.
- Preserve existing board, panel, touch, encoder, and Wi-Fi drivers and their license notices. Do not assume the documented panel controller until board revision is verified.
- Keep LVGL calls on the established UI task/lock path. Prefer small state snapshots and pure helpers over cross-task widget access.
- Embedded diagnostics must avoid credentials and distinguish observed data from command requests.

## Rotor behavior and networking

- Fresh, validated UDP `AZ?` geographic feedback is white ACTUAL; missing, invalid, or stale data is `---` with its needle hidden. It is not a mechanical turn count.
- The selected 0–450 degree value is a request. GO, STOP, and PARK sends are unconfirmed. Never auto-start or replay motion on boot/reconnection; STOP stays accessible.
- ORDER #012 makes the encoder the sole local TARGET input. The dial's compass, needles and background are inert to touch, and the CONFIG favorites list is read-only. Verify disjoint command touch rectangles, swipe cancellation and explicit taps in both rotations. Keep the web dashboard behavior and CONFIG navigation intact.
- Keep the client on local UDP 12001 and send the documented protocol to controller UDP 12000. Do not change the production controller.
- Parse only the documented `AZ:x.y\r` response (optional final LF), reject malformed or out-of-range values, bind to the expected source, and expire feedback after 3 seconds. Keep startup and reconnect query-only.
- Use the approved SVG as the UI reference. Keep 360 x 360 safe-area readability, compass marks, touch targets, ring alpha, and clear stale/link states.
- If Maidenhead features are later implemented, validate locator pairs and derive coordinates before calculating bearings. Short-path bearing is clockwise from true north; long path is short path plus 180 degrees modulo 360. Do not show a bearing without verified source locators.
- Carry the Shack Clock palette and instrument hierarchy forward; do not introduce app-like panels or labels that are absent from the approved face.

## Embedded diagnostics

- For an approved device-debug phase, preserve raw boot/serial logs, timestamps, reset reason, IDF version, target, and firmware hash. Decode panic addresses only against the matching ELF/map file.
- Use `idf.py monitor` and `idf.py coredump-debug` only when hardware/serial access is explicitly approved. Do not erase, flash, or reconfigure secure boot as a diagnostic shortcut.
- Keep USB/bootloader observations separate from inferred application state; report missing evidence explicitly.

## Verification

- Run `python -m unittest discover -s tools/rotorhost -v` for simulator coverage.
- Build only the approved `rotorknob` variant using the pinned IDF and an isolated build directory/configuration.
- Use `tools/lvhost` if its native dependencies are present; capture/read back states for feedback available/stale, target bounds, controls, and STOP visibility.
- Check packet parsing, source validation, freshness, reconnect and no-motion-on-start invariants. A host test or successful build does not prove hardware compatibility.
- Do not flash, access hardware, commit, or push without separate explicit authorization.
