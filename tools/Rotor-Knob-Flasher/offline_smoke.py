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
from flasher_core import load_package, require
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
        original = bytes(simulator.memory)

        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            log_path = folder / "export.log"
            root = tk.Tk()
            root.withdraw()
            app = FlasherApp(root, simulator, simulated_ports, Settings(folder / "settings.json"))

            def wait():
                deadline = time.monotonic() + 30
                while time.monotonic() < deadline:
                    root.update()
                    if not app.busy:
                        root.update()
                        if not app.busy:
                            require(app.status.get() != "Fehlgeschlagen", "GUI operation failed.")
                            return
                    time.sleep(0.01)
                raise TimeoutError("GUI worker did not finish.")

            # Every dialog is substituted; no real COM enumeration or serial opening is allowed.
            with patch("flasher_app.filedialog.askdirectory", return_value=str(folder)), \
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

                app.backup_button.invoke()
                wait()
                backup, = folder.glob("*.bin")
                require(backup.read_bytes() == original, "Backup bytes mismatch.")
                confirm.return_value = False
                app.flash_button.invoke()
                require(simulator.writes == [], "Cancelled flash proceeded.")
                confirm.return_value = True
                app.flash_button.invoke()
                wait()
                app.verify_button.invoke()
                wait()
                require(len(simulator.writes) == len(package.segments), "Incorrect flash plan.")
                open_file.return_value = str(backup)
                app.restore_button.invoke()
                wait()
                require(bytes(simulator.memory) == original, "Restore mismatch.")
                require(len(list(folder.glob("*.bin"))) == 3, "Fresh backups missing.")
                app.restart_button.invoke()
                wait()
                require(simulator.resets == 1, "Restart failed.")
                lines.append("PASS GUI full backup, cancel/confirm, manifest flash, verify, restore, restart")

                app.export_button.invoke()
                require("Verified backup" in log_path.read_text(encoding="utf-8"), "Log export failed.")
                require(app.percent.get() == 100, "Progress did not complete.")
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
