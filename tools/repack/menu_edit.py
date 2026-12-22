#!/usr/bin/env python3
# Bare. Long press an entry of a list menu (page and link menus, tab menus...) to edit the menu in
# place: move entries, hide them with the eye, bring hidden ones back from the bottom.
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

.field public title:Ljava/lang/String;
.field public context:Landroid/content/Context;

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
    move v1, v3
    goto :run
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
    invoke-virtual {p1}, Landroid/view/View;->getParent()Landroid/view/ViewParent;
    move-result-object v0
    instance-of v1, v0, Landroid/widget/ListView;
    if-eqz v1, :failed_quiet
    check-cast v0, Landroid/widget/ListView;
    new-instance v1, Lbare/Edit;
    invoke-direct {v1, v0, p1}, Lbare/Edit;-><init>(Landroid/widget/ListView;Landroid/view/View;)V
    invoke-virtual {v0, v1}, Landroid/widget/ListView;->setAdapter(Landroid/widget/ListAdapter;)V
    :try_end
    .catch Ljava/lang/RuntimeException; {:try_start .. :try_end} :failed
    const/4 v0, 0x1
    return v0
    :failed
    move-exception v0
    :failed_quiet
    const/4 v0, 0x0
    return v0
.end method
""")

# the editor: the same list with its own rows (Turkish on a Turkish phone, English otherwise)
ITEM_TEXT='0x7f010865'; ROW_TEXT='0x7f01086b'; EYE='0x7f090174'; EYE_OFF='0x7f090175'; ARROW='0x7f09013f'
MENU='Lbare/Menu;'
open(d+'/smali_classes3/bare/Edit.smali','w',encoding='utf-8').write(""".class public final Lbare/Edit;
.super Landroid/widget/BaseAdapter;
.implements Landroid/view/View$OnClickListener;

.field public list:Landroid/widget/ListView;
.field public old:Landroid/widget/ListAdapter;
.field public model:Ls59;
.field public shown:Ljava/util/ArrayList;
.field public hidden:Ljava/util/ArrayList;
.field public size:F
.field public face:Landroid/graphics/Typeface;
.field public color:I
.field public height:I

.method public constructor <init>(Landroid/widget/ListView;Landroid/view/View;)V
    .locals 8
    invoke-direct {p0}, Landroid/widget/BaseAdapter;-><init>()V
    iput-object p1, p0, Lbare/Edit;->list:Landroid/widget/ListView;
    invoke-virtual {p1}, Landroid/widget/ListView;->getAdapter()Landroid/widget/ListAdapter;
    move-result-object v0
    iput-object v0, p0, Lbare/Edit;->old:Landroid/widget/ListAdapter;
    check-cast v0, Lov9;
    iget-object v0, v0, Lov9;->q:Ls59;
    iput-object v0, p0, Lbare/Edit;->model:Ls59;
    # look exactly like the row that was pressed
    const v1, """+ITEM_TEXT+"""
    invoke-virtual {p2, v1}, Landroid/view/View;->findViewById(I)Landroid/view/View;
    move-result-object v1
    if-nez v1, :found
    const v1, """+ROW_TEXT+"""
    invoke-virtual {p2, v1}, Landroid/view/View;->findViewById(I)Landroid/view/View;
    move-result-object v1
    :found
    check-cast v1, Landroid/widget/TextView;
    invoke-virtual {v1}, Landroid/widget/TextView;->getTextSize()F
    move-result v2
    iput v2, p0, Lbare/Edit;->size:F
    invoke-virtual {v1}, Landroid/widget/TextView;->getTypeface()Landroid/graphics/Typeface;
    move-result-object v2
    iput-object v2, p0, Lbare/Edit;->face:Landroid/graphics/Typeface;
    invoke-virtual {v1}, Landroid/widget/TextView;->getCurrentTextColor()I
    move-result v2
    iput v2, p0, Lbare/Edit;->color:I
    invoke-virtual {p2}, Landroid/view/View;->getHeight()I
    move-result v2
    iput v2, p0, Lbare/Edit;->height:I

    # entries in order, one null between groups
    new-instance v1, Ljava/util/ArrayList;
    invoke-direct {v1}, Ljava/util/ArrayList;-><init>()V
    iput-object v1, p0, Lbare/Edit;->shown:Ljava/util/ArrayList;
    iget-object v2, v0, Lzu8;->r:Ljava/util/ArrayList;
    invoke-virtual {v2}, Ljava/util/ArrayList;->size()I
    move-result v2
    const/4 v3, 0x0
    const/4 v4, 0x0
    const/4 v5, 0x0
    :items
    if-ge v3, v2, :items_done
    invoke-static {v0, v3}, """+MENU+"""->at(Ls59;I)Ljava/lang/String;
    move-result-object v6
    if-nez v6, :entry
    # a gap: remember it only if entries came before
    invoke-virtual {v1}, Ljava/util/ArrayList;->size()I
    move-result v4
    goto :item_next
    :entry
    if-eqz v4, :add
    invoke-virtual {v1, v5}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z
    const/4 v4, 0x0
    :add
    invoke-virtual {v1, v6}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z
    :item_next
    add-int/lit8 v3, v3, 0x1
    goto :items
    :items_done

    new-instance v1, Ljava/util/ArrayList;
    invoke-direct {v1}, Ljava/util/ArrayList;-><init>()V
    iput-object v1, p0, Lbare/Edit;->hidden:Ljava/util/ArrayList;
    invoke-static {}, """+MENU+"""->prefs()Landroid/content/SharedPreferences;
    move-result-object v2
    invoke-interface {v2}, Landroid/content/SharedPreferences;->getAll()Ljava/util/Map;
    move-result-object v2
    invoke-interface {v2}, Ljava/util/Map;->keySet()Ljava/util/Set;
    move-result-object v2
    invoke-interface {v2}, Ljava/util/Set;->iterator()Ljava/util/Iterator;
    move-result-object v2
    :keys
    invoke-interface {v2}, Ljava/util/Iterator;->hasNext()Z
    move-result v3
    if-eqz v3, :keys_done
    invoke-interface {v2}, Ljava/util/Iterator;->next()Ljava/lang/Object;
    move-result-object v3
    check-cast v3, Ljava/lang/String;
    const-string v4, "h:"
    invoke-virtual {v3, v4}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z
    move-result v4
    if-eqz v4, :keys
    const/4 v4, 0x2
    invoke-virtual {v3, v4}, Ljava/lang/String;->substring(I)Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v1, v3}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z
    goto :keys
    :keys_done
    return-void
.end method

# rows: 0 done, then the entries, then (if any) a header and the hidden ones, then reset
.method public getCount()I
    .locals 3
    iget-object v0, p0, Lbare/Edit;->shown:Ljava/util/ArrayList;
    invoke-virtual {v0}, Ljava/util/ArrayList;->size()I
    move-result v0
    add-int/lit8 v0, v0, 0x2
    iget-object v1, p0, Lbare/Edit;->hidden:Ljava/util/ArrayList;
    invoke-virtual {v1}, Ljava/util/ArrayList;->size()I
    move-result v1
    if-eqz v1, :done
    add-int/2addr v0, v1
    add-int/lit8 v0, v0, 0x1
    :done
    return v0
.end method

.method public getItem(I)Ljava/lang/Object;
    .locals 1
    const/4 v0, 0x0
    return-object v0
.end method

.method public getItemId(I)J
    .locals 2
    int-to-long v0, p1
    return-wide v0
.end method

.method public word(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    .locals 2
    invoke-static {}, Ljava/util/Locale;->getDefault()Ljava/util/Locale;
    move-result-object v0
    invoke-virtual {v0}, Ljava/util/Locale;->getLanguage()Ljava/lang/String;
    move-result-object v0
    const-string v1, "tr"
    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :english
    return-object p1
    :english
    return-object p2
.end method

.method public px(I)I
    .locals 2
    iget-object v0, p0, Lbare/Edit;->list:Landroid/widget/ListView;
    invoke-virtual {v0}, Landroid/view/View;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {v0}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v0
    iget v0, v0, Landroid/util/DisplayMetrics;->density:F
    int-to-float v1, p1
    mul-float/2addr v0, v1
    float-to-int v0, v0
    return v0
.end method

.method public row()Landroid/widget/LinearLayout;
    .locals 6
    iget-object v0, p0, Lbare/Edit;->list:Landroid/widget/ListView;
    invoke-virtual {v0}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v0
    new-instance v1, Landroid/widget/LinearLayout;
    invoke-direct {v1, v0}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V
    const/16 v0, 0x10
    invoke-virtual {v1, v0}, Landroid/widget/LinearLayout;->setGravity(I)V
    iget v2, p0, Lbare/Edit;->height:I
    invoke-virtual {v1, v2}, Landroid/view/View;->setMinimumHeight(I)V
    invoke-virtual {p0, v0}, Lbare/Edit;->px(I)I
    move-result v2
    const/4 v3, 0x4
    invoke-virtual {p0, v3}, Lbare/Edit;->px(I)I
    move-result v3
    const/4 v4, 0x0
    invoke-virtual {v1, v2, v4, v3, v4}, Landroid/view/View;->setPadding(IIII)V
    # the row takes its own taps, so the menu never acts on them
    const/4 v2, -0x1
    invoke-static {v2}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;
    move-result-object v2
    invoke-virtual {v1, v2}, Landroid/view/View;->setTag(Ljava/lang/Object;)V
    invoke-virtual {v1, p0}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V
    return-object v1
.end method

.method public text(Landroid/widget/LinearLayout;Ljava/lang/String;)Landroid/widget/TextView;
    .locals 5
    new-instance v0, Landroid/widget/TextView;
    invoke-virtual {p1}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v1
    invoke-direct {v0, v1}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V
    invoke-virtual {v0, p2}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V
    const/4 v1, 0x0
    iget v2, p0, Lbare/Edit;->size:F
    invoke-virtual {v0, v1, v2}, Landroid/widget/TextView;->setTextSize(IF)V
    iget-object v1, p0, Lbare/Edit;->face:Landroid/graphics/Typeface;
    invoke-virtual {v0, v1}, Landroid/widget/TextView;->setTypeface(Landroid/graphics/Typeface;)V
    iget v1, p0, Lbare/Edit;->color:I
    invoke-virtual {v0, v1}, Landroid/widget/TextView;->setTextColor(I)V
    const/4 v1, 0x1
    invoke-virtual {v0, v1}, Landroid/widget/TextView;->setSingleLine(Z)V
    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;
    const/4 v2, -0x2
    const/high16 v3, 0x3f800000
    invoke-direct {v1, v2, v2, v3}, Landroid/widget/LinearLayout$LayoutParams;-><init>(IIF)V
    invoke-virtual {p1, v0, v1}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V
    return-object v0
.end method

# an icon button; its tag is action * 1000 + index
.method public icon(Landroid/widget/LinearLayout;IFI)V
    .locals 4
    new-instance v0, Landroid/widget/ImageView;
    invoke-virtual {p1}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v1
    invoke-direct {v0, v1}, Landroid/widget/ImageView;-><init>(Landroid/content/Context;)V
    invoke-virtual {v0, p2}, Landroid/widget/ImageView;->setImageResource(I)V
    iget v1, p0, Lbare/Edit;->color:I
    invoke-virtual {v0, v1}, Landroid/widget/ImageView;->setColorFilter(I)V
    invoke-virtual {v0, p3}, Landroid/view/View;->setRotation(F)V
    const/16 v1, 0xa
    invoke-virtual {p0, v1}, Lbare/Edit;->px(I)I
    move-result v1
    invoke-virtual {v0, v1, v1, v1, v1}, Landroid/view/View;->setPadding(IIII)V
    invoke-static {p4}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;
    move-result-object v1
    invoke-virtual {v0, v1}, Landroid/view/View;->setTag(Ljava/lang/Object;)V
    invoke-virtual {v0, p0}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V
    const/16 v1, 0x2c
    invoke-virtual {p0, v1}, Lbare/Edit;->px(I)I
    move-result v1
    new-instance v2, Landroid/widget/LinearLayout$LayoutParams;
    invoke-direct {v2, v1, v1}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V
    invoke-virtual {p1, v0, v2}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V
    return-void
.end method

.method public getView(ILandroid/view/View;Landroid/view/ViewGroup;)Landroid/view/View;
    .locals 9
    invoke-virtual {p0}, Lbare/Edit;->row()Landroid/widget/LinearLayout;
    move-result-object v0
    iget-object v1, p0, Lbare/Edit;->shown:Ljava/util/ArrayList;
    invoke-virtual {v1}, Ljava/util/ArrayList;->size()I
    move-result v2

    if-nez p1, :not_done
    const-string v3, "✓  Bitti"
    const-string v4, "✓  Done"
    invoke-virtual {p0, v3, v4}, Lbare/Edit;->word(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    invoke-virtual {p0, v0, v3}, Lbare/Edit;->text(Landroid/widget/LinearLayout;Ljava/lang/String;)Landroid/widget/TextView;
    const/4 v3, 0x0
    invoke-static {v3}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;
    move-result-object v3
    invoke-virtual {v0, v3}, Landroid/view/View;->setTag(Ljava/lang/Object;)V
    return-object v0

    :not_done
    add-int/lit8 v3, p1, -0x1
    if-ge v3, v2, :below
    invoke-virtual {v1, v3}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;
    move-result-object v4
    check-cast v4, Ljava/lang/String;
    if-nez v4, :entry
    # divider between groups
    new-instance v5, Landroid/view/View;
    invoke-virtual {v0}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v6
    invoke-direct {v5, v6}, Landroid/view/View;-><init>(Landroid/content/Context;)V
    const/4 v6, 0x2
    invoke-virtual {v5, v6}, Landroid/view/View;->setMinimumHeight(I)V
    const v6, 0x33808080
    invoke-virtual {v5, v6}, Landroid/view/View;->setBackgroundColor(I)V
    return-object v5
    :entry
    invoke-virtual {p0, v0, v4}, Lbare/Edit;->text(Landroid/widget/LinearLayout;Ljava/lang/String;)Landroid/widget/TextView;
    const v5, """+ARROW+"""
    const/high16 v6, 0x42b40000
    add-int/lit16 v7, v3, 0x7d0
    invoke-virtual {p0, v0, v5, v6, v7}, Lbare/Edit;->icon(Landroid/widget/LinearLayout;IFI)V
    const/high16 v6, 0x43870000
    add-int/lit16 v7, v3, 0xbb8
    invoke-virtual {p0, v0, v5, v6, v7}, Lbare/Edit;->icon(Landroid/widget/LinearLayout;IFI)V
    const v5, """+EYE+"""
    const/4 v6, 0x0
    add-int/lit16 v7, v3, 0x3e8
    invoke-virtual {p0, v0, v5, v6, v7}, Lbare/Edit;->icon(Landroid/widget/LinearLayout;IFI)V
    return-object v0

    :below
    sub-int v3, v3, v2
    iget-object v1, p0, Lbare/Edit;->hidden:Ljava/util/ArrayList;
    invoke-virtual {v1}, Ljava/util/ArrayList;->size()I
    move-result v4
    if-eqz v4, :reset
    if-nez v3, :hidden_entry
    const-string v5, "Gizlenenler"
    const-string v6, "Hidden"
    invoke-virtual {p0, v5, v6}, Lbare/Edit;->word(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v5
    invoke-virtual {p0, v0, v5}, Lbare/Edit;->text(Landroid/widget/LinearLayout;Ljava/lang/String;)Landroid/widget/TextView;
    move-result-object v5
    const/high16 v6, 0x3f000000
    invoke-virtual {v5, v6}, Landroid/view/View;->setAlpha(F)V
    return-object v0
    :hidden_entry
    add-int/lit8 v3, v3, -0x1
    if-ge v3, v4, :reset
    invoke-virtual {v1, v3}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;
    move-result-object v5
    check-cast v5, Ljava/lang/String;
    invoke-virtual {p0, v0, v5}, Lbare/Edit;->text(Landroid/widget/LinearLayout;Ljava/lang/String;)Landroid/widget/TextView;
    move-result-object v5
    const/high16 v6, 0x3f000000
    invoke-virtual {v5, v6}, Landroid/view/View;->setAlpha(F)V
    const v5, """+EYE_OFF+"""
    const/4 v6, 0x0
    add-int/lit16 v7, v3, 0xfa0
    invoke-virtual {p0, v0, v5, v6, v7}, Lbare/Edit;->icon(Landroid/widget/LinearLayout;IFI)V
    return-object v0

    :reset
    const-string v5, "Sıfırla"
    const-string v6, "Reset"
    invoke-virtual {p0, v5, v6}, Lbare/Edit;->word(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v5
    invoke-virtual {p0, v0, v5}, Lbare/Edit;->text(Landroid/widget/LinearLayout;Ljava/lang/String;)Landroid/widget/TextView;
    const/16 v5, 0x1388
    invoke-static {v5}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;
    move-result-object v5
    invoke-virtual {v0, v5}, Landroid/view/View;->setTag(Ljava/lang/Object;)V
    return-object v0
.end method

# save the positions of the group around index i
.method public save(I)V
    .locals 7
    iget-object v0, p0, Lbare/Edit;->shown:Ljava/util/ArrayList;
    :back
    if-lez p1, :start
    add-int/lit8 v1, p1, -0x1
    invoke-virtual {v0, v1}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;
    move-result-object v1
    if-eqz v1, :start
    add-int/lit8 p1, p1, -0x1
    goto :back
    :start
    invoke-static {}, """+MENU+"""->prefs()Landroid/content/SharedPreferences;
    move-result-object v1
    invoke-interface {v1}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v1
    const/4 v2, 0x0
    :next
    invoke-virtual {v0}, Ljava/util/ArrayList;->size()I
    move-result v3
    if-ge p1, v3, :done
    invoke-virtual {v0, p1}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;
    move-result-object v3
    if-eqz v3, :done
    check-cast v3, Ljava/lang/String;
    const-string v4, "o:"
    invoke-virtual {v4, v3}, Ljava/lang/String;->concat(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    invoke-interface {v1, v3, v2}, Landroid/content/SharedPreferences$Editor;->putInt(Ljava/lang/String;I)Landroid/content/SharedPreferences$Editor;
    add-int/lit8 v2, v2, 0x1
    add-int/lit8 p1, p1, 0x1
    goto :next
    :done
    invoke-interface {v1}, Landroid/content/SharedPreferences$Editor;->apply()V
    return-void
.end method

.method public onClick(Landroid/view/View;)V
    .locals 9
    invoke-virtual {p1}, Landroid/view/View;->getTag()Ljava/lang/Object;
    move-result-object v0
    check-cast v0, Ljava/lang/Integer;
    invoke-virtual {v0}, Ljava/lang/Integer;->intValue()I
    move-result v0
    if-ltz v0, :out
    div-int/lit16 v1, v0, 0x3e8
    rem-int/lit16 v0, v0, 0x3e8
    iget-object v2, p0, Lbare/Edit;->shown:Ljava/util/ArrayList;
    iget-object v3, p0, Lbare/Edit;->hidden:Ljava/util/ArrayList;
    invoke-static {}, """+MENU+"""->prefs()Landroid/content/SharedPreferences;
    move-result-object v4
    invoke-interface {v4}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v4

    if-nez v1, :not_done
    iget-object v5, p0, Lbare/Edit;->model:Ls59;
    invoke-static {v5}, """+MENU+"""->apply(Ls59;)V
    iget-object v5, p0, Lbare/Edit;->list:Landroid/widget/ListView;
    iget-object v6, p0, Lbare/Edit;->old:Landroid/widget/ListAdapter;
    invoke-virtual {v5, v6}, Landroid/widget/ListView;->setAdapter(Landroid/widget/ListAdapter;)V
    return-void

    :not_done
    const/4 v5, 0x1
    if-ne v1, v5, :not_hide
    # never hide the last entry: there would be nothing left to long press
    const/4 v5, 0x0
    const/4 v6, 0x0
    :count
    invoke-virtual {v2}, Ljava/util/ArrayList;->size()I
    move-result v7
    if-ge v5, v7, :counted
    invoke-virtual {v2, v5}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;
    move-result-object v7
    if-eqz v7, :count_next
    add-int/lit8 v6, v6, 0x1
    :count_next
    add-int/lit8 v5, v5, 0x1
    goto :count
    :counted
    const/4 v5, 0x2
    if-lt v6, v5, :out
    invoke-virtual {v2, v0}, Ljava/util/ArrayList;->remove(I)Ljava/lang/Object;
    move-result-object v5
    check-cast v5, Ljava/lang/String;
    invoke-virtual {v3, v5}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z
    const-string v6, "h:"
    invoke-virtual {v6, v5}, Ljava/lang/String;->concat(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v5
    const/4 v6, 0x1
    invoke-interface {v4, v5, v6}, Landroid/content/SharedPreferences$Editor;->putBoolean(Ljava/lang/String;Z)Landroid/content/SharedPreferences$Editor;
    goto :changed

    :not_hide
    const/4 v5, 0x4
    if-ne v1, v5, :not_show
    invoke-virtual {v3, v0}, Ljava/util/ArrayList;->remove(I)Ljava/lang/Object;
    move-result-object v5
    check-cast v5, Ljava/lang/String;
    invoke-virtual {v2, v5}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z
    const-string v6, "h:"
    invoke-virtual {v6, v5}, Ljava/lang/String;->concat(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v5
    invoke-interface {v4, v5}, Landroid/content/SharedPreferences$Editor;->remove(Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    goto :changed

    :not_show
    const/4 v5, 0x5
    if-ne v1, v5, :move
    invoke-interface {v4}, Landroid/content/SharedPreferences$Editor;->clear()Landroid/content/SharedPreferences$Editor;
    invoke-virtual {v2, v3}, Ljava/util/ArrayList;->addAll(Ljava/util/Collection;)Z
    invoke-virtual {v3}, Ljava/util/ArrayList;->clear()V
    goto :changed

    :move
    const/4 v5, 0x2
    if-ne v1, v5, :down
    add-int/lit8 v5, v0, -0x1
    goto :swap
    :down
    add-int/lit8 v5, v0, 0x1
    :swap
    if-ltz v5, :out
    invoke-virtual {v2}, Ljava/util/ArrayList;->size()I
    move-result v6
    if-ge v5, v6, :out
    invoke-virtual {v2, v5}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;
    move-result-object v6
    if-eqz v6, :out
    invoke-static {v2, v0, v5}, Ljava/util/Collections;->swap(Ljava/util/List;II)V
    invoke-virtual {p0, v5}, Lbare/Edit;->save(I)V
    invoke-virtual {p0}, Landroid/widget/BaseAdapter;->notifyDataSetChanged()V
    return-void

    :changed
    invoke-interface {v4}, Landroid/content/SharedPreferences$Editor;->apply()V
    invoke-virtual {p0}, Landroid/widget/BaseAdapter;->notifyDataSetChanged()V
    :out
    return-void
.end method
""")
