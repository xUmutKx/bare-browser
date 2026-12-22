# Applies Bare changes to an apktool-decoded 2.2.0 armeabi-v7a APK.
import re,sys,glob,os
d=sys.argv[1]
def edit(p,a,b,n=1):
    s=open(p).read(); c=s.count(a); assert c==n,(p,a,c); open(p,'w').write(s.replace(a,b))
f=d+'/smali/bl1.smali'   # welcome page: shorter entrance
edit(f,'const-wide/16 v1, 0x17c\n','const-wide/16 v1, 0xc8\n')
edit(f,'const-wide/16 v5, 0x28a\n','const-wide/16 v5, 0xc8\n')
edit(f,'const-wide/16 v8, 0x46\n','const-wide/16 v8, 0x1e\n')
edit(f,'const-wide/16 v8, 0x226\n','const-wide/16 v8, 0xb4\n')
edit(f,'const-wide/16 v8, 0x78\n','const-wide/16 v8, 0x0\n')
f=d+'/smali/v40.smali'   # menu sheet: black when the theme's background is pure black
# v11/v12 are dead here (both are overwritten right after); Lba9;->e resolves a theme attribute.
edit(f,'    :cond_29\n','    :cond_29\n'
     '    const v11, 0x01010031\n\n'
     '    invoke-static {v13, v11, v14}, Lba9;->e(Landroid/content/Context;ILjava/lang/String;)Landroid/util/TypedValue;\n\n'
     '    move-result-object v11\n\n'
     '    iget v11, v11, Landroid/util/TypedValue;->data:I\n\n'
     '    const/high16 v12, -0x1000000\n\n'
     '    if-ne v11, v12, :bare_keep\n\n'
     '    move v0, v12\n\n'
     '    :bare_keep\n')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import axml
m=d+'/AndroidManifest.xml'
b=open(m,'rb').read()
open(m,'wb').write(axml.rename(b,label='Bare Test'))
for x in glob.glob(d+'/res/**/*.xml',recursive=True):
    b=open(x,'rb').read()
    if b[:2]==b'\x03\x00' and 'org.barebrowser' in ''.join(axml.read_pool(b,8)[0]):
        open(x,'wb').write(axml.rename(b)); print('renamed in',x[len(d):])
