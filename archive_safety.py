"""Kiểm tra tệp nén không tin cậy: gói ứng dụng (.xapk/.apkm/.apks) và bản sao lưu (.vdbak)."""
import os
import re
import shutil
import struct
from pathlib import Path, PurePosixPath

PACKAGE_NAME = re.compile(r'[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+')
OBB_NAME = re.compile(r'[A-Za-z0-9._-]+\.obb', re.IGNORECASE)
MAX_MEMBERS = 5000
MAX_BUNDLE_BYTES = 12 * 1024 ** 3
_RESERVED = re.compile(r'(?:con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\..*)?', re.IGNORECASE)
_BASE_IMAGES = {'system.img', 'vendor.img', 'userdata.img', 'userdata-qemu.img', 'encryptionkey.img', 'cache.img',
                'sdcard.img', 'ramdisk.img', 'ramdisk-qemu.img', 'initrd', 'version_num.cache'}


class UnsafeArchive(RuntimeError):
    pass


def safe_relative_path(name):
    """Return a relative path that stays inside its root on Windows and POSIX, or raise."""
    text = name.replace('\\', '/')
    parts = PurePosixPath(text).parts
    if not parts or text.startswith('/') or '\0' in text:
        raise UnsafeArchive(f'Đường dẫn không an toàn trong tệp nén: {name!r}')
    for part in parts:
        if part == '..' or ':' in part or part != part.rstrip('. ') or _RESERVED.fullmatch(part):
            raise UnsafeArchive(f'Đường dẫn không an toàn trong tệp nén: {name!r}')
    return Path(*parts)


def extract_app_bundle(archive, destination):
    """Extract only APK/OBB files. Returns (apk_paths, [(package, obb_path)])."""
    destination = Path(destination)
    members = archive.infolist()
    if len(members) > MAX_MEMBERS:
        raise UnsafeArchive('Gói ứng dụng chứa quá nhiều tệp.')
    wanted = [m for m in members if not m.is_dir() and m.filename.lower().endswith(('.apk', '.obb'))]
    total = sum(m.file_size for m in wanted)
    if total > MAX_BUNDLE_BYTES:
        raise UnsafeArchive('Gói ứng dụng quá lớn sau khi giải nén.')
    if total * 1.05 > shutil.disk_usage(destination).free:
        raise UnsafeArchive('Ổ đĩa tạm không đủ dung lượng để giải nén gói ứng dụng.')
    apks, obbs = [], []
    for number, member in enumerate(wanted):
        relative = safe_relative_path(member.filename)
        if member.filename.lower().endswith('.obb'):
            package = relative.parent.name
            # These two values reach `adb shell`, which re-parses them as a command line.
            if not PACKAGE_NAME.fullmatch(package) or not OBB_NAME.fullmatch(relative.name):
                raise UnsafeArchive(f'Tên tệp OBB không hợp lệ: {member.filename!r}')
        target = destination / str(number) / relative.name
        target.parent.mkdir()
        with archive.open(member) as source, target.open('xb') as output:
            shutil.copyfileobj(source, output, 1024 * 1024)
        if member.filename.lower().endswith('.obb'):
            obbs.append((package, target))
        else:
            apks.append(target)
    return sorted(apks, key=lambda p: p.name), obbs


def check_disk_image(path, siblings=()):
    """Reject restored QCOW2 images that point QEMU at files outside the virtual machine."""
    with open(path, 'rb') as image:
        header = image.read(104)
        if header[:4] != b'QFI\xfb':
            return
        if len(header) < 72:
            raise UnsafeArchive(f'Ổ đĩa ảo bị hỏng: {Path(path).name}')
        version, offset, length = struct.unpack_from('>IQI', header, 4)
        if version >= 3:
            if len(header) < 80 or struct.unpack_from('>Q', header, 72)[0] & 0x4:
                raise UnsafeArchive(f'Ổ đĩa ảo dùng tệp dữ liệu bên ngoài: {Path(path).name}')
        if not offset:
            return
        if not 0 < length <= 1023:
            raise UnsafeArchive(f'Ổ đĩa ảo bị hỏng: {Path(path).name}')
        image.seek(offset)
        backing = image.read(length).decode('utf-8', 'replace')
    unified = backing.replace('\\', '/')
    without_drive = re.sub(r'^[A-Za-z]:/', '/', unified)
    name = without_drive.rsplit('/', 1)[-1]
    # A moved AVD keeps its old absolute path, so only the final name can be matched.
    if (unified.startswith('//') or ':' in without_drive or '"' in backing or '{' in backing
            or name not in _BASE_IMAGES.union(siblings)):
        raise UnsafeArchive(f'Ổ đĩa ảo trỏ tới tệp ngoài máy ảo: {Path(path).name}')


def check_restored_avd(root):
    for folder, _dirs, files in os.walk(root):
        for name in files:
            if name.lower().endswith(('.qcow2', '.img')):
                images = [f for f in files if f.lower().endswith(('.img', '.qcow2'))]
                check_disk_image(Path(folder) / name, images)
