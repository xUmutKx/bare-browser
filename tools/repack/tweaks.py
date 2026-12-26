#!/usr/bin/env python3
"""Hooks bare.Tweaks in: the address bar's place for "Search" and buttons, and the tab cards' icons."""
import sys,os,glob
d=sys.argv[1]; os.makedirs(d+'/smali_classes3',exist_ok=True)
for cls,call in (('toolbar/top/ToolbarPhone','toolbar'),('tasks/tab_management/TabGridView','card')):
    path,=glob.glob(f'{d}/smali*/org/chromium/chrome/browser/{cls}.smali')
    s=open(path).read()
    a=s.index('.method public final onFinishInflate()V'); i=s.index('\n',s.index('.locals',a))+1
    s=s[:i]+f'\n    invoke-static {{p0}}, Lbare/Tweaks;->{call}(Landroid/view/View;)V\n'+s[i:]
    os.remove(path); open(d+'/smali_classes3/'+os.path.basename(path),'w').write(s)
print('tweaks: ok')
