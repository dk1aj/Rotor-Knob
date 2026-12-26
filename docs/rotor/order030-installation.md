# ORDER #030 — v0.1.18 installation and hardware verification

## Installation

- **CONFIRMED:** The operator authorized installation on the primary and confirmed safe stationary conditions after returning the USB-C plug to the native ESP32-S3 orientation. The flasher independently identified COM12, USB `303A:1001`, ESP32-S3 revision v0.2, expected ROM MAC and 16 MiB flash. The ROM reported Secure Boot, flash encryption and secure download mode disabled.
- **CONFIRMED:** espsecure verified the existing RSA-3072 signature on the v0.1.18 package and the retained v0.1.17 recovery package. The native Rotor-Knob-Flasher backend validated the live table and wrote only `0x0`, `0xf000` and `0x20000`. Native integrity checks and independent readback verified all three images. Application SHA-256 is `D437C3C35E6B4EBFFBD302A6DAC9B6D9050DCFEA28D35224C20BB462BE5809AB`.
- **CONFIRMED:** NVS, NVS keys, LittleFS and coredump partition bytes matched before and after flashing, before the explicit restart. After boot, all exposed settings and favorite values matched the v0.1.17 baseline. The primary reports the same pre-existing card status. The companion was not accessed or changed.

## Installed behavior

- **CONFIRMED:** The primary served v0.1.18, both exact production HTML pages and valid LIVE feedback. A fresh Edge profile loaded the dashboard and CONFIG without an authentication challenge. The dashboard fit 800 × 480 with all ten favorites and visible STOP. A read-only native 360 × 360 screenshot showed the normal v0.1.18 face and `LINK OK`. The read-only tests issued no rotor commands and the sampled command revision stayed at zero.
- **CONFIRMED:** HTTP `GET /api/companion` and primary serial `@companion` returned the same UART state. Driver initialization passed. Across the first 27 complete LAN samples, the peer was never present. HELLO negotiation could not be verified and PING/PONG remained at 0/0. Timeouts, frame errors, message errors and transmit errors all read zero. RTT remains unavailable. With an absent peer the current firmware continues HELLO retries and starts the heartbeat only after a valid HELLO. The exposed counters do not independently establish whether electrical traffic appeared on the pins.
- **CONFIRMED:** During UART-driver initialization, reported free heap fell by 132 internal bytes and 3,332 PSRAM bytes. The separately requested task stack is 3,072 bytes in PSRAM. The 15 samples before the first extra reset showed a median of 80,195 bytes free internal heap and a free PSRAM range of 7,605,844–8,130,140 bytes. The five v0.1.17 samples showed a median of 80,871 bytes free internal heap and 7,603,140 bytes free PSRAM. These are observed values across the sampled runtime states.

## Reset investigation

- **CONFIRMED:** The first observation recorded 27 of 32 complete LAN samples. Five sample attempts failed with a connection reset or timeout. Uptime dropped twice after the requested restart, from 80 to 9 seconds and from 13 to 9 seconds on successive successful reads. The latest boot log reported reason 11, `ESP_RST_USB`. The first additional reset's reason was not captured.
- **CONFIRMED:** The startup log reported an older coredump. Its partition bytes already matched the pre-installation contents before the first normal reboot. No watchdog, panic or brownout message was captured in the available logs.
- **INFERRED:** The interruptions occurred during checks that opened the native USB console. The most recent reason identifies the USB peripheral. The exact trigger and the first additional reset reason have yet to be established.
- **CONFIRMED:** A separate three-minute observation using LAN only returned 36 of 36 complete samples. Uptime advanced from 87 to 262 seconds with no new reset or watchdog event. The peer stayed absent in all 36 samples. At the final sample, free heap was 82,679 internal bytes and 7,605,844 PSRAM bytes.

The installation evidence is under `build_order030/`. The later compatible companion passed live HELLO/PING/PONG, automatic reconnection and 361/361 LIVE measurements. The operator accepted the installed v0.1.18 primary and companion v0.1.0 in [ORDER #031](order031-dual-processor.md#final-operator-acceptance), closing ORDER #030.
