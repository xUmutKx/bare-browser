#!/usr/bin/env python3
"""Hooks bare.Extras in: app start (lock, tab discarding) and the home page (wallpaper, settings)."""
import sys,os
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
print('extras: ok')
