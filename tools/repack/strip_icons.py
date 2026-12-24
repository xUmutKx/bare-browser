#!/usr/bin/env python3
# Bare. Tab group strip: no white disc behind the favicons, and the favicon sits large in the circle.
# For an `apktool d -r` decoded 2.2.0 armeabi-v7a APK. Usage: strip_icons.py <decoded dir>
import sys
p=sys.argv[1]+'/smali/p5g.smali'
s=open(p).read()
def edit(a,b):
    global s; assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
a=s.index('.method public static m(Landroid/content/Context;Landroid/graphics/Bitmap;II)'); b=s.index('.end method',a); m=s[a:b]; old=m
def one(x,y):
    global m; assert m.count(x)==1,(x,m.count(x)); m=m.replace(x,y)
# Bare's own icons (black tile: black near the top edge) take the whole disc; a site's own favicon
# keeps three quarters of it, centred
call='    invoke-static {p0, p1, p2}, Lp5g;->l('
one(call,'''    add-int/2addr p2, p3

    add-int/2addr p2, p3

    invoke-virtual {p1}, Landroid/graphics/Bitmap;->getWidth()I

    move-result v0

    div-int/lit8 v0, v0, 0x2

    invoke-virtual {p1}, Landroid/graphics/Bitmap;->getHeight()I

    move-result v1

    div-int/lit8 v1, v1, 0x10

    invoke-virtual {p1, v0, v1}, Landroid/graphics/Bitmap;->getPixel(II)I

    move-result v0

    const/4 p3, 0x0

    const/high16 v1, -0x1000000

    if-eq v0, v1, :bare_full

    div-int/lit8 p3, p2, 0x8

    sub-int/2addr p2, p3

    sub-int/2addr p2, p3

    :bare_full
'''+call)
# the disc behind it turns black, so light default icons show on it
one('    aput-object p0, p2, p1\n','''    const/high16 v1, -0x1000000

    invoke-virtual {p0, v1}, Landroid/graphics/drawable/Drawable;->setTint(I)V

    aput-object p0, p2, p1
''')
s=s.replace(old,m)
open(p,'w').write(s)
