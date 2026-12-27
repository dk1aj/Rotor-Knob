"""Deterministic offline target. It never imports serial or accesses hardware."""

import hashlib
from contextlib import contextmanager
from dataclasses import replace
from types import SimpleNamespace

from flasher_core import COMPANION, COMPANION_FLASH_ID, PRIMARY, DeviceInfo, SECTOR_SIZE, require

COMPANION_SIM_CONTEXT = b"Simulated companion bootloader and partition sector".ljust(0x8000, b"\xff")


def simulated_ports():
    return [SimpleNamespace(device="COM47", description="USB Serial/JTAG (simulation)", vid=0x303A, pid=0x1001),
            SimpleNamespace(device="COM91", description="CH340 companion (simulation)", vid=0x1A86, pid=0x7523)]


class Simulator:
    def __init__(self, partition_table, target=PRIMARY):
        self.memory = bytearray(b"\xff" * target.flash_size)
        if target == COMPANION:
            self.memory[0x1000:0x9000] = COMPANION_SIM_CONTEXT
            description, revision, flash_id = "ESP32-U4WDH (revision v3.1) simulated", 301, COMPANION_FLASH_ID
        else:
            self.memory[0x8000:0x8000 + len(partition_table)] = partition_table
            description, revision, flash_id = "ESP32-S3 simulated rev v0.2", None, None
        self.memory[0x9000:0x9008] = b"settings"
        self.target = target
        self.device_info = DeviceInfo(target.chip, description, target.mac, target.flash_size,
                                      False, False, False, "SIMULATED security flags 0x00000000", revision, flash_id)
        self.opened = 0
        self.closed = 0
        self.prepared = 0
        self.transfer_rates = []
        self.reads = []
        self.verifications = []
        self.writes = []
        self.resets = 0
        self.fail_read = False
        self.fail_verify = False
        self.fail_write = False
        self.swap_after_backup = False
        self.swap_after_table_read = False

    @contextmanager
    def connect(self, port, log, progress, *, target=PRIMARY):
        require(port.supports(target) and target == self.target, "Simulator: prohibited port or processor")
        self.opened += 1
        self.log = log
        self.progress = progress
        self.log(f"SIMULATION: {port.name}")
        try:
            yield self
        finally:
            self.closed += 1

    def info(self):
        return self.device_info

    def prepare_flash(self, baud):
        self.prepared += 1
        self.transfer_rates.append(baud)

    def read(self, address, length):
        self.reads.append((address, length))
        if self.fail_read:
            raise OSError("Simulated disconnected device")
        if self.swap_after_table_read and address == 0x8000:
            self.device_info = replace(self.device_info, mac="11:22:33:44:55:66")
        self.progress(50)
        self.progress(100)
        return bytes(self.memory[address:address + length])

    def verify(self, address, expected):
        self.verifications.append((address, len(expected)))
        require(not self.fail_verify and self.read(address, len(expected)) == expected, "Simulated readback mismatch")
        if self.swap_after_backup and len(expected) == self.target.flash_size:
            self.device_info = replace(self.device_info, mac="11:22:33:44:55:66")

    def write(self, segments):
        for segment in segments:
            self.writes.append((segment.address, len(segment.data)))
            end = (segment.address + len(segment.data) + SECTOR_SIZE - 1) // SECTOR_SIZE * SECTOR_SIZE
            self.memory[segment.address:end] = b"\xff" * (end - segment.address)
            if self.fail_write:
                raise OSError("Simulated write failure after erase")
            self.memory[segment.address:segment.address + len(segment.data)] = segment.data
            self.progress(100)

    def digest(self, address, length):
        return hashlib.md5(self.memory[address:address + length]).hexdigest()

    def restart(self):
        self.resets += 1
