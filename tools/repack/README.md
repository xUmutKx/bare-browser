# Patching the released APK without building

Tied to `Bare-2.2.0-armeabi-v7a.apk`: the edited class names are R8 output and change every release.
Needs apktool 2.12.1, zipalign, apksigner and your own keystore.

```bash
apktool d -r -o dec Bare-2.2.0-armeabi-v7a.apk
python3 tools/repack/apkpatch.py dec
apktool d -o fw ~/.local/share/apktool/framework/1.apk   # framework colour names
python3 tools/repack/amoled.py dec fw/res/values/public.xml   # optional: needs `pip install brotli`
apktool b dec -o unsigned.apk
zipalign -p -f 4 unsigned.apk aligned.apk
apksigner sign --ks your.p12 --out Bare-Test.apk aligned.apk
```

The result installs as `org.barebrowser.test`, next to the real Bare.

`amoled.py` turns dark greys black in the resource table, resource XML and built-in web pages. It
does this for every dark theme, not only Dark AMOLED.
