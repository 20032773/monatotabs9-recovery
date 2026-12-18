#!/bin/bash
set -e
dev=device/samsung/gts9wifi
mkdir -p "$dev"
cp -a ../device/. "$dev/"
tar xzf ../inputs.gz -C "$dev"
# Without crypto includes the backup code still references AID_MEDIA_RW.
sed -i '1i#include <private/android_filesystem_config.h>' bootable/recovery/partitionmanager.cpp
python3 "$dev/battery.py" bootable/recovery/twrp.cpp
export FOX_BUILD_DEVICE=gts9wifi FOX_VARIANT=monatotabs9-${VARIANT} ALLOW_MISSING_DEPENDENCIES=true
export OF_SCREEN_H=2016 OF_STATUS_H=80
case "$VARIANT" in
  R3a.1) export OF_SKIP_FBE_DECRYPTION=1 ;;
  R3b.1)
    bash "$dev/crypto.sh"
    python3 "$dev/r3b1.py"
    ;;
  *) exit 2 ;;
esac
set +e
source build/envsetup.sh
declare -F lunch mka || exit 1
lunch twrp_gts9wifi-bp2a-eng || exit 1
jobs=4
if [[ "$VARIANT" == R3b.1 ]]; then
  jobs=3
  export GOMAXPROCS=3
fi
mka -j"$jobs" adbd recoveryimage || exit 1
