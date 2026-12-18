# OrangeFox · SM-X710

Choose **OrangeFox gts9wifi** in Actions. R3a.1 is the no-decryption control. R3b.1 is an experimental FBE build for LOS 24 A2. It replaces R3b, which stalled on startup. Keep a working LOS recovery and an external backup. Stop if metadata decryption fails. Do not format data or metadata.

R3b.1 adds the A2 vendor_dlkm smcinvoke driver, HIDL manager declaration and logd scheduling profile tested in RAM. Recovery AVB retains the recovery fingerprint and omits boot-specific properties. The effective KeyMint patch level, decryption and fingerprint continuity require hardware testing. The framework is still Android 16. This is a development-key build.

Experimental gts9wifi recovery for LineageOS 24 A2. No hardware validation yet. Keep a working LOS recovery and off-device backup. Do not flash this development build for routine updates.

A public Ubuntu runner syncs OrangeFox fox_16.0, builds recovery and checks the image. The C1 kernel is a prebuilt 5.15.227-monatotabs9 Image. A2 recovery supplies 331 modules, DTB and DTBO. Touch firmware comes from [the gts9wifi reference tree](https://github.com/rainbowdashh/android_device_samsung_gts9wifi/tree/fe92d0fbb50f6563a69d021b1e9249858bb56c03). The FBE variant uses [Samsung recovery components](https://github.com/ygecesefa/gts9wifi-ubuntu-port/tree/781f63466cb98a1f2b0596332c2efbfb639f3095/recovery/patches).

R3a omits userdata and metadata from recovery fstab and excludes Samsung decryption services. Test ADB, microSD, touch and rotation first. Confirm PIN and fingerprint operation in LOS after a recovery round trip before testing sideload or image writes. This experiment cannot establish the cause of any previous fingerprint failures. No One UI support. AVB uses an Android development key.
