# ORDER #031 — Dedicated companion and hardware acceptance

The operator authorized development, building, installation and live verification for both processors. The primary remains v0.1.18 with the verified signed ESP32-S3 package. The standalone v0.1.0 ESP32 application uses the existing UART1 nets and shared frame codec. It responds to HELLO and echoes the sequence of each valid PING in PONG. The primary retains presence detection, heartbeat timing and rotor authority.

Build both targets with the pinned ESP-IDF 5.5.5 environment. The primary uses the existing `rotorknob` variant, `sdkconfig.rotorknob`, `build_rotorknob` and the accepted LVGL 9.3.0 resources. Verify the resulting application against the preserved signed package before using that package. The companion uses `companion/`, separate `build_order031_dual/esp32` output, ESP32 revision 3, 4 MiB DIO 40 MHz flash and a copy of the factory partition definition for build-time bounds checks. Expected outputs are the ESP32 ELF, image and application-only local package. Use the existing project key to sign the application for distribution and verify it locally. Keep the existing boot path and eFuse policy.

For installation, validate the ROM identities and live layouts independently for each USB orientation. Compare the companion's bootloader and partition sector against both verified backups. The companion install writes only the signed application's sector-aligned range from `0x10000`, within the existing factory slot. Preserve the bootloader, table, NVS, PHY data and storage. If installation fails, the pre-existing same-unit backup supplies the original bytes for the affected application sectors. Bootloader and partition-table writes are outside this authorization. Primary and companion nonvolatile data are never passed to the diagnostic protocol.

The verification covered the shared protocol offline, independent device readback, both startup versions, bidirectional exchange, a controlled companion-only interruption and recovery, and continuous read-only observation of LIVE feedback. On 2026-12-26 the operator accepted the 30-minute test and cancelled the original 60-minute test.

## Build and primary verification

- **CONFIRMED:** ESP-IDF 5.5.5 built both targets. The primary rebuild matched the executable and data payload of the signed v0.1.18 reference after normalizing permitted build metadata. Its existing on-device application independently matched the reference byte for byte. The idempotent install retained those signed bytes and restarted the primary. Its bootloader, table, NVS and OTA metadata matched their preflight reads.
- **CONFIRMED:** The paired host test exchanged HELLO and correlated PING/PONG through the production protocol cores. It passed delayed peer startup, CRC and payload errors, unrelated-frame rejection and reconnect after a simulated peer restart. The existing UDP, NVS, HTTP and web checks passed.
- **CONFIRMED:** The dedicated companion package is `dist/Rotor-Knob-Companion-v0.1.0/`. The 167,936-byte signed application is SHA-256 `92E0EE8CBC424CED3092AF870E0139A0EA7932D8D5DB724B1ED8F70A359AFF25`. espsecure and esptool verified the signature, image checksum and validation hash. Its build-time table matches the observed table byte for byte. Both complete original companion backups still match their recorded SHA-256.

## Companion installation on 2026-12-26

- **CONFIRMED:** The CH340 route appeared on COM11 at USB location `1-6`. ROM identification independently matched the ESP32-U4WDH v3.1, MAC `48:3F:DA:D2:AA:30`, 4 MiB embedded flash ID `0x164046` and recorded security configuration. The first attempt stopped before writing because the local installer used the default SPI pin selection. The official esptool query identified the flash using the ROM's eFuse-defined pads. The corrected installer uses those pads and retains the original identity and flash checks.
- **CONFIRMED:** The live bootloader and partition sector matched both original backups. The installer programmed 167,936 bytes at `0x10000` through `0x38fff`. Native verification passed and independent readback matched the signed image byte for byte. The preflight and post-write digests matched across the rest of the 4 MiB flash.
- **CONFIRMED:** The companion booted from the factory slot as v0.1.0 and enabled the 2 Mbaud UART1 link. The primary continued serving v0.1.18. All 10 initial LAN samples reported the identified companion on protocol 6 and valid LIVE feedback. The primary's PING/PONG counters advanced from 4/4 to 8/8. The measured primary UART driver heap deltas for this boot were 140 bytes internal and 3,332 bytes PSRAM.
- **CONFIRMED:** The companion console recorded one HELLO received and one HELLO sent after boot. The primary accepted the reply advertising companion v0.1.0 and protocol 6. The companion subsequently logged matched PING receives and PONG sends. The primary counted the correlated PONGs and measured round-trip latency. These paired observations verify bidirectional UART communication.

## Companion-only interruption and recovery

- **CONFIRMED:** The identified companion was held in its ROM bootloader for 25 seconds and then restarted to its factory application. The primary marked the companion absent at observation time 30 seconds, reported one timeout and marked it present with a new PONG at 44 seconds. All 41 samples over 80 seconds retained valid LIVE feedback. Primary uptime advanced from 699 to 779 seconds and the rotor command revision stayed at zero.

## 30-minute stability verification

- **CONFIRMED:** The operator shortened the planned run to 30 minutes while it was underway. The read-only observer collected 361 complete five-second LAN samples from 07:51:32 UTC on 2026-12-26 over 1,800 seconds. Every sample reported primary v0.1.18, companion v0.1.0 on protocol 6 and valid LIVE rotor feedback.
- **CONFIRMED:** Primary uptime advanced from 801 to 2,601 seconds. The 30 companion console readings showed continuous uptime and stable free heap of 300,264 bytes. The monitored logs showed no new reset, watchdog, panic or brownout. PONGs advanced from 25 to 385 and the timeout count remained at one from the deliberate interruption. The measured round-trip range was 454–2,170 microseconds with a median of 1,016 microseconds. Both sides reported zero UART errors.
- **CONFIRMED:** The observation used HTTP GETs and passive logging. It recorded one GO and one PARK at approximately 18 minutes 25 seconds and 18 minutes 40 seconds. LIVE feedback and companion presence remained valid throughout. The operator confirmed both commands were intentional and confirmed no unintended rotor movement.
- **Evidence:** The receipt, companion boot logs, reconnection summary, raw stability logs and verified 30-minute summary are in the local build_order031_dual evidence directory. The last read-only LAN check after the logger stopped still reported both expected versions, a present companion and valid LIVE feedback.

## Final operator acceptance

On 2026-12-26 the operator accepted the primary Rotor-Knob v0.1.18 and secondary Rotor-Knob-Companion v0.1.0. The acceptance covers the verified bidirectional HELLO/PING/PONG exchange, automatic reconnection and all 361/361 successful LIVE measurements. The original 60-minute test was cancelled, and the 30-minute run satisfies the stability requirement. ORDER #030 and ORDER #031 are DONE.

| Accepted application | SHA-256 | Annotated source tag |
| --- | --- | --- |
| Rotor-Knob v0.1.18 | `D437C3C35E6B4EBFFBD302A6DAC9B6D9050DCFEA28D35224C20BB462BE5809AB` | `v0.1.18` |
| Rotor-Knob-Companion v0.1.0 | `92E0EE8CBC424CED3092AF870E0139A0EA7932D8D5DB724B1ED8F70A359AFF25` | `companion-v0.1.0` |

Use the [runbook](../../RUNBOOK.md#companion-recovery-qualification) and [ORDER #029 recovery qualification](order029-companion-recovery.md) for any separately authorized recovery. Device backups, signing material, binary packages and raw diagnostic captures stay in private local storage.
