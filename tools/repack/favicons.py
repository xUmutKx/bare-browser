#!/usr/bin/env python3
# Bare. Common sites show a black-tile, white-glyph icon in place of their own favicon.
# For an `apktool d -r` decoded 2.3.0 armeabi-v7a APK. Icons are the ones in icons/ next to this script.
# Usage: favicons.py <decoded dir>
import sys,os
from PIL import Image,ImageChops
d=sys.argv[1]
ICONS=os.path.join(os.path.dirname(os.path.abspath(__file__)),'icons')
# site: icon names to try in the pack
want='''duckduckgo.com:duckduckgo
google.com:google
google.com.tr:google
bing.com:bing
search.brave.com:brave
brave.com:brave
yandex.com:yandex
yandex.com.tr:yandex
startpage.com:startpage
ecosia.org:ecosia
qwant.com:qwant
search.yahoo.com:yahoo,yahoo_mail
perplexity.ai:perplexity
kagi.com:kagi
reddit.com:reddit
youtube.com:youtube
instagram.com:instagram
x.com:x,twitter_x,x_twitter,twitter
twitter.com:twitter
facebook.com:facebook
whatsapp.com:whatsapp
telegram.org:telegram
discord.com:discord
twitch.tv:twitch
tiktok.com:tiktok
linkedin.com:linkedin
pinterest.com:pinterest
tumblr.com:tumblr
snapchat.com:snapchat
threads.net:threads
mastodon.social:mastodon
bsky.app:bluesky
quora.com:quora
medium.com:medium
wikipedia.org:wikipedia
github.com:github
gitlab.com:gitlab
stackoverflow.com:stackoverflow,stack_exchange,stackexchange
claude.ai:claude
chatgpt.com:chatgpt,openai
gemini.google.com:gemini,google_gemini
copilot.microsoft.com:copilot,microsoft_copilot
chat.deepseek.com:deepseek
mail.google.com:gmail
drive.google.com:google_drive,drive
maps.google.com:google_maps,maps
translate.google.com:google_translate,translate
news.google.com:google_news
photos.google.com:google_photos
calendar.google.com:calendar_google
play.google.com:google_play,play_store,google_play_store
outlook.live.com:outlook,microsoft_outlook
proton.me:proton,protonmail,proton_mail
netflix.com:netflix
primevideo.com:prime_video,amazon_prime_video
disneyplus.com:disney_plus,disneyplus
spotify.com:spotify
soundcloud.com:soundcloud
steampowered.com:steam
epicgames.com:epic_games
amazon.com:amazon,amazon_shopping
amazon.com.tr:amazon,amazon_shopping
trendyol.com:trendyol
hepsiburada.com:hepsiburada
sahibinden.com:sahibinden
n11.com:n11
aliexpress.com:aliexpress
temu.com:temu
ebay.com:ebay
paypal.com:paypal
binance.com:binance
notion.so:notion
trello.com:trello
slack.com:slack
zoom.us:zoom
dropbox.com:dropbox
figma.com:figma
canva.com:canva
speedtest.net:speedtest
imdb.com:imdb
duolingo.com:duolingo
shazam.com:shazam
archive.org:internet_archive,archive
news.ycombinator.com:hacker_news,hackernews,ycombinator
f-droid.org:f_droid,fdroid
apkmirror.com:apkmirror
eksisozluk.com:eksi_sozluk,eksisozluk'''
os.makedirs(d+'/assets/bare_fav',exist_ok=True); sites=0
def glyph(path):
    """The white glyph of a black-tile icon without its tile, filling the square."""
    im=Image.open(path).convert('RGBA')
    a=ImageChops.multiply(im.convert('L'),im.getchannel('A'))
    a=a.crop(a.point(lambda v:255 if v>24 else 0).getbbox())
    side=round(max(a.size)*1.08); square=Image.new('L',(side,side),0)
    square.paste(a,((side-a.width)//2,(side-a.height)//2))
    out=Image.new('RGBA',(256,256),(255,255,255,0)); out.putalpha(square.resize((256,256),Image.LANCZOS))
    return out
for line in want.split('\n'):
    site,names=line.split(':')
    n=next((x for x in names.split(',') if os.path.exists(f'{ICONS}/{x}.png')),None)
    if not n: continue
    glyph(f'{ICONS}/{n}.png').save(f'{d}/assets/bare_fav/{site}.png'); sites+=1

def insert(path,method,code):
    s=open(path).read(); a=s.index(method); b=s.index('\n',s.index('.locals',a))+1
    assert s.count(method)==1
    open(path,'w').write(s[:b]+code+s[b:])
CB='Lorg/chromium/components/favicon/LargeIconBridge$LargeIconCallback;'
TAB='Lorg/chromium/chrome/browser/tab/Tab;'
# page favicons (toolbar, tab list)
old=d+'/smali/org/chromium/chrome/browser/tab/TabFavicon.smali'
insert(old,'.method public static onFaviconAvailable(',
 f'\n    invoke-static {{p0, p1}}, Lbare/Fav;->tab({TAB}Landroid/graphics/Bitmap;)Landroid/graphics/Bitmap;\n\n    move-result-object p1\n')
# icons looked up by address (new tab, suggestions, history, bookmarks)
insert(d+'/smali_classes2/go8.smali','.method public final b(Lorg/chromium/url/GURL;II'+CB+')Z',
 f'\n    invoke-static {{p1, p4}}, Lbare/Fav;->wrap(Lorg/chromium/url/GURL;{CB}){CB}\n\n    move-result-object p4\n')
# search engine list and address bar: the icons bundled for them are picked by host here
se=d+'/smali/f81.smali'
s=open(se).read(); x='    :cond_1\n    const/4 v1, 0x0\n'; assert s.count(x)==1
s=s.replace(x,'''    :cond_1
    if-eqz p1, :bare_none

    const-string v1, "https://"

    invoke-virtual {v1, p1}, Ljava/lang/String;->concat(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    invoke-static {v1}, Lbare/Fav;->find(Ljava/lang/String;)Landroid/graphics/Bitmap;

    move-result-object v1

    if-eqz v1, :bare_none

    return-object v1

    :bare_none
    const/4 v1, 0x0
'''); open(se,'w').write(s)

# classes.dex is at the method-reference limit: the patched class moves to the new dex
os.makedirs(d+'/smali_classes3/bare',exist_ok=True)
os.rename(old,d+'/smali_classes3/TabFavicon.smali')
os.rename(se,d+'/smali_classes3/f81.smali')

open(d+'/smali_classes3/bare/Fav.smali','w').write(f""".class public final Lbare/Fav;
.super Ljava/lang/Object;
.implements {CB}

.field public spec:Ljava/lang/String;
.field public next:{CB}

.method public constructor <init>()V
    .locals 0
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    return-void
.end method

# the icon for an address: the host, then each parent domain, looked up in assets/bare_fav
.method public static find(Ljava/lang/String;)Landroid/graphics/Bitmap;
    .locals 5
    const/4 v4, 0x0
    if-eqz p0, :none
    const-string v0, "http"
    invoke-virtual {{p0, v0}}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z
    move-result v0
    if-eqz v0, :none
    invoke-static {{p0}}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;
    move-result-object v0
    invoke-virtual {{v0}}, Landroid/net/Uri;->getHost()Ljava/lang/String;
    move-result-object v0
    if-eqz v0, :none
    const-class v1, Lbare/Fav;
    invoke-virtual {{v1}}, Ljava/lang/Class;->getClassLoader()Ljava/lang/ClassLoader;
    move-result-object v1
    :again
    new-instance v2, Ljava/lang/StringBuilder;
    invoke-direct {{v2}}, Ljava/lang/StringBuilder;-><init>()V
    const-string v3, "assets/bare_fav/"
    invoke-virtual {{v2, v3}}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {{v2, v0}}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v3, ".png"
    invoke-virtual {{v2, v3}}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {{v2}}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v2
    invoke-virtual {{v1, v2}}, Ljava/lang/ClassLoader;->getResourceAsStream(Ljava/lang/String;)Ljava/io/InputStream;
    move-result-object v2
    if-eqz v2, :parent
    invoke-static {{v2}}, Landroid/graphics/BitmapFactory;->decodeStream(Ljava/io/InputStream;)Landroid/graphics/Bitmap;
    move-result-object v4
    invoke-static {{v4}}, Lbare/Icons;->themed(Landroid/graphics/Bitmap;)Landroid/graphics/Bitmap;
    move-result-object v4
    return-object v4
    :parent
    const/16 v2, 0x2e
    invoke-virtual {{v0, v2}}, Ljava/lang/String;->indexOf(I)I
    move-result v2
    if-ltz v2, :none
    add-int/lit8 v2, v2, 0x1
    invoke-virtual {{v0, v2}}, Ljava/lang/String;->substring(I)Ljava/lang/String;
    move-result-object v0
    goto :again
    :none
    return-object v4
.end method

.method public static tab({TAB}Landroid/graphics/Bitmap;)Landroid/graphics/Bitmap;
    .locals 1
    if-eqz p0, :keep
    invoke-interface {{p0}}, {TAB}->getUrl()Lorg/chromium/url/GURL;
    move-result-object v0
    if-eqz v0, :keep
    iget-object v0, v0, Lorg/chromium/url/GURL;->a:Ljava/lang/String;
    invoke-static {{v0}}, Lbare/Fav;->find(Ljava/lang/String;)Landroid/graphics/Bitmap;
    move-result-object v0
    if-eqz v0, :keep
    return-object v0
    :keep
    return-object p1
.end method

.method public static wrap(Lorg/chromium/url/GURL;{CB}){CB}
    .locals 2
    new-instance v0, Lbare/Fav;
    invoke-direct {{v0}}, Lbare/Fav;-><init>()V
    iget-object v1, p0, Lorg/chromium/url/GURL;->a:Ljava/lang/String;
    iput-object v1, v0, Lbare/Fav;->spec:Ljava/lang/String;
    iput-object p1, v0, Lbare/Fav;->next:{CB}
    return-object v0
.end method

.method public onLargeIconAvailable(Landroid/graphics/Bitmap;IZI)V
    .locals 2
    iget-object v0, p0, Lbare/Fav;->spec:Ljava/lang/String;
    invoke-static {{v0}}, Lbare/Fav;->find(Ljava/lang/String;)Landroid/graphics/Bitmap;
    move-result-object v0
    if-eqz v0, :keep
    move-object p1, v0
    const/4 p2, 0x0
    const/4 p3, 0x0
    const/4 p4, 0x1
    :keep
    iget-object v1, p0, Lbare/Fav;->next:{CB}
    invoke-interface {{v1, p1, p2, p3, p4}}, {CB}->onLargeIconAvailable(Landroid/graphics/Bitmap;IZI)V
    return-void
.end method
""")
# the address bar: its colour follows the site, so the glyph picks its colour as it is drawn
bar=d+'/smali/w19.smali'; s=open(bar).read(); a=s.index('.method public final draw(Landroid/graphics/Canvas;)V'); b=s.index('\n',s.index('.locals',a))+1
open(bar,'w').write(s[:b]+'\n    iget-boolean v0, p0, Lw19;->r:Z\n\n    sput-boolean v0, Lbare/Icons;->dark:Z\n'+s[b:])
view=d+'/smali/org/chromium/chrome/browser/omnibox/status/StatusView.smali'
insert(view,'.method public final c(Landroid/graphics/drawable/Drawable;ILy1c;)V',
 '\n    invoke-static {p1}, Lbare/Icons;->adapt(Landroid/graphics/drawable/Drawable;)Landroid/graphics/drawable/Drawable;\n\n    move-result-object p1\n')
os.rename(view,d+'/smali_classes3/StatusView.smali')
print('favicons:',sites,'sites')
