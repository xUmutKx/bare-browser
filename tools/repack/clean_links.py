#!/usr/bin/env python3
# Bare. Links that are copied or shared lose their tracking parameters (clean/Clean.java).
# For an `apktool d -r` decoded APK. Usage: clean_links.py <decoded dir> <r8.jar> <out dir>
# Writes <out dir>/classes4.dex, which has to be added to the rebuilt APK.
import sys,os,re,glob,subprocess,tempfile
d,r8,out=sys.argv[1:]
HERE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'clean')
CS='Ljava/lang/CharSequence;'; S='Ljava/lang/String;'; CD='Landroid/content/ClipData;'; I='Landroid/content/Intent;'
# framework call -> the static method that takes the same registers
SWAP={f'invoke-static %s, {CD}->newPlainText({CS}{CS}){CD}':f'invoke-static %s, Lbare/Clean;->plain({CS}{CS}){CD}',
      f'invoke-static %s, {CD}->newHtmlText({CS}{CS}{S}){CD}':f'invoke-static %s, Lbare/Clean;->html({CS}{CS}{S}){CD}',
      f'invoke-virtual %s, {I}->putExtra({S}{S}){I}':f'invoke-static %s, Lbare/Clean;->extra({I}{S}{S}){I}',
      f'invoke-virtual %s, {I}->putExtra({S}{CS}){I}':f'invoke-static %s, Lbare/Clean;->extra({I}{S}{CS}){I}'}
RULES=[]
for old,new in SWAP.items():
    a,b=old.split('%s'); kind=a.split()[0]
    RULES.append((re.compile(re.escape(kind)+r'(/range)? (\{[^}]*\})'+re.escape(b)),new))
total=0; files=0
for f in glob.glob(d+'/smali*/**/*.smali',recursive=True):
    s=open(f,encoding='utf-8').read()
    # only where text is copied or shared: other putExtra calls stay as they are
    if 'ClipData;->new' not in s and '"android.intent.extra.TEXT"' not in s: continue
    n=0
    for rx,new in RULES:
        s,k=rx.subn(lambda m:new.replace('invoke-static',f'invoke-static{m.group(1) or ""}')%m.group(2),s); n+=k
    if not n: continue
    # classes.dex is at the method-reference limit: patched classes move to the new dex
    rel=os.path.relpath(f,d).split(os.sep,1)[1]
    to=os.path.join(d,'smali_classes3',rel)
    if os.path.abspath(f)!=os.path.abspath(to):
        os.remove(f); os.makedirs(os.path.dirname(to),exist_ok=True)
    open(to,'w',encoding='utf-8').write(s); total+=n; files+=1
assert total>=10,total
with tempfile.TemporaryDirectory() as t:
    android=os.path.join(os.path.dirname(os.path.abspath(r8)),'android.jar')   # the SDK's, next to r8.jar
    subprocess.run(['javac','--release','11','-classpath',android,'-d',t,*glob.glob(HERE+'/*.java'),*glob.glob(HERE+'/../stubs/**/*.java',recursive=True)],check=True)
    os.makedirs(out,exist_ok=True)
    subprocess.run(['java','-cp',r8,'com.android.tools.r8.D8','--release','--min-api','29','--lib',android,'--output',out,
                    *glob.glob(t+'/bare/*.class')],check=True)
    os.replace(out+'/classes.dex',out+'/classes4.dex')   # D8 always names it classes.dex
print('clean links:',total,'calls in',files,'classes')
