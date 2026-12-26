#!/usr/bin/env python3
# Bare. Shorter welcome entrance animation.
# For an `apktool d -r` decoded 2.3.0 armeabi-v7a APK. Usage: welcome_speed.py <decoded dir>
import sys
d=sys.argv[1]
def edit(p,a,b,n=1):
    s=open(p).read(); c=s.count(a); assert c==n,(p,a,c); open(p,'w').write(s.replace(a,b))
f=d+'/smali/mo1.smali'   # welcome page: shorter entrance
edit(f,'const-wide/16 v1, 0x17c\n','const-wide/16 v1, 0xc8\n')
edit(f,'const-wide/16 v5, 0x28a\n','const-wide/16 v5, 0xc8\n')
edit(f,'const-wide/16 v8, 0x46\n','const-wide/16 v8, 0x1e\n')
edit(f,'const-wide/16 v8, 0x226\n','const-wide/16 v8, 0xb4\n')
s=open(f).read(); i=s.index('const-wide/16 v5, 0xc8\n'); a='const-wide/16 v8, 0x78\n'; assert s[i:].count(a)==1
open(f,'w').write(s[:i]+s[i:].replace(a,'const-wide/16 v8, 0x0\n'))
# and the one-row toolbar is not picked for a new install
s=open(f).read(); i=s.index('"Bare.Appearance.AdaptiveAddressBar"'); x='const/4 v1, 0x1\n'; j=s.index(x,i); assert j-i<120
open(f,'w').write(s[:j]+'const/4 v1, 0x0\n'+s[j+len(x):])
