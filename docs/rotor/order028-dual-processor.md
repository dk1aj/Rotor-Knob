# ORDER #028 — Dual-processor investigation

The operator accepted v0.1.17. This investigation used read-only LAN diagnostics, passive Windows device enumeration, the signed v0.1.17 build and the verified ORDER #022 archive. The labels below distinguish current observations, historical records and source-derived expectations.

## Hardware and running firmware

| Item | Evidence and result |
| --- | --- |
| Main processor | **CONFIRMED:** Windows enumerated native USB Serial/JTAG `303A:1001` with the known primary serial identity. The current boot log reported ESP32-S3 revision 0.2 with two cores. The trusted-LAN hostname served v0.1.17, and both HTML pages matched the signed production resources. **Historical identification:** ESP32-S3R8 with 16 MiB flash and 8 MiB Octal PSRAM. See the [archived inventory](../archive/vfo-knob-migration/STATUS.md) and [ESP32-S3 series datasheet](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf). The package declares ESP32-S3 with 16 MiB flash. |
| Main CPU | **CONFIRMED in build configuration:** two Xtensa LX7 cores configured at 240 MHz, with Wi-Fi and lwIP on core 0. The networking supervisor, console, netlog and HTTP task use core 0. UI and encoder tasks use core 1. The rotor UDP task is not pinned. See `sdkconfig.rotorknob`, `main/app_main.c`, `components/webcfg/webcfg.c` and `components/rotor_client/rotor_client.c`. |
| Secondary processor | **Historical identification:** ESP32-U4WDH v3.1. The part has two Xtensa LX6 cores, 4 MiB in-package flash, 520 KiB on-chip SRAM, 2.4 GHz 802.11b/g/n and Classic Bluetooth plus BLE capability. It has no integrated PSRAM. **UNKNOWN:** free runtime RAM, external PSRAM, installed antenna type, RF path, usable Wi-Fi range and coexistence on this board. See the [archived inventory](../archive/vfo-knob-migration/STATUS.md) and [ESP32 series datasheet](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf). |
| Companion firmware | **CONFIRMED in the archive:** `companion/main/` implements Classic Bluetooth audio/control and UART. `companion/sdkconfig.defaults` enables BR/EDR, A2DP, HFP Audio Gateway and SPP with BLE disabled in that build. The archive contains the original signed vendor application v1.33.0 with its manifest. **UNKNOWN:** installed companion version, live key policy, eFuse state and present companion runtime configuration. An app package does not contain a full device flash image. |
| Companion host access | **Historical:** the migration inventory records a CH340 bridge. **CONFIRMED in this session:** Windows showed a CP210x bridge in addition to the identified primary. A USB bridge identifies its own chip and serial interface. **UNKNOWN:** the current mapping from the bridge to the secondary ESP32. No serial port was opened, no boot strap or reset was asserted, and no new full companion dump was attempted. Existing originals and recovery files were preserved. |

The selected v0.1.17 ELF contains `ui_task`, `encoder_task`, `net_task`, `rotor_task` and the production HTTP handlers. It has no `bt_link_init` symbol. The installed Rotor-Knob build therefore supplies no live UART peer diagnostics through that driver. The main processor remains the sole authority for rotor state and UDP commands. The controller's established source IP and UDP source port 12001 remain the operating identity. Controller queries and command destination default to UDP 12000.

## Current architecture

```mermaid
flowchart LR
    Browser["Trusted LAN browser"] -->|"HTTP UI and API"| Main["ESP32-S3: rotor state, validation, Wi-Fi"]
    Panel["360 × 360 display, encoder and touch"] <--> Main
    Main <-->|"UDP 12001 ↔ 12000"| Controller["Existing Yaesu rotor controller"]
    Main -.-|"Board UART link, inactive in Rotor-Knob v0.1.17"| Secondary["ESP32 companion"]
```

## Existing UART and recovery

- **CONFIRMED in source:** The historical link is UART1 on both chips. ESP32-S3 GPIO38 TX goes to companion GPIO18 RX, and companion GPIO23 TX goes to ESP32-S3 GPIO48 RX, as inferred from the two pin definitions. Electrical continuity was not measured. The configuration is 2,000,000 baud, 8N1, full duplex with separate wires, with CTS/RTS flow control disabled. Main RX/TX rings are 4,096/2,048 bytes. The archived companion link uses 8,192 bytes per direction. See `components/board/include/board_pins.h`, `components/bt_link/bt_link.c` and archive `companion/main/link.c`.
- **CONFIRMED in source:** Frames carry `A5 5A`, type, little-endian length, up to 1,024 payload bytes and CRC-16/CCITT-FALSE covering type, length and payload. The parser delivers only complete frames within the length and CRC rules. Some messages implement their own acknowledgement or state refresh. CRC detects accidental corruption. It provides no sender authentication or replay protection. See `components/bt_link/include/bt_link_proto.h`.
- **Source-derived capacity:** 2 Mbit/s at 8N1 gives an ideal 200,000 bytes/s per direction, or about 198,642 payload bytes/s for full-size frames. This ceiling excludes task delays, competing audio, buffering and acknowledgements. With the 1,020-byte firmware data payload and 11 bytes of framing and offset, the equivalent ceiling is about 197,866 bytes/s before ACK delays. **Live UART throughput: NOT MEASURED.**
- **CONFIRMED in source:** The main sends HELLO once per second while seeking a peer, then PING and state requests every five seconds. The companion replies PONG with the received sequence. The main invalidates the peer after 15 seconds of silence. The archived companion also sends its own HELLO at startup and after its peer goes silent. HELLO, renegotiation and timeout handling are software mechanisms. Hardware reset routing and timing were not verified.
- **CONFIRMED in archive:** The companion has an original 4 MiB dual-OTA layout with two 0x1E0000 app slots. The historical updater uses BEGIN, offset DATA with ACKs and a four-frame window, then END, image validation and trial boot. It verifies the recorded SHA-256, application identity and image integrity including the configured RSA signature policy. The peer must explicitly KEEP a trial with a compatible rollback bootloader. Timing limits and refusal reasons cover interruptions and rejected images. Updates through this link do not write bootloader or partition table. See archive `companion/partitions.csv`, `companion/sdkconfig.defaults` and `companion/main/upd.c`.
- **Recovery requirement:** Keep the known signed application, documented layout and existing recovery backups. Before any future Companion write, verify the physical interface and identity, bootloader compatibility, signing authorization and recovery path. Obtain and validate a full read-only snapshot of that exact unit where supported. Stop at an unverified port, unavailable read-only path or restricted access. Never substitute the vendor application for a full backup. The historical ROM/bench path and its protections were not exercised in ORDER #028.

## Resource measurements

Twelve fresh TCP connections per endpoint from one LAN client. Each result includes connection setup, HTTP response and reading the complete body. The browser was not used to generate load. Figures are a short operating sample in LIVE mode with fresh feedback. No command, external load, interruption or reconnect was induced.

| Metric | Result |
| --- | --- |
| CPU utilization per core | **NOT MEASURED.** The existing passive TCP log provided the boot identity but no CPU or idle samples during the capture. Configured core affinities describe task placement only. |
| Internal heap | 77,827–80,971 bytes free during `/api/rotor` samples, of 288,027 bytes of internal allocator capacity. Lowest reported minimum-free counter was 40,504 bytes. `/api/status` reported 80,695–83,815 bytes free in its separate series. |
| PSRAM allocator | 7,603,140 bytes free of 8,304,492 bytes. Occupied allocator capacity was 701,352 bytes, about 8.45%. Reported minimum free was 7,602,972 bytes. Allocator capacity differs from nominal chip size. |
| HTTP elapsed time | `/api/rotor` median 73.11 ms, range 65.12–102.00 ms. `/api/status` median 67.46 ms, range 65.38–88.85 ms. Both returned HTTP 200 without credentials. |
| Web resources | Signed linked dashboard gzip 11,278 bytes, CONFIG 21,767 bytes including the embedded terminator, captive portal 5,969 bytes. Configured HTTP task stack 5,632 bytes on core 0. These are size and configuration observations. Webserver-attributable live heap, CPU and peak stack use are NOT MEASURED. |
| UDP feedback | Sample age 6–1,087 ms. Counters advanced from 374 queries and 374 replies to 378 queries and 377 replies, with zero invalid replies observed. Counts may differ while a reply is in flight. Query-to-reply latency is NOT MEASURED. Receive age measures time since the last accepted reply and is not round-trip latency. |
| Task stability / reconnect | The reported web session stayed constant and uptime advanced during the sample. This establishes short-session continuity only. Long-duration task stability, live WLAN reconnect behavior and UART fault recovery are NOT MEASURED. |

The ESP32-S3 keeps its existing 5,632-byte HTTP task and compact static assets. The measurements show available memory during this workload. They establish neither peak-load headroom nor a benefit from offloading. Existing web and UDP simulator regressions cover multi-session interaction and reconnection without movement replay.

## Candidate comparison

The payload budgets below are examples for sizing, not measured demands or promised performance.

| Candidate | Feasibility, resources and potential benefit | UART, failures, security and recovery |
| --- | --- | --- |
| A. HTTP server and HTML | Conditional. Static assets fit the known flash budget. A full HTTP service needs Wi-Fi buffers, concurrent sockets, application flash, and a versioned state/command contract in limited companion RAM. It could remove the S3 HTTP stack and response serialization. The UI assets occupy little flash today. | Serve assets locally on the companion. Telemetry at 2 KiB/s per viewer plus bounded commands could fit the UART ceiling, but contention, revisions, authentication, startup synchronization and STOP latency remain untested. A companion failure would disable web control. Retain the physical interface, S3-owned authority, a bounded fallback plan and mismatched-version rejection. |
| B. Independent Wi-Fi | Conditional on antenna, installed board wiring, simultaneous RF behavior and available memory. A separate address and station bring-up would be required. It could serve a separate maintenance endpoint, with no established availability improvement for rotor control. | No UART for station association. Proxied telemetry or commands would share UART with application traffic. Duplicate link ownership, DHCP changes, RF coexistence and credential duplication add failure modes. Keep the S3's controller-facing IP and UDP socket. Recover via the existing S3 network and configuration. |
| C. NTP synchronization | Technically feasible if secondary Wi-Fi works. Needs a clock and an NTP client. The main already uses the ESP-IDF SNTP client. Transferring this function adds a clock dependency with no measured resource gain. | Tens of bytes per time update. Main retains time when peer is missing, rejects bad epochs and distinguishes stale time. Keep trusted time sources and the existing S3 path as fallback. |
| D. Diagnostics and event logging | Feasible conditionally after a proven transport and backup. Bounded static queues and RAM could capture breadcrumbs separately from HTTP. A second copy helps only if it survives failures and can be retrieved. | Example budget 1 KiB/s with a cap and drop policy. No log must block the S3. Restrict records to sanitized events and keep access on the trusted LAN. Limit retained data and allow immediate disablement. A companion outage only loses optional telemetry. |
| E. System health monitoring | Feasible conditionally. Fixed heartbeat records and small counters need little RAM. An independent observer could record S3 outages on a working UART. Benefits and fault independence depend on shared power and reset behavior. | A 64-byte heartbeat each second is about 71 wire bytes/s including framing. Monitoring remains observational. It cannot reset or command either processor. On timeout, flag unknown health. S3 continues operating, and the monitor can be disabled. |
| F. Configuration export | Technically possible using an S3-produced, nonsecret, versioned snapshot. A separate export service would still need buffer/HTTP resources, though it could serve a cached download. The existing S3 export is infrequent and low cost. | A 4 KiB export has a raw lower bound of about 21 ms on the UART. Reject stale generations and oversized transfers. Passwords and backup images do not leave their existing protected path. Recover by discarding the snapshot and using native S3 export. |

## Options and decision

| Option | Outcome |
| --- | --- |
| **1. Keep all Rotor-Knob services on the ESP32-S3** | **Recommended.** Preserves the accepted authority, single network identity, recovery plan and physical controls. The short LAN sample does not establish a bottleneck or a resource gain worth adding another processor. |
| 2. Read-only diagnostics and monitoring on the companion | The least disruptive future experiment. Bound queues and rates, leave the S3 authoritative, and fail silently when the companion disappears. Requires a verified companion recovery path and a measurable diagnostics benefit. |
| 3. Webserver and Wi-Fi on the companion | Defer until RF, available RAM, actual UART capacity and failure isolation are quantified. Splits web access from the control authority and introduces a two-version security and recovery problem. |

```mermaid
flowchart LR
    Browser["Trusted LAN browser"] --> S3["ESP32-S3: web UI and sole rotor authority"]
    Panel["Physical controls"] <--> S3
    S3 <--> Controller["Existing UDP controller"]
    S3 -->|"Sanitized, bounded telemetry only"| Monitor["Option 2: companion diagnostics and health"]
```

```mermaid
flowchart LR
    Browser["Trusted LAN browser"] --> Web["Option 3: companion web, own LAN address"]
    Web <-->|"Versioned intent and telemetry, no UDP forwarding"| S3["ESP32-S3: validates and owns rotor state"]
    Panel["Physical controls"] <--> S3
    S3 <--> Controller["Existing UDP controller, original source IP and port"]
```

Any future transport must retain explicit GO/PARK, STOP priority and current session/generation/revision checks. Treat a restarted companion or expired reply as unknown, discard pending motion intents, and re-establish state before accepting new actions. Separate bounded monitoring from movement traffic. Never let the secondary transmit commands to the existing controller. The physical knob must work through a companion crash or network loss. An independent WLAN requires a separate identity. The device serves HTTP and an existing unauthenticated TCP diagnostic stream on its trusted LAN, so restrict both to that LAN. Privileged settings continue to require explicit administrator credentials.

## Proposed phases

1. Establish a verified companion identity and read-only recovery path, then agree on a concrete monitoring requirement.
2. With separate authorization, test a receive-only monitoring prototype and measure S3 heap, CPU, UART interference and behavior when the companion restarts or disappears. Compare against option 1 with the same workload.
3. Keep option 1 unless option 2 produces a measurable improvement with unchanged control and recovery guarantees. Reconsider web offload only if measurements establish a bottleneck that option 2 or a main-side optimization cannot resolve.
