#!/usr/bin/env python3
# Bare.
"""Where do the bytes in an APK go?

Usage:
    tools/apk-size-report.py ChromePublic.apk [--top 25]
    tools/apk-size-report.py old.apk new.apk        # diff by category

Reads the zip directory only, so it runs anywhere with Python 3 and needs no
Android SDK. Two sizes matter and they are different questions:

  download   compressed size inside the zip; roughly what the APK weighs.
  installed  uncompressed size; what the device ends up holding. Native libs
             and assets stored uncompressed (Chromium does this on purpose so
             they can be mmap'd) count the same in both columns.
"""

import argparse
import re
import sys
import zipfile

# First matching rule wins. Order matters.
CATEGORIES = [
    ("native: libmonochrome / libchrome", re.compile(r"^lib/[^/]+/lib(monochrome|chrome|chromium).*\.so$")),
    ("native: other .so", re.compile(r"^lib/.*\.so$")),
    ("dex (Java code)", re.compile(r"\.dex$")),
    ("v8 snapshots", re.compile(r"(snapshot_blob|v8_context_snapshot).*\.bin$|^assets/.*snapshot.*")),
    ("icu data", re.compile(r"icudtl\.dat$")),
    ("locale paks", re.compile(r"^assets/(stored-)?locales/.*\.pak$")),
    ("resources.pak / other paks", re.compile(r"\.pak$")),
    ("bundled extension (crx)", re.compile(r"\.crx$")),
    ("res/ (layouts, drawables, png)", re.compile(r"^res/")),
    ("resources.arsc", re.compile(r"^resources\.arsc$")),
    ("other assets", re.compile(r"^assets/")),
    ("META-INF / signing", re.compile(r"^META-INF/")),
]


def categorize(name):
    for label, rx in CATEGORIES:
        if rx.search(name):
            return label
    return "other"


def scan(path):
    cats, files = {}, []
    with zipfile.ZipFile(path) as z:
        for i in z.infolist():
            if i.is_dir():
                continue
            c = categorize(i.filename)
            d = cats.setdefault(c, [0, 0, 0])
            d[0] += i.compress_size
            d[1] += i.file_size
            d[2] += 1
            files.append((i.compress_size, i.file_size, i.filename))
    return cats, files


def mb(n):
    return "%8.2f" % (n / 1048576.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("apk", nargs="+")
    ap.add_argument("--top", type=int, default=25)
    a = ap.parse_args()
    if len(a.apk) > 2:
        sys.exit("one APK to report, two to diff")

    cats, files = scan(a.apk[0])
    if len(a.apk) == 1:
        tot_c = sum(v[0] for v in cats.values())
        tot_u = sum(v[1] for v in cats.values())
        print("%-36s %9s %9s %6s" % ("category", "download", "installed", "files"))
        for k, v in sorted(cats.items(), key=lambda kv: -kv[1][0]):
            print("%-36s %s MB %s MB %6d" % (k, mb(v[0]), mb(v[1]), v[2]))
        print("%-36s %s MB %s MB" % ("TOTAL", mb(tot_c), mb(tot_u)))
        print("\nlargest files (download size):")
        for c, u, n in sorted(files, reverse=True)[: a.top]:
            print("  %s MB  %s MB  %s" % (mb(c), mb(u), n))
    else:
        new, _ = scan(a.apk[1])
        print("%-36s %10s %10s %10s" % ("category", "old", "new", "delta"))
        for k in sorted(set(cats) | set(new)):
            o = cats.get(k, [0, 0, 0])[0]
            n = new.get(k, [0, 0, 0])[0]
            print("%-36s %s MB %s MB %+9.2f MB" % (k, mb(o), mb(n), (n - o) / 1048576.0))


if __name__ == "__main__":
    main()
