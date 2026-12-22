#!/usr/bin/env python3
# Bare. Start the site caption mirroring that 2.2.0 ships switched off.
# For an `apktool d -r` decoded 2.2.0 armeabi-v7a APK. Usage: captions.py <decoded dir>
import sys
d=sys.argv[1]
def edit(p,a,b,n=1):
    s=open(p).read(); c=s.count(a); assert c==n,(p,a,c); open(p,'w').write(s.replace(a,b))
# site captions drawn as page elements: start the mirroring loop that 2.2.0 ships switched off
post='    invoke-virtual {v2, p0}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z\n'
g=d+'/smali/gc1.smali'; s=open(g).read()
a=s.index('iget-object p0, v0, Lqc1;->K:Lmc1;'); b=s.index(post.strip(),a)+len(post.strip())
assert b-a<300 and s.count('Lqc1;->K:Lmc1;')==1
s=s[:b]+'\n\n    iget-object p0, v0, Lqc1;->L:Lmc1;\n\n'+post+s[b:]
open(g,'w').write(s)

