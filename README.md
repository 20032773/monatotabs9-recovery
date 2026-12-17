# OrangeFox R3a · SM-X710

Experimental gts9wifi recovery for LineageOS 24 A2. No hardware validation yet. Keep a working LOS recovery and off-device backup. Do not flash this development build for routine updates.

Run **Actions → R3a → Run workflow** on main. A public Ubuntu runner syncs OrangeFox fox_16.0 (Android 16), builds recovery and checks the image. No private repository access is needed. The C1 kernel is a prebuilt 5.15.227-monatotabs9 Image. The A2 5.15.208 recovery supplies 331 modules, DTB and DTBO. Module loading and BTF compatibility need device testing. Touch firmware comes from [the gts9wifi reference tree](https://github.com/rainbowdashh/android_device_samsung_gts9wifi/tree/fe92d0fbb50f6563a69d021b1e9249858bb56c03).

R3a omits userdata and metadata from recovery fstab and excludes Samsung decryption services. Test ADB, microSD, touch and rotation first. Confirm PIN and fingerprint operation in LOS after a recovery round trip before testing sideload or image writes. This experiment cannot establish the cause of any previous fingerprint failures. No One UI support. AVB uses an Android development key.
