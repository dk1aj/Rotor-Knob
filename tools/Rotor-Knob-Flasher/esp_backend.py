"""Pinned esptool 4.11 adapter. No COM port is opened during import or discovery."""

import io
import re
from contextlib import contextmanager, redirect_stdout, redirect_stderr
from types import SimpleNamespace

import serial
from esptool import cmds

from flasher_core import (DEFAULT_BAUD, TRANSFER_RATES, DeviceInfo, FLASH_SIZE,
                          discover_ports, require, sha256)


class LogStream(io.TextIOBase):
    def __init__(self, log, progress):
        self.log = log
        self.progress = progress
        self.pending = ""

    def write(self, text):
        self.pending += text
        while "\n" in self.pending:
            line, self.pending = self.pending.split("\n", 1)
            self.emit(line)
        return len(text)

    def emit(self, line):
        if line.strip():
            self.log(line.strip())
            match = re.search(r"\((\d+)\s*%\)", line)
            if match:
                self.progress(int(match.group(1)))

    def flush(self):
        if self.pending:
            self.emit(self.pending)
            self.pending = ""


class EspBackend:
    def __init__(self, enumerate_ports):
        self.enumerate_ports = enumerate_ports

    @contextmanager
    def connect(self, port, log, progress):
        # A COM assignment can change after the operator selects it. Refuse stale
        # or ambiguous enumeration before touching the serial interface.
        current = [p for p in discover_ports(self.enumerate_ports) if p.name.upper() == port.name.upper()]
        require(port.eligible and len(current) == 1 and current[0].eligible,
                "Selected COM port is missing, ambiguous or no longer native USB Serial/JTAG.")
        stream = LogStream(log, progress)
        with redirect_stdout(stream), redirect_stderr(stream):
            connection = serial.Serial(port=None, baudrate=115200, exclusive=True)
            connection.port = current[0].name
            connection.dtr = False
            connection.rts = False
            try:
                log(f"Opening {connection.port} at 115200 baud for chip detection.")
                connection.open()
                esp = cmds.detect_chip(port=connection, baud=115200, connect_mode="default_reset")
                yield EspDevice(esp, log, progress)
            finally:
                connection.close()
                stream.flush()


class EspDevice:
    def __init__(self, esp, log, progress):
        self.esp = esp
        self.log = log
        self.progress = progress
        self.security_details = ""
        self.rom_security = None
        self.attached = False
        self.prepared = False

    def info(self):
        esp = self.esp
        if esp.CHIP_NAME != "ESP32-S3":
            return DeviceInfo(esp.CHIP_NAME, esp.CHIP_NAME, "unavailable", 0, None, None, None)
        if not self.security_details:
            # The ROM security command is available prior to running the RAM stub.
            security = esp.get_security_info()
            self.rom_security = security
            flags = security["parsed_flags"]
            self.security_details = (f"ROM security flags 0x{security['flags']:08X}; "
                                     f"SPI_BOOT_CRYPT_CNT={security['flash_crypt_cnt']}; "
                                     + ", ".join(f"{name}={int(active)}" for name, active in flags.items()))
        if esp.secure_download_mode:
            security = self.rom_security
            return DeviceInfo(esp.CHIP_NAME, "ESP32-S3 (secure download mode)", "unavailable", 0,
                              security["parsed_flags"]["SECURE_BOOT_EN"],
                              bin(security["flash_crypt_cnt"]).count("1") % 2 == 1,
                              True, self.security_details)
        mac = ":".join(f"{byte:02X}" for byte in esp.read_mac())
        description = esp.get_chip_description() + " · " + ", ".join(esp.get_chip_features())
        secure_boot = bool(esp.get_secure_boot_enabled())
        encryption = bool(esp.get_flash_encryption_enabled())
        if not self.attached:
            if not esp.IS_STUB:
                esp.flash_spi_attach(0)
            self.attached = True
        # Never substitute a default size when JEDEC identification fails.
        esp.cache["flash_id"] = None
        detected_size = cmds.detect_flash_size(esp)
        size = cmds.flash_size_bytes(detected_size) or 0
        return DeviceInfo(esp.CHIP_NAME, description, mac, size, secure_boot, encryption,
                          bool(esp.secure_download_mode), self.security_details)

    def prepare_flash(self, baud=DEFAULT_BAUD):
        require(baud in TRANSFER_RATES, "Unsupported transfer rate.")
        self.info().check_writable()
        require(not getattr(self.esp, "stub_is_disabled", False), "This device prohibits the RAM flash stub.")
        if not self.esp.IS_STUB:
            self.esp = self.esp.run_stub()
        # esptool otherwise reopens the COM port on a failed write, bypassing our
        # identity check. A disconnected operation must fail and be retried explicitly.
        self.esp.WRITE_FLASH_ATTEMPTS = 1
        if baud != self.esp._port.baudrate:
            self.esp.change_baud(baud)
        self.esp.flash_set_parameters(FLASH_SIZE)
        self.prepared = True

    def read(self, address, length):
        require(self.prepared, "Flash session was not prepared.")
        self.progress(0)
        last_percent = -1

        def report(done, total):
            nonlocal last_percent
            percent = done * 100 // total
            if percent != last_percent:
                self.progress(percent)
                last_percent = percent

        self.log(f"Reading 0x{address:06X} + {length:,} bytes")
        return self.esp.read_flash(address, length, report)

    def verify(self, address, expected):
        # Read back the bytes independently of esptool's own write-MD5 check.
        actual = self.read(address, len(expected))
        require(actual == expected, f"Readback mismatch at 0x{address:X}; expected SHA-256 "
                f"{sha256(expected)}, received {sha256(actual)}")

    def write(self, segments):
        require(self.prepared, "Flash session was not prepared.")
        self.info().check_writable()
        args = SimpleNamespace(compress=True, no_compress=False, no_stub=False,
                               force=False, encrypt=False, encrypt_files=None,
                               ignore_flash_encryption_efuse_setting=False,
                               flash_size="keep", flash_mode="keep", flash_freq="keep",
                               erase_all=False, chip="esp32s3", addr_filename=[])
        for segment in segments:
            image = io.BytesIO(segment.data)
            image.name = segment.name
            args.addr_filename.append((segment.address, image))
        try:
            cmds.write_flash(self.esp, args)
        finally:
            for _, image in args.addr_filename:
                image.close()

    def restart(self):
        self.info().check_target()
        self.esp.hard_reset()
