#!/usr/bin/env python3
# Bare. Install as org.barebrowser.test, named Bare, next to the official app.
# The version code goes up by 10, so icon caches keyed on it drop the old blue icon.
# For an `apktool d -r` decoded 2.2.0 armeabi-v7a APK. Usage: rename.py <decoded dir>
import sys,os,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import axml
import sys
d=sys.argv[1]
def edit(p,a,b,n=1):
    s=open(p).read(); c=s.count(a); assert c==n,(p,a,c); open(p,'w').write(s.replace(a,b))
m=d+'/AndroidManifest.xml'
b=open(m,'rb').read()
open(m,'wb').write(axml.rename(b,label='Bare'))
for x in glob.glob(d+'/res/**/*.xml',recursive=True):
    b=open(x,'rb').read()
    if b[:2]==b'\x03\x00' and 'org.barebrowser' in ''.join(axml.read_pool(b,8)[0]):
        open(x,'wb').write(axml.rename(b)); print('renamed in',x[len(d):])


# android:versionCode (resource id 0x0101021b) of the binary manifest
import struct
b=bytearray(open(m,'rb').read()); o=8; ids=[]; done=0
while o<len(b):
    t,hs,size=struct.unpack_from('<HHI',b,o)
    if t==0x0180: ids=struct.unpack_from('<%dI'%((size-hs)//4),b,o+hs)
    elif t==0x0102:
        ext=o+hs; astart,asize,c=struct.unpack_from('<HHH',b,ext+8)
        for i in range(c):
            a=ext+astart+i*asize; name=struct.unpack_from('<I',b,a+4)[0]
            if name<len(ids) and ids[name]==0x0101021b:
                struct.pack_into('<I',b,a+16,struct.unpack_from('<I',b,a+16)[0]+10); done+=1
    o+=size
assert done==1,done
open(m,'wb').write(b)
