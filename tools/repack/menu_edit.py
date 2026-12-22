#!/usr/bin/env python3
# Bare. Long press an entry of a list menu (page and link menus, tab menus...) to hide it or move it.
# For an `apktool d -r` decoded 2.2.0 armeabi-v7a APK. Usage: menu_edit.py <decoded dir>
import sys,os,glob
d=sys.argv[1]
def one(name):
    p=glob.glob(f'{d}/smali*/{name}.smali'); assert len(p)==1,(name,p); return p[0]
def edit(p,a,b):
    s=open(p).read(); assert s.count(a)==1,(p,a,s.count(a)); open(p,'w').write(s.replace(a,b))
MODEL='Lorg/chromium/ui/modelutil/PropertyModel;'
# the obfuscated names used below must be what they are in 2.2.0
for n,x in (('r59','.field public final b:'+MODEL),('zu8','.method public N(I)Ljava/lang/Object;'),
            ('nu8',' b:Likc;'),('ux3',' a:Landroid/content/Context;')):
    assert x in open(one(n)).read(),(n,x)
# every list menu builds its adapter here: drop hidden entries, apply the saved order
p=one('xu8'); s=open(p).read()
a=s.index('.method public static d(Ls59;'); b=s.index('\n',s.index('.locals',a))+1
open(p,'w').write(s[:b]+'\n    invoke-static {p0}, Lbare/Menu;->apply(Ls59;)V\n'+s[b:])
# and every row goes through here
p=one('mu8'); s=open(p).read()
a=s.index('.method public final getView('); b=s.index('.end method',a)
m=s[a:b]; x='invoke-virtual {p2, p0}, Landroid/view/View;->setEnabled(Z)V\n'; assert m.count(x)==1
m=m.replace(x,x+f'\n    invoke-static {{p2, v2}}, Lbare/Menu;->bind(Landroid/view/View;{MODEL})V\n')
open(p,'w').write(s[:a]+m+s[b:])

os.makedirs(d+'/smali_classes3/bare',exist_ok=True)
open(d+'/smali_classes3/bare/Menu.smali','w',encoding='utf-8').write(""".class public final Lbare/Menu;
.super Ljava/lang/Object;
.implements Landroid/view/View$OnLongClickListener;
.implements Landroid/content/DialogInterface$OnClickListener;

# entry title -> titles of the group it was last shown in, in shown order
.field public static final groups:Ljava/util/HashMap;

.field public title:Ljava/lang/String;
.field public context:Landroid/content/Context;

.method static constructor <clinit>()V
    .locals 1
    new-instance v0, Ljava/util/HashMap;
    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V
    sput-object v0, Lbare/Menu;->groups:Ljava/util/HashMap;
    return-void
.end method

.method public constructor <init>()V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public static prefs()Landroid/content/SharedPreferences;
    .locals 3
    sget-object v0, Lux3;->a:Landroid/content/Context;
    const-string v1, "bare_menu"
    const/4 v2, 0x0
    invoke-virtual {v0, v1, v2}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    return-object v0
.end method

.method public static key(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    .locals 1
    invoke-virtual {p0, p1}, Ljava/lang/String;->concat(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

# the text of a menu entry, or null for dividers, headers and icon rows
.method public static title(Lorg/chromium/ui/modelutil/PropertyModel;)Ljava/lang/String;
    .locals 3
    const/4 v2, 0x0
    if-eqz p0, :none
    sget-object v0, Lnu8;->b:Likc;
    invoke-virtual {p0, v0}, Lorg/chromium/ui/modelutil/PropertyModel;->h(Lckc;)Ljava/lang/Object;
    move-result-object v0
    instance-of v1, v0, Ljava/lang/CharSequence;
    if-eqz v1, :none
    invoke-virtual {v0}, Ljava/lang/Object;->toString()Ljava/lang/String;
    move-result-object v0
    invoke-virtual {v0}, Ljava/lang/String;->length()I
    move-result v1
    if-eqz v1, :none
    return-object v0
    :none
    return-object v2
.end method

.method public static at(Ls59;I)Ljava/lang/String;
    .locals 2
    iget-object v0, p0, Lzu8;->r:Ljava/util/ArrayList;
    invoke-virtual {v0, p1}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;
    move-result-object v0
    instance-of v1, v0, Lr59;
    if-eqz v1, :none
    check-cast v0, Lr59;
    iget-object v0, v0, Lr59;->b:Lorg/chromium/ui/modelutil/PropertyModel;
    invoke-static {v0}, Lbare/Menu;->title(Lorg/chromium/ui/modelutil/PropertyModel;)Ljava/lang/String;
    move-result-object v0
    return-object v0
    :none
    const/4 v0, 0x0
    return-object v0
.end method

.method public static rank(Ls59;I)I
    .locals 3
    invoke-static {p0, p1}, Lbare/Menu;->at(Ls59;I)Ljava/lang/String;
    move-result-object v0
    const-string v1, "o:"
    invoke-static {v1, v0}, Lbare/Menu;->key(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    invoke-static {}, Lbare/Menu;->prefs()Landroid/content/SharedPreferences;
    move-result-object v1
    const/16 v2, 0x3e8
    invoke-interface {v1, v0, v2}, Landroid/content/SharedPreferences;->getInt(Ljava/lang/String;I)I
    move-result v0
    return v0
.end method

.method public static hidden(Ljava/lang/String;)Z
    .locals 3
    const-string v0, "h:"
    invoke-static {v0, p0}, Lbare/Menu;->key(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    invoke-static {}, Lbare/Menu;->prefs()Landroid/content/SharedPreferences;
    move-result-object v1
    const/4 v2, 0x0
    invoke-interface {v1, v0, v2}, Landroid/content/SharedPreferences;->getBoolean(Ljava/lang/String;Z)Z
    move-result v0
    return v0
.end method

.method public static apply(Ls59;)V
    .locals 1
    :try_start
    invoke-static {p0}, Lbare/Menu;->hide(Ls59;)V
    invoke-static {p0}, Lbare/Menu;->order(Ls59;)V
    :try_end
    .catch Ljava/lang/RuntimeException; {:try_start .. :try_end} :failed
    return-void
    :failed
    move-exception v0
    return-void
.end method

# remove hidden entries, unless that would leave the menu without any entry
.method public static hide(Ls59;)V
    .locals 5
    iget-object v0, p0, Lzu8;->r:Ljava/util/ArrayList;
    invoke-virtual {v0}, Ljava/util/ArrayList;->size()I
    move-result v0
    const/4 v1, 0x0
    const/4 v2, 0x0
    :count
    if-ge v1, v0, :counted
    invoke-static {p0, v1}, Lbare/Menu;->at(Ls59;I)Ljava/lang/String;
    move-result-object v3
    if-eqz v3, :next
    invoke-static {v3}, Lbare/Menu;->hidden(Ljava/lang/String;)Z
    move-result v4
    if-nez v4, :next
    add-int/lit8 v2, v2, 0x1
    :next
    add-int/lit8 v1, v1, 0x1
    goto :count
    :counted
    if-eqz v2, :done
    add-int/lit8 v1, v0, -0x1
    :remove
    if-ltz v1, :done
    invoke-static {p0, v1}, Lbare/Menu;->at(Ls59;I)Ljava/lang/String;
    move-result-object v3
    if-eqz v3, :keep
    invoke-static {v3}, Lbare/Menu;->hidden(Ljava/lang/String;)Z
    move-result v4
    if-eqz v4, :keep
    invoke-virtual {p0, v1}, Lzu8;->N(I)Ljava/lang/Object;
    :keep
    add-int/lit8 v1, v1, -0x1
    goto :remove
    :done
    return-void
.end method

# sort each run of entries between dividers by saved rank, and remember the runs
.method public static order(Ls59;)V
    .locals 9
    iget-object v0, p0, Lzu8;->r:Ljava/util/ArrayList;
    invoke-virtual {v0}, Ljava/util/ArrayList;->size()I
    move-result v0
    const/4 v1, 0x0
    :run
    if-ge v1, v0, :done
    invoke-static {p0, v1}, Lbare/Menu;->at(Ls59;I)Ljava/lang/String;
    move-result-object v2
    if-nez v2, :start
    add-int/lit8 v1, v1, 0x1
    goto :run
    :start
    move v3, v1
    :end
    if-ge v3, v0, :sort
    invoke-static {p0, v3}, Lbare/Menu;->at(Ls59;I)Ljava/lang/String;
    move-result-object v2
    if-eqz v2, :sort
    add-int/lit8 v3, v3, 0x1
    goto :end
    # run is [v1, v3): insertion sort, stable for equal ranks
    :sort
    add-int/lit8 v4, v1, 0x1
    :outer
    if-ge v4, v3, :record
    move v5, v4
    :inner
    if-le v5, v1, :inserted
    add-int/lit8 v6, v5, -0x1
    invoke-static {p0, v6}, Lbare/Menu;->rank(Ls59;I)I
    move-result v7
    invoke-static {p0, v5}, Lbare/Menu;->rank(Ls59;I)I
    move-result v8
    if-le v7, v8, :inserted
    invoke-virtual {p0, v5}, Lzu8;->N(I)Ljava/lang/Object;
    move-result-object v7
    invoke-virtual {p0, v6, v7}, Lzu8;->add(ILjava/lang/Object;)V
    move v5, v6
    goto :inner
    :inserted
    add-int/lit8 v4, v4, 0x1
    goto :outer
    :record
    new-instance v4, Ljava/util/ArrayList;
    invoke-direct {v4}, Ljava/util/ArrayList;-><init>()V
    sget-object v6, Lbare/Menu;->groups:Ljava/util/HashMap;
    :add
    if-ge v1, v3, :run
    invoke-static {p0, v1}, Lbare/Menu;->at(Ls59;I)Ljava/lang/String;
    move-result-object v2
    invoke-virtual {v4, v2}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z
    invoke-virtual {v6, v2, v4}, Ljava/util/HashMap;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;
    add-int/lit8 v1, v1, 0x1
    goto :add
    :done
    return-void
.end method

.method public static bind(Landroid/view/View;Lorg/chromium/ui/modelutil/PropertyModel;)V
    .locals 3
    invoke-static {p1}, Lbare/Menu;->title(Lorg/chromium/ui/modelutil/PropertyModel;)Ljava/lang/String;
    move-result-object v0
    if-eqz v0, :done
    new-instance v1, Lbare/Menu;
    invoke-direct {v1}, Lbare/Menu;-><init>()V
    iput-object v0, v1, Lbare/Menu;->title:Ljava/lang/String;
    invoke-virtual {p0}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v2
    iput-object v2, v1, Lbare/Menu;->context:Landroid/content/Context;
    invoke-virtual {p0, v1}, Landroid/view/View;->setOnLongClickListener(Landroid/view/View$OnLongClickListener;)V
    :done
    return-void
.end method

.method public onLongClick(Landroid/view/View;)Z
    .locals 4
    :try_start
    new-instance v0, Landroid/app/AlertDialog$Builder;
    iget-object v1, p0, Lbare/Menu;->context:Landroid/content/Context;
    invoke-direct {v0, v1}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V
    iget-object v1, p0, Lbare/Menu;->title:Ljava/lang/String;
    invoke-virtual {v0, v1}, Landroid/app/AlertDialog$Builder;->setTitle(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;
    const/4 v1, 0x4
    new-array v1, v1, [Ljava/lang/CharSequence;
    const/4 v2, 0x0
    const-string v3, "Gizle"
    aput-object v3, v1, v2
    const/4 v2, 0x1
    const-string v3, "Yukarı taşı"
    aput-object v3, v1, v2
    const/4 v2, 0x2
    const-string v3, "Aşağı taşı"
    aput-object v3, v1, v2
    const/4 v2, 0x3
    const-string v3, "Menüleri sıfırla"
    aput-object v3, v1, v2
    invoke-virtual {v0, v1, p0}, Landroid/app/AlertDialog$Builder;->setItems([Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;
    invoke-virtual {v0}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;
    :try_end
    .catch Ljava/lang/RuntimeException; {:try_start .. :try_end} :failed
    const/4 v0, 0x1
    return v0
    :failed
    move-exception v0
    const/4 v0, 0x0
    return v0
.end method

.method public onClick(Landroid/content/DialogInterface;I)V
    .locals 8
    invoke-static {}, Lbare/Menu;->prefs()Landroid/content/SharedPreferences;
    move-result-object v0
    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v0
    iget-object v1, p0, Lbare/Menu;->title:Ljava/lang/String;
    if-nez p2, :not_hide
    const-string v2, "h:"
    invoke-static {v2, v1}, Lbare/Menu;->key(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v2
    const/4 v3, 0x1
    invoke-interface {v0, v2, v3}, Landroid/content/SharedPreferences$Editor;->putBoolean(Ljava/lang/String;Z)Landroid/content/SharedPreferences$Editor;
    goto :save
    :not_hide
    const/4 v2, 0x3
    if-ne p2, v2, :move
    invoke-interface {v0}, Landroid/content/SharedPreferences$Editor;->clear()Landroid/content/SharedPreferences$Editor;
    goto :save
    :move
    sget-object v2, Lbare/Menu;->groups:Ljava/util/HashMap;
    invoke-virtual {v2, v1}, Ljava/util/HashMap;->get(Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v3
    if-eqz v3, :save
    check-cast v3, Ljava/util/ArrayList;
    invoke-virtual {v3, v1}, Ljava/util/ArrayList;->indexOf(Ljava/lang/Object;)I
    move-result v4
    if-ltz v4, :save
    const/4 v5, 0x1
    if-ne p2, v5, :down
    add-int/lit8 v5, v4, -0x1
    goto :swap
    :down
    add-int/lit8 v5, v4, 0x1
    :swap
    if-ltz v5, :save
    invoke-virtual {v3}, Ljava/util/ArrayList;->size()I
    move-result v6
    if-ge v5, v6, :save
    invoke-static {v3, v4, v5}, Ljava/util/Collections;->swap(Ljava/util/List;II)V
    const/4 v4, 0x0
    :rank
    if-ge v4, v6, :save
    invoke-virtual {v3, v4}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;
    move-result-object v5
    check-cast v5, Ljava/lang/String;
    const-string v7, "o:"
    invoke-static {v7, v5}, Lbare/Menu;->key(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v5
    invoke-interface {v0, v5, v4}, Landroid/content/SharedPreferences$Editor;->putInt(Ljava/lang/String;I)Landroid/content/SharedPreferences$Editor;
    add-int/lit8 v4, v4, 0x1
    goto :rank
    :save
    invoke-interface {v0}, Landroid/content/SharedPreferences$Editor;->apply()V
    iget-object v0, p0, Lbare/Menu;->context:Landroid/content/Context;
    const-string v1, "Menüyü kapatıp tekrar aç"
    const/4 v2, 0x0
    invoke-static {v0, v1, v2}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;
    move-result-object v0
    invoke-virtual {v0}, Landroid/widget/Toast;->show()V
    return-void
.end method
""")
