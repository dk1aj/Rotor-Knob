# Rotor-Knob Flasher for Windows

Portable Windows x64 GUI for both Rotor-Knob processors. The packaged `Rotor-Knob-Flasher.exe` includes Python, Tkinter, esptool and pyserial. Select one processor and its firmware package at a time. Physical device access requires separate operator approval.

| Target | USB interface | Chip and flash | Device MAC | Accepted package |
|---|---|---|---|---|
| Primary MCU | Native USB Serial/JTAG `303A:1001` | ESP32-S3, 16 MiB | `44:BD:8D:6E:43:E0` | `dist/Rotor-Knob-v0.1.20/` |
| Secondary MCU | CH340 `1A86:7523` | ESP32-U4WDH v3.1, 4 MiB | `48:3F:DA:D2:AA:30` | `dist/Rotor-Knob-Companion-v0.1.0/` |

## Operation

1. Select the processor and use its qualified USB interface. Discover or refresh the COM list, then select the assigned port. For the companion orientation and isolation steps, see the [runbook](../../RUNBOOK.md#companion-recovery-qualification). On loss of the selected port, choose the new assignment explicitly.
2. Select **Gerät lesen** to display the COM port, detected chip, MAC, flash capacity and security state. This enters the selected processor's ROM loader and may reset it. The Flasher opens only the selected serial route and checks the actual chip and MAC before every write.
3. Select **Ordner wählen** or **ZIP wählen** for the approved firmware package. The Flasher checks the selected processor against the manifest, image sizes, hashes, expected layout and write addresses. ZIP members are read in memory. Selecting another processor clears the package and device information.
4. Choose **Baud** in the target-device panel: 115200, 230400, 460800 (default), or 921600. Device detection begins at 115200 and the selected rate applies to flash, backup, readback verification and restoration. Transfer errors stop the operation and are shown in the log and an error dialog.
5. **Backup erstellen** independently reads and verifies the entire selected flash (16 MiB primary or 4 MiB companion). Keep the resulting uniquely named `.bin` and matching `.json` together. The JSON records chip, MAC, size and SHA-256. The operator selects the destination directory.
6. **Firmware flashen** displays the processor, port, MAC and write plan for confirmation. It checks live USB identity, chip, MAC, flash size, security and layout before performing the non-erase writes with native esptool integrity checks. Primary backup and independent readback are manual options. Companion installation always includes independent application readback and checks that flash outside the app-write range stayed byte-identical.
7. **Flash verifizieren** independently compares the selected package's planned writes with flash without writing to it or creating a backup.
8. **Backup wiederherstellen** validates a device-specific image and its metadata or qualified recovery digest, then asks for a fresh backup destination and confirmation. A new complete verified backup precedes the full restore, followed by full readback. A different target, capacity or incompatible layout stops the operation.
9. **Neu starten** explicitly resets the selected and identified processor. The Flasher leaves the device in the ROM or RAM loader after flash or recovery. If an operation fails, inspect the log before restarting. esptool's write retry that would reopen the COM port is disabled.
10. **Protokoll exportieren** saves the timestamped operation log. The progress bar shows the current transfer stage. The last directory is persisted in `%LOCALAPPDATA%\Rotor-Knob-Flasher\settings.json`.

## Primary installation and recovery

The verified project partition table has SHA-256 `AE6B95BE9B3159FD4778EAAC70D36FD1EF01E5FE4BC469AA90D5A5AE17DB3D8B`. The allowed regions are:

| File | Offset | Maximum region |
| --- | ---: | ---: |
| bootloader.bin | `0x000000` | `0x8000` |
| partition-table.bin | `0x008000` | `0x1000` |
| ota_data_initial.bin | `0x00F000` | `0x2000` |
| rotorknob.bin | `0x020000` | `0x300000` |

ORDER #008 specifies three writes; it preserves the matching partition table. A compatible manifest with `partition_table_write: true` and a matching fourth write at `0x8000` selects all four regions. No full-chip erase is offered. A legacy ORDER #007 manifest can be verified but its `erase_all: true` plan is blocked for installation. RF.Guru multi-device manifests, other layouts, different MAC addresses, incompatible chips and flash sizes, and hardware-protected raw flash operations are rejected. The known original firmware and pre-v0.1.0 recovery images can be restored using their independently recorded SHA-256 values from the project recovery records.

## Companion installation and recovery

The companion package writes only the signed factory application at `0x10000` within the existing slot ending at `0x1A0000`. Its SHA-256 must equal the image independently signature-verified in ORDER #031. The Flasher verifies the qualified ROM security state, eFuse-defined SPI pads and embedded flash JEDEC ID `0x164046` before using the RAM stub. It verifies the existing bootloader and partition sector against ORDER #029 before writing. It accepts both the qualified original factory image and the already-installed v0.1.0 image. It reads the application back independently and compares the digests of the ranges before and after the write.

The device-specific 4 MiB restore accepts a matching BIN and JSON pair with the qualified layout or the exact verified original ORDER #029 dump. Store the recovery data privately. See the [companion acceptance](../../docs/rotor/order031-dual-processor.md#companion-installation-on-2026-12-26) and the [installation and recovery instructions](../../RUNBOOK.md#windows-installation-and-recovery).

Both processors use esptool flash header parameters set to `keep`. Each operation retains one identified serial connection. The Flasher has no command to alter eFuses, override security, format storage or perform a Full Erase. The previous executable is preserved in `dist/Rotor-Knob-Flasher-Recovery/Rotor-Knob-Flasher-ORDER020.exe` with SHA-256 `EB0C02A0C3082587AAC07E1AD6CB1FE7926DA8BE57B7BE72DD8CAA2FDBB38ABE`.

## Development and reproduction

Use Windows x64 Python 3.10 with Tkinter. Run the following in this directory:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v test_flasher
.\.venv\Scripts\python.exe flasher_app.py --self-test source-smoke.txt ../../dist/Rotor-Knob-v0.1.20 ../../dist/Rotor-Knob-Companion-v0.1.0
.\build.ps1
Start-Process -FilePath .\Rotor-Knob-Flasher.exe -ArgumentList '--self-test','exe-smoke.txt','../../dist/Rotor-Knob-v0.1.20','../../dist/Rotor-Knob-Companion-v0.1.0' -WindowStyle Hidden -Wait
Get-Content exe-smoke.txt
```

`build.ps1` uses PyInstaller 6.19.0 with `--onefile --windowed` and collects esptool 4.11.0 assets, including both RAM stubs. The unit tests use the accepted v0.1.20 and v0.1.0 packages. The self-test exercises the actual Tkinter GUI with simulated ports and flash. A nonzero process exit indicates failure. See the [ORDER #035 verification record](../../docs/rotor/order035-dual-processor-flasher.md).

## ORDER #020 verification

- 36/36 unit tests passed, including the native esptool writer's simulated MD5 failure and all four transfer rates.
- Source GUI and installed EXE GUI tests passed using only simulated ports and flash. Reports in `build_rotorknob/order020-flasher-unit.log`, `order020-source-smoke.txt`, and `order020-exe-installed-smoke.txt`.
- `Rotor-Knob-Flasher.exe` is a portable PE32+ Windows GUI x64 executable with 10,165,408 bytes. SHA-256 `EB0C02A0C3082587AAC07E1AD6CB1FE7926DA8BE57B7BE72DD8CAA2FDBB38ABE`.
- All 7,471 pre-existing firmware/configuration/release files remained byte-identical.

## ORDER #009 verification

- 31/31 unit tests passed, including the actual esptool write API with simulated stub responses.
- Source and packaged EXE GUI tests passed. See `source-smoke.txt`, `exe-smoke.txt` (workspace temp), and `exe-smoke-default-temp.txt` (normal Windows temp outside the restricted sandbox).
- `Rotor-Knob-Flasher.exe`: PE32+ Windows GUI x64, 10,164,920 bytes.
- SHA-256 `DD9DE759F711E93EEDEFA2CB971C97ED8C77D74219FC8196E577BAC94A2BF5DE`.
