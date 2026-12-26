#!/usr/bin/env python3
# Bare. Black Bare menu sheet when the theme's background is pure black.
# For an `apktool d -r` decoded 2.3.0 armeabi-v7a APK. Usage: black_menu.py <decoded dir>
import sys
d=sys.argv[1]
def edit(p,a,b,n=1):
    s=open(p).read(); c=s.count(a); assert c==n,(p,a,c); open(p,'w').write(s.replace(a,b))
f=d+'/smali_classes2/m60.smali'   # menu sheet: black when the theme's background is pure black
# v11/v12 are dead here (both are overwritten right after); Lsd9;->e resolves a theme attribute.
edit(f,'    :cond_29\n','    :cond_29\n'
     '    const v11, 0x01010031\n\n'
     '    invoke-static {v13, v11, v14}, Lsd9;->e(Landroid/content/Context;ILjava/lang/String;)Landroid/util/TypedValue;\n\n'
     '    move-result-object v11\n\n'
     '    iget v11, v11, Landroid/util/TypedValue;->data:I\n\n'
     '    const/high16 v12, -0x1000000\n\n'
     '    if-ne v11, v12, :bare_keep\n\n'
     '    move v0, v12\n\n'
     '    :bare_keep\n')
