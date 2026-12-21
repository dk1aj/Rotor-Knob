# Rotor-Knob Flasher for Windows

Portable Windows x64 GUI for the project's Guition ESP32-S3 with 16 MiB flash and MAC `44:BD:8D:6E:43:E0`. The packaged `Rotor-Knob-Flasher.exe` includes Python, Tkinter, esptool and pyserial. A firmware package is selected separately.

## Operation

1. Connect the native USB Serial/JTAG interface. Start the EXE. The port list is discovered automatically and can be refreshed or selected manually. Only USB VID/PID `303A:1001` is eligible. The CH340 companion interface is marked blocked.
2. Select **Gerät lesen** to display the chip, revision/features, MAC, detected flash size, and hardware security state. The detailed ROM flags are in the log. This enters the ROM loader and may reset the S3.
3. Select **Ordner wählen** or **ZIP wählen** for the approved firmware package. The CONFIG correction is `dist/Rotor-Knob-v0.1.2/`, verified offline and awaiting hardware installation approval. Earlier v0.1.1 and v0.1.0 packages remain available. The manifest, all four image sizes, SHA-256 digests, approved partition layout, and selected write addresses are verified before enabling installation. ZIP members are read in memory and never extracted. Use a package from a trusted source; the manifest hashes validate integrity.
4. **Backup erstellen** reads and independently verifies all 16,777,216 bytes, then saves a uniquely named `.bin` plus same-stem `.json` (chip, MAC, size, SHA-256). Keep both together. The destination directory is selected by the operator.
5. **Firmware flashen** displays the planned writes and requires confirmation. It checks the current USB interface, live MAC, chip, flash size, and security status, checks the installed partition table when the manifest preserves it, and creates a fresh verified full backup before writing. Each written segment is independently read back and compared byte for byte.
6. **Flash verifizieren** compares the selected package's planned writes with flash without writing to it.
7. **Backup wiederherstellen** validates the selected 16 MiB image and its metadata (or a known project recovery digest), then asks for a fresh backup destination and confirmation. A new complete verified backup is created before restoring and reading back the complete image.
8. **Neu starten** explicitly resets the identified S3. Flash and recovery operations leave the device in the loader until this action is selected. If an operation fails, inspect the log and resolve the failure before restarting. A failed operation never automatically retries a write on a reopened COM port.
9. **Protokoll exportieren** saves the timestamped operation log. The progress bar shows the current transfer stage, including backup and readback. The last directory is persisted in `%LOCALAPPDATA%\Rotor-Knob-Flasher\settings.json`.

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
.\.venv\Scripts\python.exe flasher_app.py --self-test source-smoke.txt ../../dist/rotorknob-v0.1.0-order008
.\build.ps1
Start-Process -FilePath .\Rotor-Knob-Flasher.exe -ArgumentList '--self-test','exe-smoke.txt','../../dist/rotorknob-v0.1.0-order008' -WindowStyle Hidden -Wait
Get-Content exe-smoke.txt
```

`build.ps1` uses PyInstaller 6.19.0 with `--onefile --windowed` and collects esptool 4.11.0 data assets including the S3 RAM stub. The unit tests use the repository's existing firmware packages and simulated device responses. The self-test exercises the actual Tkinter GUI and all workflows with simulated ports and flash, checks the packaged S3 stub resource, and writes a report with `PASS` lines or a failure traceback. A nonzero process exit indicates failure. Hardware use requires a separate approved phase; the offline tests establish software behavior only.

## ORDER #009 verification

- 31/31 unit tests passed, including the actual esptool write API with simulated stub responses.
- Source and packaged EXE GUI tests passed. See `source-smoke.txt`, `exe-smoke.txt` (workspace temp), and `exe-smoke-default-temp.txt` (normal Windows temp outside the restricted sandbox).
- `Rotor-Knob-Flasher.exe`: PE32+ Windows GUI x64, 10,164,920 bytes.
- SHA-256 `DD9DE759F711E93EEDEFA2CB971C97ED8C77D74219FC8196E577BAC94A2BF5DE`.
