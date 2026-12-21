---
name: dk1aj-rotor-knob
description: Develop and verify the independent Rotor-Knob firmware, LVGL rotor interface, UDP interoperability, host simulator, and project documentation while preserving existing hardware drivers and the accepted Yaesu rotor controller.
---

# Rotor-Knob Development Skill

Use this skill for Rotor-Knob firmware, UI, protocol, simulator, or operator documentation work.

## Read first

- Read SPEC.md for product behavior, protocol, telemetry limits, hardware constraints, and acceptance boundaries.
- Read PLAN.md and STATUS.md before choosing work. Respect the current phase and approval status.
- Use CodeGraph before searching or reading indexed source when .codegraph exists. Confirm code changes against the returned source.
- Use RTK for supported non-destructive reads, search, Git status, and diffs.

## Hardware and source preservation

- Keep the existing board, panel, touch, and encoder drivers intact unless a separately approved phase explicitly includes a driver change.
- The board pin map says 360 x 360. Its comment calls the panel ST77916, while panel.h, panel.c, and the init sequence identify SH8601. Treat controller identity as unresolved until verified against the actual board revision.
- Do not assume this board has the production controller's ADS1115 or analog position signal.
- Preserve all applicable copyright and license notices when reusing or adapting code.
- Do not modify the accepted Yaesu-G1000DXC-Remote production controller.

## Protocol rules

- The controller listens on UDP port 12000 for Knob commands and AZ? queries. Its position reply goes to UDP port 12001.
- GO and PARK require the configured authorized Knob IP and UDP source port 12001.
- STOP is accepted before source authorization in the inspected controller implementation; do not assume STOP is source-restricted.
- GO payload: <PST><AZIMUTH>ddd</AZIMUTH></PST>; STOP: <PST><STOP>1</STOP></PST>; PARK: <PST><PARK>1</PARK></PST>.
- PstRotator query uses UDP port 12000 with AZ?; reply is AZ:x.y followed by carriage return on port 12001.
- AZ? is geographic modulo 360, never mechanical 0–450 feedback.
- Controller UDP commands have no verified acknowledgement. Render them sent/unconfirmed.
- The controller's WSJT-X input uses UDP 2236. Fresh valid data has priority for 35 seconds inside the controller. It only acts on explicit GO/PARK. Do not send movement on WS reception, boot, Wi-Fi join, or reconnection.
- rotctld TCP port 4533 does not currently provide a position response.
- Keep geographic feedback typed as ACTUAL and mechanical targets typed as requests. Missing or stale data is not zero.

## UI and application patterns

- Follow EpiBeam for a light compass/ring face, compact state and host interaction coverage. ORDER #012 requires encoder-only local TARGET adjustment and explicit touch command buttons.
- Follow Clock where pure rendering or timing logic benefits from separation and deterministic host simulation. Do not introduce a full framebuffer/canvas without a measured need.
- Keep LVGL rendering on its expected task/lock path. Pass user intent and network state between tasks through small state snapshots/events.
- Keep STOP touch-accessible in every active motion/parking view.
- Under ORDER #012 the compass ring, needles and background are display-only. The physical encoder selects the 0–450 degree request; CONFIG favorites are read-only locally, with existing selection and editing in the web dashboard. GO is centered at (180,180), with STOP and PARK at (126,228) and (234,228). Keep the 86 × 44 pixel command hitboxes separate and within the ring. Cancel swiped or lost presses. STOP remains visible on the dial; CONFIG retains Back navigation.
- Under ORDER #006, show fresh validated UDP geographic azimuth as ACTUAL. Hide its needle and show `---` only for missing, invalid, or stale feedback. Never claim that it identifies mechanical overlap turns.

## Testing procedure

1. Add pure host tests for angle conversion, bounds, target-source selection, payload formatting, stale-age checks, and startup/reconnect invariants.
2. Add a deterministic network simulator for command datagrams, geographic query replies, packet loss, malformed data, delayed data, and WS priority/expiry.
3. Use the existing LVGL host harness for touch mapping, encoder behavior, circular safe area, unavailable/stale status, and STOP visibility.
4. Verify simulator values are visibly identified as simulated and cannot be presented as measured hardware feedback.
5. Check settings validation/persistence and diagnostics without logging credentials.
6. Review the diff for driver changes, production controller changes, license omissions, unintended radio-face changes, or unapproved build/hardware work.
7. Treat fresh AZ? geographic feedback as ACTUAL; command sends are unconfirmed. Startup and reconnect may query position but must never resend GO or PARK.
8. Keep STOP visible and usable; missing, invalid, or stale ACTUAL is unavailable, never zero. Never synthesize mechanical turn count, movement, or controller acceptance.
9. Keep Rotor-Knob application code gated by the `rotorknob` variant. Bind its UDP source to local port 12001 and send documented packets to the configured endpoint (default UDP 12000).
10. Run the PC simulator first, including absent/malformed/stale replies and source-port authorization. Simulation does not establish hardware or movement safety.

A build does not prove hardware compatibility. Hardware or live movement checks require their own approved phase and documented stop/recovery plan.

## Documentation maintenance

After approved work, update STATUS.md with evidence-backed status values only, keep exactly one next step, record material design choices in DECISIONS.md, and add a concise CHANGELOG.md entry. Keep new project documentation in English.
