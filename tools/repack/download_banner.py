#!/usr/bin/env python3
# Bare. The "Downloading file" message stays until the download has ended, with a neutral icon.
# For an `apktool d -r` decoded 2.2.0 APK. Usage: download_banner.py <decoded dir>
import sys,os
d=sys.argv[1]
p=d+'/smali/l85.smali'; s=open(p).read()
M='Lorg/chromium/ui/modelutil/PropertyModel;'
# right after the message's model is created
a=f'iput-object v5, v0, Ll85;->C:{M}\n'; assert s.count(a)==1
s=s.replace(a,a+f'\n    invoke-static {{v5}}, Ll85;->bareStay({M})V\n')
s+=f"""
.method public static bareStay({M})V
    .locals 3
    # DURATION: a day, so the message is still there when the finished state replaces it
    sget-object v0, Ldp9;->x:Lhkc;
    const-wide/32 v1, 0x5265c00
    invoke-virtual {{p0, v0, v1, v2}}, {M}->r(Lhkc;J)V
    # ICON_TINT_COLOR: none, the drawables carry their own colour
    sget-object v0, Ldp9;->q:Lgkc;
    const/4 v1, 0x0
    invoke-virtual {{p0, v0, v1}}, {M}->q(Lgkc;I)V
    return-void
.end method
"""
# classes.dex is at the method-reference limit: the patched class moves to the new dex
os.makedirs(d+'/smali_classes3',exist_ok=True)
os.remove(p); open(d+'/smali_classes3/l85.smali','w').write(s)
