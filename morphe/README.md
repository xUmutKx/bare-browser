# Bare patches for Morphe

The changes in `tools/repack`, one named patch each, for the official Bare 2.3.0 APK (arm32 and arm64).

Build: check out `MorpheApp/morphe-patches-template`, remove its example patches and `extensions/extension`,
create `patches/src/main/kotlin/app/bare/`, run `make.py` (see its docstring), then
`./gradlew :patches:buildAndroid`. The bundle is `patches/build/libs/patches-*.mpp`.

Test: `java -jar cli.jar patch -p patches-*.mpp Bare-2.3.0-armeabi-v7a.apk`

The bundle holds modified parts of Bare, built from its APK; it is not committed here.
