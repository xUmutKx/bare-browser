#!/usr/bin/env python3
# Bare. Offer (and default to) a backup that needs no passphrase, in a 2.3.0 armeabi-v7a
# apktool -r decoded APK. The file keeps Bare's container format, sealed with a passphrase that
# is built into the app, so anyone holding the file can open it.
import sys,os,re
d=sys.argv[1]
P='Lorg/chromium/chrome/browser/bare/backup/'
CREATE=d+'/smali/org/chromium/chrome/browser/bare/backup/BareBackupCreateFragment.smali'
RESTORE=d+'/smali/org/chromium/chrome/browser/bare/backup/BareBackupRestoreFragment.smali'
KEY='bare-no-passphrase-7Qx!m2#Vr9$Lk4^Tz8'

s=open(CREATE).read()
m=re.search(r'\.method public final X1\(\)V',s); assert m
s=s.replace('.method public final X1()V','.method public final X1enc()V',1)
s+='''
.method public final X1()V
    .locals 0

    invoke-static {p0}, Lbare/Plain;->save(%sBareBackupCreateFragment;)V

    return-void
.end method
''' % P
open(CREATE,'w').write(s)

s=open(RESTORE).read()
a='iput-object v1, p1, %sBareBackupButtonPreference;->f0:Ljava/lang/Runnable;' % P
i=s.index('iput-object p0, v1, Ll31;->r:'); j=s.index(a,i); assert j-i<200
s=s[:j]+'''invoke-static {p0, v1}, Lbare/Plain;->wrap(%sBareBackupRestoreFragment;Ljava/lang/Runnable;)Ljava/lang/Runnable;

    move-result-object v1

    ''' % P + s[j:]
open(RESTORE,'w').write(s)

os.makedirs(d+'/smali_classes3/bare',exist_ok=True)
def esc(t): return t.encode('unicode_escape').decode().replace('\\x','\\u00').replace('"','\\"')

def text(both):
    tr,en=both
    return f'''const-string v1, "{esc(tr)}"
    const-string v3, "{esc(en)}"
    invoke-static {{v1, v3}}, Lbare/Plain;->t(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v1'''

def dialog(title,message,yes,no,listener):
    return f'''
    invoke-static {{v0}}, Lbare/Crash;->install(Landroid/content/Context;)V
    invoke-static {{v0}}, Lv21;->a(Landroid/content/Context;)Landroid/app/AlertDialog$Builder;
    move-result-object v0
    {text(title)}
    invoke-virtual {{v0, v1}}, Landroid/app/AlertDialog$Builder;->setTitle(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;
    {text(message)}
    invoke-virtual {{v0, v1}}, Landroid/app/AlertDialog$Builder;->setMessage(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;
    {text(yes)}
    invoke-virtual {{v0, v1, {listener}}}, Landroid/app/AlertDialog$Builder;->setPositiveButton(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;
    {text(no)}
    invoke-virtual {{v0, v1, {listener}}}, Landroid/app/AlertDialog$Builder;->setNegativeButton(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;
    invoke-virtual {{v0}}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;
'''

open(d+'/smali_classes3/bare/Plain.smali','w').write(f'''.class public final Lbare/Plain;
.super Ljava/lang/Object;

# q: the fragment; r: what the restore button did before (null while saving)
.implements Landroid/content/DialogInterface$OnClickListener;
.implements Ljava/lang/Runnable;

.field public q:Ljava/lang/Object;
.field public r:Ljava/lang/Runnable;

.method public constructor <init>()V
    .locals 0
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method private static t(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    .locals 2
    invoke-static {{}}, Ljava/util/Locale;->getDefault()Ljava/util/Locale;
    move-result-object v0
    invoke-virtual {{v0}}, Ljava/util/Locale;->getLanguage()Ljava/lang/String;
    move-result-object v0
    const-string v1, "tr"
    invoke-virtual {{v1, v0}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :en
    return-object p0
    :en
    return-object p1
.end method

.method private static key()[B
    .locals 2
    const-string v0, "{esc(KEY)}"
    sget-object v1, Ljava/nio/charset/StandardCharsets;->UTF_8:Ljava/nio/charset/Charset;
    invoke-virtual {{v0, v1}}, Ljava/lang/String;->getBytes(Ljava/nio/charset/Charset;)[B
    move-result-object v0
    return-object v0
.end method

.method public static save({P}BareBackupCreateFragment;)V
    .locals 4
    new-instance v2, Lbare/Plain;
    invoke-direct {{v2}}, Lbare/Plain;-><init>()V
    iput-object p0, v2, Lbare/Plain;->q:Ljava/lang/Object;
    invoke-virtual {{p0}}, Lorg/chromium/chrome/browser/settings/ChromeBaseSettingsFragment;->I0()Landroid/content/Context;
    move-result-object v0
{dialog(('Yedek şifrelensin mi?','Encrypt the backup?'),('Şifresiz yedek kolay açılır: dosyayı ele geçiren herkes kayıtlı şifrelerine ve oturumlarına ulaşabilir.','A backup without a passphrase is easy to open: anyone who gets the file can reach your saved passwords and sessions.'),('Şifresiz kaydet','No passphrase'),('Şifreli','Encrypt'),'v2')}
    return-void
.end method

.method public static wrap({P}BareBackupRestoreFragment;Ljava/lang/Runnable;)Ljava/lang/Runnable;
    .locals 1
    new-instance v0, Lbare/Plain;
    invoke-direct {{v0}}, Lbare/Plain;-><init>()V
    iput-object p0, v0, Lbare/Plain;->q:Ljava/lang/Object;
    iput-object p1, v0, Lbare/Plain;->r:Ljava/lang/Runnable;
    return-object v0
.end method

.method public run()V
    .locals 4
    iget-object v0, p0, Lbare/Plain;->q:Ljava/lang/Object;
    check-cast v0, {P}BareBackupRestoreFragment;
    invoke-virtual {{v0}}, Lorg/chromium/chrome/browser/settings/ChromeBaseSettingsFragment;->I0()Landroid/content/Context;
    move-result-object v0
{dialog(('Yedeği aç','Open backup'),('Bu yedeği şifresiz mi kaydettin?','Did you save this backup without a passphrase?'),('Şifresiz aç','Open without'),('Şifre gir','Enter passphrase'),'p0')}
    return-void
.end method

.method public onClick(Landroid/content/DialogInterface;I)V
    .locals 4
    const/4 v0, -0x1
    const/4 v1, 0x0
    iget-object v2, p0, Lbare/Plain;->q:Ljava/lang/Object;
    iget-object v3, p0, Lbare/Plain;->r:Ljava/lang/Runnable;
    if-nez v3, :restore

    check-cast v2, {P}BareBackupCreateFragment;
    if-ne p2, v0, :encrypted
    new-instance v3, Lm21;
    invoke-direct {{v3}}, Ljava/lang/Object;-><init>()V
    iput-object v2, v3, Lm21;->a:{P}BareBackupCreateFragment;
    invoke-static {{}}, Lbare/Plain;->key()[B
    move-result-object v0
    invoke-virtual {{v3, v1, v0}}, Lm21;->b(Z[B)V
    return-void
    :encrypted
    invoke-virtual {{v2}}, {P}BareBackupCreateFragment;->X1enc()V
    return-void

    :restore
    if-ne p2, v0, :typed
    check-cast v2, {P}BareBackupRestoreFragment;
    invoke-static {{}}, Lbare/Plain;->key()[B
    move-result-object v0
    invoke-virtual {{v2, v1, v0}}, {P}BareBackupRestoreFragment;->c2(Z[B)V
    return-void
    :typed
    invoke-interface {{v3}}, Ljava/lang/Runnable;->run()V
    return-void
.end method
''')
# classes.dex is at the method-reference limit: move the two patched fragments to the new dex
for f in (CREATE,RESTORE):
    os.rename(f,d+'/smali_classes3/'+os.path.basename(f))
print('plain backup: patched')
