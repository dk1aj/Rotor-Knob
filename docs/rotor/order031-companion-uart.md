# ORDER #031 — Companion UART troubleshooting

## Confirmed cause of the missing handshake

The two installed firmware images configure different UART bit rates and speak different protocols. The v0.1.18 primary uses UART1 at 2,000,000 baud, 8N1, without hardware flow control. Its link begins frames with `A5 5A` and uses CRC-16/CCITT-FALSE. The installed companion image `TAIJI_KNOB_32` version `1` uses UART1 at 921,600 baud, also 8N1 without hardware flow control, and accepts received packets beginning with `A3`. Both mismatches independently prevent normal HELLO negotiation. The diagnostic task starts PING/PONG only after accepting a valid HELLO. Source and linked primary evidence are in `components/bt_link/bt_link_uart.c`, `components/bt_link/include/bt_link_proto.h`, `components/bt_link/bt_diag_protocol.c` and `build_order031/primary-uart-init.asm`.

The companion evidence comes from the actual flash backups. Both 4 MiB files matched SHA-256 `2ECDD8F818B5E1800D742D382B219B982E31F3FA213B1A3DB46D829968921566`. The app at `0x10000` has the previously verified `TAIJI_KNOB_32` descriptor and validation hash. Xtensa disassembly of its IROM shows a direct call from `0x400da279` to the UART initialization at `0x400db540`. The routine loads `0x000e1000` into the baud field, calls UART configuration for port 1, and passes TX 23 and RX 18 with unchanged RTS/CTS. The UART task at `0x400dafe4` reads port 1 and rejects input whose first packet byte does not equal `0xa3` at `0x400db072–0x400db07b`. Transmit paths fill headers beginning with `BD`, for example at `0x400db005` and `0x400db4c8`. These findings establish the incompatibility. They do not reconstruct every factory packet or establish electrical activity.

## Pins and physical evidence

| Net in the manufacturer schematic | Primary ESP32-S3 | Companion ESP32-U4WDH | Status |
| --- | --- | --- | --- |
| `ESP32S3_TX` | GPIO38 TX | GPIO18 RX | Matches both firmware images |
| `ESP32S3_RX` | GPIO48 RX | GPIO23 TX | Matches both firmware images |

Sheets `2_ESP32S3-R8.png` and `3_ESP32-CHIP.png` from the manufacturer match the source and disassembly. The latter also shows the CH340 going to the companion's UART0, a separate circuit from the internal UART1. The operator confirmed unavailable probing access or instrumentation. Both directions were checked against the schematic. Electrical continuity, physical TX/RX waveforms, signal levels, measured bit rate and captured frame counts remain unknown. The software parser counts CRC/length failures only after recognizing its sync pattern. Zero errors and zero PING/PONG are therefore consistent with either incompatible traffic or an idle input. See the [Waveshare schematic archive](https://files.waveshare.com/wiki/ESP32-S3-Knob-Touch-LCD-1.8/ESP32-S3-Knob-Touch-LCD-1.8-schematic.zip).

## Archived signed companion v1.33.0

- **CONFIRMED — protocol match.** The archived source uses the same protocol header byte for byte as the primary, with software protocol version 6. The archived binary also sets 2,000,000 baud and TX 23 / RX 18, emits `A5 5A` and uses CRC seed `0xffff` and polynomial `0x1021`. Its source responds to HELLO and echoes the sequence in PONG. The existing offline fixture checks valid and invalid frames, delayed startup, RTT correlation, timeout and reconnection. These are software checks.
- **CONFIRMED — image identity and hardware fit.** The 987,136-byte archive application matches SHA-256 `FDE7831F804DC16325F1ED4BBBC0B44B1CB8535A467961F8E8D4B7241B66527C`. Image checksum and validation hash are valid. espsecure verified the RSA v2 signature using the public key tied to the hash-verified archive. The image header calls for an ESP32 revision v3.0–v3.99 and 4 MiB DIO flash, consistent with the identified v3.1 device. This is format, signature and hardware-family verification. Running-device boot and link compatibility remain untested.
- **CONFIRMED — current layout blocks the archived update path.** The captured factory table has one factory app and no OTA slots or OTA metadata. The archive has a separate bootloader version 2, two 1,920 KiB OTA slots, different NVS/PHY boundaries and an erased initial OTA data image. The active bootloader and partition table differ from the archive. The update over UART requires an inactive OTA slot, and v0.1.18 implements diagnostics only. Simply replacing the app or using the archived OTA path does not qualify as a compatible installation.

## Reset investigation

ORDER #030 recorded two additional uptime drops during tests that opened the native USB console. The operator confirmed that the USB-C plug remained in place. The latest stored boot reason was `11 = ESP_RST_USB`. ESP-IDF 5.5.5 maps ESP32-S3 USB UART and USB JTAG core resets to reason 11 and assigns distinct values to panic (4), watchdog (5–7) and brownout (9). The first additional reset has no retained reason. An older coredump already existed before the verified installation. No corresponding new panic, watchdog or brownout evidence was captured. The Windows event channels inspected contain no target entries for the reset window. Timing supports a host-side USB console trigger, but the control-line sequence was not captured and cannot be attributed conclusively. See [ESP-IDF reset reasons](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32s3/api-reference/system/misc_system_api.html#reset-reason).

## Completed thirty-minute LAN observation

The observation ran on 2026-12-24 from 13:13:05 to 13:43:06 UTC. The interval between first and last samples was 1,800.016 seconds. It used read-only HTTP queries and a continuous TCP log connection. Neither USB serial interface was opened.

| Metric | Result |
| --- | --- |
| Complete samples | 361 of 361, maximum spacing 5.031 seconds |
| Main firmware and uptime | v0.1.18 throughout, from 910 to 2,710 seconds |
| Resets during observation | Zero uptime drops and no new boot messages, watchdog, panic or brownout events. The initial TCP log replay showed the earlier USB reset. |
| Internal heap | 76,143–79,651 bytes free, median 79,607, total 287,691. Device lifetime minimum ended at 39,900 bytes. |
| PSRAM | 7,605,844 bytes free in every sample, total 8,313,604. Device lifetime minimum was 7,605,436 bytes. |
| Live rotor feedback | Valid in 361 of 361 samples. Age 2–1,300 ms with 513 ms median. Reply counter 880 → 2,636, invalid replies 0, command revision stayed 0. |
| Companion | UART driver running in every sample, peer never present. No valid HELLO or heartbeat was observed. PING/PONG, timeouts, frame, message and transmit error counters stayed at 0. RTT was unavailable. |

The samples, filtered TCP log and computed summary are in `build_order031/samples.jsonl`, `build_order031/netlog.jsonl` and `build_order031/summary.json`. Both companion dumps retained their original hashes. The observation left both firmware images, hardware configuration and Git references untouched.

## Historical recommendation before the dedicated companion

Keep the factory companion and its verified backups in place. If the diagnostic link is needed, qualify the matching signed v1.33.0 companion bench package on spare equivalent hardware with its own bootloader and table. Record a passive trace in both directions and confirm HELLO, PING and PONG, storage behavior and normal boot before requesting a separate migration approval for this unit. Direct replacement or a baud-only change would leave a known incompatibility. Continue using LAN for routine diagnostics until the cause of the USB reset sequence is isolated.

The operator subsequently approved a dedicated v0.1.0 responder for the qualified factory slot. The accepted installation preserved the original bootloader, partition table and both private factory backups. The [final hardware record](order031-dual-processor.md#final-operator-acceptance) documents the successful link and operator acceptance.
