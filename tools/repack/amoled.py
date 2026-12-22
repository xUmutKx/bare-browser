#!/usr/bin/env python3
# Bare. Turn dark greys into true black in an apktool -r decoded APK.
import sys,os,re,glob,struct,gzip,brotli
d,fw=sys.argv[1],sys.argv[2]
LIMIT=0x3b          # brightest channel still counted as "dark grey"
def dark(r,g,b): return max(r,g,b)<=LIMIT and max(r,g,b)-min(r,g,b)<=12 and max(r,g,b)>0
# framework colours that are dark surfaces (dynamic colour on Android 12+)
FW=set()
for m in re.finditer(r'type="color" name="(system_[a-z0-9_]+)" id="(0x[0-9a-f]+)"',open(fw).read()):
    n=m.group(1)
    if re.fullmatch(r'system_neutral[12]_(800|900)',n) or (n.endswith('_dark') and re.match(r'system_(surface|background)',n)):
        FW.add(int(m.group(2),16))

def patch_value(b,o,count):
    size,_,typ,data=struct.unpack_from('<HBBI',b,o)
    if 0x1c<=typ<=0x1f and data>>24==0xff and dark((data>>16)&255,(data>>8)&255,data&255):
        struct.pack_into('<I',b,o+4,0xff000000); count['literal']+=1
    elif typ==0x01 and data in FW:
        struct.pack_into('<BI',b,o+3,0x1c,0xff000000); count['dynamic']+=1

def arsc(path,count):
    b=bytearray(open(path,'rb').read())
    def walk(o,end):
        while o<end:
            t,hs,size=struct.unpack_from('<HHI',b,o)
            if t==0x0002: walk(o+hs,o+size)
            elif t==0x0200: walk(o+hs,o+size)
            elif t==0x0201: typechunk(o,hs,size)
            o+=size
    def typechunk(o,hs,size):
        _,flags,_,n,start=struct.unpack_from('<BBHII',b,o+8)
        offs=[]
        for i in range(n):
            if flags&1: offs.append(struct.unpack_from('<H',b,o+hs+4*i+2)[0]*4)
            elif flags&2:
                v=struct.unpack_from('<H',b,o+hs+2*i)[0]
                if v!=0xffff: offs.append(v*4)
            else:
                v=struct.unpack_from('<I',b,o+hs+4*i)[0]
                if v!=0xffffffff: offs.append(v)
        for off in set(offs):
            e=o+start+off
            esize,eflags=struct.unpack_from('<HH',b,e)
            if eflags&8:      # compact entry: type in the high byte of flags
                typ=eflags>>8; data=struct.unpack_from('<I',b,e+4)[0]
                if 0x1c<=typ<=0x1f and data>>24==0xff and dark((data>>16)&255,(data>>8)&255,data&255):
                    struct.pack_into('<I',b,e+4,0xff000000); count['literal']+=1
                elif typ==0x01 and data in FW:
                    struct.pack_into('<H',b,e+2,(eflags&255)|0x1c00); struct.pack_into('<I',b,e+4,0xff000000); count['dynamic']+=1
            elif eflags&1:    # style / array
                parent,c=struct.unpack_from('<II',b,e+8)
                for k in range(c): patch_value(b,e+esize+12*k+4,count)
            else: patch_value(b,e+esize,count)
    walk(0,len(b))
    open(path,'wb').write(b)

def binxml(path,count):
    b=bytearray(open(path,'rb').read())
    if b[:4]!=b'\x03\x00\x08\x00': return
    o=8
    while o<len(b):
        t,hs,size=struct.unpack_from('<HHI',b,o)
        if t==0x0102:
            ext=o+hs; astart,asize,c=struct.unpack_from('<HHH',b,ext+8)
            for i in range(c): patch_value(b,ext+astart+i*asize+12,count)
        o+=size
    open(path,'wb').write(b)

def css(text,count):
    def hexsub(m):
        h=m.group(1)
        if dark(int(h[0:2],16),int(h[2:4],16),int(h[4:6],16)): count['web']+=1; return '#000000'
        return m.group(0)
    text=re.sub(r'#([0-9a-fA-F]{6})(?![0-9a-zA-Z_-])',hexsub,text)
    def rgbsub(m):
        if dark(int(m.group(2)),int(m.group(3)),int(m.group(4))): count['web']+=1; return m.group(1)+'0, 0, 0'
        return m.group(0)
    text=re.sub(r'(rgba?\(\s*)(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})',rgbsub,text)
    # --google-grey-900-rgb: 32, 33, 36;
    text=re.sub(r'(-rgb:\s*)(\d{1,3}),\s*(\d{1,3}),\s*(\d{1,3})(?=\s*;)',rgbsub,text)
    # space-separated form used by the DevTools tokens: rgb(31 31 31 / 100%)
    def rgbsp(m):
        if dark(int(m.group(2)),int(m.group(3)),int(m.group(4))): count['web']+=1; return m.group(1)+'0 0 0'
        return m.group(0)
    text=re.sub(r'(rgba?\(\s*)(\d{1,3}) +(\d{1,3}) +(\d{1,3})(?=\s*[/)])',rgbsp,text)
    # 4% white sheets laid over a black page read as grey (chrome://flags list)
    text,k=re.subn(r'(background(?:-color)?:\s*)rgba\(255,\s*255,\s*255,\s*0?\.04\)',r'\1transparent',text)
    count['web']+=k
    # DevTools: dark unless the user picks otherwise, and black surfaces when dark
    theme='name:"ui-theme",type:r.Settings.SettingType.ENUM,defaultValue:"systemPreferred"'
    if theme in text:
        text=text.replace(theme,theme.replace('"systemPreferred"','"dark"')); count['devtools']+=1
    if '--sys-color-cdt-base-container:' in text and '&.theme-with-dark-background' in text:
        names=['surface','base-container','base-container-elevated','cdt-base-container','surface1','surface2','surface3','surface4','surface5']
        text+='\n:root.theme-with-dark-background{'+''.join(f'--sys-color-{n}:#000000!important;' for n in names)+'}\n'
        count['devtools']+=1
    # DevTools: dark whatever the stored setting says, black from the first frame, and let a
    # long press on console or source text select it instead of opening the DevTools menu
    pick='this.#o=t?s:this.setting.get()'
    if pick in text:
        text=text.replace(pick,'this.#o=o?s:"dark"')
        text+=('\ndocument.addEventListener("contextmenu",e=>{if(e.composedPath().some(n=>n.classList&&'
               '["console-message-wrapper","cm-content"].some(c=>n.classList.contains(c))))e.stopImmediatePropagation()},true);\n')
        count['devtools']+=1
    if '<title>DevTools</title>' in text:
        text,k=re.subn(r'<style>.*?</style>','<style>:root{color-scheme:dark}html,body{background:#000}</style>',text,1,re.S)
        count['devtools']+=k
    # built-in games: black only while the dark theme is on, the original look in light
    DARK="matchMedia('(prefers-color-scheme: dark)').matches"
    if "const SKY = '#8fd3ff';" in text:
        for name,light,dk in [('INK','#0d0b1a','#e0e0e0'),('SKY','#8fd3ff','#000000'),('GRASS','#3b9b4a','#000000'),
                              ('GRASS_TOP','#2b7a37','#222222'),('PANEL','#e9f7ff','#000000')]:
            old=f"const {name} = '{light}';"; assert old in text,old
            text=text.replace(old,f"const {name} = {DARK} ? '{dk}' : '{light}';")
        for old,new in [("{a: INK, b: '#fff'",f"{{a: INK, b: {DARK} ? '#777777' : '#fff'"),
                        ("a: '#3d5af1', b: '#7db8fa'",f"a: {DARK} ? '#ffffff' : '#3d5af1', b: {DARK} ? '#bebebe' : '#7db8fa'")]:
            text=text.replace(old,new)
        count['games']+=1
    if 'kit.SKY' in text:
        for tail in ('for(const cl of clouds)','const cspan'):
            text=text.replace("g.fillStyle='#fff';"+tail,f"g.fillStyle={DARK}?'#222222':'#fff';"+tail)
        if "'#b5e5f5'" in text:
            for old,dk in [('#b5e5f5','#000000'),('#f6f0bd','#333333'),('#7ca3b1','#111111'),('#3b9b4a','#000000'),
                           ('#348c43','#000000'),('#555761','#141414'),('#62636c','#191919'),('#f6eee7','#777777'),
                           ('#e26e66','#8a3a36'),('#f6ebc1','#666666')]:
                text=text.replace("'"+old+"'",f"({DARK}?'{dk}':'{old}')")
            count['games']+=1
    if '--bg-sky: #8fd3ff' in text:
        text+=('\n@media (prefers-color-scheme: dark){.bare-games,.bare-games-full{--bg-ink:#e0e0e0;--bg-sky:#000;'
               '--bg-grass:#000;--bg-grass-top:#222;--bg-panel:#000}.bare-games,.bare-games-card,.bg-panel,'
               '.bare-games-full .bg-icon-btn{border-color:#333!important}.bare-games-full::backdrop{background:#000}}\n')
        count['games']+=1
    if text.strip().startswith('html{') and '#8fd3ff' in text:
        text+='\n@media (prefers-color-scheme: dark){html{background:#000}}\n'; count['games']+=1
    meta='<meta name="theme-color" content="#8fd3ff">'
    if meta in text:
        text=text.replace('<meta name="color-scheme" content="light">','<meta name="color-scheme" content="light dark">')
        text=text.replace(meta,'<meta name="theme-color" content="#8fd3ff" media="(prefers-color-scheme: light)">'
                               '<meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">')
        count['games']+=1
    return text

def pak(path,count):
    b=open(path,'rb').read()
    ver,enc,n,na=struct.unpack_from('<IB3xHH',b,0); assert ver==5,ver
    ent=[struct.unpack_from('<HI',b,12+6*i) for i in range(n+1)]
    ali=b[12+6*(n+1):12+6*(n+1)+4*na]
    blobs=[]
    for i in range(n):
        raw=b[ent[i][1]:ent[i+1][1]]
        kind='gz' if raw[:2]==b'\x1f\x8b' else 'br' if raw[:2]==b'\x1e\x9b' else ''
        try:
            data=gzip.decompress(raw) if kind=='gz' else brotli.decompress(raw[8:]) if kind=='br' else raw
            if b'\0' in data[:4096]: raise ValueError
            s=data.decode('utf-8'); new=css(s,count)
            if new!=s:
                data=new.encode()
                raw=gzip.compress(data,9,mtime=0) if kind=='gz' else raw[:2]+len(data).to_bytes(6,'little')+brotli.compress(data) if kind=='br' else data
        except Exception: pass
        blobs.append(raw)
    off=12+6*(n+1)+4*na; out=bytearray(b[:12])
    for (rid,_),raw in zip(ent,blobs): out+=struct.pack('<HI',rid,off); off+=len(raw)
    out+=struct.pack('<HI',ent[n][0],off)+ali+b''.join(blobs)
    open(path,'wb').write(out)

c=dict(literal=0,dynamic=0,web=0,devtools=0,games=0)
arsc(d+'/resources.arsc',c); print('arsc',c)
for x in glob.glob(d+'/res/**/*.xml',recursive=True): binxml(x,c)
print('+xml',c)
for x in glob.glob(d+'/assets/*.pak*')+glob.glob(d+'/assets/locales/*.pak'): pak(x,c)
print('+pak',c)
