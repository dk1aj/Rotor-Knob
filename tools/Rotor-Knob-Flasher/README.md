# Rotor-Knob Flasher for Windows

Portable Windows x64 GUI for the project's Guition ESP32-S3 with 16 MiB flash and MAC `44:BD:8D:6E:43:E0`. The packaged `Rotor-Knob-Flasher.exe` includes Python, Tkinter, esptool and pyserial. A firmware package is selected separately.

## Operation

1. Connect the native USB Serial/JTAG interface. Start the EXE. The port list is discovered automatically and can be refreshed or selected manually. Only USB VID/PID `303A:1001` is eligible. The CH340 companion interface is marked blocked.
2. Select **Gerät lesen** to display the chip, revision/features, MAC, detected flash size, and hardware security state. The detailed ROM flags are in the log. This enters the ROM loader and may reset the S3.
3. Select **Ordner wählen** or **ZIP wählen** for the approved firmware package. The operator confirmed installation of the current release `dist/Rotor-Knob-v0.1.15/` and authorized release publication. The manifest, all four image sizes, SHA-256 digests, approved partition layout, and selected write addresses are verified before enabling installation. ZIP members are read in memory and never extracted. Use a package from a trusted source.
4. Choose **Baud** in the target-device panel: 115200, 230400, 460800 (default), or 921600. Device detection begins at 115200 and the selected rate applies to flash, backup, readback verification and restoration. Transfer errors stop the operation and are shown in the log and an error dialog.
5. **Backup erstellen** is an independent optional action for firmware installation. It reads and independently verifies all 16,777,216 bytes, then saves a uniquely named `.bin` plus same-stem `.json` (chip, MAC, size, SHA-256). Keep both together. The destination directory is selected by the operator.
6. **Firmware flashen** displays the planned writes and requires confirmation. It checks the current USB interface, live MAC, chip, flash size, security status and installed partition table when the manifest preserves it. It then writes the planned segments with native esptool integrity checks. Under ORDER #020 there is no automatic backup, mandatory backup directory or independent post-flash readback.
7. **Flash verifizieren** independently compares the selected package's planned writes with flash without writing to it or creating a backup.
8. **Backup wiederherstellen** validates the selected 16 MiB image and its metadata (or a known project recovery digest), then asks for a fresh backup destination and confirmation. A new complete verified backup is created before restoring and reading back the complete image.
9. **Neu starten** explicitly resets the identified S3. Flash and recovery operations leave the device in the loader until this action is selected. If an operation fails, inspect the log and resolve the failure before restarting. A failed operation never automatically retries a write on a reopened COM port.
10. **Protokoll exportieren** saves the timestamped operation log. The progress bar shows the current transfer stage. The last directory is persisted in `%LOCALAPPDATA%\Rotor-Knob-Flasher\settings.json`.

## Supported packages and recovery

The verified project partition table has SHA-256 `AE6B95BE9B3159FD4778EAAC70D36FD1EF01E5FE4BC469AA90D5A5AE17DB3D8B`. The allowed regions are:

| File | Offset | Maximum region |
| --- | ---: | ---: |
| bootloader.bin | `0x000000` | `0x8000` |
| partition-table.bin | `0x008000` | `0x1000` |
| ota_data_initial.bin | `0x00F000` | `0x2000` |
| rotorknob.bin | `0x020000` | `0x300000` |

ORDER #008 specifies three writes; it preserves the matching partition table. A compatible manifest with `partition_table_write: true` and a matching fourth write at `0x8000` selects all four regions. No full-chip erase is offered. A legacy ORDER #007 manifest can be verified but its `erase_all: true` plan is blocked for installation. RF.Guru multi-device manifests, other layouts, different MAC addresses, incompatible chips and flash sizes, and hardware-protected raw flash operations are rejected. The known original firmware and pre-v0.1.0 recovery images can be restored using their independently recorded SHA-256 values from the project recovery records.

The tool performs raw S3 flash operations with esptool's header parameters set to `keep` for exact readback. The project MAC and USB ID are checks for this specific board, and recovery images are device-specific. A single verified serial connection is retained for each operation. esptool's automatic write retry/reopen is disabled. Protection checks remain enabled. The flasher has no eFuse write, companion write, SD formatting, or full erase command.

## Development and reproduction

Use Windows x64 Python 3.10 with Tkinter. Run the following in this directory:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v test_flasher
.\.venv\Scripts\python.exe flasher_app.py --self-test source-smoke.txt ../../dist/Rotor-Knob-v0.1.12
.\build.ps1
Start-Process -FilePath .\Rotor-Knob-Flasher.exe -ArgumentList '--self-test','exe-smoke.txt','../../dist/Rotor-Knob-v0.1.12' -WindowStyle Hidden -Wait
Get-Content exe-smoke.txt
```

`build.ps1` uses PyInstaller 6.19.0 with `--onefile --windowed` and collects esptool 4.11.0 data assets including the S3 RAM stub. The unit tests use the verified v0.1.12 package and create a temporary legacy full-erase manifest fixture with those same images. The self-test exercises the actual Tkinter GUI with simulated ports and flash, checks the packaged S3 stub resource, confirms independent backup and verification, and injects a transfer error. A nonzero process exit indicates failure. Hardware use requires separate approval.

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
