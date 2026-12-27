"""Portable Tkinter operator interface. All serial operations run on a worker."""

import json
import os
import queue
import sys
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from flasher_core import (COMPANION, PRIMARY, DEFAULT_BAUD, TRANSFER_RATES, Operations, discover_ports, load_backup,
                          load_package, sha256)

TARGETS = (PRIMARY, COMPANION)


class Settings:
    def __init__(self, path):
        self.path = Path(path)
        self.directory = str(Path.home())
        try:
            value = json.loads(self.path.read_text(encoding="utf-8"))["directory"]
            if Path(value).is_dir():
                self.directory = value
        except (OSError, ValueError, KeyError, TypeError):
            pass

    def remember(self, directory):
        self.directory = str(directory)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps({"directory": self.directory}), encoding="utf-8")
        temporary.replace(self.path)


class FlasherApp:
    def __init__(self, root, backend, enumerate_ports, settings):
        self.root = root
        self.enumerate_ports = enumerate_ports
        self.settings = settings
        self.events = queue.Queue()
        self.operations = Operations(backend, self.log, self.progress)
        self.ports = []
        self.package = None
        self.busy = False
        self.buttons = []
        self.log_lines = []
        self.com = tk.StringVar()
        self.processor = tk.StringVar(value=PRIMARY.label)
        self.target_text = tk.StringVar()
        self.baud = tk.StringVar(value=str(DEFAULT_BAUD))
        self.device_text = tk.StringVar(value="Geräteinformationen noch nicht gelesen.")
        self.package_text = tk.StringVar(value="Kein Firmwarepaket ausgewählt.")
        self.status = tk.StringVar(value="Bereit")
        self.percent = tk.DoubleVar(value=0)
        self.build_ui()
        self.refresh_ports()
        self.root.after(50, self.poll_events)

    def button(self, parent, text, callback):
        control = ttk.Button(parent, text=text, command=callback)
        self.buttons.append(control)
        return control

    def build_ui(self):
        self.root.title("Rotor-Knob Flasher")
        self.root.geometry("940x750")
        self.root.minsize(800, 680)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.configure(bg="#eef2f5")
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background="#eef2f5")
        style.configure("TLabelframe", background="#eef2f5", padding=12)
        style.configure("TLabelframe.Label", background="#eef2f5", foreground="#18384a", font=("Segoe UI", 11, "bold"))
        style.configure("TLabel", background="#eef2f5", foreground="#18384a", font=("Segoe UI", 10))
        style.configure("TButton", padding=(10, 7), font=("Segoe UI", 10))
        style.configure("Accent.TButton", background="#176e77", foreground="white")
        style.map("Accent.TButton", background=[("disabled", "#a7b5b8"), ("active", "#105862")])
        style.configure("Horizontal.TProgressbar", background="#176e77", troughcolor="#ced8de")
        header = tk.Frame(self.root, bg="#173749", padx=20, pady=14)
        header.pack(fill="x")
        tk.Label(header, text="Rotor-Knob Flasher", bg="#173749", fg="white", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(header, textvariable=self.target_text, bg="#173749", fg="#c6dce4", font=("Segoe UI", 10)).pack(anchor="w")

        body = ttk.Frame(self.root, padding=(16, 10))
        body.pack(fill="both", expand=True)
        device = ttk.LabelFrame(body, text="Zielgerät")
        device.pack(fill="x", pady=(0, 8))
        target_row = ttk.Frame(device)
        target_row.pack(fill="x", pady=(0, 6))
        ttk.Label(target_row, text="Prozessor").pack(side="left", padx=(0, 8))
        self.processor_box = ttk.Combobox(target_row, textvariable=self.processor,
                                          values=[target.label for target in TARGETS], state="readonly",
                                          width=32, font=("Segoe UI", 10))
        self.processor_box.pack(side="left")
        self.processor_box.bind("<<ComboboxSelected>>", lambda _: self.target_changed())
        row = ttk.Frame(device)
        row.pack(fill="x")
        self.port_box = ttk.Combobox(row, textvariable=self.com, state="readonly", font=("Segoe UI", 10))
        self.port_box.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.port_box.bind("<<ComboboxSelected>>", lambda _: self.port_changed())
        self.button(row, "Aktualisieren", self.refresh_ports).pack(side="left", padx=(0, 8))
        self.inspect_button = self.button(row, "Gerät lesen", self.inspect)
        self.inspect_button.pack(side="left")
        ttk.Label(row, text="Baud").pack(side="left", padx=(12, 4))
        self.baud_box = ttk.Combobox(row, textvariable=self.baud, values=TRANSFER_RATES,
                                     state="readonly", width=8, font=("Segoe UI", 10))
        self.baud_box.pack(side="left")
        ttk.Label(device, textvariable=self.device_text, wraplength=850, justify="left").pack(anchor="w", pady=(8, 0))

        package = ttk.LabelFrame(body, text="Firmwarepaket")
        package.pack(fill="x", pady=(0, 8))
        row = ttk.Frame(package)
        row.pack(fill="x")
        self.button(row, "Ordner wählen", lambda: self.select_package(False)).pack(side="left", padx=(0, 8))
        self.button(row, "ZIP wählen", lambda: self.select_package(True)).pack(side="left")
        ttk.Label(package, textvariable=self.package_text, wraplength=850, justify="left").pack(anchor="w", pady=(8, 0))

        controls = ttk.LabelFrame(body, text="Operationen")
        controls.pack(fill="x", pady=(0, 8))
        self.backup_button = self.button(controls, "Backup erstellen", self.backup)
        self.flash_button = self.button(controls, "Firmware flashen", self.flash)
        self.flash_button.configure(style="Accent.TButton")
        self.verify_button = self.button(controls, "Flash verifizieren", self.verify)
        self.restore_button = self.button(controls, "Backup wiederherstellen", self.restore)
        self.restart_button = self.button(controls, "Neu starten", self.restart)
        for control in (self.backup_button, self.flash_button, self.verify_button, self.restore_button, self.restart_button):
            control.pack(side="left", padx=(0, 6), fill="x", expand=True)

        progress_row = ttk.Frame(body)
        progress_row.pack(fill="x", pady=(0, 8))
        ttk.Label(progress_row, textvariable=self.status).pack(side="left", padx=(0, 14))
        ttk.Progressbar(progress_row, variable=self.percent, maximum=100).pack(side="left", fill="x", expand=True)

        logs = ttk.LabelFrame(body, text="Protokoll")
        logs.pack(fill="both", expand=True)
        log_area = ttk.Frame(logs)
        log_area.pack(fill="both", expand=True)
        self.log_box = tk.Text(log_area, height=8, wrap="word", bg="#172b36", fg="#e5edf1", font=("Consolas", 10), state="disabled", padx=8, pady=6)
        scrollbar = ttk.Scrollbar(log_area, command=self.log_box.yview)
        self.log_box.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.log_box.pack(side="left", fill="both", expand=True)
        self.export_button = self.button(logs, "Protokoll exportieren", self.export_log)
        self.export_button.pack(anchor="e", pady=(8, 0))

    def log(self, message):
        self.events.put(("log", str(message)))

    def progress(self, value):
        self.events.put(("progress", max(0, min(100, value))))

    def append_log(self, message):
        line = f"[{datetime.now():%H:%M:%S}] {message.rstrip()}\n"
        self.log_lines.append(line)
        self.log_box.configure(state="normal")
        self.log_box.insert("end", line)
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def selected_port(self):
        index = self.port_box.current()
        return self.ports[index] if 0 <= index < len(self.ports) else None

    @property
    def target(self):
        return TARGETS[self.processor_box.current()]

    def target_changed(self):
        if self.busy:
            return
        self.package = None
        self.package_text.set("Kein Firmwarepaket ausgewählt.")
        self.com.set("")
        self.refresh_ports()

    def refresh_ports(self):
        if self.busy:
            return
        old = self.selected_port()
        target = self.target
        self.target_text.set(f"{target.label}  •  {target.capacity}  •  Ziel-MAC {target.mac}")
        try:
            self.ports = discover_ports(self.enumerate_ports)
            self.port_box.configure(values=[port.label(target) for port in self.ports])
            self.com.set("")
            eligible = [index for index, port in enumerate(self.ports) if port.supports(target)]
            if old in self.ports:
                self.port_box.current(self.ports.index(old))
            elif old is None and len(eligible) == 1:
                self.port_box.current(eligible[0])
            self.append_log(f"{len(self.ports)} COM-Port(s) gefunden, {len(eligible)} für {target.usb_name}.")
        except Exception as error:
            self.ports = []
            self.port_box.configure(values=[])
            self.com.set("")
            self.append_log(f"COM-Suche fehlgeschlagen: {error}")
        self.port_changed()

    def port_changed(self):
        port = self.selected_port()
        target = self.target
        self.device_text.set("Gerät lesen, um Chip, MAC und Sicherheitsstatus zu prüfen."
                             if port and port.supports(target) else f"Schnittstelle wählen ({target.usb_name}).")
        self.status.set("Bereit")
        self.percent.set(0)
        self.update_buttons()

    def update_buttons(self):
        for button in self.buttons:
            button.configure(state="disabled" if self.busy else "normal")
        self.port_box.configure(state="disabled" if self.busy else "readonly")
        self.processor_box.configure(state="disabled" if self.busy else "readonly")
        self.baud_box.configure(state="disabled" if self.busy else "readonly")
        if self.busy:
            return
        port = self.selected_port()
        if not port or not port.supports(self.target):
            for button in (self.inspect_button, self.backup_button, self.flash_button, self.verify_button,
                           self.restore_button, self.restart_button):
                button.configure(state="disabled")
        if self.package is None or self.package.target != self.target or self.package.erase_all:
            self.flash_button.configure(state="disabled")
        if self.package is None or self.package.target != self.target:
            self.verify_button.configure(state="disabled")

    def remember(self, directory):
        try:
            self.settings.remember(directory)
        except OSError as error:
            self.append_log(f"Verzeichnis konnte nicht gespeichert werden: {error}")

    def start(self, title, action, callback=None, on_error=None):
        if self.busy:
            return
        self.busy = True
        self.status.set(title)
        self.percent.set(0)
        self.append_log(title)
        self.update_buttons()

        def worker():
            try:
                result = action()
                self.events.put(("done", (callback, result)))
            except Exception as error:
                self.events.put(("error", (on_error, f"{type(error).__name__}: {error}")))

        threading.Thread(target=worker, daemon=False).start()

    def poll_events(self):
        while True:
            try:
                kind, value = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == "log":
                self.append_log(value)
            elif kind == "progress":
                self.percent.set(value)
            elif kind == "error":
                on_error, value = value
                if on_error:
                    on_error()
                self.append_log(f"FEHLER: {value}")
                self.status.set("Fehlgeschlagen")
                self.busy = False
                self.update_buttons()
                messagebox.showerror("Operation fehlgeschlagen", value, parent=self.root)
            elif kind == "done":
                callback, result = value
                if callback:
                    callback(result)
                self.percent.set(100)
                self.status.set("Abgeschlossen")
                self.append_log("Operation abgeschlossen.")
                self.busy = False
                self.update_buttons()
        self.root.after(50, self.poll_events)

    def inspect(self):
        port = self.selected_port()
        target = self.target
        self.device_text.set("Geräteprüfung läuft…")
        self.start("Gerät lesen", lambda: self.operations.inspect(port, target=target),
                   lambda info: self.device_text.set(f"{port.name}\n" + "\n".join(info.summary().splitlines()[:3])),
                   lambda: self.device_text.set("Geräteprüfung fehlgeschlagen. Details im Protokoll."))

    def select_package(self, is_zip):
        target = self.target
        if is_zip:
            path = filedialog.askopenfilename(parent=self.root, initialdir=self.settings.directory, filetypes=[("Firmware ZIP", "*.zip")])
        else:
            path = filedialog.askdirectory(parent=self.root, initialdir=self.settings.directory)
        if not path:
            return
        self.remember(Path(path).parent if is_zip else path)
        self.package = None
        self.package_text.set("Paket wird geprüft…")

        def loaded(package):
            self.package = package
            self.package_text.set(f"SHA-256 geprüft · {Path(path).name}\n{package.summary()}")
            self.append_log(f"Paket verifiziert: {path}\n{package.summary()}")

        self.start("Manifest und SHA-256 prüfen", lambda: load_package(path, target), loaded,
                   lambda: self.package_text.set("Paketprüfung fehlgeschlagen."))

    def backup_directory(self):
        directory = filedialog.askdirectory(parent=self.root, initialdir=self.settings.directory, title="Verzeichnis für neue vollständige Sicherung")
        if directory:
            self.remember(directory)
        return directory

    def backup(self):
        directory = self.backup_directory()
        if directory:
            port = self.selected_port()
            baud = int(self.baud.get())
            target = self.target
            self.start("Vollständiges Backup erstellen",
                       lambda: self.operations.backup(port, directory, baud=baud, target=target))

    def flash(self):
        port, package = self.selected_port(), self.package
        baud = int(self.baud.get())
        target = self.target
        verification = ("Die Factory-App wird nach dem Schreiben zurückgelesen."
                        if target == COMPANION else "Backup und Flash-Verifikation können manuell ausgeführt werden.")
        if messagebox.askyesno("Flash bestätigen",
                f"{target.label}\n{port.name} · Ziel-MAC {target.mac} · {baud} Baud\n\n{package.summary()}\n\n"
                f"Die aufgeführten Flashbereiche werden überschrieben. {verification} Fortfahren?",
                icon="warning", parent=self.root):
            self.start("Firmware flashen",
                       lambda: self.operations.flash(port, package, confirmed=True, baud=baud, target=target))

    def verify(self):
        port, package = self.selected_port(), self.package
        baud = int(self.baud.get())
        target = self.target
        self.start("Flashinhalt verifizieren",
                   lambda: self.operations.verify_package(port, package, baud=baud, target=target))

    def restore(self):
        target = self.target
        path = filedialog.askopenfilename(parent=self.root, initialdir=self.settings.directory,
                                          filetypes=[(f"{target.capacity} Flash-Backup", "*.bin")])
        if not path:
            return
        self.remember(Path(path).parent)
        port = self.selected_port()
        baud = int(self.baud.get())

        def loaded(backup):
            directory = self.backup_directory()
            if directory and messagebox.askyesno("Wiederherstellung bestätigen",
                    f"{target.label}\n{port.name} · Ziel-MAC {target.mac}\n{path}\nSHA-256 {sha256(backup.data)}\n\n"
                    f"Der gesamte {target.capacity} Flash wird überschrieben. Zuvor wird eine neue vollständige Sicherung in {directory} erstellt. Fortfahren?",
                    icon="warning", parent=self.root):
                # The validation worker has finished; begin the separately confirmed action.
                self.root.after_idle(lambda: self.start("Backup wiederherstellen",
                    lambda: self.operations.restore(port, backup, directory, confirmed=True, baud=baud, target=target)))

        self.start("Backup-Datei und SHA-256 prüfen", lambda: load_backup(path, target), loaded)

    def restart(self):
        port = self.selected_port()
        target = self.target
        self.start("Gerät neu starten", lambda: self.operations.restart(port, target=target))

    def export_log(self):
        path = filedialog.asksaveasfilename(parent=self.root, initialdir=self.settings.directory,
                                          initialfile=f"rotorknob-{datetime.now():%Y%m%d-%H%M%S}.log",
                                          defaultextension=".log", filetypes=[("Logdatei", "*.log"), ("Text", "*.txt")])
        if path:
            try:
                Path(path).write_text("".join(self.log_lines), encoding="utf-8")
                self.remember(Path(path).parent)
                self.append_log(f"Protokoll gespeichert: {path}")
            except OSError as error:
                messagebox.showerror("Export fehlgeschlagen", str(error), parent=self.root)

    def close(self):
        if self.busy:
            messagebox.showinfo("Operation läuft", "Bitte warten, bis die laufende Operation beendet ist.", parent=self.root)
        else:
            self.root.destroy()


def main():
    if len(sys.argv) in (4, 5) and sys.argv[1] == "--self-test":
        from offline_smoke import run
        return run(Path(sys.argv[2]), Path(sys.argv[3]),
                   Path(sys.argv[4]) if len(sys.argv) == 5 else None)
    from serial.tools.list_ports import comports
    from esp_backend import EspBackend
    root = tk.Tk()
    settings_path = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Rotor-Knob-Flasher" / "settings.json"
    app = FlasherApp(root, EspBackend(comports), comports, Settings(settings_path))
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
