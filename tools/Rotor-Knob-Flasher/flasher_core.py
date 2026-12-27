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
COMPANION_IMAGE = "rotor-knob-companion.bin"
COMPANION_ADDRESS = 0x10000
COMPANION_SLOT_END = 0x1A0000
COMPANION_FLASH_ID = 0x164046
# Qualified ORDER #029 bootloader + partition sector and original app prefix.
COMPANION_CONTEXT_HASH = "b19dfb7b829d6bc60e686d0d7fe198030f0cdd812f1ef348e57cdeeb211869d3"
COMPANION_ORIGINAL_APP_HASH = "e1d1ae02dfcb2c557a3e5fc617e70e53f155f129b367abdc72459510e6a48027"
COMPANION_BACKUP_HASH = "2ecdd8f818b5e1800d742d382b219b982e31f3fa213b1a3db46d829968921566"
# ORDER #031 independently verified the RSA-3072 signature on these exact bytes.
COMPANION_APP_HASH = "92e0ee8cbc424ced3092af870e0139a0ea7932d8d5db724b1ed8f70a359aff25"
COMPANION_PARTITION_HASH = "ad10b00df4e97b6799ab3fe48495e6d9581473970ad98f2a8a9650c5a3dba9dc"


@dataclass(frozen=True)
class Target:
    label: str
    chip: str
    mac: str
    flash_size: int
    usb: tuple
    usb_name: str

    @property
    def capacity(self):
        return f"{self.flash_size // (1024 * 1024)} MiB"


PRIMARY = Target("Primary MCU — ESP32-S3", "ESP32-S3", TARGET_MAC, FLASH_SIZE,
                 TARGET_USB, "USB Serial/JTAG 303A:1001")
COMPANION = Target("Secondary MCU — ESP32-U4WDH", "ESP32", "48:3F:DA:D2:AA:30",
                   4 * 1024 * 1024, (0x1A86, 0x7523), "CH340 1A86:7523")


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
    target: Target = PRIMARY

    @property
    def writes_table(self):
        return any(s.name == "partition-table.bin" for s in self.segments)

    def summary(self):
        product = "Rotor-Knob-Companion" if self.target == COMPANION else "Rotor-Knob"
        rows = [f"{product} {self.release}"]
        rows.extend(f"0x{s.address:06X}  {s.name} ({len(s.data):,} bytes)" for s in self.segments)
        if self.target == COMPANION:
            rows.append("Factory application only. Readback and preserved-region verification required.")
        elif not self.writes_table:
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


def load_companion_package(manifest, read):
    require(manifest.get("version") == "v0.1.0" and manifest.get("chip") == "esp32",
            "Expected the signed Rotor-Knob-Companion v0.1.0 package.")
    require(manifest.get("mac", "").upper() == COMPANION.mac
            and manifest.get("flash_size") == COMPANION.flash_size, "Companion manifest identity mismatch.")
    require(manifest.get("writes") == {COMPANION_IMAGE: "0x10000"}
            and manifest.get("factory_slot_end") == "0x1a0000"
            and manifest.get("erases_entire_flash") is False
            and not {"project", "installation_plan", "flash", "package_files"} & manifest.keys(),
            "Unsafe companion flash plan.")
    require(manifest.get("flash_mode") == "dio" and manifest.get("flash_frequency_mhz") == 40
            and manifest.get("partition_sha256", "").lower() == COMPANION_PARTITION_HASH,
            "Unsupported companion flash configuration or partition layout.")
    data = read(COMPANION_IMAGE, COMPANION_SLOT_END - COMPANION_ADDRESS)
    require(type(manifest.get("size")) is int and 0 < len(data) == manifest["size"]
            and len(data) % SECTOR_SIZE == 0, "Invalid companion image size.")
    require(sha256(data) == manifest.get("sha256", "").lower() == COMPANION_APP_HASH,
            "Companion SHA-256 must match the independently verified signed image from ORDER #031.")
    return Package(manifest["version"], (Segment(COMPANION_IMAGE, COMPANION_ADDRESS, data),),
                   b"", False, COMPANION)


def load_package(path, target=PRIMARY):
    """Snapshot verified bytes so later source-file changes cannot alter a write."""
    with package_reader(path) as read:
        manifest = unique_json(read("manifest.json", 1024 * 1024))
        if target == COMPANION:
            return load_companion_package(manifest, read)
        require(manifest.get("project") == "Rotor-Knob", "Wrong project for the primary MCU.")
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
    location: str | None = None
    serial_number: str | None = None

    @property
    def eligible(self):
        return self.supports(PRIMARY)

    def supports(self, target):
        return ((self.vid, self.pid) == target.usb
                and re.fullmatch(r"COM[1-9][0-9]*", self.name.upper()) is not None)

    def label(self, target=PRIMARY):
        usb = f"{self.vid:04X}:{self.pid:04X}" if self.vid is not None and self.pid is not None else "unknown USB ID"
        return f"{self.name} · {self.description} · {usb}" + ("" if self.supports(target) else " · blocked")


def discover_ports(enumerate_ports):
    return [Port(p.device, p.description, p.vid, p.pid, getattr(p, "location", None),
                 getattr(p, "serial_number", None))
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
    revision: int | None = None
    flash_id: int | None = None

    def check_target(self, target=PRIMARY):
        require(self.chip == target.chip, f"Incompatible chip: {self.chip}")
        require(self.mac.upper() == target.mac, f"Unexpected target MAC: {self.mac}")
        require(self.flash_size == target.flash_size, f"Incompatible flash size: {self.flash_size} bytes")
        if target == COMPANION:
            require(self.description.startswith("ESP32-U4WDH ") and self.revision == 301,
                    f"Incompatible companion chip or revision: {self.description}")
            require(self.flash_id == COMPANION_FLASH_ID, "Unexpected companion embedded flash JEDEC ID.")

    def check_writable(self, target=PRIMARY):
        self.check_target(target)
        require(self.secure_boot is False and self.flash_encryption is False and self.secure_download is False,
                "Hardware security state prevents raw flash operations.")

    def summary(self):
        size = f"{self.flash_size // (1024 * 1024)} MiB" if self.flash_size else "unavailable"
        return (f"{self.description}\nMAC {self.mac} · Flash {size}\n"
                f"Secure boot: {self.secure_boot} · Encryption: {self.flash_encryption} · "
                f"Secure download mode: {self.secure_download}\n{self.security_details}")


def save_backup(directory, data, info, target=PRIMARY):
    info.check_target(target)
    require(len(data) == target.flash_size, "Incomplete flash backup.")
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


@dataclass(frozen=True)
class Backup:
    target: Target
    data: bytes


def check_backup_layout(data, target, digest):
    if target == COMPANION:
        require(sha256(data[0x1000:0x9000]) == COMPANION_CONTEXT_HASH,
                "Companion backup bootloader or partition layout mismatch.")
    elif digest not in LEGACY_BACKUPS:
        require(sha256(data[0x8000:0x8C00]) == PARTITION_HASH, "Primary backup partition layout mismatch.")


def load_backup(path, target=PRIMARY):
    path = Path(path)
    require(path.stat().st_size == target.flash_size, f"Backup must be exactly {target.capacity}.")
    with path.open("rb") as stream:
        data = stream.read(target.flash_size + 1)
    require(len(data) == target.flash_size, "Backup size changed while reading.")
    digest = sha256(data)
    sidecar = path.with_suffix(".json")
    if sidecar.exists():
        meta = unique_json(sidecar.read_bytes())
        require(meta["format"] == 1 and meta["chip"] == target.chip and meta["mac"].upper() == target.mac,
                "Backup identity mismatch.")
        require(meta["size"] == target.flash_size and meta["sha256"].lower() == digest, "Backup SHA-256 mismatch.")
    else:
        known = digest == COMPANION_BACKUP_HASH if target == COMPANION else digest in LEGACY_BACKUPS
        require(known, "Backup needs its matching JSON metadata or a known recovery hash.")
    check_backup_layout(data, target, digest)
    return Backup(target, data)


class Operations:
    """All device access goes through a single identified, open connection per operation."""

    def __init__(self, backend, log, progress):
        self.backend = backend
        self.log = log
        self.progress = progress

    @contextmanager
    def connected(self, port, raw=False, *, baud=DEFAULT_BAUD, target=PRIMARY):
        require(port is not None and port.supports(target), f"Required USB interface: {target.usb_name}.")
        require(baud in TRANSFER_RATES, "Unsupported transfer rate.")
        with self.backend.connect(port, self.log, self.progress, target=target) as device:
            info = device.info()
            self.log(info.summary())
            info.check_target(target)
            if raw:
                info.check_writable(target)
                self.log(f"Transfer rate: {baud} baud")
                device.prepare_flash(baud)
            yield device, info

    def inspect(self, port, *, target=PRIMARY):
        require(port is not None and port.supports(target), f"Required USB interface: {target.usb_name}.")
        with self.backend.connect(port, self.log, self.progress, target=target) as device:
            info = device.info()
            self.log(info.summary())
            try:
                info.check_writable(target)
            except FlasherError as error:
                self.log(f"Flash operations blocked: {error}")
            return info

    def backup_connected(self, device, info, directory, target):
        self.log(f"Reading full {target.capacity} flash backup...")
        data = device.read(0, target.flash_size)
        require(len(data) == target.flash_size, "Incomplete flash read.")
        device.verify(0, data)
        path = save_backup(directory, data, info, target)
        self.log(f"Verified backup: {path}\nSHA-256 {sha256(data)}")
        return path

    def backup(self, port, directory, *, baud=DEFAULT_BAUD, target=PRIMARY):
        with self.connected(port, raw=True, baud=baud, target=target) as (device, info):
            return self.backup_connected(device, info, directory, target)

    def check_layout(self, device, target, package=None):
        if target == COMPANION:
            require(sha256(device.read(0x1000, 0x8000)) == COMPANION_CONTEXT_HASH,
                    "Installed companion bootloader or partition layout differs from ORDER #029.")
        elif package is None:
            require(sha256(device.read(0x8000, 0xC00)) == PARTITION_HASH,
                    "Installed primary partition table is unsupported.")
        else:
            expected = package.partition_table.ljust(SECTOR_SIZE, b"\xff")
            require(device.read(0x8000, SECTOR_SIZE) == expected,
                    "Installed partition table differs from package.")

    def flash(self, port, package, *, confirmed=False, baud=DEFAULT_BAUD, target=PRIMARY):
        require(confirmed, "Explicit confirmation is required.")
        require(package.target == target, "Firmware package is for a different processor.")
        require(not package.erase_all, "Full erase requested by manifest; installation blocked.")
        with self.connected(port, raw=True, baud=baud, target=target) as (device, _):
            self.check_layout(device, target, package)
            if target == COMPANION:
                self.flash_companion(device, package)
            else:
                device.info().check_writable(target)
                self.log("Writing manifest segments...")
                device.write(package.segments)
                self.log("Manifest writes completed with esptool integrity checks. Manual readback verification available. Restart when ready.")

    def flash_companion(self, device, package):
        segment, = package.segments
        require(segment.address == COMPANION_ADDRESS and sha256(segment.data) == COMPANION_APP_HASH,
                "Unexpected companion application segment.")
        length = len(segment.data)
        end = COMPANION_ADDRESS + length
        current = sha256(device.read(COMPANION_ADDRESS, length))
        require(current in (COMPANION_ORIGINAL_APP_HASH, COMPANION_APP_HASH),
                "Unexpected installed companion application.")
        before = device.digest(0, COMPANION_ADDRESS)
        after = device.digest(end, COMPANION.flash_size - end)
        device.info().check_writable(COMPANION)
        if current != COMPANION_APP_HASH:
            device.write((segment,))
        self.verify_connected(device, (segment,))
        require(device.digest(0, COMPANION_ADDRESS) == before
                and device.digest(end, COMPANION.flash_size - end) == after,
                "Companion flash outside the application write range changed.")
        self.log("Companion application readback passed. Flash outside the write range is unchanged. Restart when ready.")

    def verify_connected(self, device, segments):
        for segment in segments:
            self.log(f"Verifying {segment.name} at 0x{segment.address:X}...")
            device.verify(segment.address, segment.data)
            self.log(f"Verified {segment.name}: SHA-256 {sha256(segment.data)}")

    def verify_package(self, port, package, *, baud=DEFAULT_BAUD, target=PRIMARY):
        require(package.target == target, "Firmware package is for a different processor.")
        with self.connected(port, raw=True, baud=baud, target=target) as (device, _):
            self.check_layout(device, target, package)
            self.verify_connected(device, package.segments)

    def restore(self, port, backup, backup_dir, confirmed=False, *, baud=DEFAULT_BAUD, target=PRIMARY):
        require(confirmed, "Explicit confirmation is required.")
        require(isinstance(backup, Backup) and backup.target == target, "Backup is for a different processor.")
        data = backup.data
        require(len(data) == target.flash_size, f"Backup must be exactly {target.capacity}.")
        check_backup_layout(data, target, sha256(data))
        with self.connected(port, raw=True, baud=baud, target=target) as (device, info):
            self.check_layout(device, target)
            self.backup_connected(device, info, backup_dir, target)
            self.check_layout(device, target)
            device.info().check_writable(target)
            segment = Segment("full flash backup", 0, data)
            device.write((segment,))
            self.verify_connected(device, (segment,))
            self.log("Full flash restore verified. Restart when ready.")

    def restart(self, port, *, target=PRIMARY):
        with self.connected(port, target=target) as (device, _):
            device.restart()
            self.log("Hardware reset requested.")
