"""Package validation and guarded flash operations, independent of Tk and esptool."""

import hashlib
import json
import re
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path, PurePosixPath
from uuid import uuid4
from zipfile import ZipFile

FLASH_SIZE = 16 * 1024 * 1024
TARGET_MAC = "44:BD:8D:6E:43:E0"
TARGET_USB = (0x303A, 0x1001)
SECTOR_SIZE = 4096
TRANSFER_RATES = (115200, 230400, 460800, 921600)
DEFAULT_BAUD = 460800
# Verified ORDER #007/#008 layout, including the partition table itself.
LAYOUT = {
    "bootloader.bin": (0x0, 0x8000),
    "partition-table.bin": (0x8000, 0x1000),
    "ota_data_initial.bin": (0xF000, 0x2000),
    "rotorknob.bin": (0x20000, 0x300000),
}
PARTITION_HASH = "ae6b95be9b3159fd4778eaac70d36fd1ef01e5fe4bc469aa90d5a5ae17db3d8b"
LEGACY_BACKUPS = {
    "2470f8bcbd1531fa8954595fd8ab1594c48a13da553f045ed070dd49fc07959e",
    "c6c9e7e3f79ec24692382cfb2f252fd5e44da9c5275e5702e6bed5cbce59c0b2",
}


class FlasherError(Exception):
    pass


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise FlasherError(message)


def unique_json(data):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    return json.loads(data, object_pairs_hook=pairs)


@dataclass(frozen=True)
class Segment:
    name: str
    address: int
    data: bytes


@dataclass(frozen=True)
class Package:
    release: str
    segments: tuple
    partition_table: bytes
    erase_all: bool

    @property
    def writes_table(self):
        return any(s.name == "partition-table.bin" for s in self.segments)

    def summary(self):
        rows = [f"Rotor-Knob {self.release}"]
        rows.extend(f"0x{s.address:06X}  {s.name} ({len(s.data):,} bytes)" for s in self.segments)
        if not self.writes_table:
            rows.append("Installed partition table must match package.")
        if self.erase_all:
            rows.append("Installation blocked: manifest requires full erase.")
        return "\n".join(rows)


@contextmanager
def package_reader(path):
    path = Path(path)
    if path.is_dir():
        def read(name, limit):
            member = path / name
            require(member.resolve().parent == path.resolve(), f"Unsafe package path: {name}")
            with member.open("rb") as stream:
                data = stream.read(limit + 1)
            require(len(data) <= limit, f"Oversized package file: {name}")
            return data
        yield read
        return

    require(path.suffix.lower() == ".zip", "Select a package directory or ZIP file.")
    with ZipFile(path) as archive:
        names = archive.namelist()
        require(len(names) == len(set(names)), "Duplicate ZIP member names.")
        manifests = [name for name in names if PurePosixPath(name).name == "manifest.json"]
        require(len(manifests) == 1, "ZIP must contain exactly one manifest.json.")
        manifest = PurePosixPath(manifests[0])
        require(not manifest.is_absolute() and ".." not in manifest.parts and "\\" not in str(manifest),
                "Unsafe ZIP manifest path.")

        def read(name, limit):
            info = archive.getinfo(str(manifest.parent / name))
            require(info.file_size <= limit, f"Oversized ZIP member: {name}")
            with archive.open(info) as stream:
                data = stream.read(limit + 1)
            require(len(data) <= limit, f"Oversized ZIP member: {name}")
            return data
        yield read


def load_package(path):
    """Snapshot verified bytes so later source-file changes cannot alter a write."""
    with package_reader(path) as read:
        manifest = unique_json(read("manifest.json", 1024 * 1024))
        require(manifest["project"] == "Rotor-Knob", "Wrong project.")
        build = manifest["build"]
        require(build["target"] == "esp32s3" and build["variant"] == "rotorknob", "Wrong firmware target.")
        preflight = manifest.get("device_preflight", {})
        require(preflight.get("mac", TARGET_MAC).upper() == TARGET_MAC, "Manifest target MAC mismatch.")
        require(preflight.get("flash_size", "16MB") == "16MB", "Manifest flash size mismatch.")
        files = {}
        for entry in manifest["package_files"]:
            name = entry["file"]
            require(name in LAYOUT and name not in files, f"Unexpected or duplicate package file: {name}")
            data = read(name, LAYOUT[name][1])
            require(type(entry["size"]) is int and len(data) == entry["size"] and len(data) > 0,
                    f"File size mismatch: {name}")
            require(sha256(data) == entry["sha256"].lower(), f"SHA-256 mismatch: {name}")
            files[name] = data
        require(set(files) == set(LAYOUT), "Missing required firmware images.")
        require(sha256(files["partition-table.bin"]) == PARTITION_HASH, "Unsupported partition layout.")

        if "installation_plan" in manifest:
            plan = manifest["installation_plan"]
            writes = plan["writes"]
            erase_all = plan["erase_all"]
            write_table = plan["partition_table_write"]
        else:
            plan = manifest["flash"]
            require(plan["chip"] == "esp32s3", "Wrong flash chip.")
            writes = plan["addresses_from_build_rotorknob_flasher_args_json"]
            erase_all = plan["erase_all"]
            write_table = True
        require(type(erase_all) is bool and type(write_table) is bool, "Invalid flash plan flags.")
        expected = set(LAYOUT)
        if not write_table:
            expected.remove("partition-table.bin")
        require(set(writes) == expected, "Unexpected or missing flash address entries.")
        segments = []
        for name, value in writes.items():
            require(isinstance(value, str) and re.fullmatch(r"0x[0-9a-fA-F]+", value), f"Invalid address: {name}")
            address = int(value, 16)
            require(address == LAYOUT[name][0], f"Unsafe address for {name}: {value}")
            segments.append(Segment(name, address, files[name]))
        return Package(str(manifest.get("release", build["version"])),
                       tuple(sorted(segments, key=lambda s: s.address)), files["partition-table.bin"], erase_all)


@dataclass(frozen=True)
class Port:
    name: str
    description: str
    vid: int | None
    pid: int | None

    @property
    def eligible(self):
        return (self.vid, self.pid) == TARGET_USB and re.fullmatch(r"COM[1-9][0-9]*", self.name.upper()) is not None

    def label(self):
        usb = f"{self.vid:04X}:{self.pid:04X}" if self.vid is not None and self.pid is not None else "unknown USB ID"
        return f"{self.name} · {self.description} · {usb}" + ("" if self.eligible else " · blocked")


def discover_ports(enumerate_ports):
    return [Port(p.device, p.description, p.vid, p.pid)
            for p in sorted(enumerate_ports(), key=lambda item: item.device.upper())]


@dataclass(frozen=True)
class DeviceInfo:
    chip: str
    description: str
    mac: str
    flash_size: int
    secure_boot: bool | None
    flash_encryption: bool | None
    secure_download: bool | None
    security_details: str = ""

    def check_target(self):
        require(self.chip == "ESP32-S3", f"Incompatible chip: {self.chip}")
        require(self.mac.upper() == TARGET_MAC, f"Unexpected target MAC: {self.mac}")
        require(self.flash_size == FLASH_SIZE, f"Incompatible flash size: {self.flash_size} bytes")

    def check_writable(self):
        self.check_target()
        require(self.secure_boot is False and self.flash_encryption is False and self.secure_download is False,
                "Hardware security state prevents raw flash operations.")

    def summary(self):
        size = f"{self.flash_size // (1024 * 1024)} MiB" if self.flash_size else "unavailable"
        return (f"{self.description}\nMAC {self.mac} · Flash {size}\n"
                f"Secure boot: {self.secure_boot} · Encryption: {self.flash_encryption} · "
                f"Secure download mode: {self.secure_download}\n{self.security_details}")


def save_backup(directory, data, info):
    require(len(data) == FLASH_SIZE, "Incomplete flash backup.")
    stem = f"rotorknob-{info.mac.replace(':', '')}-{datetime.now():%Y%m%d-%H%M%S}-{uuid4().hex[:8]}"
    path = Path(directory) / (stem + ".bin")
    metadata = {"format": 1, "chip": info.chip, "mac": info.mac, "size": len(data), "sha256": sha256(data)}
    # Exclusive creation preserves any prior backups even in a name collision.
    with path.open("xb") as stream:
        stream.write(data)
    require(sha256(path.read_bytes()) == metadata["sha256"], "Backup disk verification failed.")
    with path.with_suffix(".json").open("x", encoding="utf-8") as stream:
        json.dump(metadata, stream, indent=2)
    return path


def load_backup(path):
    path = Path(path)
    require(path.stat().st_size == FLASH_SIZE, "Backup must be exactly 16 MiB.")
    with path.open("rb") as stream:
        data = stream.read(FLASH_SIZE + 1)
    require(len(data) == FLASH_SIZE, "Backup size changed while reading.")
    digest = sha256(data)
    sidecar = path.with_suffix(".json")
    if sidecar.exists():
        meta = unique_json(sidecar.read_bytes())
        require(meta["format"] == 1 and meta["chip"] == "ESP32-S3" and meta["mac"].upper() == TARGET_MAC,
                "Backup identity mismatch.")
        require(meta["size"] == FLASH_SIZE and meta["sha256"].lower() == digest, "Backup SHA-256 mismatch.")
    else:
        require(digest in LEGACY_BACKUPS, "Backup needs its matching JSON metadata or a known recovery hash.")
    return data


class Operations:
    """All device access goes through a single identified, open connection per operation."""

    def __init__(self, backend, log, progress):
        self.backend = backend
        self.log = log
        self.progress = progress

    @contextmanager
    def connected(self, port, raw=False, *, baud=DEFAULT_BAUD):
        require(port.eligible, "Only native Espressif USB Serial/JTAG is permitted (303A:1001).")
        require(baud in TRANSFER_RATES, "Unsupported transfer rate.")
        with self.backend.connect(port, self.log, self.progress) as device:
            info = device.info()
            self.log(info.summary())
            info.check_target()
            if raw:
                info.check_writable()
                self.log(f"Transfer rate: {baud} baud")
                device.prepare_flash(baud)
            yield device, info

    def inspect(self, port):
        require(port.eligible, "Only native Espressif USB Serial/JTAG is permitted (303A:1001).")
        with self.backend.connect(port, self.log, self.progress) as device:
            info = device.info()
            self.log(info.summary())
            try:
                info.check_writable()
            except FlasherError as error:
                self.log(f"Flash operations blocked: {error}")
            return info

    def backup_connected(self, device, info, directory):
        self.log("Reading full 16 MiB flash backup...")
        data = device.read(0, FLASH_SIZE)
        require(len(data) == FLASH_SIZE, "Incomplete flash read.")
        device.verify(0, data)
        path = save_backup(directory, data, info)
        self.log(f"Verified backup: {path}\nSHA-256 {sha256(data)}")
        return path

    def backup(self, port, directory, *, baud=DEFAULT_BAUD):
        with self.connected(port, raw=True, baud=baud) as (device, info):
            return self.backup_connected(device, info, directory)

    def check_table(self, device, package):
        if not package.writes_table:
            expected = package.partition_table.ljust(SECTOR_SIZE, b"\xff")
            require(device.read(0x8000, SECTOR_SIZE) == expected,
                    "Installed partition table differs from package.")

    def flash(self, port, package, *, confirmed=False, baud=DEFAULT_BAUD):
        require(confirmed, "Explicit confirmation is required.")
        require(not package.erase_all, "Full erase requested by manifest; installation blocked.")
        with self.connected(port, raw=True, baud=baud) as (device, _):
            self.check_table(device, package)
            device.info().check_writable()
            self.log("Writing manifest segments...")
            device.write(package.segments)
            self.log("Manifest writes completed with esptool integrity checks. Manual readback verification available. Restart when ready.")

    def verify_connected(self, device, segments):
        for segment in segments:
            self.log(f"Verifying {segment.name} at 0x{segment.address:X}...")
            device.verify(segment.address, segment.data)
            self.log(f"Verified {segment.name}: SHA-256 {sha256(segment.data)}")

    def verify_package(self, port, package, *, baud=DEFAULT_BAUD):
        with self.connected(port, raw=True, baud=baud) as (device, _):
            self.check_table(device, package)
            self.verify_connected(device, package.segments)

    def restore(self, port, data, backup_dir, confirmed=False, *, baud=DEFAULT_BAUD):
        require(confirmed, "Explicit confirmation is required.")
        require(len(data) == FLASH_SIZE, "Backup must be exactly 16 MiB.")
        with self.connected(port, raw=True, baud=baud) as (device, info):
            self.backup_connected(device, info, backup_dir)
            device.info().check_writable()
            segment = Segment("full flash backup", 0, data)
            device.write((segment,))
            self.verify_connected(device, (segment,))
            self.log("Full flash restore verified. Restart when ready.")

    def restart(self, port):
        with self.connected(port) as (device, _):
            device.restart()
            self.log("Hardware reset requested.")
