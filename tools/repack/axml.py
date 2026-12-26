# Rename the package inside a binary AndroidManifest.xml / res xml: rewrite the string pool only.
import re,struct
def enc_len(n,u8):
    if u8: return bytes([0x80|(n>>8),n&0xFF]) if n>0x7F else bytes([n])
    return struct.pack('<HH',0x8000|(n>>16),n&0xFFFF) if n>0x7FFF else struct.pack('<H',n)
def read_pool(b,off):
    t,hs,size,n,styles,flags,sstart,_=struct.unpack_from('<HHIIIIII',b,off)
    assert t==1 and styles==0
    u8=bool(flags&0x100); out=[]
    for i in range(n):
        p=off+sstart+struct.unpack_from('<I',b,off+hs+4*i)[0]
        if u8:
            p+=2 if b[p]&0x80 else 1
            l=b[p]
            if l&0x80: l=((l&0x7F)<<8)|b[p+1]; p+=2
            else: p+=1
            out.append(b[p:p+l].decode('utf-8','surrogatepass'))
        else:
            l=struct.unpack_from('<H',b,p)[0]; p+=2
            if l&0x8000: l=((l&0x7FFF)<<16)|struct.unpack_from('<H',b,p)[0]; p+=2
            out.append(b[p:p+2*l].decode('utf-16le','surrogatepass'))
    return out,flags,size
def write_pool(strs,flags):
    u8=bool(flags&0x100); data=bytearray(); offs=[]
    for s in strs:
        offs.append(len(data))
        if u8:
            e=s.encode('utf-8','surrogatepass'); data+=enc_len(len(s.encode('utf-16le','surrogatepass'))//2,True)+enc_len(len(e),True)+e+b'\0'
        else:
            e=s.encode('utf-16le','surrogatepass'); data+=enc_len(len(e)//2,False)+e+b'\0\0'
    data+=b'\0'*(-len(data)%4)
    start=28+4*len(strs)
    return struct.pack('<HHIIIIII',1,28,start+len(data),len(strs),0,flags&~1,start,0)+struct.pack('<%dI'%len(offs),*offs)+bytes(data)
def rename(b,old='org.barebrowser',new='org.barebrowser.test',label=None):
    strs,flags,size=read_pool(b,8)
    pat=re.compile(re.escape(old)+r'(?!\.push|\.test)')
    strs=[pat.sub(new,s) for s in strs]
    rest=bytearray(b[8+size:])
    if label:
        idx=len(strs); strs.append(label)
        o=0; done=False
        while o<len(rest):
            t,hs,cs=struct.unpack_from('<HHI',rest,o)
            if t==0x0102:  # start element
                ext=o+hs
                name=struct.unpack_from('<I',rest,ext+4)[0]
                astart,asize,count=struct.unpack_from('<HHH',rest,ext+8)
                if strs[name]=='application':
                    for i in range(count):
                        a=ext+astart+i*asize
                        aname=struct.unpack_from('<I',rest,a+4)[0]
                        ids=res_ids(b)
                        if aname<len(ids) and ids[aname]==0x01010001:  # android:label
                            struct.pack_into('<IHBBI',rest,a+8,idx,8,0,3,idx); done=True
            o+=cs
        assert done,'label not found'
    pool=write_pool(strs,flags)
    body=pool+bytes(rest)
    return struct.pack('<HHI',3,8,8+len(body))+body
def res_ids(b):
    o=8
    while o<len(b):
        t,hs,cs=struct.unpack_from('<HHI',b,o)
        if t==0x0180: return struct.unpack_from('<%dI'%((cs-hs)//4),b,o+hs)
        o+=cs
    return ()
