#!/usr/bin/env python3
# Bare. Install as org.barebrowser.test, named Bare, next to the official app.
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

