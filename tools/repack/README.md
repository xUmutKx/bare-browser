# Patching the released APK without building

Tied to `Bare-2.3.0-armeabi-v7a.apk`: the edited class names are R8 output and change every release.
Needs apktool 2.12.1, zipalign, apksigner and your own keystore.

```bash
apktool d -r -o dec Bare-2.3.0-armeabi-v7a.apk
apktool d -o full Bare-2.3.0-armeabi-v7a.apk                  # decoded resources, for icon.py
apktool d -o fw ~/.local/share/apktool/framework/1.apk        # framework colour names
python3 tools/repack/rename.py dec                            # install next to the official app
python3 tools/repack/welcome_speed.py dec
python3 tools/repack/black_menu.py dec
python3 tools/repack/captions.py dec
python3 tools/repack/scroll_invisible.py dec
python3 tools/repack/favicons.py dec                         # black-tile icons: icons/*.svg, shipped as their 192px renderings
python3 tools/repack/progress_white.py dec                   # white loading bar in dark theme
python3 tools/repack/greys.py dec                               # AMOLED: greys written into the code (after favicons)
python3 tools/repack/tweaks.py dec                              # centred "Search", buttons in the corner, tab card icon colour
python3 tools/repack/downloads.py dec                           # download rows: APK icon or extension, long press selects, newest first
python3 tools/repack/extras.py dec                              # long press on the home page: wallpaper, app lock, tab discarding
python3 tools/repack/clean_links.py dec r8.jar out            # copied and shared links lose trackers   # needs android.jar (Android SDK) next to r8.jar
# after `apktool b`, before zipalign: zip -j unsigned.apk out/classes4.dex
# (r8.jar: com.android.tools:r8 from https://dl.google.com/dl/android/maven2/)
python3 tools/repack/strip_icons.py dec                      # tab group strip: no white disc
python3 tools/repack/download_line.py dec                    # download line stays, its words centred
python3 tools/repack/chip_icon.py dec                        # reading mode button without words
python3 tools/repack/menu_edit.py dec                        # long press a menu entry to edit the menu in place
python3 tools/repack/plain.py dec                             # backup without a passphrase
python3 tools/repack/amoled.py dec fw/res/values/public.xml   # needs `pip install brotli`
python3 tools/repack/icon.py dec full/res Bare-2.3.0-armeabi-v7a.apk   # needs pillow, numpy, scipy
apktool b dec -o unsigned.apk
zipalign -p -f 4 unsigned.apk aligned.apk
apksigner sign --ks your.p12 --out Bare.apk aligned.apk
```

The result installs as `org.barebrowser.test` under the name Bare, next to the official app.

`plain.py` adds a save and open choice that uses a passphrase built into the app, so anyone holding
such a backup file can open it.

`amoled.py` turns dark greys black in the resource table, resource XML and built-in web pages. It
does this for every dark theme, not only Dark AMOLED. DevTools is always dark.
