#!/usr/bin/env python3
"""Turns the tools/repack scripts into the resources of the patch bundle, one set per patch.
Usage: make.py <work dir> <morphe-patches-template checkout>
<work dir> holds: arm32/ and arm64/ (`apktool d -r` of the two 2.3.0 APKs), arm32.apk, chk/ (`apktool d`
of arm32.apk), public.xml (framework), r8.jar with android.jar beside it, cli.jar (morphe-desktop)."""
import os,shutil,subprocess,hashlib,sys,glob,filecmp,struct,re
W,TPL=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2])
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tools','repack')
ORIG=W+'/arm32'; IN=W+'/arm32.apk'
FEATURES={'rename':['rename.py'],'welcome':['welcome_speed.py'],'blackmenu':['black_menu.py'],'captions':['captions.py'],
 'scroll':['scroll_invisible.py'],'backup':['plain.py'],'download':['download_line.py'],'favicons':['download_line.py','favicons.py'],
 'progress':['progress_white.py'],'strip':['strip_icons.py'],'chip':['chip_icon.py'],'menu':['menu_edit.py'],'extras':['extras.py'],'tweaks':['tweaks.py'],'downloads':['downloads.py'],
 'clean':['clean_links.py'],'greys':['download_line.py','favicons.py','greys.py'],'amoled':['amoled.py'],'icon':['icon.py']}
ARGS={'clean_links.py':[W+'/r8.jar',W+'/clout'],'amoled.py':[W+'/public.xml'],'icon.py':[W+'/chk/res',IN]}
def tree(d):
    r={}
    for base,_,fs in os.walk(d):
        for f in fs:
            p=os.path.join(base,f); r[os.path.relpath(p,d)]=p
    return r

# apply every feature to its own copy of the decoded APK
for name,scripts in FEATURES.items():
    d=W+'/work/'+name; shutil.rmtree(d,ignore_errors=True); shutil.copytree(ORIG,d)
    for s in scripts:
        r=subprocess.run(['python3',T+'/'+s,d]+ARGS.get(s,[]),capture_output=True,text=True)
        assert r.returncode==0,(name,s,r.stderr[-2000:])
    print('done',name,flush=True)

# what each one changed
import re,hashlib
def classes(d):
    r={}
    for f in glob.glob(d+'/smali*/**/*.smali',recursive=True):
        s=open(f,encoding='utf-8').read()
        r[re.search(r'^\.class[^\n]* (L[^;\n]+;)',s,re.M)[1]]=(f,hashlib.md5(s.encode()).digest())
    return r
def files(d):
    return {k:v for k,v in tree(d).items() if not re.match(r'(smali|build|original)',k) and k!='apktool.yml'}
oc=classes(ORIG); of=files(ORIG); R={}
for name in FEATURES:
    base=W+'/work/'+{'favicons':'download','greys':'favicons'}[name] if name in ('favicons','greys') else ORIG
    bc=classes(base) if base!=ORIG else oc; bf=files(base) if base!=ORIG else of
    d=W+'/work/'+name; c=classes(d); f=files(d)
    R[name]=({k:v[0] for k,v in c.items() if k not in bc or bc[k][1]!=v[1]},
             {k:v for k,v in f.items() if k not in bf or not filecmp.cmp(v,bf[k],shallow=False)},
             set(k for k in c if k not in bc), set(bc)-set(c), set(bf)-set(f))

# package the changes
P=TPL+'/patches'; RES=P+'/src/main/resources/bare'
shutil.rmtree(RES,ignore_errors=True); os.makedirs(RES)
def smali(paths,out):
    subprocess.run(['java','-cp',W+'/cli.jar','com.android.tools.smali.smali.Main','a','-o',out,*paths],check=True,capture_output=True)
def splices(a,b):
    ops=[];i=j=0;n,m=len(a),len(b)
    while i<n or j<m:
        if i<n and j<m and a[i]==b[j]:
            k=4096
            while k>1 and not (a[i:i+k]==b[j:j+k] and len(a[i:i+k])==k): k//=2
            i+=k;j+=k; continue
        # find where both agree again, with the smallest total skip
        found=None
        for skip in range(1,200000):
            for x,y in ((skip,skip),(0,skip),(skip,0)):
                s=a[i+x:i+x+24]
                if len(s)==24 and s==b[j+y:j+y+24]: found=(x,y); break
            if found: break
        if not found:
            for skip in range(1,65):
                for x in range(skip+1):
                    s=a[i+x:i+x+24]
                    if len(s)==24 and s==b[j+skip-x:j+skip-x+24]: found=(x,skip-x); break
                if found: break
        x,y=found or (n-i,m-j)
        ops.append((i,x,b[j:j+y])); i+=x; j+=y
    merged=[]
    for o,l,d in ops:
        if merged and o-(merged[-1][0]+merged[-1][1])<16:
            po,pl,pd=merged[-1]; merged[-1]=(po,o+l-po,pd+a[po+pl:o]+d)
        else: merged.append((o,l,d))
    return merged
def apply(a,ops):
    out=bytearray(a)
    for o,l,d in reversed(ops): out[o:o+l]=d
    return bytes(out)
of=files(ORIG); touched={}
for name,(cls,fs,new,gone,gf) in R.items():
    assert not gone and not gf,(name,gone,gf)
    mod=[p for k,p in cls.items() if k not in new]; add=[p for k,p in cls.items() if k in new]
    if mod: smali(mod,f'{RES}/{name}.classes')
    if add: smali(add,f'{RES}/{name}.mpe')
    if fs:
        os.makedirs(f'{RES}/{name}'); index=[]
        for n,(rel,p) in enumerate(sorted(fs.items())):
            b=open(p,'rb').read()
            if rel in of and not (rel.startswith('res/') or rel=='AndroidManifest.xml'):
                a=open(of[rel],'rb').read(); ops=splices(a,b); assert apply(a,ops)==b,rel
                blob=b''.join(struct.pack('>III',o,l,len(d))+d for o,l,d in ops); kind='patch'
                touched.setdefault(rel,[]).append((name,[(o,l) for o,l,d in ops],len(a)==len(b)))
            else: blob=b; kind='new'
            open(f'{RES}/{name}/{n}','wb').write(blob); index.append(f'{n}\t{kind}\t{rel}')
        open(f'{RES}/{name}/index','w').write('\n'.join(index)+'\n')
    print(name,flush=True)
# the bare.* Java shared by several patches
shutil.copy(W+'/clout/classes4.dex',RES+'/runtime.mpe')
for rel,l in touched.items():
    if len(l)>1:
        print('shared',rel,[(n,len(o),same) for n,o,same in l])
        (_,x,same),(_,y,_)=l
        print(' first keeps length:',same,'overlapping ranges:',sum(1 for o,n in x for p,q in y if o<p+q and p<o+n))

# the manifest's version code differs per architecture: one more for arm64
d=W+'/work/rename64'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(W+'/arm64',d)
subprocess.run(['python3',T+'/rename.py',d],check=True,capture_output=True)
shutil.copy(d+'/AndroidManifest.xml',RES+'/rename/manifest-arm64')

shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'Patches.kt'),P+'/src/main/kotlin/app/bare/Patches.kt')
