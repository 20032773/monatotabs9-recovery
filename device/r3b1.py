"""Configure SM-X710 FBE support in a fresh OrangeFox tree."""
import hashlib
import shutil
from pathlib import Path

dev = Path(__file__).resolve().parent
root = dev / 'recovery/root'
mods = root / 'lib/modules'
extra = dev / 'r3b1'
driver = extra / 'smcinvoke_dlkm.ko'
if hashlib.sha256(driver.read_bytes()).hexdigest() != 'f6ba3921a94f976a67fd289051a71322927aba310780613c4c98697756834aed':
    raise ValueError('Unexpected A2 smcinvoke module')
deps = 'qseecom_proxy mem_buf_dev gh_rm_drv gh_dbl gh_msgq gh_arm_drv secure_buffer qcom-scm'.split()
for name in deps:
    if not (mods / (name + '.ko')).is_file():
        raise ValueError(name)
shutil.copyfile(driver, mods / driver.name)
for name, entry in (
    ('modules.dep', '/lib/modules/smcinvoke_dlkm.ko: ' + ' '.join('/lib/modules/' + d + '.ko' for d in deps)),
    ('modules.load', 'smcinvoke_dlkm'),
    ('modules.load.recovery', 'smcinvoke_dlkm'),
):
    path = mods / name
    text = path.read_text()
    if 'smcinvoke_dlkm' in text:
        raise ValueError('Duplicate module in ' + name)
    path.write_text(text.rstrip() + '\n' + entry + '\n')

etc = root / 'system/etc'
(etc / 'vintf').mkdir(exist_ok=True)
shutil.copyfile(extra / 'manifest.xml', etc / 'vintf/manifest.xml')
shutil.copyfile(extra / 'task_profiles.json', etc / 'task_profiles.json')

# Standalone A2 recovery does not declare properties for the boot partition.
# Keep recovery fingerprint, signing, rollback metadata and hash descriptor intact.
make = Path('build/make/core/Makefile')
text = make.read_text()
start = text.index('BOARD_AVB_RECOVERY_ADD_HASH_FOOTER_ARGS += ')
end = text.index('\n\n', start)
lines = text[start:end].splitlines()
if len(lines) != 4 or [x.strip().rstrip(' \\') for x in lines[1:]] != [
    '--prop com.android.build.recovery.fingerprint:$(BUILD_FINGERPRINT_FROM_FILE)',
    '--prop com.android.build.boot.os_version:$(PLATFORM_VERSION)',
    '--prop com.android.build.boot.security_patch:$(PLATFORM_SECURITY_PATCH)',
]:
    raise ValueError('Review upstream recovery AVB changes')
make.write_text(text[:start] + '\n'.join(lines[:2]).rstrip(' \\') + text[end:])
