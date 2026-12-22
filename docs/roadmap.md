# Roadmap: smaller and lighter without losing features

Measured on the published 2.2.0 APKs. Lines marked *estimate* are not measured.

| 2.2.0 | arm64 | 32-bit arm |
|---|---|---|
| APK file | 272 MB | 167 MB |
| `libchrome.so` | 209 MB | 109 MB |
| `.text` | 166 MB | 92 MB |

Both have the same features. The 32-bit build uses Chromium's size-first mode (`-Os`, cold code
shrunk using a profile); arm64 uses its speed-first mode (`-O2`). Part of the gap is that 32-bit
Thumb code is denser, so arm64 will not reach 92 MB.

## Can the engine be rewritten or replaced?

| Option | Result | Verdict |
|---|---|---|
| Write an engine from scratch | A many-year job for a large team; sites and extensions break meanwhile | No |
| GeckoView 162 (Firefox) | `libxul.so` is 149 MB, all native code and assets 191 MB unpacked. All Bare patches are lost, and so are Chrome Web Store extensions | No |
| Android System WebView | Engine leaves the APK, but WebView has no extension support, so uBlock Origin goes | No |
| Keep Chromium, compile it differently | No feature removed | **Yes** |

## Stage 0: a build that finishes

- Merge the branch to `main`, enable Actions, run `build-apk` with `small` on.
- Gate: an APK that installs beside Bare and restores a `.bare` backup.
- Risk: the free runner may run out of disk, memory or stages. Nothing below ships until this works.

## Stage 1: compiler only, no feature change

1. `is_high_end_android = false`: `-Os`, accurate profile, smaller inlining limit. *Estimate:*
   `.text` from 166 MB to roughly 115-140 MB.
2. `exclude_unwind_tables = true`: 22 MB of tables in 2.2.0. Native crash traces become unreadable.
- Gate: `tools/apk-size-report.py old new`, then Speedometer on the phone against 2.2.0. If scrolling or
  Speedometer is clearly worse, keep 2 and drop 1.

## Stage 2: fixes already written

- `0000564`: shorter welcome animation.
- `0000565`: the three-dot menu is black in the tab switcher on AMOLED.
- Gate: both seen working on the phone. They apply cleanly but have never been compiled.

## Stage 3: memory and CPU

1. Baseline with 25 tabs: total memory, renderer count, idle CPU, with uBlock on and off.
2. Discard background tabs after a chosen time. Never while playing audio, in a call, downloading or
   holding unsent form text.
3. Settings: discard time (off, 5, 15, 60 min), cache limit, low-memory mode.
- Gate: at least 30 % less memory with 25 tabs and no lost form text.

## Stage 4: assets

- Offer a TR + EN build. Locale paks are 4.3 MB; `resources.arsc` (8.7 MB) also shrinks.
- This does remove the other interface languages, so it is an option and not the default.

## Stage 5: open files in your own apps

- PDF, image and Office files go straight to the chosen app, with a setting to switch it off.
- This is behaviour, not size: PDFium is not in the Android build.

## Stage 6: local usage statistics

- Counters only: which menu items and features are used. No addresses, no network code, reset button.
- After a few weeks they show which features are really unused, which is the only safe basis for
  removing any.

## Not planned

Removing WebGPU (about 4 MB), WebRTC (about 3.5 MB) or autofill (about 2 MB): each loses a feature.
Sizes are rough, from `tools/text-attribution.py`.
