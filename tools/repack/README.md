# Patching the released APK without building

Tied to `Bare-2.2.0-armeabi-v7a.apk`: the edited class names are R8 output and change every release.
Needs apktool 2.12.1, zipalign, apksigner and your own keystore.

```bash
apktool d -r -o dec Bare-2.2.0-armeabi-v7a.apk
python3 tools/repack/apkpatch.py dec
apktool b dec -o unsigned.apk
zipalign -p -f 4 unsigned.apk aligned.apk
apksigner sign --ks your.p12 --out Bare-Test.apk aligned.apk
```

The result installs as `org.barebrowser.test`, next to the real Bare.
