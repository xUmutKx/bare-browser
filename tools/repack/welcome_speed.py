#!/usr/bin/env python3
# Bare. Shorter welcome entrance animation.
# For an `apktool d -r` decoded 2.2.0 armeabi-v7a APK. Usage: welcome_speed.py <decoded dir>
import sys
d=sys.argv[1]
def edit(p,a,b,n=1):
    s=open(p).read(); c=s.count(a); assert c==n,(p,a,c); open(p,'w').write(s.replace(a,b))
f=d+'/smali/bl1.smali'   # welcome page: shorter entrance
edit(f,'const-wide/16 v1, 0x17c\n','const-wide/16 v1, 0xc8\n')
edit(f,'const-wide/16 v5, 0x28a\n','const-wide/16 v5, 0xc8\n')
edit(f,'const-wide/16 v8, 0x46\n','const-wide/16 v8, 0x1e\n')
edit(f,'const-wide/16 v8, 0x226\n','const-wide/16 v8, 0xb4\n')
edit(f,'const-wide/16 v8, 0x78\n','const-wide/16 v8, 0x0\n')
