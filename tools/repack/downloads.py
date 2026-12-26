#!/usr/bin/env python3
"""The download list: own pictures per file, long press selects, a "Select" menu item, newest first."""
import sys,os,re,glob
d=sys.argv[1]; os.makedirs(d+'/smali_classes3',exist_ok=True)
ITEM='Lorg/chromium/components/offline_items_collection/OfflineItem;'
CALL='invoke-static {%s}, Lbare/Downloads;->icon(Landroid/widget/ImageView;Ljava/lang/String;Ljava/lang/String;)V'
SELECT='0x7f140764'  # the string "Select"

def edit(name,change):
    path,=glob.glob(f'{d}/smali*/{name}.smali')
    s=change(open(path).read())
    os.remove(path); open(f'{d}/smali_classes3/{name}.smali','w').write(s)

def find(pattern,s):
    return list(re.finditer(pattern.replace(r'\s+',r'\s+(?:\.line \d+\s+)*'),s))

def after(s,pattern,code):
    m=find(pattern,s); assert len(m)==1,(pattern,len(m))
    return s[:m[0].end()]+'\n\n'+code(m[0])+s[m[0].end():]

def row(s):  # finished downloads
    # Chromium's coloured file glyph is drawn over everything else in this view: leave it out
    s,n=re.subn(r'invoke-virtual \{v2, v0\}, Lorg/chromium/components/browser_ui/widget/async_image/AsyncImageView;->[kl]\(Landroid/graphics/drawable/Drawable;\)V','nop',s)
    assert n==2,n
    return after(s,r'iput-object p1, p0, Lb17;->c0:'+ITEM,lambda m:
        f'    iget-object v0, p0, Lbwa;->M:Lorg/chromium/components/browser_ui/widget/async_image/AsyncImageView;\n'
        f'    iget-object v1, p1, {ITEM}->G:Ljava/lang/String;\n'
        f'    iget-object v2, p1, {ITEM}->r:Ljava/lang/String;\n'
        f'    {CALL%"v0, v1, v2"}')
def running(s):
    return after(s,r'iget-object v6, v0, Lix8;->e:'+ITEM,lambda m:
        f'    iget-object v0, v1, Lux7;->M:Landroid/widget/ImageView;\n'
        f'    const/4 v9, 0x0\n'
        f'    iget-object v10, v6, {ITEM}->r:Ljava/lang/String;\n'
        f'    {CALL%"v0, v9, v10"}')

def longpress(s):  # always selects, the menu stays on its button
    s,n=re.subn(r'if-eqz v1, :cond_1\b','goto :cond_1',s,count=1); assert n==1; return s

def menu(s):
    m=find(r'const v1, 0x7f141726\s+invoke-static \{v1\}, Lnx8;->b\(I\)Li99;\s+move-result-object v1\s+invoke-virtual \{v0, v1\}, Lqy8;->H\(Ljava/lang/Object;\)V',s)
    assert len(m)==1,len(m)
    # first item of the row's menu
    a=s.rindex('iget-boolean v1, p0, Lbwa;->V:Z',0,m[0].start())
    return s[:a]+f'''const v1, {SELECT}

    invoke-static {{v1}}, Lnx8;->b(I)Li99;

    move-result-object v1

    invoke-virtual {{v0, v1}}, Lqy8;->H(Ljava/lang/Object;)V

    '''+s[a:]

def chosen(s):
    return after(s,r'invoke-virtual \{p2, p1\}, Lorg/chromium/ui/modelutil/PropertyModel;->e\(Ltnc;\)I\s+move-result p1',lambda m:
        f'''    const p2, {SELECT}

    if-ne p1, p2, :bare_other

    iget-object p0, p0, Lq3d;->q:Landroid/view/View;

    invoke-virtual {{p0}}, Landroid/view/View;->performLongClick()Z

    return-void

    :bare_other''').replace('iget-object p0, p0, Luva;->a:Lbwa;','iget-object p0, p0, Luva;->a:Lbwa;',1)

def newest(s):  # within a day, by time alone and not grouped by kind of file
    return after(s,r'invoke-virtual \{v0, p2\}, Ljava/util/Date;->compareTo\(Ljava/util/Date;\)I\s+move-result p2\s+if-nez p2, :cond_9',lambda m:'    goto :cond_8')

for name,change in (('b17',row),('ux7',running),('xva',longpress),('bwa',menu),('uva',chosen),('sp4',newest)):
    edit(name,change)
print('downloads: ok')
