"""Exercise the real GUI and packaged dependencies against only the simulator."""

import struct
import tempfile
import time
import traceback
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import esptool
import serial
from esptool.loader import StubFlasher
from esptool.targets.esp32s3 import ESP32S3ROM
from serial.tools import list_ports_windows
import tkinter as tk

from flasher_app import FlasherApp, Settings
from flasher_core import DEFAULT_BAUD, TRANSFER_RATES, load_package, require
from simulator import Simulator, simulated_ports


def run(report, package_path):
    root = None
    lines = []
    try:
        require(struct.calcsize("P") == 8, "Expected a 64-bit runtime.")
        require(esptool.__version__ == "4.11.0" and serial.VERSION == "3.5", "Unexpected dependency version.")
        # Loading the actual stub resource proves PyInstaller included it. No device instance is created.
        stub = StubFlasher(ESP32S3ROM)
        require(len(stub.text) > 0, "ESP32-S3 stub resource missing.")
        require(callable(list_ports_windows.comports), "Windows port enumeration missing.")
        lines.append("PASS Windows x64, esptool, pyserial, ESP32-S3 RAM stub resources")
        package = load_package(package_path)
        simulator = Simulator(package.partition_table)

        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            log_path = folder / "export.log"
            root = tk.Tk()
            root.withdraw()
            app = FlasherApp(root, simulator, simulated_ports, Settings(folder / "settings.json"))

            def wait(expected_status="Abgeschlossen"):
                deadline = time.monotonic() + 30
                while time.monotonic() < deadline:
                    root.update()
                    if not app.busy:
                        root.update()
                        if not app.busy:
                            require(app.status.get() == expected_status, f"Unexpected GUI status: {app.status.get()}")
                            return
                    time.sleep(0.01)
                raise TimeoutError("GUI worker did not finish.")

            # Every dialog is substituted; no real COM enumeration or serial opening is allowed.
            with patch("flasher_app.filedialog.askdirectory", return_value=str(folder)) as choose_directory, \
                 patch("flasher_app.filedialog.askopenfilename") as open_file, \
                 patch("flasher_app.filedialog.asksaveasfilename", return_value=str(log_path)), \
                 patch("flasher_app.messagebox.askyesno", return_value=True) as confirm, \
                 patch("flasher_app.messagebox.showerror", side_effect=AssertionError("Unexpected GUI error")), \
                 patch("serial.Serial", side_effect=AssertionError("Attempted real serial access")), \
                 patch("serial.tools.list_ports.comports", side_effect=AssertionError("Attempted real port enumeration")):
                require(app.selected_port().name == "COM47", "Automatic port selection failed.")
                app.port_box.current(1)
                app.port_changed()
                require(app.flash_button.instate(["disabled"]) and app.inspect_button.instate(["disabled"]), "Companion enabled.")
                app.port_box.current(0)
                app.port_changed()
                app.refresh_ports()
                app.inspect_button.invoke()
                wait()
                require("44:BD:8D:6E:43:E0" in app.device_text.get(), "Device information missing.")
                lines.append("PASS auto/manual COM selection, refresh, CH340 blocking, chip/MAC/security display")

                with patch("flasher_app.filedialog.askdirectory", return_value=str(package_path)):
                    app.select_package(False)
                    wait()
                require(app.package == package, "Directory package verification failed.")
                zip_path = folder / "package.zip"
                with ZipFile(zip_path, "w") as archive:
                    for name in ("manifest.json", "bootloader.bin", "partition-table.bin", "ota_data_initial.bin", "rotorknob.bin"):
                        archive.write(package_path / name, f"release/{name}")
                open_file.return_value = str(zip_path)
                app.select_package(True)
                wait()
                require(app.package == package, "ZIP package verification failed.")
                lines.append("PASS GUI directory and ZIP selection, manifest and hashes")

                require(int(app.baud.get()) == DEFAULT_BAUD, "Incorrect default transfer rate.")
                require(tuple(map(int, app.baud_box["values"])) == TRANSFER_RATES, "Incorrect baud options.")
                require(app.baud_box.instate(["readonly"]), "Baud selector must be readonly.")
                # Installation must work before any backup exists, and must never ask for a backup directory.
                directory_calls = choose_directory.call_count
                confirm.return_value = False
                app.flash_button.invoke()
                require(simulator.writes == [], "Cancelled flash proceeded.")
                confirm.return_value = True
                app.baud_box.set("921600")
                app.flash_button.invoke()
                require(app.baud_box.instate(["disabled"]), "Baud selection enabled during transfer.")
                wait()
                require(choose_directory.call_count == directory_calls, "Flash requested backup directory.")
                require(simulator.reads == [(0x8000, 4096)] and not simulator.verifications,
                        "Unexpected automatic backup or independent flash readback.")
                require(not list(folder.glob("*.bin")), "Unexpected automatic backup file.")
                require(simulator.transfer_rates == [921600], "Selected flash rate not used.")
                require(len(simulator.writes) == len(package.segments), "Incorrect flash plan.")
                lines.append("PASS independent flash without backup or readback, baud selector and confirmation")

                app.baud_box.set("115200")
                app.verify_button.invoke()
                wait()
                require(simulator.verifications == [(s.address, len(s.data)) for s in package.segments],
                        "Manual verification did not read all segments.")
                require(not list(folder.glob("*.bin")), "Manual verification created a backup.")
                app.baud_box.set("230400")
                app.backup_button.invoke()
                wait()
                backup, = folder.glob("*.bin")
                flashed = bytes(simulator.memory)
                require(backup.read_bytes() == flashed, "Manual backup bytes mismatch.")
                require(simulator.transfer_rates == [921600, 115200, 230400], "Manual transfer rates not used.")
                require(len(simulator.writes) == len(package.segments), "Manual reads wrote flash.")
                # Restore the actual manual backup after simulating a changed flash byte.
                simulator.memory[0x9000] ^= 1
                app.baud_box.set("460800")
                open_file.return_value = str(backup)
                app.restore_button.invoke()
                wait()
                require(bytes(simulator.memory) == flashed, "Restore mismatch.")
                require(len(list(folder.glob("*.bin"))) == 2, "Pre-restore backup missing.")
                require(simulator.transfer_rates[-1] == 460800, "Restore rate not used.")
                app.restart_button.invoke()
                wait()
                require(simulator.resets == 1, "Restart failed.")
                require(app.percent.get() == 100, "Progress did not complete.")
                lines.append("PASS GUI independent backup and verification, restore with safety backup, restart")

                simulator.fail_write = True
                log_start = len(app.log_lines)
                with patch("flasher_app.messagebox.showerror") as showerror:
                    app.flash_button.invoke()
                    wait("Fehlgeschlagen")
                    require(showerror.call_count == 1, "Transfer error dialog missing.")
                failed_log = "".join(app.log_lines[log_start:])
                require("FEHLER" in failed_log and "Manifest writes completed" not in failed_log
                        and "Operation abgeschlossen." not in failed_log,
                        "Failed flash reported success.")
                require(simulator.resets == 1, "Failed flash triggered a restart.")
                require(choose_directory.call_count == directory_calls + 2, "Unexpected directory request.")
                lines.append("PASS GUI transfer failure displayed, no false success, no automatic restart")

                app.export_button.invoke()
                require("Verified backup" in log_path.read_text(encoding="utf-8"), "Log export failed.")
                require(Settings(folder / "settings.json").directory == str(folder), "Directory not persisted.")
                require(simulator.opened == simulator.closed, "Simulated connection leaked.")
                lines.append("PASS GUI live progress and log export, persistent last directory, closed connections")
            root.destroy()
            root = None
        lines.append("PASS ALL OFFLINE GUI CHECKS; no hardware access")
        code = 0
    except Exception:
        lines.append(traceback.format_exc())
        code = 1
    finally:
        if root is not None:
            root.destroy()
        report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return code
