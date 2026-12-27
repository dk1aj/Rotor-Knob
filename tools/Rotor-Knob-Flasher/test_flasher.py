"""Run with python -m unittest -v test_flasher (no hardware or COM access)."""

import hashlib
import json
import shutil
import tempfile
import unittest
import zlib
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock, patch
from zipfile import ZipFile

from esp_backend import EspBackend, EspDevice, LogStream
from esptool.targets.esp32s3 import ESP32S3StubLoader
from esptool.util import FatalError
from flasher_app import Settings
from flasher_core import (COMPANION, COMPANION_ADDRESS, COMPANION_FLASH_ID, COMPANION_IMAGE, DEFAULT_BAUD,
                          PRIMARY, TRANSFER_RATES, FLASH_SIZE, LAYOUT, FlasherError, Operations,
                          discover_ports, load_backup, load_package, sha256)
from simulator import COMPANION_SIM_CONTEXT, Simulator, simulated_ports

REPO = Path(__file__).resolve().parents[2]
PACKAGE = REPO / "dist/Rotor-Knob-v0.1.20"
COMPANION_PACKAGE = REPO / "dist/Rotor-Knob-Companion-v0.1.0"
OLD_PACKAGE = None


def copy_package_fixture(destination):
    destination.mkdir()
    for name in ("manifest.json", *LAYOUT):
        shutil.copyfile(PACKAGE / name, destination / name)


def setUpModule():
    # Exercise the historical manifest format with verified current release images.
    # The fixture exists only in temporary test storage.
    global OLD_PACKAGE
    load_package(PACKAGE)
    temporary = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(temporary.cleanup)
    OLD_PACKAGE = Path(temporary.name) / "legacy-plan-fixture"
    copy_package_fixture(OLD_PACKAGE)
    path = OLD_PACKAGE / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    plan = manifest.pop("installation_plan")
    plan["writes"]["partition-table.bin"] = "0x8000"
    manifest["flash"] = {"chip": "esp32s3", "erase_all": True,
                         "addresses_from_build_rotorknob_flasher_args_json": plan["writes"]}
    path.write_text(json.dumps(manifest), encoding="utf-8")


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.package_dir = self.root / "package"
        copy_package_fixture(self.package_dir)

    def edit_manifest(self, change):
        path = self.package_dir / "manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        change(manifest)
        path.write_text(json.dumps(manifest), encoding="utf-8")

    def test_release_package_and_snapshot(self):
        package = load_package(self.package_dir)
        self.assertEqual(package.release, "v0.1.20")
        self.assertEqual([s.address for s in package.segments], [0, 0xF000, 0x20000])
        self.assertFalse(package.writes_table)
        (self.package_dir / "bootloader.bin").write_bytes(b"corrupt")
        self.assertEqual(len(package.segments[0].data), 22416)
        with self.assertRaises(FlasherError):
            load_package(self.package_dir)

    def test_nested_zip(self):
        zip_path = self.root / "package.zip"
        with ZipFile(zip_path, "w") as archive:
            for path in self.package_dir.iterdir():
                archive.write(path, f"release/{path.name}")
        self.assertEqual(load_package(zip_path), load_package(self.package_dir))

    def test_hash_mismatch(self):
        path = self.package_dir / "rotorknob.bin"
        data = bytearray(path.read_bytes())
        data[-1] ^= 1
        path.write_bytes(data)
        with self.assertRaisesRegex(FlasherError, "SHA-256"):
            load_package(self.package_dir)

    def test_wrong_address(self):
        self.edit_manifest(lambda m: m["installation_plan"]["writes"].update({"rotorknob.bin": "0x9000"}))
        with self.assertRaisesRegex(FlasherError, "Unsafe address"):
            load_package(self.package_dir)

    def test_wrong_target(self):
        self.edit_manifest(lambda m: m["build"].update(target="esp32"))
        with self.assertRaisesRegex(FlasherError, "Wrong firmware target"):
            load_package(self.package_dir)

    def test_wrong_manifest_mac(self):
        self.edit_manifest(lambda m: m["device_preflight"].update(mac="48:3F:DA:D2:AA:30"))
        with self.assertRaisesRegex(FlasherError, "MAC"):
            load_package(self.package_dir)

    def test_explicit_table_write(self):
        def change(m):
            m["installation_plan"]["partition_table_write"] = True
            m["installation_plan"]["writes"]["partition-table.bin"] = "0x8000"
        self.edit_manifest(change)
        package = load_package(self.package_dir)
        self.assertEqual([s.address for s in package.segments], [0, 0x8000, 0xF000, 0x20000])
        self.assertTrue(package.writes_table)

    def test_old_erase_all_plan_is_recognized(self):
        package = load_package(OLD_PACKAGE)
        self.assertTrue(package.erase_all)
        self.assertEqual(len(package.segments), 4)

    def test_extra_companion_image_rejected(self):
        self.edit_manifest(lambda m: m["package_files"].append({"file": "companion.bin", "size": 1, "sha256": "0" * 64}))
        with self.assertRaisesRegex(FlasherError, "Unexpected"):
            load_package(self.package_dir)

    def test_zip_path_traversal(self):
        zip_path = self.root / "malicious.zip"
        with ZipFile(zip_path, "w") as archive:
            archive.writestr("../manifest.json", "{}")
        with self.assertRaisesRegex(FlasherError, "Unsafe ZIP"):
            load_package(zip_path)

    def test_duplicate_manifest_key(self):
        (self.package_dir / "manifest.json").write_text('{"project":"Rotor-Knob","project":"Other"}', encoding="utf-8")
        with self.assertRaisesRegex(FlasherError, "Duplicate JSON"):
            load_package(self.package_dir)


class OperationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = load_package(PACKAGE)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.sim = Simulator(self.package.partition_table)
        self.logs = []
        self.progress = []
        self.ops = Operations(self.sim, self.logs.append, self.progress.append)
        self.port, self.companion = discover_ports(simulated_ports)

    def test_discovery_and_info(self):
        self.assertEqual(self.port.name, "COM47")
        self.assertTrue(self.port.eligible)
        self.assertFalse(self.companion.eligible)
        self.assertEqual(self.ops.inspect(self.port), self.sim.device_info)
        self.assertEqual(self.sim.prepared, 0)
        self.assertEqual(self.sim.opened, self.sim.closed)

    def test_companion_rejected_before_connection(self):
        with self.assertRaises(FlasherError):
            self.ops.flash(self.companion, self.package, confirmed=True)
        self.assertEqual(self.sim.opened, 0)

    def test_no_confirmation(self):
        with self.assertRaises(FlasherError):
            self.ops.flash(self.port, self.package)
        with self.assertRaises(FlasherError):
            self.ops.restore(self.port, bytes(FLASH_SIZE), self.root)
        self.assertEqual(self.sim.opened, 0)

    def test_wrong_mac_chip_size_and_security(self):
        original = self.sim.device_info
        for changes in ({"mac": "48:3F:DA:D2:AA:30"}, {"chip": "ESP32"}, {"flash_size": 4 * 1024 * 1024},
                        {"secure_boot": True}, {"flash_encryption": True}, {"secure_download": True}, {"secure_boot": None}):
            with self.subTest(changes=changes):
                self.sim.device_info = replace(original, **changes)
                with self.assertRaises(FlasherError):
                    self.ops.flash(self.port, self.package, confirmed=True)
        self.assertEqual(self.sim.prepared, 0)
        self.assertEqual(self.sim.writes, [])
        self.assertEqual(self.sim.opened, self.sim.closed)

    def test_backup_flash_verify_restore_and_restart(self):
        original = bytes(self.sim.memory)
        path = self.ops.backup(self.port, self.root)
        self.assertEqual(load_backup(path).data, original)
        self.ops.flash(self.port, self.package, confirmed=True)
        self.assertEqual([address for address, _ in self.sim.writes], [0, 0xF000, 0x20000])
        self.assertEqual(self.sim.memory[0x9000:0x9008], b"settings")
        self.ops.verify_package(self.port, self.package)
        self.ops.restore(self.port, load_backup(path), self.root, confirmed=True)
        self.assertEqual(bytes(self.sim.memory), original)
        self.assertEqual(len(list(self.root.glob("*.bin"))), 2)
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(self.sim.resets, 0)
        self.ops.restart(self.port)
        self.assertEqual(self.sim.resets, 1)
        self.assertIn(100, self.progress)
        self.assertEqual(self.sim.opened, self.sim.closed)

    def test_four_segment_write(self):
        package = load_package(OLD_PACKAGE)
        # Model a future non-erase manifest requesting the complete four-part plan.
        package = replace(package, erase_all=False)
        self.ops.flash(self.port, package, confirmed=True)
        self.assertEqual([address for address, _ in self.sim.writes], [0, 0x8000, 0xF000, 0x20000])

    def test_erase_all_blocked(self):
        with self.assertRaisesRegex(FlasherError, "Full erase"):
            self.ops.flash(self.port, load_package(OLD_PACKAGE), confirmed=True)
        self.assertEqual(self.sim.opened, 0)

    def test_partition_mismatch(self):
        self.sim.memory[0x8000] = 0
        with self.assertRaisesRegex(FlasherError, "partition table"):
            self.ops.flash(self.port, self.package, confirmed=True)
        self.assertEqual(self.sim.writes, [])

    def test_mac_changes_after_restore_backup(self):
        source = self.root / "source"
        source.mkdir()
        backup = load_backup(self.ops.backup(self.port, source))
        self.sim.swap_after_backup = True
        with self.assertRaisesRegex(FlasherError, "MAC"):
            self.ops.restore(self.port, backup, self.root, confirmed=True)
        self.assertEqual(self.sim.writes, [])
        self.assertEqual(len(list(self.root.glob("*.bin"))), 1)

    def test_mac_changes_after_partition_check(self):
        self.sim.swap_after_table_read = True
        with self.assertRaisesRegex(FlasherError, "MAC"):
            self.ops.flash(self.port, self.package, confirmed=True)
        self.assertEqual(self.sim.writes, [])

    def test_partition_read_failure_stops_write(self):
        self.sim.fail_read = True
        with self.assertRaises(OSError):
            self.ops.flash(self.port, self.package, confirmed=True)
        self.assertEqual(self.sim.writes, [])
        self.assertFalse(list(self.root.glob("*.bin")))
        self.assertEqual(self.sim.opened, self.sim.closed)

    def test_manual_backup_read_failure(self):
        self.sim.fail_read = True
        with self.assertRaises(OSError):
            self.ops.backup(self.port, self.root)
        self.assertFalse(list(self.root.glob("*.bin")))
        self.assertEqual(self.sim.writes, [])

    def test_write_failure_never_reports_success_or_resets(self):
        self.sim.fail_write = True
        with self.assertRaises(OSError):
            self.ops.flash(self.port, self.package, confirmed=True)
        self.assertFalse(list(self.root.glob("*.bin")))
        self.assertFalse(any("Manifest writes completed" in line for line in self.logs))
        self.assertEqual(self.sim.resets, 0)
        self.assertEqual(self.sim.opened, self.sim.closed)

    def test_flash_without_backup_or_readback(self):
        self.sim.fail_verify = True
        self.ops.flash(self.port, self.package, confirmed=True)
        self.assertEqual(self.sim.reads, [(0x8000, 4096)])
        self.assertEqual(self.sim.verifications, [])
        self.assertEqual(self.sim.writes, [(s.address, len(s.data)) for s in self.package.segments])
        self.assertFalse(list(self.root.iterdir()))
        self.assertEqual(self.sim.transfer_rates, [DEFAULT_BAUD])
        self.assertEqual(self.sim.resets, 0)

    def test_manual_backup_and_verification_independent(self):
        original = bytes(self.sim.memory)
        path = self.ops.backup(self.port, self.root, baud=230400)
        self.assertEqual(load_backup(path).data, original)
        self.assertEqual(self.sim.verifications, [(0, FLASH_SIZE)])
        self.assertEqual(self.sim.writes, [])
        for segment in self.package.segments:
            self.sim.memory[segment.address:segment.address + len(segment.data)] = segment.data
        self.ops.verify_package(self.port, self.package, baud=921600)
        self.assertEqual(self.sim.verifications[1:], [(s.address, len(s.data)) for s in self.package.segments])
        self.assertEqual(self.sim.transfer_rates, [230400, 921600])
        self.assertEqual(self.sim.writes, [])
        self.assertEqual(len(list(self.root.glob("*.bin"))), 1)

    def test_all_transfer_rates_and_invalid_rate(self):
        for baud in TRANSFER_RATES:
            with self.subTest(baud=baud):
                self.ops.flash(self.port, self.package, confirmed=True, baud=baud)
        self.assertEqual(self.sim.transfer_rates, list(TRANSFER_RATES))
        with self.assertRaisesRegex(FlasherError, "transfer rate"):
            self.ops.flash(self.port, self.package, confirmed=True, baud=12345)
        self.assertEqual(self.sim.opened, len(TRANSFER_RATES))

    def test_verify_mismatch(self):
        self.ops.flash(self.port, self.package, confirmed=True)
        self.sim.memory[0x20000] ^= 1
        with self.assertRaisesRegex(FlasherError, "readback mismatch"):
            self.ops.verify_package(self.port, self.package)
        self.assertEqual(self.sim.resets, 0)

    def test_tampered_backup_and_missing_metadata(self):
        path = self.ops.backup(self.port, self.root)
        with path.open("r+b") as stream:
            stream.write(b"tamper")
        with self.assertRaisesRegex(FlasherError, "SHA-256"):
            load_backup(path)
        path.with_suffix(".json").unlink()
        with self.assertRaisesRegex(FlasherError, "metadata"):
            load_backup(path)

    def test_backup_wrong_size(self):
        path = self.root / "short.bin"
        path.write_bytes(b"short")
        with self.assertRaisesRegex(FlasherError, "16 MiB"):
            load_backup(path)

    def test_settings_persist(self):
        path = self.root / "settings.json"
        Settings(path).remember(self.root)
        self.assertEqual(Settings(path).directory, str(self.root))


class AdapterTests(unittest.TestCase):
    def test_stale_or_ambiguous_port_never_opened(self):
        port = discover_ports(simulated_ports)[0]
        for device_list in ([], [replace_port(port.name)], [simulated_ports()[0], simulated_ports()[0]]):
            with patch("esp_backend.serial.Serial") as serial_open:
                with self.assertRaises(FlasherError):
                    with EspBackend(lambda: device_list).connect(port, lambda _: None, lambda _: None):
                        self.fail("Unsafe port connected")
                serial_open.assert_not_called()

    def test_esptool_adapter_parameters_and_readback(self):
        chip = Mock()
        chip.CHIP_NAME = "ESP32-S3"
        chip.IS_STUB = False
        chip.secure_download_mode = False
        chip.stub_is_disabled = False
        chip.cache = {}
        chip.get_security_info.return_value = {"flags": 0, "flash_crypt_cnt": 0, "parsed_flags": {"SECURE_BOOT_EN": False}}
        chip.read_mac.return_value = (0x44, 0xBD, 0x8D, 0x6E, 0x43, 0xE0)
        chip.get_chip_description.return_value = "ESP32-S3 simulated"
        chip.get_chip_features.return_value = ["WiFi", "PSRAM 8MB"]
        chip.get_secure_boot_enabled.return_value = 0
        chip.get_flash_encryption_enabled.return_value = False
        chip.flash_id.return_value = 0x1840EF
        chip.run_stub.return_value = chip
        chip._port.baudrate = 115200
        chip.read_flash.side_effect = lambda address, length, callback: (callback(length, length), b"\xff" * length)[1]
        logs, progress = [], []
        device = EspDevice(chip, logs.append, progress.append)
        self.assertEqual(device.info().flash_size, FLASH_SIZE)
        device.prepare_flash()
        self.assertEqual(chip.WRITE_FLASH_ATTEMPTS, 1)
        chip.change_baud.assert_called_once_with(DEFAULT_BAUD)
        chip.flash_set_parameters.assert_called_once_with(FLASH_SIZE)
        device.verify(0, b"\xff" * 10)
        self.assertIn(100, progress)
        package = load_package(PACKAGE)

        def check_args(esp, args):
            self.assertIs(esp, chip)
            self.assertFalse(args.force or args.erase_all or args.encrypt)
            self.assertEqual((args.flash_mode, args.flash_freq, args.flash_size), ("keep",) * 3)
            self.assertEqual([(addr, sha256(image.read())) for addr, image in args.addr_filename],
                             [(s.address, sha256(s.data)) for s in package.segments])

        with patch("esp_backend.cmds.write_flash", side_effect=check_args) as write:
            device.write(package.segments)
            write.assert_called_once()
        device.restart()
        chip.hard_reset.assert_called_once()

        for baud in TRANSFER_RATES:
            with self.subTest(baud=baud):
                chip.change_baud.reset_mock()
                chip._port.baudrate = 115200
                device = EspDevice(chip, logs.append, progress.append)
                device.prepare_flash(baud)
                if baud == 115200:
                    chip.change_baud.assert_not_called()
                else:
                    chip.change_baud.assert_called_once_with(baud)
        chip.change_baud.side_effect = OSError("Transfer baud change failed")
        device = EspDevice(chip, logs.append, progress.append)
        with self.assertRaisesRegex(OSError, "baud change failed"):
            device.prepare_flash(921600)
        self.assertFalse(device.prepared)

    def test_serial_cleanup_on_detection_failure(self):
        port = discover_ports(simulated_ports)[0]
        with patch("esp_backend.serial.Serial") as serial_open, patch("esp_backend.cmds.detect_chip", side_effect=OSError("failed")):
            with self.assertRaises(OSError):
                with EspBackend(simulated_ports).connect(port, lambda _: None, lambda _: None):
                    pass
            serial_open.return_value.close.assert_called_once()

    def test_companion_adapter_qualified_pads_and_write_arguments(self):
        chip = Mock()
        chip.CHIP_NAME = "ESP32"
        chip.IS_STUB = False
        chip.secure_download_mode = False
        chip.stub_is_disabled = False
        chip.cache = {}
        chip.read_mac.return_value = bytes.fromhex("483FDAD2AA30")
        chip.get_chip_description.return_value = "ESP32-U4WDH (revision v3.1)"
        chip.get_chip_revision.return_value = 301
        chip.get_secure_boot_enabled.return_value = False
        chip.get_flash_encryption_enabled.return_value = False
        chip.read_efuse.return_value = 0
        chip.get_chip_spi_pads.return_value = (6, 17, 8, 11, 16)
        chip.flash_id.return_value = COMPANION_FLASH_ID
        chip.run_stub.return_value = chip
        chip._port.baudrate = 115200
        device = EspDevice(chip, lambda _: None, lambda _: None, COMPANION)
        chip.get_chip_spi_pads.return_value = (0, 0, 0, 0, 0)
        with self.assertRaisesRegex(FlasherError, "SPI pads"):
            device.prepare_flash()
        chip.flash_spi_attach.assert_not_called()
        chip.run_stub.assert_not_called()

        chip.get_chip_spi_pads.return_value = (6, 17, 8, 11, 16)
        chip.read_efuse.side_effect = lambda word: (1 << 8) if word == 6 else 0
        with self.assertRaisesRegex(FlasherError, "security state"):
            device.prepare_flash()
        chip.run_stub.assert_not_called()

        chip.read_efuse.side_effect = None
        device.prepare_flash()
        chip.flash_spi_attach.assert_called_once_with(188777542)
        chip.get_security_info.assert_not_called()
        chip.flash_set_parameters.assert_called_once_with(COMPANION.flash_size)
        self.assertEqual(chip.WRITE_FLASH_ATTEMPTS, 1)
        package = load_package(COMPANION_PACKAGE, COMPANION)

        def verify_write(esp, args):
            self.assertIs(esp, chip)
            self.assertEqual(args.chip, "esp32")
            self.assertFalse(args.force or args.erase_all or args.encrypt)
            self.assertEqual((args.flash_mode, args.flash_freq, args.flash_size), ("keep",) * 3)
            [(address, image)] = args.addr_filename
            self.assertEqual(address, COMPANION_ADDRESS)
            self.assertEqual(image.read(), package.segments[0].data)

        with patch("esp_backend.cmds.write_flash", side_effect=verify_write) as write:
            device.write(package.segments)
            write.assert_called_once()
        chip.hard_reset.assert_not_called()

    def test_real_esptool_write_api_with_simulated_stub_responses(self):
        # Exercise the actual pinned esptool writer, including image checks,
        # compression, segment addresses and its device MD5 verification.
        package = load_package(PACKAGE)
        sim = Simulator(package.partition_table)
        chip = Mock(spec=ESP32S3StubLoader)
        chip.CHIP_NAME = "ESP32-S3"
        chip.IS_STUB = True
        chip.IMAGE_CHIP_ID = 9
        chip.FLASH_SECTOR_SIZE = 4096
        chip.FLASH_WRITE_SIZE = 16384
        chip.BOOTLOADER_FLASH_OFFSET = 0
        chip.WRITE_FLASH_ATTEMPTS = 1
        chip.secure_download_mode = False
        chip.cache = {}
        chip.get_security_info.return_value = {"flags": 0, "flash_crypt_cnt": 0, "parsed_flags": {"SECURE_BOOT_EN": False}}
        chip.read_mac.return_value = (0x44, 0xBD, 0x8D, 0x6E, 0x43, 0xE0)
        chip.get_chip_description.return_value = "ESP32-S3 simulated stub"
        chip.get_chip_features.return_value = ["WiFi", "PSRAM 8MB"]
        chip.get_secure_boot_enabled.return_value = 0
        chip.get_flash_encryption_enabled.return_value = False
        chip.get_encrypted_download_disabled.return_value = False
        chip.flash_id.return_value = 0x1840EF
        chip.get_chip_revision.return_value = 2
        chip.get_major_chip_version.return_value = 0
        chip.read_flash.side_effect = lambda address, length, callback: (callback(length, length), bytes(sim.memory[address:address + length]))[1]
        written = {}
        transfer = {}

        def begin(size, compressed_size, address):
            transfer.update(size=size, address=address, data=bytearray())
            return (compressed_size + chip.FLASH_WRITE_SIZE - 1) // chip.FLASH_WRITE_SIZE

        def block(data, sequence, timeout):
            transfer["data"].extend(data)

        def finish(reboot, timeout):
            self.assertFalse(reboot)
            data = zlib.decompress(transfer["data"])
            self.assertEqual(len(data), transfer["size"])
            address = transfer["address"]
            sim.memory[address:address + len(data)] = data
            written[address] = data

        chip.flash_defl_begin.side_effect = begin
        chip.flash_defl_block.side_effect = block
        chip.flash_defl_finish.side_effect = finish
        chip.flash_md5sum.side_effect = lambda address, size: hashlib.md5(sim.memory[address:address + size]).hexdigest()
        device = EspDevice(chip, lambda _: None, lambda _: None)
        device.prepared = True
        with patch("sys.stdout", LogStream(lambda _: None, lambda _: None)):
            device.write(package.segments)
        self.assertEqual(written, {s.address: s.data for s in package.segments})
        chip.flash_defl_finish.assert_called()
        chip.flash_md5sum.assert_called()
        chip.hard_reset.assert_not_called()
        for segment in package.segments:
            device.verify(segment.address, segment.data)
        # Native write MD5 failure still propagates even with no independent readback.
        chip.flash_md5sum.side_effect = None
        chip.flash_md5sum.return_value = "0" * 32
        with patch("sys.stdout", LogStream(lambda _: None, lambda _: None)):
            with self.assertRaisesRegex(FatalError, "MD5"):
                device.write(package.segments)

    def test_log_stream_live_progress(self):
        logs, progress = [], []
        stream = LogStream(logs.append, progress.append)
        stream.write("Writing at 0x00002000... (42 %)\n")
        stream.write("Partial")
        stream.flush()
        self.assertEqual(progress, [42])
        self.assertEqual(logs[-1], "Partial")


class CompanionTests(unittest.TestCase):
    def setUp(self):
        self.package = load_package(COMPANION_PACKAGE, COMPANION)
        self.primary_package = load_package(PACKAGE)
        self.primary_port, self.port = discover_ports(simulated_ports)
        self.sim = Simulator(b"", COMPANION)
        self.logs = []
        self.ops = Operations(self.sim, self.logs.append, lambda _: None)
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        layout = patch("flasher_core.COMPANION_CONTEXT_HASH", sha256(COMPANION_SIM_CONTEXT))
        original = patch("flasher_core.COMPANION_ORIGINAL_APP_HASH",
                         sha256(b"\xff" * len(self.package.segments[0].data)))
        self.addCleanup(layout.stop)
        self.addCleanup(original.stop)
        layout.start()
        original.start()

    def test_cross_processor_package_and_port_rejected(self):
        with self.assertRaisesRegex(FlasherError, "primary MCU"):
            load_package(COMPANION_PACKAGE)
        with self.assertRaisesRegex(FlasherError, "Companion"):
            load_package(PACKAGE, COMPANION)
        for port, package, target in ((self.port, self.primary_package, COMPANION),
                                      (self.primary_port, self.package, PRIMARY)):
            with self.assertRaisesRegex(FlasherError, "different processor"):
                self.ops.flash(port, package, confirmed=True, target=target)
        self.assertEqual(self.sim.opened, 0)

    def test_companion_hash_and_exact_non_erase_plan(self):
        for name in ("manifest.json", COMPANION_IMAGE):
            shutil.copyfile(COMPANION_PACKAGE / name, self.folder / name)
        manifest_path = self.folder / "manifest.json"
        manifest = json.loads(manifest_path.read_bytes())
        manifest["erases_entire_flash"] = True
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(FlasherError, "flash plan"):
            load_package(self.folder, COMPANION)
        manifest["erases_entire_flash"] = False
        manifest["writes"][COMPANION_IMAGE] = "0x20000"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(FlasherError, "flash plan"):
            load_package(self.folder, COMPANION)
        manifest["writes"][COMPANION_IMAGE] = "0x10000"
        image = self.folder / COMPANION_IMAGE
        changed = b"\x00" + image.read_bytes()[1:]
        image.write_bytes(changed)
        manifest["sha256"] = sha256(changed)
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(FlasherError, "independently verified"):
            load_package(self.folder, COMPANION)

    def test_companion_install_preserves_regions_and_verifies(self):
        before = bytes(self.sim.memory)
        self.ops.flash(self.port, self.package, confirmed=True, target=COMPANION)
        segment, = self.package.segments
        self.assertEqual(self.sim.writes, [(COMPANION_ADDRESS, len(segment.data))])
        self.assertEqual(self.sim.verifications, self.sim.writes)
        end = COMPANION_ADDRESS + len(segment.data)
        self.assertEqual(bytes(self.sim.memory[:COMPANION_ADDRESS]), before[:COMPANION_ADDRESS])
        self.assertEqual(bytes(self.sim.memory[end:]), before[end:])
        self.ops.flash(self.port, self.package, confirmed=True, target=COMPANION)
        self.assertEqual(len(self.sim.writes), 1)
        self.assertEqual(self.sim.resets, 0)

    def test_companion_rejects_identity_layout_and_application_mismatch(self):
        original = self.sim.device_info
        for changes in ({"mac": PRIMARY.mac}, {"revision": 300}, {"flash_size": FLASH_SIZE},
                        {"flash_id": 0x184046}, {"secure_boot": True}):
            with self.subTest(changes=changes):
                self.sim.device_info = replace(original, **changes)
                with self.assertRaises(FlasherError):
                    self.ops.flash(self.port, self.package, confirmed=True, target=COMPANION)
        self.sim.device_info = original
        self.sim.memory[0x8000] ^= 1
        with self.assertRaisesRegex(FlasherError, "partition layout"):
            self.ops.flash(self.port, self.package, confirmed=True, target=COMPANION)
        self.sim.memory[0x8000] ^= 1
        self.sim.memory[COMPANION_ADDRESS] ^= 1
        with self.assertRaisesRegex(FlasherError, "installed companion application"):
            self.ops.flash(self.port, self.package, confirmed=True, target=COMPANION)
        self.assertFalse(self.sim.writes)

    def test_companion_backup_restore_and_wrong_identity(self):
        original = bytes(self.sim.memory)
        path = self.ops.backup(self.port, self.folder, target=COMPANION)
        backup = load_backup(path, COMPANION)
        self.assertEqual(backup.data, original)
        with self.assertRaisesRegex(FlasherError, "16 MiB"):
            load_backup(path)
        meta = path.with_suffix(".json")
        record = json.loads(meta.read_bytes())
        meta.write_text(json.dumps(dict(record, mac=PRIMARY.mac)), encoding="utf-8")
        with self.assertRaisesRegex(FlasherError, "identity"):
            load_backup(path, COMPANION)
        with self.assertRaisesRegex(FlasherError, "different processor"):
            self.ops.restore(self.primary_port, backup, self.folder, confirmed=True)
        self.sim.memory[0x9000] ^= 1
        self.ops.restore(self.port, backup, self.folder, confirmed=True, target=COMPANION)
        self.assertEqual(self.sim.writes, [(0, COMPANION.flash_size)])
        self.assertEqual(self.sim.verifications, [(0, COMPANION.flash_size)] * 3)
        self.assertEqual(bytes(self.sim.memory), original)
        self.assertEqual(len(list(self.folder.glob("*.bin"))), 2)
        self.ops.restart(self.port, target=COMPANION)
        self.assertEqual(self.sim.resets, 1)

    def test_companion_readback_and_preserved_region_failures_are_reported(self):
        self.sim.fail_verify = True
        with self.assertRaisesRegex(FlasherError, "readback mismatch"):
            self.ops.flash(self.port, self.package, confirmed=True, target=COMPANION)
        self.sim.fail_verify = False
        with patch.object(self.sim, "digest", side_effect=["prefix", "suffix", "changed"]):
            with self.assertRaisesRegex(FlasherError, "outside"):
                self.ops.flash(self.port, self.package, confirmed=True, target=COMPANION)
        self.assertFalse(any("Companion application readback passed" in line for line in self.logs))
        self.assertEqual(self.sim.opened, self.sim.closed)


def replace_port(name):
    port = simulated_ports()[1]
    port.device = name
    return port


if __name__ == "__main__":
    unittest.main()
