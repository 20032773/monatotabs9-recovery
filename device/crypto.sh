#!/bin/bash
# Run from the OrangeFox source root. Only extract reviewed ramdisk paths.
set -euo pipefail
dev=device/samsung/gts9wifi
root=$dev/recovery/root
tmp=$(mktemp -d)
mkdir -p "$tmp/recovery/root/vendor/etc/vintf"
fetch() {
  curl --retry 4 -fsSL "https://raw.githubusercontent.com/$1" -o "$tmp/$2"
  echo "$3  $tmp/$2" | sha256sum -c -
}
manifest=recovery/root/vendor/etc/vintf/manifest.xml
fetch "rainbowdashh/android_device_samsung_gts9wifi/fe92d0fbb50f6563a69d021b1e9249858bb56c03/$manifest" "$manifest" fcc3bbf1e1f317ab54e6a4d0eb153e155e97f66249a447122ed84719a8429165
while read -r file digest; do
  fetch "ygecesefa/gts9wifi-ubuntu-port/781f63466cb98a1f2b0596332c2efbfb639f3095/recovery/patches/$file" "$file" "$digest"
  (cd "$tmp" && git apply --whitespace=nowarn --exclude=recovery/root/init.recovery.qcom.rc --include='recovery/root/*' "$file")
done <<'PATCHES'
0004-Decrypt-data-KeyMint-qseecomd-and-gatekeeper-from-th.patch d2b9c1ef6d610fed19424abb5ec4928e27bbb1a798ed0128c3fab6b6b4e62ab1
0005-Decrypt-data-qseecomd-s-listener-libraries.patch 6390986d81e8dba2e06c37a6622278575085b87ed00ce6e9f411bf4fa67888e6
0006-Decrypt-data-a-VINTF-manifest-TWRP-can-read-TrustZon.patch f4c1876baf45fd4051636593c83503eb8dfd87b9d5afa5245e857db8a1826164
0007-Decrypt-data-Android-15-version-in-the-header-real-p.patch e42cce02e9ca0f6dee8c3b1305026ee8d48f27f5ad8c3b265c8c736e5852a489
0008-Decrypt-data-Samsung-Weaver-hermesd-K250A-and-the-SP.patch da34731aa1923873d7d4e9038faf69d48d8fa35fd696fe28d62fbf1285420485
PATCHES
cp -a "$tmp/recovery/root/." "$root/"
# fox_16 already starts KeyMint. Retain only tablet-specific setup.
sed -n '/^on init/,/^service keymint-qti/{ /^service/!p; }' "$root/init.recovery.keymint.rc" > "$root/init.recovery.kalama.rc"
rm "$root/init.recovery.keymint.rc"
cat >> "$root/init.recovery.qcom.rc" <<'RC'

import /init.recovery.kalama.rc
import /init.recovery.spu.rc
import /init.recovery.qcom_decrypt.rc
RC
sed -i '/^service keymint-qti /,/^$/s/^    group root$/    group root drmrpc/' device/qcom/twrp-common/crypto/init.recovery.qcom_decrypt.rc
cat >> "$dev/BoardConfig.mk" <<'MK'

TW_INCLUDE_CRYPTO := true
TW_INCLUDE_CRYPTO_FBE := true
TW_INCLUDE_FBE_METADATA_DECRYPT := true
TW_USE_FSCRYPT_POLICY := 2
BOARD_USES_METADATA_PARTITION := true
BOARD_USES_QCOM_FBE_DECRYPTION := true
TW_INCLUDE_RESETPROP := true
TW_INCLUDE_LIBRESETPROP := true
RECOVERY_SDCARD_ON_DATA := true
MK
echo 'PRODUCT_PACKAGES += qcom_decrypt' >> "$dev/twrp_gts9wifi.mk"
cat > "$dev/system.prop" <<'PROP'
ro.boot.dynamic_partitions=true
ro.hardware.keystore=mdfpp
ro.hardware.gatekeeper=mdfpp
ro.crypto.dm_default_key.options_format.version=2
ro.crypto.volume.metadata.method=dm-default-key
PROP
cat >> "$root/system/etc/recovery.fstab" <<'FSTAB'
/dev/block/by-name/metadata /metadata ext4 noatime,nosuid,nodev,noauto_da_alloc,discard,journal_checksum,data=ordered,errors=panic,sync wait,wrappedkey,first_stage_mount
/dev/block/bootdevice/by-name/userdata /data f2fs noatime,nosuid,nodev,discard,usrquota,grpquota,fsync_mode=nobarrier,reserve_root=32768,resgid=5678,inlinecrypt wait,quota,reservedsize=128M,fscompress,fileencryption=aes-256-xts:aes-256-cts:v2+inlinecrypt_optimized+wrappedkey_v0,metadata_encryption=aes-256-xts:wrappedkey_v0,keydirectory=/metadata/vold/metadata_encryption
FSTAB
# Android recreates /data/per_boot on every boot. Recovery never uses it.
# Avoid requesting a new per-boot wrapped key from Samsung KeyMint.
echo '3750c7ea1d694c83b7d370840bad1a27970fcd9b0110f84c81b5a793ad1cae34  system/vold/FsCrypt.cpp' | sha256sum -c -
sed -i '/^    KeyBuffer per_boot_key;$/,/Wrote per boot key reference to:/d' system/vold/FsCrypt.cpp
grep -q 'Wrote system DE key reference' system/vold/FsCrypt.cpp
