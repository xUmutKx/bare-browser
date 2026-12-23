#!/usr/bin/env python3
# Bare. White logo on true black: launcher icon and the leaves of the new tab and
# opening animations, in an apktool -r decoded APK.
# Usage: icon.py <decoded dir> <fully decoded res dir> <original apk>
import sys,os,io,re,glob,hashlib,struct,zipfile,functools
import numpy as np
from scipy.ndimage import distance_transform_edt as edt
from PIL import Image,ImageDraw
d,full,apk=sys.argv[1:]
z=zipfile.ZipFile(apk)
byhash={}
for n in z.namelist():
    if n.startswith('res/'): byhash.setdefault(hashlib.md5(z.read(n)).hexdigest(),[]).append(n)
done=0
# upper leaf white, lower leaf very light grey so the two read apart
UPPER,LOWER=255,0xbe
def paths():
    """The two leaves from leaves.svg (absolute M, C and Z only), as (fill, points)."""
    svg=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'leaves.svg')).read()
    out=[]
    for fill,d in re.findall(r'<path fill="#([0-9a-f]{6})" d="([^"]+)"',svg):
        n=[float(v) for v in re.findall(r'-?[0-9.]+',d)]
        pts=[(n[0],n[1])]
        for i in range(2,len(n),6):
            p=[pts[-1]]+[(n[i+k],n[i+k+1]) for k in (0,2,4)]
            for t in (j/48 for j in range(1,49)):
                w=((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3)
                pts.append(tuple(sum(w[k]*p[k][c] for k in range(4)) for c in (0,1)))
        out.append((int(fill[:2],16),pts))
    assert len(out)==2
    return out

def render(w):
    """The leaves as a smooth w x w image on transparency, drawn 4x larger and scaled down."""
    big=Image.new('L',(w*4,w*4),0); grey=Image.new('L',(w*4,w*4),UPPER)
    for fill,pts in paths():
        q=[(x*w*4/432,y*w*4/432) for x,y in pts]
        ImageDraw.Draw(big).polygon(q,fill=255)
        ImageDraw.Draw(grey).polygon(q,fill=fill,outline=fill,width=8)
    g=grey.resize((w,w),Image.LANCZOS)
    return Image.merge('RGBA',[g,g,g,big.resize((w,w),Image.LANCZOS)])

# The launcher icon is the line version of the leaves, like the rest of a line icon pack: the lower
# leaf whole, the upper one stopping short of it. Sizes are fractions of the visible tile.
STROKE,GAP,SPAN=0.056,0.040,0.64
@functools.lru_cache(maxsize=None)
def lines(w):
    """White outlines on transparency, w x w, the visible tile being the middle two thirds."""
    n=w*4; tile=n*2/3
    shapes=[np.array(pts) for _,pts in paths()]
    every=np.vstack(shapes); lo,hi=every.min(0),every.max(0)
    k=SPAN*tile/max(hi-lo); off=n/2-(lo+hi)/2*k
    def mask(pts):
        im=Image.new('1',(n,n),0); ImageDraw.Draw(im).polygon([tuple(q) for q in pts*k+off],fill=1)
        return np.array(im)
    upper,lower=(mask(p) for p in shapes)
    upper&=edt(~lower)>(STROKE+GAP)*tile
    ring=lambda m: np.where(m,edt(m),edt(~m))<=STROKE*tile/2
    alpha=Image.fromarray(((ring(upper)|ring(lower))*255).astype('uint8')).resize((w,w),Image.LANCZOS)
    out=Image.new('RGBA',(w,w),(255,255,255,0)); out.putalpha(alpha)
    return out

# twice the density's size, so launchers that enlarge the icon stay sharp
def foreground(f):
    return lines(Image.open(f).width*2).copy()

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

# the favicon of Bare's own pages: 16dp bitmaps of the blue logo, now bare-favicon.svg at three
# times the pixels so it stays sharp where it is shown larger
for name,px,mono in (('HwT',16,0),('ain',24,0),('HUi',32,0),('fS-',48,0),('WoU',16,1),('_-r',24,1),('08r',32,1),('GE0',48,1)):
    old=Image.open(io.BytesIO(z.read('res/'+name))); assert old.size==(px,px),(name,old.size)
    w=px*3; big=w*4
    r=render(round(big*432/260)); k=r.width/432
    mark=r.crop((round(85*k),round(86*k),round(85*k)+big,round(86*k)+big))
    if mono:
        out=Image.new('RGBA',(big,big),(255,255,255,0)); out.putalpha(mark.getchannel('A'))
    else:
        out=Image.new('RGBA',(big,big),(0,0,0,0))
        ImageDraw.Draw(out).rounded_rectangle((0,0,big-1,big-1),radius=big*58//260,fill=(0,0,0,255))
        out.alpha_composite(mark)
    out.resize((w,w),Image.LANCZOS).save(os.path.join(d,'res',name),
        'WEBP' if z.read('res/'+name)[:4]==b'RIFF' else 'PNG',lossless=True); done+=1

# the animated leaves are two blue gradients in binary XML: upper leaf white, lower light grey
GRADIENTS={0xffffffff:'2b3cea 2d41ef 3250f3 385ef4 3f70f5 4987f6 529bf6 5aacf7 65bbf8 73cdfa',
           0xffbebebe:'3e6cf3 437af5 4a8af6 5196f7 56a0f6 5ea8f7 65b2f7 6db9f8 75c3f8 7fd0fa'}
swap={0xff000000|int(c,16):new for new,cs in GRADIENTS.items() for c in cs.split()}
leaf=0
for f in glob.glob(d+'/res/**/*.xml',recursive=True):
    x=bytearray(open(f,'rb').read())
    if x[:4]!=b'\x03\x00\x08\x00': continue
    o=8; n=0
    while o<len(x):
        t,hs,size=struct.unpack_from('<HHI',x,o)
        if t==0x0102:
            ext=o+hs; astart,asize,c=struct.unpack_from('<HHH',x,ext+8)
            for i in range(c):
                at=ext+astart+i*asize+12; typ=x[at+3]; val=struct.unpack_from('<I',x,at+4)[0]
                if 0x1c<=typ<=0x1f and val in swap: struct.pack_into('<I',x,at+4,swap[val]); n+=1
        o+=size
    if n: open(f,'wb').write(x); leaf+=n
assert leaf>=20,leaf
print('leaf colours',leaf)

# the logo on the new tab and welcome screens is drawn by code from these colour arrays
p=d+'/smali/py0.smali'; t=open(p).read()
def flat(t,label,colour):
    a=t.index('    :'+label+'\n    .array-data 4\n'); b=t.index('    .end array-data',a)
    return t[:a]+'    :%s\n    .array-data 4\n'%label+'        %s\n'%colour*10+t[b:]
WHITE,GREY='-0x1','-0x414142'
t=flat(t,'array_1',WHITE); t=flat(t,'array_2',GREY)
for reg,old,new in (('I',('-0x59371a','-0x9a8451'),WHITE),('J',('-0x998147','-0x4e2b14'),GREY)):
    for v,o in zip(('v0','v1'),old):
        x=f'const {v}, {o}\n'; assert t.count(x)==1,x; t=t.replace(x,f'const {v}, {new}\n')
open(p,'w').write(t)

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
