"""Pinned esptool 4.11 adapter. No COM port is opened during import or discovery."""

import io
import re
from contextlib import contextmanager, redirect_stdout, redirect_stderr
from types import SimpleNamespace

import serial
from esptool import cmds

from flasher_core import (COMPANION, COMPANION_FLASH_ID, DEFAULT_BAUD, PRIMARY, TRANSFER_RATES, DeviceInfo,
                          discover_ports, require, sha256)

# The qualified ORDER #029 ROM eFuse fields and embedded flash pad map.
COMPANION_SPI_PADS = (6, 17, 8, 11, 16)
COMPANION_EFUSE0_MASK = 0xFF << 20  # FLASH_CRYPT_CNT and UART_DOWNLOAD_DIS
COMPANION_EFUSE6_MASK = 0x3B0      # ABS_DONE_0/1 and download encrypt/decrypt/cache controls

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
    def connect(self, port, log, progress, *, target=PRIMARY):
        # A COM assignment can change after the operator selects it. Refuse stale
        # or ambiguous enumeration before touching the serial interface.
        ports = discover_ports(self.enumerate_ports)
        current = [p for p in ports if p.name.upper() == port.name.upper()]
        require(port.supports(target) and len(current) == 1 and current[0].supports(target)
                and (current[0].location, current[0].serial_number) == (port.location, port.serial_number),
                f"Selected COM port is missing, ambiguous or no longer matches {target.usb_name}.")
        if target == COMPANION and port.location:
            location = port.location.split(":", 1)[0]
            require(not any(p.supports(PRIMARY) and p.location
                            and p.location.split(":", 1)[0] == location for p in ports),
                    "Primary USB and companion CH340 appear at the same USB location.")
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
                yield EspDevice(esp, log, progress, target)
            finally:
                connection.close()
                stream.flush()


class EspDevice:
    def __init__(self, esp, log, progress, target=PRIMARY):
        self.esp = esp
        self.log = log
        self.progress = progress
        self.target = target
        self.security_details = ""
        self.rom_security = None
        self.attached = False
        self.prepared = False

    def info(self):
        esp = self.esp
        if esp.CHIP_NAME != self.target.chip:
            return DeviceInfo(esp.CHIP_NAME, esp.CHIP_NAME, "unavailable", 0, None, None, None)
        if self.target == COMPANION:
            return self.companion_info()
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

    def companion_info(self):
        esp = self.esp
        require(not esp.secure_download_mode, "Companion download mode is restricted.")
        mac = ":".join(f"{byte:02X}" for byte in esp.read_mac())
        description = esp.get_chip_description()
        revision = esp.get_chip_revision()
        require(mac == COMPANION.mac, f"Unexpected target MAC: {mac}")
        require(description.startswith("ESP32-U4WDH ") and revision == 301,
                f"Incompatible companion chip or revision: {description}")
        secure_boot = bool(esp.get_secure_boot_enabled())
        encryption = bool(esp.get_flash_encryption_enabled())
        require(not (esp.read_efuse(0) & COMPANION_EFUSE0_MASK or esp.read_efuse(6) & COMPANION_EFUSE6_MASK)
                and not (secure_boot or encryption), "Companion security state differs from ORDER #029.")
        if not self.attached:
            pads = esp.get_chip_spi_pads()
            require(pads == COMPANION_SPI_PADS, f"Unexpected companion embedded flash SPI pads: {pads}")
            clk, q, d, hd, cs = pads
            # Use the same packing as esptool's ESP32 ROM-only path and ORDER #031.
            esp.flash_spi_attach((hd << 24) | (cs << 18) | (d << 12) | (q << 6) | clk)
            self.attached = True
        esp.cache["flash_id"] = None
        flash_id = esp.flash_id()
        require(flash_id == COMPANION_FLASH_ID, f"Unexpected companion flash JEDEC ID: 0x{flash_id:06X}")
        size = cmds.flash_size_bytes(cmds.detect_flash_size(esp)) or 0
        return DeviceInfo(esp.CHIP_NAME, description, mac, size, secure_boot, encryption, False,
                          "Qualified ESP32 ROM eFuse state and embedded SPI pads", revision, flash_id)

    def prepare_flash(self, baud=DEFAULT_BAUD):
        require(baud in TRANSFER_RATES, "Unsupported transfer rate.")
        self.info().check_writable(self.target)
        require(not getattr(self.esp, "stub_is_disabled", False), "This device prohibits the RAM flash stub.")
        if not self.esp.IS_STUB:
            self.esp = self.esp.run_stub()
        # esptool otherwise reopens the COM port on a failed write, bypassing our
        # identity check. A disconnected operation must fail and be retried explicitly.
        self.esp.WRITE_FLASH_ATTEMPTS = 1
        if baud != self.esp._port.baudrate:
            self.esp.change_baud(baud)
        self.esp.flash_set_parameters(self.target.flash_size)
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

    def digest(self, address, length):
        require(self.prepared, "Flash session was not prepared.")
        return self.esp.flash_md5sum(address, length)

    def write(self, segments):
        require(self.prepared, "Flash session was not prepared.")
        self.info().check_writable(self.target)
        args = SimpleNamespace(compress=True, no_compress=False, no_stub=False,
                               force=False, encrypt=False, encrypt_files=None,
                               ignore_flash_encryption_efuse_setting=False,
                               flash_size="keep", flash_mode="keep", flash_freq="keep",
                               erase_all=False, chip=self.target.chip.lower().replace("-", ""), addr_filename=[])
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
        self.info().check_target(self.target)
        self.esp.hard_reset()
