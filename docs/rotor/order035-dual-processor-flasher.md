# ORDER #035 — Dual-processor Windows Flasher

## Result

**CONFIRMED — DONE** for implementation, executable build and offline acceptance. The operator confirmed successful companion installation with the new Windows Flasher over COM11. Companion hardware acceptance is **BLOCKED** pending the verification record from that flash run. Primary installation with the new Flasher remains **NOT TESTED**. The previously reported COM12 and COM11 assignments are informational.

The [installation runbook](../../RUNBOOK.md#windows-installation-and-recovery) describes both targets. The [Flasher guide](../../tools/Rotor-Knob-Flasher/README.md) lists package selection, backup, restore, verification and restart controls. ORDER #034 governs further work.

## Companion installation hardware acceptance

| Check | Result | Evidence |
|---|---|---|
| Companion installation on COM11 | PASS — operator reported | The operator confirmed a successful flash with the new `Rotor-Knob-Flasher.exe`. |
| Running companion firmware | PASS — independently observed | `GET /api/companion` reported `v0.1.0`, protocol 6 and an active UART. |
| UART HELLO, PING and PONG | PASS — independently observed | The presence flag and advertised version come from a valid HELLO. PING and correlated PONG advanced together from 63/63 to 66/66, with zero UART, timeout, frame, message and TX errors. RTT was 1,014–1,015 µs. |
| Primary operation | PASS — independently observed | The v0.1.20 dashboard returned HTTP 200. WLAN and LIVE rotor feedback were available in both samples. Uptime advanced from 319 s to 331 s in the same web session. |
| Companion flash verification | BLOCKED — evidence pending | The exported log of the successful flash run is needed to confirm application readback and the preserved-region check independently. The Flasher implements both checks before reporting success. |

Two read-only LAN snapshots from 2026-12-26 10:46:12–10:46:24 UTC are stored in `build_order035/companion-hardware-http.json`. The primary also reported the existing settings diagnostic `card fault`, seen in the earlier ORDER #031 records. Dashboard, WLAN and rotor feedback were available during these checks. No serial port was opened, no rotor commands were sent and the flash was not repeated for this verification.

## Implementation evidence

- **CONFIRMED** — CodeGraph identified the existing Tk worker and serial adapter, manifest loader, backup handling and simulator. The processor selection reuses these paths. Changing the selection clears the previous package and device information. The worker keeps one selected port and target throughout the operation.
- **CONFIRMED** — The primary v0.1.20 manifest still uses `0x0`, `0xf000` and `0x20000`. Primary backup and independent verification remain manual. The live layout check also applies to a legacy manifest that explicitly includes the table, so its write request cannot override an incompatible live layout.
- **CONFIRMED** — The ORDER #031 installer qualified ESP32-U4WDH v3.1, the companion MAC and JEDEC ID `0x164046`. Its working SPI attach used ROM eFuse pads `(6, 17, 8, 11, 16)`. The adapter reads the same pad map and security fields and uses the same packing before flash identification. It requires the qualified bootloader and partition-sector fingerprint derived from the two matching ORDER #029 backups.
- **CONFIRMED** — The companion manifest accepts the independently RSA-3072-verified v0.1.0 image by its exact SHA-256. Companion installation permits only the qualified original or already-installed application bytes and writes only the signed factory application at `0x10000`. It verifies application readback and checks preserved flash ranges against their pre-write digests. The 4 MiB same-device restore requires metadata or the verified ORDER #029 recovery digest, a compatible live layout, a verified safety backup and full readback.
- **CONFIRMED** — All 17 files in the two accepted firmware packages match their pre-work hashes. The tool build used Python 3.10.11 x64, Tk 8.6, esptool 4.11.0, pyserial 3.5 and PyInstaller 6.19.0 with the existing portable windowed one-file build and bundled esptool assets.

## Offline acceptance

| ID | Result | Evidence |
|---|---|---|
| AC-01 | PASS | Real Tkinter GUI selects the primary profile and enables its eligible USB route. |
| AC-02 | PASS | The same GUI selects the secondary profile and displays its ESP32-U4WDH details. |
| AC-03 | PASS | Simulated COM reassignment requires a new selection when the old port disappears. Stale and ambiguous ports are rejected. |
| AC-04 | PASS | Chip, MAC, revision, JEDEC ID, flash capacity and security mismatches stop identification or writes. The companion adapter fixture checks the qualified SPI attach argument. |
| AC-05 | PASS | The accepted v0.1.20 package loads from a folder and ZIP. |
| AC-06 | PASS | The accepted companion v0.1.0 package loads. A replaced image with a recomputed manifest hash is rejected. |
| AC-07 | PASS | Both cross-processor package directions are rejected. The GUI also rejects switching a loaded package to another processor. |
| AC-08 | PASS | The primary writes the original three offsets. The companion writes only `0x10000` and checks independent readback and preserved bytes. |
| AC-09 | PASS | Verified full backups contain 16 MiB for the primary and 4 MiB for the companion. |
| AC-10 | PASS | Wrong capacity, MAC and digest are rejected. Same-device restore creates a safety backup and verifies full readback. |
| AC-11 | PASS | Full-erase manifests are blocked. Both adapter paths set `erase_all=False` and retain security enforcement. |
| AC-12 | PASS | Existing primary package, baud, backup, readback, restore, restart, progress, failure and export paths passed. |
| AC-13 | PASS | The Windows x64 GUI EXE built and passed its packaged simulator run with both RAM stubs. |

43 unit tests passed. The source GUI and portable EXE passed the offline simulator with both accepted packages. The logs are `build_order035/unit.log`, `build_order035/source-smoke.txt`, `build_order035/exe-smoke.txt` and `build_order035/build.log`. Companion layout and original-app fixtures used synthetic flash bytes. The separately verified ORDER #029 fingerprints are the production checks.

## Executables

| File | Size | SHA-256 |
|---|---:|---|
| `tools/Rotor-Knob-Flasher/Rotor-Knob-Flasher.exe` | 10,173,356 bytes | `ED8087D8B496D66DF1A4005534F79C920AE2C5DE8EB3B67EFBAA4C1977A85727` |
| `dist/Rotor-Knob-Flasher-Recovery/Rotor-Knob-Flasher-ORDER020.exe` | 10,165,408 bytes | `EB0C02A0C3082587AAC07E1AD6CB1FE7926DA8BE57B7BE72DD8CAA2FDBB38ABE` |
