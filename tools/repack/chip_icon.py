#!/usr/bin/env python3
# Bare. The "Reading mode" button on the toolbar stays an icon: no words slide out beside it.
# For an `apktool d -r` decoded 2.2.0 APK. Usage: chip_icon.py <decoded dir>
import sys
p=sys.argv[1]+'/smali/pg.smali'; s=open(p).read()
a=s.index('const v14, 0x7f1414dc'); b=s.index('iput v14, v8, Lvi2;->j:I',a)
# v9 is still null/zero here, set just before for the fields around it
assert 'const/4 v9, 0x0' in s[a:b] and s[a:b].rindex('const/4 v9, 0x0')>s[a:b].rfind('v9, 0x7f')
s=s[:b]+'iput v9, v8, Lvi2;->j:I'+s[b+len('iput v14, v8, Lvi2;->j:I'):]
open(p,'w').write(s)
