#!/usr/bin/env python3
# Bare. The download line and words in the address bar stay for the whole download (they went after
# three seconds), and the words are centred on the bar and shrink to fit instead of sitting off to
# one side. For an `apktool d -r` decoded 2.3.0 APK. Usage: download_line.py <decoded dir>
import sys,re
d=sys.argv[1]
def patch(path,edits):
    s=open(path).read()
    for a,b in edits:
        assert len(re.findall(a,s))==1,(path,a,len(re.findall(a,s)))
        s=re.sub(a,lambda m: b(m) if callable(b) else b,s)
    open(path,'w').write(s)
# the "only briefly" test of refresh()
patch(d+'/smali/yf1.smali',[(r'\n    if-gez v0, :cond_2\n',"\n")])
NL=r'(?:\s|\.line \d+)*'
patch(d+'/smali/w19.smali',[
 # centre: the same room on both sides of the middle of the bar
 (r'\n    :cond_b\n'+NL+r'sub-float p0, v5, v0\n','''
    :cond_b
    sget-object v1, Lyf1;->e:Landroid/graphics/RectF;

    invoke-virtual {v1}, Landroid/graphics/RectF;->centerX()F

    move-result v1

    sub-float v8, v1, v0

    sub-float v9, v5, v1

    invoke-static {v8, v9}, Ljava/lang/Math;->min(FF)F

    move-result v8

    sub-float v0, v1, v8

    add-float v5, v1, v8

    sub-float p0, v5, v0
'''),
 # shrink to fit, down to three quarters; after that the ellipsis takes over
 (r'\n    :cond_d\n(?='+NL+r'sget-object v1, Landroid/text/TextUtils\$TruncateAt;->END)','''
    :cond_d
    invoke-virtual {v12, v4}, Landroid/graphics/Paint;->measureText(Ljava/lang/String;)F

    move-result v2

    cmpg-float v1, v2, p0

    if-lez v1, :bare_fits

    div-float v2, p0, v2

    const/high16 v1, 0x3f400000    # 0.75f

    invoke-static {v1, v2}, Ljava/lang/Math;->max(FF)F

    move-result v2

    mul-float/2addr v2, v3

    invoke-virtual {v12, v2}, Landroid/graphics/Paint;->setTextSize(F)V

    :bare_fits
''')])
