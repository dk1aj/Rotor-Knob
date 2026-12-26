# ORDER #029 — Companion access and recovery qualification

## Status and evidence boundary

**CONFIRMED — Backup verified and direct recovery documented.** After operator confirmation of a normal display and a stationary rotor, esptool 4.14.0 identified the mapped CH340 companion as ESP32-U4WDH v3.1, MAC `48:3F:DA:D2:AA:30`, dual core at up to 240 MHz with a 40 MHz crystal. The ROM reported 4 MiB embedded flash, flash ID `0x46/0x4016`, and 3.3 V. Selective eFuse reads showed Secure Boot and flash encryption disabled and UART download available. Raw security records stay outside Git.

**CONFIRMED — Two independent captures.** The ROM-only high-speed read stopped without a dump. The standard Espressif RAM stub completed one read at 460800 baud. A second attempt at that rate reported a short block. The independent retry at 115200 baud matched all 4,194,304 bytes. Full dump, independent read, partition table, identity records, checksums and the device-specific recovery reference are in the private ORDER #029 directory beside the repository. No restoration was exercised.

**CONFIRMED — Installed factory layout.** The ESP-IDF parser verified the live table. It contains NVS at `0x9000` (24 KiB), PHY data at `0xf000` (4 KiB), the factory app at `0x10000` (1,600 KiB) and storage at `0x1a0000` (1,408 KiB). It has no OTA metadata or OTA slots. esptool verified the embedded checksums and validation hashes of the live bootloader at `0x1000` and the factory app. Both identify ESP-IDF `v5.4-727-g5cbd2a3877`. The app descriptor reads `TAIJI_KNOB_32`, version `1`. The factory app and bootloader differ from the vendor archive. No RSA v2 signature block was identified in the factory app.

**CONFIRMED — Normal boot and primary operation.** The operator reconnected USB after the backup, which restored native USB at COM12. The guarded serial tool stopped before opening that port. The operator then restored the CH340 orientation, confirmed the normal display and a stationary rotor, and authorized the isolated companion reset and passive capture. The ROM reported `POWERON_RESET`, `SPI_FAST_FLASH_BOOT` and entry `0x4008060c`, matching the captured bootloader. The factory app reached Bluetooth initialization and reported NVS error 4354 while reading the Bluetooth address size, plus A2DP and BLE advertising warnings. The seven-second capture showed one boot. UART1 protocol activity and Bluetooth operation were unverified. A final LAN check confirmed v0.1.17, both exact production pages, preserved exposed settings and valid LIVE feedback. No rotor commands were issued.

## Baseline and archive

- **CONFIRMED:** Local and remote `rotorknob` and the peeled v0.1.17 tag point to `8ce8adbe49f7f0030a5126e8d811da9c3ea2c790`. Read-only LAN GETs returned v0.1.17 and exact production bytes for both web pages. WLAN and LIVE rotor feedback were available. The [accepted release](releases/v0.1.17/acceptance.md) supplies the primary firmware evidence.
- **CONFIRMED:** The verified ORDER #022 archive contains the original companion source tree, the vendor v1.33.0 application and the companion bench artifacts. All four files match their archive manifest hashes. The application is 987,136 bytes. esptool recognized its ESP32 header, v1.33.0 descriptor, valid checksum and validation hash. espsecure verified the application's RSA signature with its embedded public key from the SHA-256-matched archive image. This is separate from authentication against the running companion's hardware trust policy.
- **CONFIRMED:** The archived bench bootloader reports version 2. The archived table parses with NVS at `0x9000` (20 KiB), OTA data at `0xe000` (8 KiB), PHY data at `0x10000` (4 KiB), OTA slots at `0x20000` and `0x200000` (1,920 KiB each), and coredump at `0x3e0000` (128 KiB). The published bootloader and table addresses are `0x1000` and `0x8000`. These offsets describe the archived layout.
- **CONFIRMED:** The inventory before acquisition found no 4 MiB same-device backup in the workspace or the ORDER #022 archive `dist` and `windows-install` directories. The two verified full reads are new private recovery artifacts.

## Windows enumeration and orientation

| Observation | Evidence |
| --- | --- |
| Primary orientation | Windows enumerated native Espressif USB Serial/JTAG `303A:1001` on COM12, with the expected primary serial identity and location `1-6:x.0`. The PnP location was the USB root's port 6. |
| Other connected USB bridge | Windows enumerated Silicon Labs CP210x `10C4:EA60` on COM14, USB serial `0001`, location `1-1.1.3`. It remained present while the native primary disappeared and reappeared. This excludes it from the observed orientation change. Its attached target remains unknown. |
| Companion orientation | The alternate route enumerated as USB-SERIAL CH340 `1A86:7523` on COM11. Windows reported no USB serial string. Its location `1-6` and the PnP location path match the primary's physical hub port with the native USB interface absent. This agrees with the archive's single-socket design. See the [original documentation](https://github.com/Guru-RF/VFO-Knob/blob/main/docs/headset.md). |
| Non-USB serial links | Eight FlexRadio virtual COM ports were present. They have no connection to the companion qualification. |

PnP paths, bridge properties and the primary hardware serial are recorded locally under `build_order029/`. The operator reported a single USB-C cable. The alternate CH340 and unchanged CP210x were observed after the request to flip the device-side plug. Confirm the companion chip and expected MAC in the ROM before inspecting flash contents. COM numbers alone carry no identity.

## Read-only qualification plan

1. Establish the device-side USB-C orientation and stop if Windows cannot associate the documented CH340 route with the same connection. Confirm the rotor is stationary, the primary display remains normal and the primary remains on v0.1.17 before any controlled companion-only reset. Preserve the normal boot log when a passive receiver is available.
2. Use the installed esptool 4.14.0 for ROM interrogation. Use ROM-only identification first and keep automatic reset behavior explicit. Match the detected ESP32 chip and MAC to the historical device record before reading data. Record flash ID and size and read only the security-related eFuse fields. Stop at an unexpected target, unsupported or restricted reads, or any possible effect on the primary processor. Positive ROM access is not permission to override security settings.
3. Use a standard full read at `0x000000` for exactly the detected capacity. The historical 4 MiB layout would require `0x400000` bytes. Save the raw dump and device-specific identification, security and verification records in the authorized timestamped private directory outside the repository. Never place the full dump or raw eFuse records in Git.
4. Verify the size and SHA-256, decode the partition table and identify the bootloader and applications. When OTA metadata and slots are present, evaluate their integrity and record any state-derived boot candidate. Use the archived signed vendor application as a comparison reference where applicable. Report archive identity, a matching signature key and an independently trusted key as distinct forms of evidence. Attempt an independent second full read when the standard read path supports it. Preserve both reads if they differ.
5. Return the isolated companion to its original normal boot path. Compare the primary WLAN session, served version and nonsecret settings fingerprint. Confirm visible display behavior and rotor stillness with the operator and use passive feedback status. No movement test is part of this procedure.

The installed tool help confirms `read_mac`, `flash_id` and `read_flash`, using underscore syntax. Standard classic ESP32 ROM-only reads are supported by this installed esptool implementation. With the verified companion port and safe conditions, enter ROM with the confirmed companion-only reset path, use `--no-stub` and keep subsequent operations in the identified ROM session with `--before no_reset --after no_reset`. Complete and review `read_mac` before advancing to `flash_id` and read-only eFuse `summary`. For a confirmed 4 MiB unencrypted target and allowed reads, the read arguments would be `read_flash --flash_size 4MB 0x000000 0x400000 <private-backup-file>`. This does not select a port or authorize a write.

## Recovery paths

### A — Direct companion USB-UART and ROM

The confirmed companion-side USB route and the documented ROM bootloader procedure are prerequisites. ESP32 enters the UART ROM loader when its own GPIO0 is low at reset. Use a confirmed companion-only auto-reset circuit or confirmed companion BOOT and EN controls. Leave the housing and wiring intact while they remain unidentified. UART0 bootloader access is separate from the internal UART1 link. See [Espressif boot mode selection](https://docs.espressif.com/projects/esptool/en/release-v4/esp32/advanced-topics/boot-mode-selection.html).

For a future separately authorized restoration, bind the verified USB topology and expected companion MAC to the port immediately before a write. Validate flash ID, capacity, the live partition layout, Secure Boot and flash-encryption state, and the same-device dump's SHA-256. Stop on any mismatch, restricted download mode or unavailable signature compatibility. Plaintext vendor and raw encrypted dumps have different restoration requirements. Do not treat either as portable between devices or disable protection to use it.

The device-specific write reference is in the private `RECOVERY.md`. A full same-unit raw restoration uses the verified 4 MiB file at `0x000000` and preserves flash header parameters, under its own authorization. Verify independent full readback before return to normal boot. No restoration has been performed.

### B — Original signed update over internal UART1

The archived source assigns ESP32-S3 GPIO38 TX to companion GPIO18 RX and GPIO23 TX on the companion to ESP32-S3 GPIO48 RX. The original configuration uses UART1, 2,000,000 baud, 8N1, no CTS/RTS, CRC-16/CCITT-FALSE and HELLO/PING/PONG. The archived updater needs an inactive OTA slot and a compatible rollback bootloader. The installed factory-only companion cannot use that update path. The UART driver remains inactive in accepted Rotor-Knob v0.1.17. Compatibility of the installed `TAIJI_KNOB_32` image with the archived diagnostic protocol is unknown.
