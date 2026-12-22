#!/usr/bin/env python3
# Bare. Tab group strip: no white disc behind the favicons, and the favicon fills the circle.
# For an `apktool d -r` decoded 2.2.0 armeabi-v7a APK. Usage: strip_icons.py <decoded dir>
import sys
p=sys.argv[1]+'/smali/p5g.smali'
s=open(p).read()
def edit(a,b):
    global s; assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
a=s.index('.method public static m(Landroid/content/Context;Landroid/graphics/Bitmap;II)'); b=s.index('.end method',a); m=s[a:b]; old=m
def one(x,y):
    global m; assert m.count(x)==1,(x,m.count(x)); m=m.replace(x,y)
# the favicon takes the whole disc and a little more (24dp for 20dp), with no inset
call='    invoke-static {p0, p1, p2}, Lp5g;->l('
one(call,'''    add-int/2addr p2, p3

    add-int/2addr p2, p3

    mul-int/lit8 p2, p2, 0x6

    div-int/lit8 p2, p2, 0x5

    const/4 p3, 0x0

'''+call)
# the disc behind it turns black, so light default icons show on it
one('    aput-object p0, p2, p1\n','''    const/high16 v1, -0x1000000

    invoke-virtual {p0, v1}, Landroid/graphics/drawable/Drawable;->setTint(I)V

    aput-object p0, p2, p1
''')
s=s.replace(old,m)
open(p,'w').write(s)
