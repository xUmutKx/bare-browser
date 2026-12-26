#!/usr/bin/env python3
# Bare. White logo on true black: launcher icon and the leaves of the new tab and
# opening animations, in an apktool -r decoded APK.
# Usage: icon.py <decoded dir> <fully decoded res dir> <original apk>
import sys,os,io,re,glob,hashlib,struct,zipfile,functools,json
import numpy as np
import axml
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
LINES=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lines.json')))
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
def lines(w,stroke=STROKE,gap=GAP):
    """White outlines on transparency, w x w, the visible tile being the middle two thirds."""
    n=w*4; tile=n*2/3
    shapes=[np.array(pts) for _,pts in paths()]
    every=np.vstack(shapes); lo,hi=every.min(0),every.max(0)
    k=SPAN*tile/max(hi-lo); off=n/2-(lo+hi)/2*k
    def mask(pts):
        im=Image.new('1',(n,n),0); ImageDraw.Draw(im).polygon([tuple(q) for q in pts*k+off],fill=1)
        return np.array(im)
    upper,lower=(mask(p) for p in shapes)
    upper&=edt(~lower)>(stroke+gap)*tile
    ring=lambda m: np.where(m,edt(m),edt(~m))<=stroke*tile/2
    alpha=Image.fromarray(((ring(upper)|ring(lower))*255).astype('uint8')).resize((w,w),Image.LANCZOS)
    out=Image.new('RGBA',(w,w),(255,255,255,0)); out.putalpha(alpha)
    return out

def mark(w):
    """The line mark filling a w x w tile; small ones get a heavier line so it does not fade."""
    heavy=max(1.0,(64/w)**0.5)
    big=lines(w*3//2 if w>64 else w*6,STROKE*heavy,GAP*heavy)
    k=big.width//6
    return big.crop((k,k,big.width-k,big.height-k)).resize((w,w),Image.LANCZOS)

# twice the density's size, so launchers that enlarge the icon stay sharp
def foreground(f):
    return lines(Image.open(f).width*2).copy()

for f in glob.glob(full+'/mipmap-*dpi/bare_icon_v5*'):
    name=os.path.basename(f).split('.')[0]
    if f.endswith('.xml') or name.endswith(('_monochrome','_foreground')): continue
    # legacy icon, which file managers and installers show: true black right to the edge of a
    # smooth squircle (plate.png) or circle, 768px at every density so enlarging it stays sharp
    old=Image.open(f); w=768
    if name.endswith('_round'):
        shape=Image.new('L',(w*4,w*4),0); ImageDraw.Draw(shape).ellipse((0,0,w*4-1,w*4-1),fill=255)
    else: shape=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'plate.png'))
    out=Image.new('RGBA',(w,w),(0,0,0,255)); out.alpha_composite(mark(w)); out.putalpha(shape.resize((w,w),Image.LANCZOS))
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
plate_art=foreground(glob.glob(full+'/mipmap-xxxhdpi/bare_icon_v5_foreground*')[0])
for f in glob.glob(full+'/mipmap-*dpi/*app_icon*'):
    name=os.path.basename(f).split('.')[0]; w=Image.open(f).width
    if name=='layered_app_icon_background': out=Image.new('RGBA',(w,w),(0,0,0,255))
    elif name=='layered_app_icon_monochrome': continue
    elif name=='layered_app_icon': out=plate_art.resize((w,w),Image.LANCZOS)
    else:
        k=plate_art.width//6; out=Image.new('RGBA',(w,w),(0,0,0,255))
        out.alpha_composite(plate_art.crop((k,k,plate_art.width-k,plate_art.height-k)).resize((w,w),Image.LANCZOS))
    put(f,out)

# the favicon of Bare's own pages: 16dp bitmaps of the blue logo, now bare-favicon.svg at three
# times the pixels so it stays sharp where it is shown larger
for name,px,mono in (('HwT',16,0),('ain',24,0),('HUi',32,0),('fS-',48,0),('WoU',16,1),('_-r',24,1),('08r',32,1),('GE0',48,1)):
    old=Image.open(io.BytesIO(z.read('res/'+name))); assert old.size==(px,px),(name,old.size)
    w=px*3; big=w*4
    art=mark(big)
    if mono: out=art
    else:
        out=Image.new('RGBA',(big,big),(0,0,0,0))
        ImageDraw.Draw(out).rounded_rectangle((0,0,big-1,big-1),radius=big*58//260,fill=(0,0,0,255))
        out.alpha_composite(art)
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
p=d+'/smali/y01.smali'; t=open(p).read()
def flat(t,label,colour):
    a=t.index('    :'+label+'\n    .array-data 4\n'); b=t.index('    .end array-data',a)
    return t[:a]+'    :%s\n    .array-data 4\n'%label+'        %s\n'%colour*10+t[b:]
WHITE,GREY='-0x1','-0x414142'
t=flat(t,'array_1',WHITE); t=flat(t,'array_2',WHITE)
old=re.findall(r'const-string v0, "(M [^"]+)"',t); assert len(old)==2
# the outlines reach further out than the filled leaves did and the animation moves them up and
# down: shrink them about the middle so the top is never cut off
def fit(path,k=0.86): return re.sub(r'[0-9]+(?:\.[0-9]+)?',lambda m:'%.1f'%(512+(float(m[0])-512)*k),path)
for a,b in zip(old,(LINES['upper'],LINES['lower'])):
    t=t.replace('"%s"'%a,'"%s"'%fit(b))
for reg,old,new in (('I',('-0x59371a','-0x9a8451'),WHITE),('J',('-0x998147','-0x4e2b14'),WHITE)):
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

# --- a binary XML writer, just enough for a one-path vector drawable ---
def vector_xml(dp,viewport,path):
    attrs=['height','width','viewportWidth','viewportHeight','fillColor','pathData']
    ids=[0x01010155,0x01010159,0x01010402,0x01010403,0x01010404,0x01010405]
    strs=attrs+['android','http://schemas.android.com/apk/res/android','vector','path',path]
    pool=axml.write_pool(strs,0)
    def chunk(t,body): return struct.pack('<HHI',t,16,16+len(body))+struct.pack('<II',1,0xffffffff)+body
    def start(name,a):
        body=struct.pack('<IIHHHHHH',0xffffffff,strs.index(name),20,20,len(a),0,0,0)
        for n,raw,typ,val in a: body+=struct.pack('<IIIHBBI',7,n,raw,8,0,typ,val)      # 7: the android namespace
        return chunk(0x0102,body)
    def end(name): return chunk(0x0103,struct.pack('<II',0xffffffff,strs.index(name)))
    f=lambda v: struct.unpack('<I',struct.pack('<f',v))[0]
    size=(dp<<8)|1; p=strs.index(path)
    body=(pool+struct.pack('<HHI',0x0180,8,8+4*len(ids))+struct.pack('<%dI'%len(ids),*ids)
          +chunk(0x0100,struct.pack('<II',6,7))
          +start('vector',[(0,0xffffffff,5,size),(1,0xffffffff,5,size),(2,0xffffffff,4,f(viewport)),(3,0xffffffff,4,f(viewport))])
          +start('path',[(4,0xffffffff,0x1c,0xffffffff),(5,p,3,p)])
          +end('path')+end('vector')+chunk(0x0101,struct.pack('<II',6,7)))
    return struct.pack('<HHI',0x0003,8,8+len(body))+body

def repoint(arsc,old,new):
    """Point the resource table's file paths in `old` at `new`, appending it to the string pool."""
    b=bytearray(arsc); o=12
    t,hs,size,n,nstyles,flags,sstart,ystart=struct.unpack_from('<HHIIIIII',b,o); assert t==1
    u8=bool(flags&0x100)
    def text(i):
        p=o+sstart+struct.unpack_from('<I',b,o+hs+4*i)[0]
        if u8:
            p+=2 if b[p]&0x80 else 1
            l=b[p]
            if l&0x80: l=((l&0x7f)<<8)|b[p+1]; p+=1
            return bytes(b[p+1:p+1+l]).decode('utf-8','replace')
        l=struct.unpack_from('<H',b,p)[0]; return bytes(b[p+2:p+2+2*l]).decode('utf-16le','replace')
    hit=[i for i in range(n) if text(i) in old]; assert len(hit)==len(old),(len(hit),len(old))
    e=new.encode(); assert len(e)<128
    item=bytes([len(e),len(e)])+e+b'\0' if u8 else struct.pack('<H',len(e))+new.encode('utf-16le')+b'\0\0'
    item+=b'\0'*(-len(item)%4)
    end=ystart if nstyles else size          # end of the string data, within the chunk
    for i in hit: struct.pack_into('<I',b,o+hs+4*i,end-sstart)
    b[o+end:o+end]=item
    struct.pack_into('<I',b,o+4,size+len(item))
    if nstyles: struct.pack_into('<I',b,o+24,ystart+len(item))
    struct.pack_into('<I',b,4,len(b))
    return bytes(b)

# launcher, splash and themed icon: one vector, sharp at any size
old=set()
for f in glob.glob(full+'/mipmap-*dpi/bare_icon_v5_*'):
    if not os.path.basename(f).startswith(('bare_icon_v5_foreground','bare_icon_v5_monochrome')): continue
    names=byhash[hashlib.md5(open(f,'rb').read()).hexdigest()]; old.update(names)
open(os.path.join(d,'res','bare_fg.xml'),'wb').write(vector_xml(108,432.0,LINES['icon']))
p=d+'/resources.arsc'; a=open(p,'rb').read()
open(p,'wb').write(repoint(a,old,'res/bare_fg.xml'))

# what was still Chromium blue: its logo becomes the leaves, flat blue symbols become white
def save(name,img):
    img.save(os.path.join(d,name),'WEBP' if z.read(name)[:4]==b'RIFF' else 'PNG',lossless=True)
swirls=('res/juT','res/9cP','res/0wS','res/AO8')
for name in swirls:
    save(name,mark(Image.open(io.BytesIO(z.read(name))).width))
# one-colour silhouettes of the filled leaves (themed and notification icons) become lines as well
def silhouette(img):
    al=np.array(img)[...,3]>128
    ys,xs=np.nonzero(al)
    if len(ys)<50: return None
    box=(int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1)
    cut=Image.fromarray(al[box[1]:box[3],box[0]:box[2]].astype('uint8')*255).resize((48,48))
    return box,np.array(cut)>127,(box[2]-box[0])/(box[3]-box[1])
_,shape,ratio=silhouette(render(432))
traced=0
for name in z.namelist():
    if not name.startswith('res/') or name in swirls or z.read(name)[:4] not in (b'\x89PNG',b'RIFF'): continue
    im=Image.open(io.BytesIO(z.read(name))).convert('RGBA')
    if not 16<=im.width<=600: continue
    got=silhouette(im)
    if not got: continue
    box,m,r=got
    px=np.array(im); px=px[px[...,3]>128][:,:3].astype(int)
    if abs(r-ratio)>0.15 or (m&shape).sum()/(m|shape).sum()<0.82 or px.std(0).max()>12: continue
    w=max(im.width,im.height); art=mark(w*2)
    art=art.crop(art.getbbox()).resize((box[2]-box[0],box[3]-box[1]),Image.LANCZOS)
    out=Image.new('RGBA',im.size,(0,0,0,0))
    solid=Image.new('RGBA',art.size,tuple(int(v) for v in px.mean(0))+(0,)); solid.putalpha(art.getchannel('A'))
    out.paste(solid,box[:2]); save(name,out); traced+=1
print('silhouettes traced',traced)

# the two vector copies of the logo (storage screen)
old_paths={}
for name in z.namelist():
    b=z.read(name)
    if not name.startswith('res/') or b[:4]!=b'\x03\x00\x08\x00' or b'M\x00 \x002\x003\x005\x00' not in b and b'M 235.0 840.7' not in b: continue
    strs,flags,size=axml.read_pool(b,8)
    for i,v in enumerate(strs):
        if v.startswith('M 235.0 840.7 C 199.5'): strs[i]=LINES['upper']
        elif v.startswith('M 235.0 840.7 C 255.8'): strs[i]=LINES['lower']
        else: continue
        old_paths[name]=1
    body=axml.write_pool(strs,flags)+open(os.path.join(d,name),'rb').read()[8+size:]
    open(os.path.join(d,name),'wb').write(struct.pack('<HHI',3,8,8+len(body))+body)
assert len(old_paths)>=2,old_paths

white=0
for name in z.namelist():
    if not name.startswith('res/') or name in swirls or name.endswith('.9.png') or z.read(name)[:4] not in (b'\x89PNG',b'RIFF'): continue
    im=Image.open(io.BytesIO(z.read(name))).convert('RGBA')
    if not 16<=im.width<=600 or abs(im.width-im.height)>2: continue
    a=np.array(im); px=a[a[...,3]>128][:,:3].astype(int)
    if len(px)<im.width*im.height//12: continue
    blue=((px[:,2]>190)&(px[:,0]<130)&(px[:,2]-px[:,0]>100)).mean()
    if blue<0.9: continue
    a[...,:3]=255; save(name,Image.fromarray(a)); white+=1
print('whitened blue symbols',white)

# download message: its arrow and check mark in the text colour instead of the accent colour. The
# two drawables are the only files that use the colour 0x7f070282.
done_xml=0
for name in z.namelist():
    if not name.startswith('res/') or z.read(name)[:4]!=b'\x03\x00\x08\x00': continue
    x=bytearray(z.read(name))
    if struct.pack('<HBBI',8,0,1,0x7f070282) not in x: continue
    o=8
    while o<len(x):
        t,hs,size=struct.unpack_from('<HHI',x,o)
        if t==0x0102:
            ext=o+hs; astart,asize,c=struct.unpack_from('<HHH',x,ext+8)
            for i in range(c):
                at=ext+astart+i*asize+12; typ=x[at+3]; val=struct.unpack_from('<I',x,at+4)[0]
                if typ==1 and val==0x7f070282: x[at+3]=0x1c; struct.pack_into('<I',x,at+4,0x33808080)
                elif typ==2 and val==0x7f050178: struct.pack_into('<I',x,at+4,0x01010036)
        o+=size
    open(os.path.join(d,name),'wb').write(x); done_xml+=1
assert done_xml==2,done_xml
