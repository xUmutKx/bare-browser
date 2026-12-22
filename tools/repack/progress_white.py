#!/usr/bin/env python3
# Bare. White page-loading bar in dark theme (blue stays in light theme, where white would not show).
# For an `apktool d -r` decoded 2.2.0 armeabi-v7a APK. Usage: progress_white.py <decoded dir>
import sys
p=sys.argv[1]+'/smali/org/chromium/chrome/browser/toolbar/ToolbarProgressBar.smali'
s=open(p).read()
a=s.index('.method public final g(I)V'); b=s.index('\n',s.index('.locals 2',a))+1
assert b-a<100
s=s[:b]+'''
    invoke-virtual {p0}, Landroid/view/View;->getContext()Landroid/content/Context;

    move-result-object v0

    invoke-virtual {v0}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;

    move-result-object v0

    invoke-virtual {v0}, Landroid/content/res/Resources;->getConfiguration()Landroid/content/res/Configuration;

    move-result-object v0

    iget v0, v0, Landroid/content/res/Configuration;->uiMode:I

    and-int/lit8 v0, v0, 0x30

    const/16 v1, 0x20

    if-ne v0, v1, :bare_light

    const/4 p1, -0x1

    :bare_light
'''+s[b:]
open(p,'w').write(s)
