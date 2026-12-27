# ORDER #040.2 — Independent Rotor Feedback & WSJT-X

## Live evidence from the installed v0.1.28

- **CONFIRMED.** The Knob continued its one-second `AZ?` position queries while its Wi-Fi stayed connected. Across 68 read-only status samples, the position reply counter remained at 134 and ACTUAL was unavailable. The selected external 0° target remained valid. The device had previously accepted 243 external target packets at revision 6. The workstation's 23 position probes timed out while the controller answered ICMP.
- **CONFIRMED.** The operator identified the controller's CP210x on COM14. A 22-second receive-only capture at 115200 baud recorded 21 `<PST>AZ?</PST>` requests from the Knob and 21 `NOT SENT (POSITION INVALID)` results. All 22 periodic samples reported ADC 224 and `OUT OF RANGE`. The filter stayed at `0/10 NOT READY`, the controller reported FAULT, and the motor direction was STOP. The calibrated lower bound in the Yaesu `include/position_calibration.h` is 240. The deployed controller suppresses numeric position replies when its measured feedback is invalid. The deployed Knob treated that silence as a lost link.
- **UNKNOWN.** The electrical reason for the low ADC reading and the physical angle during the capture were unverified. The earlier 30° indication and an external target arriving only on the WSJT-X RX-to-TX transition were operator observations. The prior ORDER #040.1 capture found 38 Status packets with an empty DX locator. No live HF or deliberate rotor motion was part of this verification.

The private captures are in `build_order0402/live-series.jsonl`, `live-wire.jsonl`, `yaesu-com14.bin` and `yaesu-com14.log`. Two earlier read-only rotctld queries timed out. The firmware's TCP session cleanup can stop manual control, so diagnosis proceeded through UDP and receive-only UART.

## Firmware changes

The Yaesu `src/pstrotator.cpp` responds to the configured Knob's existing position query with an explicit `AZ:NA<CR>` from UDP 12000 when its ADC measurement is unavailable. The established numeric response and other clients' behavior are preserved. WSJT-X Status parsing accepts valid locators in both RX and TX. It exports a distinct `TARGET:ddd<CR>` from UDP 12002. Missing, invalid and expired WSJT-X data do not determine ACTUAL or the controller link. The existing WSJT-X priority interval applies only to explicit GO.

The Knob `rotor_client.c` tracks valid controller contact independently of the current measured sample. Fresh numeric position updates the actual needle. An unavailable or aged sample clears the current angle and identifies previously measured data as stale. Only recognized status or position responses from the configured controller endpoint refresh its link. GO and PARK require a fresh numeric measurement, and STOP retains its existing priority. The separate target receiver keeps the selected value and the 1 Hz indication through WSJT-X silence and transport reconnect. Existing mechanical limits, calibration, motor protections, controller command framing and Companion UART remain in effect.

## Offline evidence

- The nine Yaesu host checks passed with the built controller sources. They exercise the real WSJT-X Status parser with RX/TX/RX packets, continuous measured replies during a period without WSJT-X, the captured ADC count 224, invalid and stale samples, geographic wrap, mechanical endpoints, manual control, STOP and precise PARK.
- The production Knob UDP and HTTP fixtures passed with interleaved target and position streams, an unavailable status, malformed data, wrong endpoints, duplicate targets, zero and 359° transitions, and explicit movement guards. The UDP task opened and closed sockets cleanly over 100 loss and recovery cycles without generated movement commands. The simulator, map-generator and web CONFIG tests passed.
- The signed dashboard and private map passed the Edge layout suite for Compass and Map, both themes and desktop presets. The project-local Edge audit also passed.
- Native LVGL passed 8,640 rotor checks, 66 splash checks and 11,665 clockface checks. Both rotations passed, including visibility and pulse checks, stale position, command hit areas and explicit GO, STOP and PARK. LVGL free memory was 981,864 bytes before and after 80 external-alert cycles and 200 CONFIG cycles. Device runtime heap and PSRAM remain unmeasured on v0.1.29.
- The Flasher passed 43 unit tests and both the source and portable GUI self-tests with the staged signed v0.1.29 package and the accepted Companion fixture. The tests used simulated flash and serial ports.

## Installation boundary

The private Knob package is `dist/Rotor-Knob-v0.1.29/`. The separate private controller package is `dist-controller/Yaesu-G1000DXC-Remote-ORDER040.2/`. The Knob uses its existing RSA-3072 non-erase plan. The Yaesu package uses the established ESP32 image format and writes only the application at `0x10000` after separate operator authorization and confirmation of the live partition layout and active app0. Live acceptance of the paired candidates remains pending.

| Application | Build | Bytes | SHA-256 |
|---|---|---:|---|
| Knob v0.1.29 | ESP-IDF 5.5.5, ESP32-S3, `rotorknob`, RSA-3072 | 2,035,712 | `5366C132861DE4C5867AED7AD5D7C420388BE25FCFC9EE9338B59EE326994897` |
| Yaesu ORDER #040.2 | PlatformIO, ESP32 `esp32dev` | 793,920 | `92196720216D7F20392351B6059D3165B61C43E2332607AF4A2E0DA302CD3276` |

The Knob image uses 65% of its application partition. The linked internal DRAM data, PSRAM BSS and IRAM text are unchanged from v0.1.28. Internal DRAM BSS increased by 16 bytes. The RSA signature, ESP32-S3 image checksum and validation hash passed. The private Natural Earth Beam Map was verified against its confirmed QTH and the prior signed image. The Yaesu image checksum and validation hash passed, and its partition table and bootloader match the previous controller build. The accepted Companion image SHA-256 remains `92E0EE8CBC424CED3092AF870E0139A0EA7932D8D5DB724B1ED8F70A359AFF25`.
