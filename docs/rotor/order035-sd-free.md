# ORDER #035 extension — SD-free operation

## What v0.1.20 did

- **CONFIRMED** — `settings_up()` called the shared `kv_init()` before starting HTTP and the display. That implementation mounted SD, tried to load the settings copies and started the shared card/NVS writer. The two 16 KiB card buffers were allocated even when the settings files were unreadable.
- **CONFIRMED** — The live v0.1.20 status reported `card fault` with `the settings have gone from this card`. In the production `card_load()` path that exact status is set when the previously recognized card answers but its settings root is absent. `nvs_side()` loads the NVS fallback. These observations identify the active settings backend on this unit.
- **CONFIRMED** — WLAN profiles and boot metadata were already stored directly in `vfo` on internal NVS. Rotor settings, favorites and the independent configuration backup use the unchanged `rotorcfg` namespace. The active configuration contains IP, rotor host, display, encoder and station parameters. Shared `vfo` preferences such as timezone, legacy loader migration values and administrator credentials went through KV. On a working legacy card its values may have been newer than the frozen NVS copy.

## SD-free implementation and upgrade

The Rotor-Knob build selects the internal KV path and loads the same `vfo` records in place. There is no conversion or reset of the `rotorcfg` schema. The NVS writer retains queued persistence for UI and web callers and flushes on an ordinary software restart. Card slot buffers, card repair, the card writer path, legacy setup and card-cache access are gone from the Rotor-Knob image. The source and recovery material for the previous card procedure are retained.

The firmware removes `POST /api/card` and the SD management fields from status. It reports internal boot and write failures. If NVS initialization fails the application preserves the partition instead of erasing it, and an unreadable shared namespace cannot authenticate with fallback admin credentials.

On the observed v0.1.20 unit the missing-card-settings case is already using internal NVS. The upgrade reuses it with the unchanged partition table and without full erase. For a different unit with authoritative legacy card settings, use the protected transfer action of the old firmware and check internal persistence before upgrading. No migration write or physical change was performed for this task. See the [pre-installation procedure](../../RUNBOOK.md#order-035-extension--sd-free-upgrade).

The next free version found in the repository, local packages and published version tags was v0.1.21. No version reservation for ORDER #036 was present in the available project records.

## Companion installation evidence

The operator confirmed the successful COM11 installation. Read-only diagnostics under ORDER #035 independently observed v0.1.0, protocol 6, HELLO and 66/66 correlated PING/PONG without errors. The accepted primary continued serving the dashboard and valid LIVE feedback.

Two independent pre-installation backups still match at 4,194,304 bytes with SHA-256 `2ECDD8F818B5E1800D742D382B219B982E31F3FA213B1A3DB46D829968921566`. The ORDER #031 historical receipt documents exact readback of the same signed v0.1.0 application and unchanged surrounding flash for that earlier installation. The export from the newer ORDER #035 COM11 run was absent from the searched project and standard export locations. Without its preserved-region verification output, no new readback or region comparison is claimed. No flash, restore or physical read was repeated.

Primary installation with the new Flasher, physical full backups generated with the new Flasher on either target, and physical full-backup restoration are **NOT TESTED**. See the [companion acceptance](order035-dual-processor-flasher.md#companion-installation-hardware-acceptance).

## Offline verification

| Area | Result |
|---|---|
| Startup with no SD interface or an unreadable card | PASS in the host fixtures. The signed image has no card mount, SD/MMC or FATFS runtime functions, legacy KV card path, card admin route or legacy warning strings. No physical cold start was performed. |
| Internal storage and settings | PASS for NVS-only boot and save, shared-setting retention, full-space and boot-read failure handling, simulated restart and preservation of profiles, configuration and favorites. The authorized migration and configuration backup/restore fixtures passed. |
| Web and CONFIG | PASS for the production HTTP routes, 4,000 repeated HTTP responses, authenticated administration, failure without credential storage, passwordless normal operation and the browser layouts. The signed Dashboard, CONFIG and provisioning resources are byte-identical to v0.1.20. |
| WLAN and rotor commands | PASS for saved Wi-Fi and provisioning, exact UDP framing, stale and invalid feedback handling, explicit GO/PARK/STOP and 100 UDP reconnections without command replay. |
| Companion UART | PASS for the paired firmware protocol and diagnostic host checks, including HELLO, correlated PONG and timeout/reconnection. |
| Physical UI harness | PASS for 8,593 native LVGL rotor checks and 66 DK1AJ boot checks. The unchanged native layout, encoder and touch behavior ran with simulated inputs. |
| Signed non-erase installation | PASS for the pinned ESP-IDF 5.5.5 ESP32-S3 build, byte-identical partition table and initial OTA data, native checksum and RSA-3072 verification with the established signing key. The portable Windows Flasher passed its simulator with the v0.1.21 primary and unchanged companion v0.1.0 package. |

Verification logs are in `build_order035_sd/`. The NVS, HTTP, UDP, paired UART and browser fixtures ran offline. Hardware operation and acceptance of the candidate remain **NOT TESTED**.

## Signed installation package

The verified package is in `dist/Rotor-Knob-v0.1.21/`. Application SHA-256 is `57A6C0B80F1A0768EF7F337933A961AFD85F1ACD684BF3C1760E5499F1DC3`. Its manifest and four file hashes match the package. All 17 files in the prior primary and companion packages retain their original SHA-256.

The retained non-erase plan writes the approved bootloader at `0x0`, initial OTA data at `0xf000` and the signed primary app at `0x20000`. It validates the existing partition table at `0x8000` and retains internal NVS. No installation or hardware reset was performed.

## Measurements

| Metric | Baseline v0.1.20 | SD-free v0.1.21 |
|---|---:|---:|
| Free internal heap | 84,187 bytes | NOT MEASURED |
| Free PSRAM | 7,607,796 bytes | NOT MEASURED |
| Signed application size | 2,035,712 bytes | 1,970,176 bytes (65,536 fewer) |
| Cold startup time | NOT MEASURED | NOT MEASURED |

Baseline heap and PSRAM are a read-only LAN sample with valid LIVE feedback, not a cold-start or minimum-heap measurement. The candidate must be installed for comparable physical runtime measurements.

Static allocations from the linked ELF decreased by 720 bytes across `.dram0.data` and `.dram0.bss`, and by 8,096 bytes in `.ext_ram.bss`. These are linked section sizes. The two fixed 16 KiB SD image buffers were removed from the boot path.
