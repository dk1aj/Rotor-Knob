"""Deterministic offline target. It never imports serial or accesses hardware."""

from contextlib import contextmanager
from dataclasses import replace
from types import SimpleNamespace

from flasher_core import DeviceInfo, FLASH_SIZE, TARGET_MAC, SECTOR_SIZE, require


def simulated_ports():
    return [SimpleNamespace(device="COM47", description="USB Serial/JTAG (simulation)", vid=0x303A, pid=0x1001),
            SimpleNamespace(device="COM91", description="CH340 companion (simulation)", vid=0x1A86, pid=0x7523)]


class Simulator:
    def __init__(self, partition_table):
        self.memory = bytearray(b"\xff" * FLASH_SIZE)
        self.memory[0x8000:0x8000 + len(partition_table)] = partition_table
        self.memory[0x9000:0x9008] = b"settings"
        self.device_info = DeviceInfo("ESP32-S3", "ESP32-S3 simulated rev v0.2", TARGET_MAC, FLASH_SIZE,
                                      False, False, False, "SIMULATED security flags 0x00000000")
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
    def connect(self, port, log, progress):
        require(port.eligible, "Simulator: prohibited port")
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
        if self.swap_after_backup and len(expected) == FLASH_SIZE:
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

    def restart(self):
        self.resets += 1
