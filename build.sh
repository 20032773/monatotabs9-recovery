#!/bin/bash
set -e
dev=device/samsung/gts9wifi
mkdir -p "$dev"
cp -a ../device/. "$dev/"
tar xzf ../inputs.gz -C "$dev"
# Without crypto includes the backup code still references AID_MEDIA_RW.
sed -i '1i#include <private/android_filesystem_config.h>' bootable/recovery/partitionmanager.cpp
export FOX_BUILD_DEVICE=gts9wifi FOX_VARIANT=monatotabs9-R3a ALLOW_MISSING_DEPENDENCIES=true
export OF_SCREEN_H=1728 OF_STATUS_H=80 OF_SKIP_FBE_DECRYPTION=1
set +e
source build/envsetup.sh
declare -F lunch mka || exit 1
lunch twrp_gts9wifi-bp2a-eng || exit 1
mka -j4 adbd recoveryimage || exit 1
