#!/usr/bin/env python3
# Bare. White logo on true black for the default launcher icon in an apktool -r decoded APK.
# Usage: icon.py <decoded dir> <fully decoded res dir> <original apk>
import sys,os,io,glob,hashlib,struct,zipfile
from PIL import Image
import numpy as np
from scipy import ndimage
d,full,apk=sys.argv[1:]
z=zipfile.ZipFile(apk)
byhash={}
for n in z.namelist():
    if n.startswith('res/'): byhash.setdefault(hashlib.md5(z.read(n)).hexdigest(),[]).append(n)
done=0
# upper leaf white, lower leaf very light grey so the two read apart
UPPER,LOWER=255,0xbe
def leaves(size):
    """Which pixels belong to the lower leaf, from the two separate shapes of the monochrome icon."""
    a=np.array(Image.open(glob.glob(full+'/mipmap-xxxhdpi/bare_icon_v5_monochrome*')[0]).convert('RGBA').getchannel('A'))
    lab,n=ndimage.label(a>100)
    big=sorted(range(1,n+1),key=lambda i:-(lab==i).sum())[:2]
    assert len(big)==2
    low=max(big,key=lambda i:ndimage.center_of_mass(lab==i)[0])
    up=big[0] if big[1]==low else big[1]
    near=ndimage.distance_transform_edt(lab!=low)<ndimage.distance_transform_edt(lab!=up)
    return np.array(Image.fromarray(near).resize(size,Image.NEAREST))

def foreground(f):
    im=Image.open(f).convert('RGBA'); g=np.where(leaves(im.size),LOWER,UPPER).astype('uint8')
    return Image.merge('RGBA',[Image.fromarray(g)]*3+[im.getchannel('A')])

for f in glob.glob(full+'/mipmap-*dpi/bare_icon_v5*'):
    name=os.path.basename(f).split('.')[0]
    if f.endswith('.xml') or name.endswith('_monochrome'): continue
    if name.endswith('_foreground'):
        out=foreground(f)
    else:
        # legacy square/round icon: the same leaves (adaptive centre two thirds) on a black plate
        plate=Image.open(f).convert('RGBA'); w=plate.width
        fg=foreground(f.replace('_round','').replace('bare_icon_v5','bare_icon_v5_foreground'))
        k=fg.width//6; fg=fg.crop((k,k,fg.width-k,fg.height-k)).resize((w,w),Image.LANCZOS)
        black=Image.new('RGBA',(w,w),(0,0,0,255)); black.alpha_composite(fg)
        out=black; out.putalpha(plate.getchannel('A'))
    buf=io.BytesIO()
    out.save(buf,'WEBP' if open(f,'rb').read(4)==b'RIFF' else 'PNG',lossless=True)
    for n in byhash[hashlib.md5(open(f,'rb').read()).hexdigest()]:
        open(os.path.join(d,n),'wb').write(buf.getvalue()); done+=1

# leftover Chromium icons (about, shortcuts, older launchers) get the same mark
def put(src,img):
    global done
    buf=io.BytesIO(); img.save(buf,'WEBP' if open(src,'rb').read(4)==b'RIFF' else 'PNG',lossless=True)
    for n in byhash.get(hashlib.md5(open(src,'rb').read()).hexdigest(),[]):
        open(os.path.join(d,n),'wb').write(buf.getvalue()); done+=1
mark=foreground(glob.glob(full+'/mipmap-xxxhdpi/bare_icon_v5_foreground*')[0])
for f in glob.glob(full+'/mipmap-*dpi/*app_icon*'):
    name=os.path.basename(f).split('.')[0]; w=Image.open(f).width
    if name=='layered_app_icon_background': out=Image.new('RGBA',(w,w),(0,0,0,255))
    elif name=='layered_app_icon_monochrome': continue
    elif name=='layered_app_icon': out=mark.resize((w,w),Image.LANCZOS)
    else:
        k=mark.width//6; out=Image.new('RGBA',(w,w),(0,0,0,255))
        out.alpha_composite(mark.crop((k,k,mark.width-k,mark.height-k)).resize((w,w),Image.LANCZOS))
    put(f,out)

# the adaptive icon's background is the colour resource 0x7f07003a (white)
p=d+'/resources.arsc'; b=bytearray(open(p,'rb').read()); hit=0
def walk(o,end,pkg=0):
    global hit
    while o<end:
        t,hs,size=struct.unpack_from('<HHI',b,o)
        if t==0x0002: walk(o+hs,o+size)
        elif t==0x0200: walk(o+hs,o+size,struct.unpack_from('<I',b,o+8)[0])
        elif t==0x0201 and pkg==0x7f and b[o+8]==7:
            flags=b[o+9]; n,start=struct.unpack_from('<II',b,o+12)
            for i in range(n):
                if flags&1:
                    idx,v=struct.unpack_from('<HH',b,o+hs+4*i); v*=4
                elif flags&2:
                    idx=i; v=struct.unpack_from('<H',b,o+hs+2*i)[0]; v=None if v==0xffff else v*4
                else:
                    idx=i; v=struct.unpack_from('<I',b,o+hs+4*i)[0]; v=None if v==0xffffffff else v
                if idx!=0x3a or v is None: continue
                e=o+start+v; eflags=struct.unpack_from('<H',b,e+2)[0]
                at=e+4 if eflags&8 else e+struct.unpack_from('<H',b,e)[0]+4
                struct.pack_into('<I',b,at,0xff000000); hit+=1
        o+=size
walk(0,len(b)); open(p,'wb').write(b)
assert done and hit,(done,hit)
print('icon files',done,'background',hit)
