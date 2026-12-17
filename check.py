import gzip
import hashlib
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
assert sum(x.endswith('.ko') for x in files) == 331
for path in (dev/'recovery/root').rglob('*'):
    if path.is_file():
        key = path.relative_to(dev/'recovery/root').as_posix()
        assert files[key] == path.read_bytes(), key
for name,text in files.items():
    if name.endswith('.rc'):
        for line in text.lower().splitlines():
            if line.strip().startswith(b'service '):
                assert not any(x in line for x in (b'keymint', b'weaver', b'gatekeeper')), (name,line)
assert any(x.endswith('/adbd') for x in files)
for locale in ('zh_TW', 'zh_CN'):
    assert files[f'twres/languages/{locale}.xml'], locale
assert any(name.startswith('twres/fonts/') and 'wqy' in name.lower() and name.endswith('.ttf')
           for name in files), 'Missing Chinese font'
print('C1, DTB, DTBO, 331 modules, device files and service checks passed')
