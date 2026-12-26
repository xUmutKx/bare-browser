#!/usr/bin/env python3
# Bare. Tab group strip: no white disc behind the favicons, and the favicon sits large in the circle.
# For an `apktool d -r` decoded 2.3.0 armeabi-v7a APK. Usage: strip_icons.py <decoded dir>
import sys
p=sys.argv[1]+'/smali/h9g.smali'
s=open(p).read()
def edit(a,b):
    global s; assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
a=s.index('.method public static m(Landroid/content/Context;Landroid/graphics/Bitmap;II)'); b=s.index('.end method',a); m=s[a:b]; old=m
def one(x,y):
    global m; assert m.count(x)==1,(x,m.count(x)); m=m.replace(x,y)
# three quarters of the disc, centred
call='    invoke-static {p0, p1, p2}, Lh9g;->l('
one(call,'''    add-int/2addr p2, p3

    add-int/2addr p2, p3

    div-int/lit8 p3, p2, 0x8

    sub-int/2addr p2, p3

    sub-int/2addr p2, p3

'''+call)
# the disc behind it follows the theme: black, or white in the light theme
one('    aput-object p0, p2, p1\n','''    invoke-static {}, Lbare/Icons;->disc()I

    move-result v1

    invoke-virtual {p0, v1}, Landroid/graphics/drawable/Drawable;->setTint(I)V

    aput-object p0, p2, p1
''')
s=s.replace(old,m)
# classes.dex is at the method-reference limit: the patched class moves to the new dex
import os
os.makedirs(sys.argv[1]+'/smali_classes3',exist_ok=True)
os.remove(p); open(sys.argv[1]+'/smali_classes3/h9g.smali','w').write(s)
