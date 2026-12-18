import gzip
import hashlib
import os
import struct
import subprocess
import sys
from pathlib import Path

b = Path(sys.argv[1]).read_bytes()
def num(i, n=4):
    return int.from_bytes(b[i:i+n], 'little')

def align(i):
    return (i+4095) & ~4095

if not __debug__:
    raise RuntimeError("Run without -O")
assert b[:8] == b'ANDROID!' and num(40) == 2 and num(36) == 4096
assert len(b) <= 109576192 and b[-64:-60] == b'AVBf'
assert hashlib.sha256(b[4096:4096+num(8)]).hexdigest() == '23639b96b93b66ca2ff580897898150714a2bbf43b55bea441e86169e914b699'
dev = Path('fox/device/samsung/gts9wifi')
o = num(1636, 8)
d = align(o+num(1632))
assert b[o:o+num(1632)] == (dev/'prebuilt/dtbo.img').read_bytes()
assert b[d:d+num(1648)] == (dev/'prebuilt/dtb.img').read_bytes()
a = align(4096+num(8))
ram = b[a:a+num(16)]
data = gzip.decompress(ram) if ram.startswith(b'\x1f\x8b') else subprocess.check_output(['lz4','-dc'], input=ram)
files = {}
i = 0
while True:
    assert data[i:i+6] == b'070701'
    size = int(data[i+54:i+62], 16)
    n = int(data[i+94:i+102], 16)
    name = data[i+110:i+109+n].decode().removeprefix('./')
    if name == 'TRAILER!!!':
        break
    i = (i+110+n+3) & ~3
    files[name] = data[i:i+size]
    i = (i+size+3) & ~3
crypto = os.environ['VARIANT'] == 'R3b.1'
assert sum(x.endswith('.ko') for x in files) == 331 + int(crypto)
for path in (dev/'recovery/root').rglob('*'):
    if path.is_file():
        key = path.relative_to(dev/'recovery/root').as_posix()
        assert files[key] == path.read_bytes(), key
services = []
for name,text in files.items():
    if name.endswith('.rc'):
        for line in text.lower().splitlines():
            if line.strip().startswith(b'service '):
                services.append(line.split()[1])
fstab = files['system/etc/recovery.fstab']
if crypto:
    # AvbFooter is network byte order, unlike the Android boot image header.
    original, offset, length = struct.unpack_from('>QQQ', b, len(b)-52)
    assert 0 < original <= offset and length >= 256 and offset + length <= len(b)-64
    vbmeta = b[offset:offset+length]
    assert vbmeta.startswith(b'AVB0') and b'com.android.build.recovery.fingerprint' in vbmeta
    assert b'com.android.build.boot.' not in vbmeta
    assert b'android.hidl.manager' in files['system/etc/vintf/manifest.xml']
    assert b'SCHED_SP_BACKGROUND' in files['system/etc/task_profiles.json']
    for name in ('modules.load', 'modules.load.recovery'):
        assert files['lib/modules/'+name].splitlines().count(b'smcinvoke_dlkm') == 1
    for service in (b'keymint-qti', b'gatekeeper-1-0', b'spu-daemon', b'hermesd', b'prepdecrypt', b'qseecomd'):
        assert services.count(service) == 1, service
    assert b'ro,noload' in files['system/bin/gts9wifi-spu-nvm.sh']
    assert b'wrappedkey_v0' in fstab and b'/metadata/vold' in fstab
    assert not any(n.startswith('vendor/etc/secnvm/') for n in files)
    assert files['system/bin/prepdecrypt.sh']
else:
    assert b'/data ' not in fstab and b'/metadata ' not in fstab
    assert not any(x in s for s in services for x in (b'keymint', b'weaver', b'gatekeeper', b'hermesd'))
assert any(x.endswith('/adbd') for x in files)
for locale in ('zh_TW', 'zh_CN'):
    assert files[f'twres/languages/{locale}.xml'], locale
assert any(name.startswith('twres/fonts/') and 'wqy' in name.lower() and name.endswith('.ttf')
           for name in files), 'Missing Chinese font'
print('C1, DTB, DTBO, modules, device files and service checks passed for', os.environ['VARIANT'])
