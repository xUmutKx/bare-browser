#!/usr/bin/env python3
# Bare. Scroll handle: not drawn, still there to grab at the edge.
# For an `apktool d -r` decoded 2.2.0 armeabi-v7a APK. Usage: scroll_invisible.py <decoded dir>
import sys
d=sys.argv[1]
def edit(p,a,b,n=1):
    s=open(p).read(); c=s.count(a); assert c==n,(p,a,c); open(p,'w').write(s.replace(a,b))
# scroll thumb: invisible, but still there to grab at the edge
edit(d+'/smali/te1.smali','.method public final onDraw(Landroid/graphics/Canvas;)V\n    .locals 18\n','.method public final onDraw(Landroid/graphics/Canvas;)V\n    .locals 18\n\n    return-void\n')
