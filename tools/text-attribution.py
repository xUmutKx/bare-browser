#!/usr/bin/env python3
# Bare.
# Rough size per component of a stripped arm64 libchrome.so. Needs numpy and readelf.
# Usage: tools/text-attribution.py libchrome.so
import sys,re,subprocess,collections,numpy as np
so=sys.argv[1]; data=np.memmap(so,dtype=np.uint8,mode='r')
S={}
for l in subprocess.check_output(['readelf','-SW',so],text=True).splitlines():
    p=re.sub(r'^\s*\[\s*\d+\]\s*','',l).split()
    if len(p)>5 and p[0].startswith('.'): S[p[0]]=(int(p[2],16),int(p[3],16),int(p[4],16))  # addr,off,size
ta,to,ts=S['.text']
# function starts from .eh_frame_hdr
a,o,s=S['.eh_frame_hdr']; h=bytes(data[o:o+s]); assert h[0]==1 and h[2]==0x03 and h[3]==0x3b, h[:4]
n=int.from_bytes(h[8:12],'little')
tab=np.frombuffer(h,dtype='<i4',offset=12,count=2*n)
starts=np.unique(tab[0::2].astype(np.int64)+a); starts=starts[(starts>=ta)&(starts<ta+ts)]
sizes=np.diff(np.append(starts,ta+ts))
# source path strings in .rodata
ra,ro,rs=S['.rodata']; rod=bytes(data[ro:ro+rs])
paths={ra+m.start():m.group().decode() for m in re.finditer(rb'(?:\.\./\.\./|gen/)[\w./+-]+\.(?:cc|cpp|h|c|rs)(?=\x00)',rod)}
keys=np.array(sorted(paths),dtype=np.int64)
w=np.frombuffer(data[to:to+ts//4*4],dtype='<u4')
adrp=np.nonzero((w&0x9F000000)==0x90000000)[0]
refs=[]
ins=w[adrp].astype(np.int64); rd=ins&31
imm=(((ins>>5)&0x7FFFF)<<2)|((ins>>29)&3); imm[imm>=(1<<20)]-=1<<21
page=((ta+adrp*4)&~0xFFF)+(imm<<12)
for k in range(1,5):
    idx=adrp+k; ok=idx<len(w)
    x=np.where(ok,w[np.minimum(idx,len(w)-1)],0).astype(np.int64)
    m=ok&((x&0xFFC00000)==0x91000000)&(((x>>5)&31)==rd)
    t=page[m]+((x[m]>>10)&0xFFF)
    hit=np.isin(t,keys)
    refs+=list(zip((ta+adrp[m][hit]*4).tolist(),t[hit].tolist()))
def comp(p):
    p=p.replace('../../','').split('/')
    if p[0]=='gen': p=p[1:]
    if p[0] in('third_party','components') and len(p)>1: return p[0]+'/'+p[1]
    return p[0]
votes=collections.defaultdict(collections.Counter)
for at,t in refs:
    f=int(np.searchsorted(starts,at,'right'))-1
    if f<0: continue
    p=paths[t]; c=comp(p)
    w_=1 if p.endswith('.h') or c in('base','third_party/abseil-cpp','third_party/libc++') else 100
    votes[f][c]+=w_
lab=[None]*len(starts)
for f,v in votes.items(): lab[f]=v.most_common(1)[0][0]
direct=collections.Counter(); 
for f,l in enumerate(lab):
    if l: direct[l]+=int(sizes[f])
# fill gaps whose two labelled neighbours agree (object files are laid out contiguously)
tot=collections.Counter(direct); prev=None; gap=[]
for f,l in enumerate(lab):
    if l is None: gap.append(f); continue
    if prev==l:
        tot[l]+=sum(int(sizes[g]) for g in gap)
    gap=[]; prev=l
M=1048576
print('functions',len(starts),'text MB',round(ts/M,1),'labelled directly',round(sum(direct.values())/M,1),'with gap fill',round(sum(tot.values())/M,1))
for c,v in tot.most_common(35): print(f'{c:40s}{v/M:7.1f}{direct[c]/M:7.1f}')
q=np.sort(sizes)[::-1]; print('biggest funcs KB',[int(x/1024) for x in q[:5]])
