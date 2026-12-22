# Side-by-side test build

A test build installs next to the real Bare under its own package name, with its own empty profile.
Nothing in the real install is touched, so it is safe to try a change on a phone that has your
daily Bare on it.

```bash
tools/variant-args.sh arm64          # package org.barebrowser.test
tools/variant-args.sh arm64 beta     # package org.barebrowser.beta
```

Append the output to `out/<dir>/args.gn` in place of the default `chrome_public_manifest_package`
line, then `gn gen` and build as usual. It is the same mechanism [CrashLab](crashlab.md) uses.

## Signature

Android treats a different package name as a different app, so the signing key does not have to
match the real one. The Chromium debug key is fine for a test build and anything signed with it
can be installed beside Bare. Do not use the test build as your only copy of anything: the debug key
is public, so it is not a build to keep long term. Sign with `tools/sign-release.sh` if you want it to
carry Bare's own key.

## Moving your data across

The test build starts empty. Bare's own backup is the way in:

1. In the real Bare: Settings > Bare > Backup and transfer > Create backup. Pick **Everything**
   (setup, bookmarks, site settings) and keep the recovery code, or **Setup only**.
2. The file is `Bare backup <date>.bare`. Copy it where the test build's file picker can reach it
   (Downloads is fine).
3. In the test build: Settings > Bare > Backup and transfer > Restore from backup.

A backup never includes cookies, logins, history or open tabs, so those start fresh. Extensions
come with a setup backup. That is a property of the backup format, not of the test package.

## What to expect

- The launcher label is the same as the real Bare unless a patch sets another, so the two icons look
  identical. Tell them apart by long-pressing the icon, or put the test build in a different
  launcher page.
- Default-browser status, notification permissions and Android's per-app storage are per package, so
  they are set up again.

## Building without a PC

Actions > build-apk > Run workflow. It runs on free GitHub runners in up to eight stages
(untested; it may run out of disk or memory). The `small` option trades speed for size and memory.
The APK is signed with the public debug key, so use it for testing only.
