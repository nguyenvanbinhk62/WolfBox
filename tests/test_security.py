import hashlib
import io
import json
import os
import stat
import struct
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from helpers import ROOT, load_core

import android_setup
import archive_safety
import secret_store
import updater
from proxy_bridge import strip_proxy_credentials

core = load_core()
SECRET = 'proxy.example:8080:alice:s3cret'


def qcow2(backing, flags=0):
    name = backing.encode()
    return struct.pack('>4sIQI', b'QFI\xfb', 3, 104, len(name)).ljust(72, b'\0') + struct.pack('>Q', flags).ljust(32, b'\0') + name


class Archives(unittest.TestCase):
    def bundle(self, names):
        data = io.BytesIO()
        with zipfile.ZipFile(data, 'w') as archive:
            for name in names:
                archive.writestr(name, b'data')
        return zipfile.ZipFile(data)

    def test_bundle_extracts_only_apk_and_obb(self):
        with tempfile.TemporaryDirectory() as folder:
            apks, obbs = archive_safety.extract_app_bundle(self.bundle(
                ['base.apk', 'config/base.apk', 'Android/obb/com.game.one/main.1.com.game.one.obb', 'evil.exe']), folder)
            self.assertEqual([p.name for p in apks], ['base.apk', 'base.apk'])
            self.assertEqual(obbs[0][0], 'com.game.one')
            self.assertFalse(list(Path(folder).rglob('*.exe')))

    def test_bundle_rejects_shell_injection_and_traversal(self):
        for name in ('Android/obb/com.a;reboot/x.obb', 'Android/obb/com.a.b/$(id).obb', '../../x.apk', 'C:/x.apk'):
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                with self.assertRaises(archive_safety.UnsafeArchive):
                    archive_safety.extract_app_bundle(self.bundle([name]), folder)

    def test_disk_images(self):
        with tempfile.TemporaryDirectory() as folder:
            image = Path(folder) / 'userdata-qemu.img.qcow2'
            for backing in ('userdata-qemu.img', r'D:\Old\May.avd\userdata-qemu.img', '/home/a/.android/avd/x.avd/cache.img'):
                image.write_bytes(qcow2(backing))
                archive_safety.check_disk_image(image)
            for backing in (r'C:\Users\a\passwords.txt', '/etc/shadow', r'\\host\share\system.img',
                            'nbd://host/system.img', 'json:{"file":"/etc/x/system.img'):
                image.write_bytes(qcow2(backing))
                with self.subTest(backing), self.assertRaises(archive_safety.UnsafeArchive):
                    archive_safety.check_disk_image(image)
            image.write_bytes(qcow2('userdata-qemu.img', flags=4))
            with self.assertRaises(archive_safety.UnsafeArchive):
                archive_safety.check_disk_image(image)

    def test_decoy_file_does_not_allow_host_path(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / 'passwords.txt').write_text('decoy')
            (Path(folder) / 'a.qcow2').write_bytes(qcow2(r'C:\Users\a\passwords.txt'))
            with self.assertRaises(archive_safety.UnsafeArchive):
                archive_safety.check_restored_avd(folder)


class Credentials(unittest.TestCase):
    def machine(self, **settings):
        return core.Android(Path('/sdk'), 1, {'proxy_mode': 'http', **settings})

    def test_strip(self):
        self.assertEqual(strip_proxy_credentials(SECRET, 'http'), 'http://proxy.example:8080')
        self.assertEqual(strip_proxy_credentials('socks5://u:p@h.example:1', 'http'), 'socks5://h.example:1')
        self.assertEqual(strip_proxy_credentials('garbage', 'http'), '')

    def test_encrypted_storage(self):
        with mock.patch.object(secret_store, 'CAN_ENCRYPT', True), \
                mock.patch.object(secret_store, '_dpapi', lambda data, protect: data[::-1]):
            saved = self.machine(proxy_address=SECRET).settings()
            self.assertNotIn('s3cret', json.dumps(saved))
            self.assertEqual(core.Android(Path('/sdk'), 1, saved).proxy_address, SECRET)

    @unittest.skipUnless(sys.platform == 'win32', 'DPAPI exists only on Windows')
    def test_real_dpapi(self):
        self.assertEqual(secret_store.unprotect(secret_store.protect(SECRET)), SECRET)

    def test_unreadable_secret_is_kept_and_blocks_direct_connection(self):
        machine = self.machine(proxy_secret='dpapi:AAAA')
        self.assertEqual((machine.proxy_address, machine.proxy_mode), ('', 'http'))
        self.assertEqual(machine.settings()['proxy_secret'], 'dpapi:AAAA')

    def test_backup_round_trip_has_no_credentials(self):
        with tempfile.TemporaryDirectory() as folder:
            machine = self.machine(proxy_address=SECRET)
            machine.device_dir = Path(folder) / 'a.avd'
            machine.device_dir.mkdir()
            (machine.device_dir / 'userdata-qemu.img').write_bytes(b'x' * 1000)
            backup, _size = machine.export_backup(Path(folder) / 'b.vdbak')
            manifest = core.read_backup_manifest(backup)
            self.assertNotIn('s3cret', json.dumps(manifest))
            self.assertNotIn('alice', json.dumps(manifest))
            core.extract_backup_avd(backup, Path(folder) / 'restored')
            self.assertEqual((Path(folder) / 'restored' / 'userdata-qemu.img').read_bytes(), b'x' * 1000)


class OldBackups(unittest.TestCase):
    def test_vietdroid_backup_is_accepted(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'old.vdbak'
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr('vietdroid-backup.json', json.dumps({
                    'format': 'vietdroid-backup-v1', 'app_version': '1.23.12.12.16.19',
                    'settings': {'name': 'Máy cũ', 'proxy_mode': 'http', 'proxy_address': SECRET, 'api_level': 34}}))
                archive.writestr('avd/userdata-qemu.img', b'data')
            settings = core.read_backup_manifest(path)['settings']
            self.assertEqual(core.Android(Path('/sdk'), 3, settings).proxy_address, SECRET)
            core.extract_backup_avd(path, Path(folder) / 'avd')
            self.assertTrue((Path(folder) / 'avd' / 'userdata-qemu.img').is_file())


class MachineList(unittest.TestCase):
    def test_recovers_from_truncated_file(self):
        data = {'next_index': 2, 'deleting': [], 'machines': [{'index': 1, 'name': 'A'}]}
        core.write_machines(data)
        core.MACHINES.write_text('{"next_ind', encoding='utf-8')
        self.assertEqual(core.read_machines(), data)
        self.assertFalse(list(core.DATA.glob('*.tmp')))

    @unittest.skipIf(os.name == 'nt', 'POSIX permissions')
    def test_file_is_private(self):
        core.write_machines({})
        self.assertEqual(stat.S_IMODE(core.MACHINES.stat().st_mode), 0o600)


class Updates(unittest.TestCase):
    def test_disabled_without_configuration(self):
        with mock.patch('urllib.request.urlopen') as network, self.assertRaises(updater.UpdatesDisabled):
            updater.check_for_update('1.0', url='', public_key_hex='')
        network.assert_not_called()

    def test_signature_and_file_check(self):
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        key = Ed25519PrivateKey.generate()
        public = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()
        entry = {'version': '2', 'url': 'https://x.example/a.exe', 'sha256': 'a' * 64, 'size_bytes': 5, 'mandatory': False}
        entry['signature'] = key.sign(updater.canonical_release_message(*(entry[k] for k in (
            'version', 'url', 'sha256', 'size_bytes', 'mandatory')))).hex()
        self.assertTrue(updater.verify_release_signature(entry, public))
        self.assertFalse(updater.verify_release_signature({**entry, 'version': '3'}, public))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'x'
            path.write_bytes(b'ok')
            self.assertTrue(updater.file_matches(path, hashlib.sha256(b'ok').hexdigest()))
            self.assertFalse(updater.file_matches(path, 'a' * 64))

    def test_sdk_package_without_checksum_is_rejected(self):
        self.assertFalse(android_setup._verify_sha1(Path('unused'), '', None))


class Elevation(unittest.TestCase):
    def test_script_fits_and_escapes_path(self):
        script = core.build_whpx_script(r"C:\Users\O'Brien\aehd.zip")
        self.assertIn("O''Brien", script)
        self.assertNotIn('__', script)
        # Conservative limit for a Windows command line started through UAC.
        self.assertLess(len(script.encode('utf-16-le')) * 4 / 3, 16000)


class Telemetry(unittest.TestCase):
    def test_no_analytics_code(self):
        for path in (*ROOT.glob('*.py'), *ROOT.glob('*.pyw')):
            text = path.read_text(encoding='utf-8').lower()
            self.assertNotIn('google-analytics', text, path.name)
            self.assertNotIn('analytics.', text, path.name)


if __name__ == '__main__':
    unittest.main()
