# Applies Bare changes to an apktool-decoded 2.2.0 armeabi-v7a APK.
import re,sys,glob,os
d=sys.argv[1]
def edit(p,a,b,n=1):
    s=open(p).read(); c=s.count(a); assert c==n,(p,a,c); open(p,'w').write(s.replace(a,b))
f=d+'/smali/bl1.smali'   # welcome page: shorter entrance
edit(f,'const-wide/16 v1, 0x17c\n','const-wide/16 v1, 0xc8\n')
edit(f,'const-wide/16 v5, 0x28a\n','const-wide/16 v5, 0xc8\n')
edit(f,'const-wide/16 v8, 0x46\n','const-wide/16 v8, 0x1e\n')
edit(f,'const-wide/16 v8, 0x226\n','const-wide/16 v8, 0xb4\n')
edit(f,'const-wide/16 v8, 0x78\n','const-wide/16 v8, 0x0\n')
f=d+'/smali/v40.smali'   # menu sheet: black when the theme's background is pure black
# v11/v12 are dead here (both are overwritten right after); Lba9;->e resolves a theme attribute.
edit(f,'    :cond_29\n','    :cond_29\n'
     '    const v11, 0x01010031\n\n'
     '    invoke-static {v13, v11, v14}, Lba9;->e(Landroid/content/Context;ILjava/lang/String;)Landroid/util/TypedValue;\n\n'
     '    move-result-object v11\n\n'
     '    iget v11, v11, Landroid/util/TypedValue;->data:I\n\n'
     '    const/high16 v12, -0x1000000\n\n'
     '    if-ne v11, v12, :bare_keep\n\n'
     '    move v0, v12\n\n'
     '    :bare_keep\n')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import axml
m=d+'/AndroidManifest.xml'
b=open(m,'rb').read()
open(m,'wb').write(axml.rename(b,label='Bare'))
for x in glob.glob(d+'/res/**/*.xml',recursive=True):
    b=open(x,'rb').read()
    if b[:2]==b'\x03\x00' and 'org.barebrowser' in ''.join(axml.read_pool(b,8)[0]):
        open(x,'wb').write(axml.rename(b)); print('renamed in',x[len(d):])

# scroll thumb: thinner black pill, faint grey outline, grey dots instead of grip lines
f=d+'/smali/te1.smali'
edit(f,'const v5, -0x424243\n','const/high16 v5, -0x1000000\n')
edit(f,'const v7, -0x1f1f20\n','const/high16 v7, -0x1000000\n')
edit(f,'const v8, -0xcfcfd0\n','const v8, -0x757576\n')
edit(f,'const v5, -0x99999a\n','const/high16 v5, -0x1000000\n')
edit(f,'const v7, -0xbbbbbc\n','const/high16 v7, -0x1000000\n')
s=open(f).read()
a=s.index('.method public final onDraw(Landroid/graphics/Canvas;)V'); b=s.index('.end method',a); m=s[a:b]
def one(x,y):
    global m; assert m.count(x)==1,(x,m.count(x)); m=m.replace(x,y)
one('const/4 v8, -0x1\n','const v8, -0x757576\n')
one('const/high16 v9, 0x41800000    # 16.0f','const/high16 v9, 0x41100000    # 9.0f')
one('const/high16 v9, 0x41c00000    # 24.0f','const/high16 v9, 0x41600000    # 14.0f')
one('const/high16 v0, 0x40e00000    # 7.0f','const/high16 v0, 0x40200000    # 2.5f')
one('const/high16 v3, 0x3fc00000    # 1.5f','const/high16 v3, 0x40200000    # 2.5f')
pill='invoke-virtual {v7, v1, v3, v3, v10}, Landroid/graphics/Canvas;->drawRoundRect(Landroid/graphics/RectF;FFLandroid/graphics/Paint;)V\n'
# v9, v12, v14, v15 are dead here; v2 is the density, v6 the opacity, v5 is 255f.
one(pill,pill+'''
    const v12, -0xb3b3b4

    invoke-virtual {v10, v12}, Landroid/graphics/Paint;->setColor(I)V

    mul-float v9, v6, v5

    invoke-static {v9}, Ljava/lang/Math;->round(F)I

    move-result v9

    invoke-virtual {v10, v9}, Landroid/graphics/Paint;->setAlpha(I)V

    sget-object v14, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    invoke-virtual {v10, v14}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    invoke-virtual {v10, v2}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    '''+pill+'''
    sget-object v14, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    invoke-virtual {v10, v14}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V
''')
open(f,'w').write(s[:a]+m+s[b:])

# site captions drawn as page elements: start the mirroring loop that 2.2.0 ships switched off
post='    invoke-virtual {v2, p0}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z\n'
g=d+'/smali/gc1.smali'; s=open(g).read()
a=s.index('iget-object p0, v0, Lqc1;->K:Lmc1;'); b=s.index(post.strip(),a)+len(post.strip())
assert b-a<300 and s.count('Lqc1;->K:Lmc1;')==1
s=s[:b]+'\n\n    iget-object p0, v0, Lqc1;->L:Lmc1;\n\n'+post+s[b:]
open(g,'w').write(s)

# no scroll thumb at all: never attach Bare's own one
edit(d+'/smali/te1.smali','.method public static h(Lty2;Lorg/chromium/chrome/browser/ActivityTabProvider;I)V\n    .locals 9\n','.method public static h(Lty2;Lorg/chromium/chrome/browser/ActivityTabProvider;I)V\n    .locals 9\n\n    return-void\n')
