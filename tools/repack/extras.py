#!/usr/bin/env python3
"""Hooks bare.Extras in: app start (lock, tab discarding) and the home page (wallpaper, settings)."""
import sys,os,re
d=sys.argv[1]; os.makedirs(d+'/smali_classes3',exist_ok=True)
def hook(path,signature,after,code):
    s=open(path).read(); a=s.index(signature); i=s.index(after,a); assert i<s.index('.end method',a); i+=len(after)
    open(path,'w').write(s[:i]+code+s[i:])
    os.rename(path,d+'/smali_classes3/'+os.path.basename(path))   # classes.dex is at the method-reference limit
app=d+'/smali/org/chromium/chrome/browser/base/SplitChromeApplication.smali'
hook(app,'.method public final onCreate()V','Lf4f;->onCreate()V\n',
 '\n    invoke-static {p0}, Lbare/Extras;->flags(Landroid/app/Application;)V\n\n    invoke-static {p0}, Lbare/Extras;->install(Landroid/app/Application;)V\n')
page=d+'/smali/org/chromium/chrome/browser/ntp/NewTabPageLayout.smali'
hook(page,'.method public final onFinishInflate()V','Landroid/view/View;->onFinishInflate()V\n',
 '\n    invoke-static {p0}, Lbare/Extras;->page(Landroid/view/View;)V\n')
# the tab strip switch: tablet or not, and the tablet layouts with it
form=d+'/smali/org/chromium/ui/base/DeviceFormFactor.smali'
s=open(form).read()
def patch(signature,anchor,code):
    global s; a=s.index(signature); i=s.index(anchor,a); assert i<s.index('.end method',a); i+=len(anchor)
    s=s[:i]+code+s[i:]
patch('.method public static a(Landroid/content/Context;)I','.locals 1\n','')
a=s.index('.method public static a(Landroid/content/Context;)I'); b=s.index('.end method',a); m=s[a:b]
assert m.count('    return p0\n')==1
s=s[:a]+m.replace('    return p0\n','''    invoke-static {v0, p0}, Lbare/Extras;->bucket(Landroid/content/Context;I)I

    move-result p0

    return p0
''').replace('invoke-virtual {p0}, Landroid/content/Context;->getResources()',
 'move-object v0, p0\n\n    invoke-virtual {v0}, Landroid/content/Context;->getResources()').replace('.locals 1','.locals 2').replace('const v0, 0x7f0c0045','const v1, 0x7f0c0045').replace('{p0, v0}, Landroid/content/res/Resources;->getInteger','{p0, v1}, Landroid/content/res/Resources;->getInteger')+s[b:]
a=s.index('.method public static c(Lorg/chromium/ui/base/WindowAndroid;)Z'); b=s.index('.end method',a); m=s[a:b]
x='    :goto_0\n    const/4 v1, 0x2\n'
m=re.sub(r'    :goto_0\n(?=(?:\s|\.line \d+)*const/4 v1, 0x2)','''    :goto_0
    sget-object v1, Lh14;->a:Landroid/content/Context;

    invoke-static {v1, p0}, Lbare/Extras;->bucket(Landroid/content/Context;I)I

    move-result p0

''',m,1); assert 'bucket' in m
s=s[:a]+m+s[b:]
open(form,'w').write(s); os.rename(form,d+'/smali_classes3/DeviceFormFactor.smali')
base=d+'/smali/w33.smali'; s=open(base).read()
sig='O0(Landroid/content/Context;Landroid/content/res/Configuration;)Z'
assert s.count('.method public '+sig)==1
s=s.replace('.method public '+sig,'.method public O0bare'+sig[2:],1)+'''
.method public '''+sig+'''
    .locals 2

    invoke-virtual {p0, p1, p2}, Lw33;->O0bare(Landroid/content/Context;Landroid/content/res/Configuration;)Z

    move-result v0

    invoke-static {p1, p2}, Lbare/Extras;->configure(Landroid/content/Context;Landroid/content/res/Configuration;)Z

    move-result v1

    or-int/2addr v0, v1

    return v0
.end method
'''
open(base,'w').write(s); os.rename(base,d+'/smali_classes3/w33.smali')
print('extras: ok')
