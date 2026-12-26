#!/usr/bin/env python3
"""AMOLED: the dark greys that are written into the code, which the resource patch cannot reach."""
import sys,re,os
d=sys.argv[1]
n=0
for name in 'bp4 hg hm1 jm1 k71 pg s71 vf4 vgh vtg w19 wg zfd'.split():
    paths=[f'{d}/{x}/{name}.smali' for x in ('smali','smali_classes2','smali_classes3')]
    path=next(p for p in paths if os.path.exists(p))
    def black(m):
        global n
        v=(-int(m[2],16))&0xffffffff
        r,g,b=(v>>16)&255,(v>>8)&255,v&255
        if v>>24==0xff and max(r,g,b)<=0x32 and max(r,g,b)-min(r,g,b)<=14 and max(r,g,b)>0:
            n+=1
            return m[1]+'-0x1000000'
        return m[0]
    s=open(path,encoding='utf-8').read()
    s=re.sub(r'(const(?:/high16)? [vp]\d+, )-0x([0-9a-f]{6,7})\b',black,s)
    open(path,'w',encoding='utf-8').write(s)
assert n>10,n
print('greys:',n)
