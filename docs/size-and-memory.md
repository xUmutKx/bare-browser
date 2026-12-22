# Why Bare is big and hungry, and what to change

Status: **analysis and a plan, not measured results.** This repo holds the patch series only, with
no Chromium checkout, so nothing below was built or timed. Every item says how to check it before
trusting it. Do the two measurements first; they decide what is worth doing.

## 1. Measure first

**Size.** Build the APK, then:

```bash
tools/apk-size-report.py out/Bare/apks/ChromePublic.apk
tools/apk-size-report.py old.apk new.apk      # after any change: what moved
```

It splits the APK into native code, dex, V8 snapshots, ICU, locale paks, resources and the bundled
uBlock Origin. Expect the native library to dominate; that is true of every Chromium APK, and it is
why most size work is about compiler flags and not about deleting features.

**Memory and CPU**, with the phone attached, 25 tabs open as in the screenshot:

```bash
adb shell dumpsys meminfo org.barebrowser                 # Java, native, graphics, total PSS
adb shell top -H -b -n 1 -d 5 | grep -i -E 'barebrowser|chrome|CrRenderer|CrGpu'
```

In Bare open `chrome://process-internals` and `chrome://memory-internals` to see how many renderer
processes exist and what each holds. Record: renderer count, PSS per renderer, GPU process PSS, and
whether the uBlock Origin background process is a separate entry.

## 2. Where 2 GB and 30 % CPU most likely come from

Ranked by how often it is the cause, **to be confirmed by section 1**:

1. **Renderer count × tab count.** Each loaded tab is a renderer of roughly 50 to 150 MB. 25 tabs
   that are all still alive is already 1 to 3 GB. Android's low-memory killer is the only thing that
   stops this by default. This is the likeliest main cause.
2. **uBlock Origin is a full desktop extension.** It runs a persistent background context and holds
   its filter lists in memory; its cost is paid once, not per tab, but it also touches every
   request. Compare `dumpsys meminfo` with it disabled.
3. **Site isolation.** Desktop-style builds can create more renderers per page than a phone build
   because cross-site iframes get their own process. `chrome://process-internals` shows it.
4. **Background tabs doing work.** Timers, audio, WebSockets and the 30 % CPU that is visible when
   the phone is idle. `top -H` names the thread: `CrRendererMain` is a page, `Compositor` and
   `CrGpuMain` are rendering, `ThreadPool` is background work.

## 3. Memory: what to change, cheapest first

| Change | Where | Effect and risk |
|---|---|---|
| Discard background tabs after N minutes, keep them in the switcher, reload on open | Java patch (tab model) | Largest single win. Loses unsaved form state in that tab. Needs a setting and an exemption for audible tabs. |
| `--enable-low-end-device-mode` equivalent as an opt-in setting | patch `SysInfo::IsLowEndDevice` read | Smaller caches, fewer raster threads, more aggressive discarding. Pages scroll a little less smoothly. |
| Cap renderer processes (`--renderer-process-limit`) | default switch | Tabs share processes once the cap is hit; fewer processes, but one crash takes more tabs with it. |
| Turn site isolation off for non-sensitive sites | feature default | Fewer renderers. Weakens a security boundary, so make it a visible choice. |
| Freeze background tab timers | feature default | Cuts idle CPU. Some pages that rely on background timers stall. |

None of these is in the series yet. They are Java and feature-default changes that need the
Chromium tree to write and compile, so they belong in the next build session, one patch each, with
the measurement above taken before and after.

## 4. Size: what to change

Everything here is a candidate. Rebuild and run `tools/apk-size-report.py old new` after each one
and keep only what moves the number.

| Candidate | Why it might help | Risk |
|---|---|---|
| Fewer locales | Each locale adds paks and string resources. Bare ships many translations (patches 0000533, 0000561). | Users on a dropped language fall back to English. |
| `symbol_level = 0` and stripped symbols | Already set in the release args. Verify the shipped `.so` is stripped. | None. |
| `is_high_end_android = false`, `exclude_unwind_tables = true` | arm64 favours speed over size by default, and 2.2.0 ships about 22 MB of unwind tables. | Slower; native stack traces are unreadable. `enable_pdf` is already off on Android. |
| `use_thin_lto` and `chrome_pgo_phase` | Smaller and faster code. Official builds enable thin LTO already. PGO needs a profile this checkout does not sync. | PGO needs the profile; check `build-from-source.md`. |
| Drop the second V8 snapshot or unused ICU data | Only the target ABI's snapshot is needed. | Check the report: if only one is present there is nothing to gain. |
| Ship uBlock Origin as a download instead of bundled | The CRX is 4 MB (`third_party/ublock_origin`). | Offline first run loses the ad blocker. Small win; low priority. |
| Split per-ABI APKs | Already done: arm and arm64 are separate APKs. | None. |
| Android App Bundle (Play) | The device downloads only its own language and density. | Play build only. |

Features Bare already removed (sign-in, telemetry, AI, XR) are in `build-constraints.md` along with
the ones a GN flag cannot remove. Do not expect large gains from removing more features: the
renderer, V8 and the network stack are most of the binary and cannot go.

## 5. Local usage statistics

Wanted: counts of what is used, kept on the device, never sent. Design to build in the next
session, so the privacy promise is checkable:

- One small Java class holding counters in the app's private SharedPreferences: pages opened,
  tabs opened and closed, searches, time in foreground, extension count. No URLs, no titles, no
  timestamps finer than a day.
- A screen under Settings > Bare showing the numbers, with a Reset button and an Export button
  that writes a plain text file the user can read.
- No network code in the class. A one-line unit test that the class has no dependency on the
  networking targets keeps it that way.

## 6. Tab switcher menu is grey on AMOLED black

Bare's AMOLED overlay (`ThemeOverlay.BrowserUI.Amoled`, patch 0000066) makes the flat surfaces
black and leaves "raised" ones at `#141414`. The tab switcher menu in the screenshot is a bottom
sheet and is drawn at about `#26282B`, so it is using a surface colour the overlay does not set.
The fix is to find which colour the sheet reads and add it to the overlay, or to point the sheet at
a surface the overlay already blackens. That needs the layout file from the Chromium tree, which
is not in this repo, so it is not written yet.
