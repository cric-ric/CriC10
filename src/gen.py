import os,html,sys
sys.path.insert(0,os.path.dirname(__file__)); from data import APPS,UI
from priv import P,C
LANGS=["en","fr","es"]
names=sorted(APPS,key=lambda s:APPS[s]["name"].lower())
def e(x): return html.escape(x,quote=True)
def alt(path,l): return {k:("https://cric-10.com"+UI[k]["pre"]+path) for k in LANGS}
JS=("<script>(function(){try{if(document.documentElement.lang!='en'||localStorage.getItem('lang'))return;"
 "var l=(navigator.language||'en').slice(0,2);if(l=='fr'||l=='es')location.replace('/'+l+location.pathname+location.search)}catch(e){}})()</script>")
def head(l,path,title,desc,extra=""):
    u=UI[l]
    links="".join(f'<link rel="alternate" hreflang="{k}" href="{alt(path,k)[k]}">' for k in LANGS)+f'<link rel="alternate" hreflang="x-default" href="https://cric-10.com{path}">'
    sw="".join(f'<a href="{UI[k]["pre"]}{path}" hreflang="{k}"{" class=cur" if k==l else ""} onclick="try{{localStorage.setItem(\'lang\',\'{k}\')}}catch(e){{}}">{k.upper()}</a>' for k in LANGS)
    nav="".join(f'<a href="{u["pre"]}/{s}/">{e(APPS[s]["name"])}</a>' for s in names)
    return f'''<!doctype html>
<html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{e(desc)}">
<link rel="icon" type="image/svg+xml" href="/logo.svg"><link rel="stylesheet" href="/style.css">{links}{extra}{JS if l=="en" else ""}</head><body>
<header><a class="logo" href="{u["pre"]}/"><img src="/logo.svg" alt="" width="36" height="36">CriC-10</a><div class="lang">{sw}</div><nav>{nav}</nav></header>
<main>
'''
def foot(l): u=UI[l]; return f'</main>\n<footer>© 2026 CriC-10 · <a href="{u["pre"]}/">{u["home"]}</a></footer>\n</body></html>\n'
def icon(s,cls):
    if os.path.exists(f'{s}/img/icon.png'): return f'<img class="{cls}" src="/{s}/img/icon.png" alt="" width="64" height="64">'
    return f'<div class="{cls}">{e(APPS[s]["name"][:2])}</div>'
def im(s,n,l):
    b,x=n.rsplit(".",1); return f"{b}_{l}.{x}" if os.path.exists(f"{s}/img/{b}_{l}.{x}") else n
def out(l,path,txt):
    d=("" if l=="en" else l+"/")+path; os.makedirs(os.path.dirname(d) or ".",exist_ok=True); open(d,"w").write(txt)
def page(s,l):
    a=APPS[s];t=a[l];u=UI[l];n=e(a["name"])
    ex=(f'<link rel="icon" href="/{s}/img/icon.png">' if os.path.exists(f'{s}/img/icon.png') else '')+(f'<meta property="og:image" content="https://cric-10.com/{s}/img/{im(s,'feature.jpg',l)}">' if os.path.exists(f'{s}/img/feature.jpg') else '')
    h=head(l,f"/{s}/",f'{n} – CriC-10',t["tagline"]+" "+t["desc"][:100],ex)
    h+=f'<h1 class="app">{icon(s,"ic0")}{n}</h1>\n<p class="lead">{e(t["tagline"])}</p>\n<p>{e(t["desc"])}</p>\n'
    if a.get("hero") and os.path.exists(f'{s}/img/feature.jpg'): h+=f'<img class="hero" src="/{s}/img/{im(s,'feature.jpg',l)}" alt="{n} – {u["feat"]}" width="1024" height="500">\n'
    h+="<ul>\n"+"".join(f"<li>{e(f)}</li>\n" for f in t["feats"])+"</ul>\n"
    w=a.get("wide"); pre="shot" if w else "phone"; dim='width="1200" height="540"' if w else f'width="{a.get("pw",450)}" height="900"'
    alts=t.get("alts") or [f"{a['name']} {u['shot']} {i}" for i in range(1,a["shots"]+1)]
    h+=f'<div class="shots{" wide" if w else ""}">'+"".join(f'<img src="/{s}/img/{im(s,f"{pre}_{i}.jpg",l)}" alt="{e(alts[i-1])}" {dim} loading="lazy">' for i in range(1,a["shots"]+1))+"</div>\n"
    h+=f'<h2>{u["get"]}</h2>\n<div class="badges">\n'+"".join(f'<span class="badge">{u["coming"]}<b>{x}</b></span>\n' for x in a["stores"])+'</div>\n'
    h+=f'<p><a href="{u["pre"]}/{s}/privacy.html">{u["priv"]}</a></p>\n'
    m=a["contact"]
    h+=f'''<h2 id="contact">{u["cf_h"]}</h2>
<form class="cform" method="post" action="/api/contact" data-ok="{e(u["cf_ok"])}" data-err="{e(u["cf_err"]+m)}">
<input type="hidden" name="app" value="{s}"><input type="hidden" name="lang" value="{l}"><input type="hidden" name="t" value="">
<label class="hp">Website<input name="website" tabindex="-1" autocomplete="off"></label>
<label>{u["cf_email"]}<input type="email" name="email" required maxlength="200" autocomplete="email"></label>
<label>{u["cf_name"]}<input name="name" maxlength="100" autocomplete="name"></label>
<label>{u["cf_msg"]}<textarea name="message" required minlength="2" maxlength="5000" rows="5"></textarea></label>
<button type="submit">{u["cf_send"]}</button><p class="cres" role="status"></p>
</form>
<p class="small">{u["cf_note"]}<a href="mailto:{m}">{m}</a>.</p>
<script src="/contact.js" defer></script>
'''
    out(l,f"{s}/index.html",h+foot(l))
def privacy(s,l):
    a=APPS[s];t=a[l];u=UI[l];n=e(a["name"])
    h=head(l,f"/{s}/privacy.html",f'{n} – {u["privh"]} – CriC-10',f'{u["privh"]}: {a["name"]}.')
    p=P[s][l];c=C[l]
    h+=f'<h1>{n} – {u["privh"]}</h1>\n<p><i>{u["by"].format(n=n)}{u["last"]}{t["upd"]}.</i></p>\n<p>{p["intro"]}</p>\n<ul>\n'+"".join(f"<li>{i}</li>\n" for i in p["items"])+"</ul>\n"
    h+=f'<h2>{c["h_ret"]}</h2>\n<p>{p["ret"]}</p>\n<h2>{c["h_kids"]}</h2>\n<p>{c["kids"]}</p>\n<h2>{c["h_sec"]}</h2>\n<p>{c["sec"]}</p>\n<h2>{c["h_rights"]}</h2>\n<p>{c["rights"]}</p>\n<h2>{c["h_who"]}</h2>\n<p>{c["who"]} {c["chg"]}</p>\n'
    h+=f'<p>{u["contact"]}<a href="mailto:{a["contact"]}">{a["contact"]}</a></p>\n'
    h+=f'<p><a href="{u["pre"]}/{s}/">← {n}</a></p>\n'
    out(l,f"{s}/privacy.html",h+foot(l))
def home(l):
    u=UI[l]
    h=head(l,"/","CriC-10",u["hdesc"])+f'<h1>{u["title"]}</h1>\n<p class="lead">{u["lead"]}</p>\n<p>{u["p"]}</p>\n<h2>{u["apps"]}</h2>\n'
    for s in names:
        a=APPS[s];n=e(a["name"])
        sh=(f'<img class="shotimg wide" src="/{s}/img/shot_1.jpg" alt="{n} {u["shot"]}" width="1200" height="540" loading="lazy">' if a.get("wide") else f'<img class="shotimg" src="/{s}/img/{im(s,f"phone_{a.get('thumb',1)}.jpg",l)}" alt="{n} {u["shot"]}" width="{a.get("pw",450)}" height="900" loading="lazy">')
        b="".join(f'<span class="badge">{u["coming"]}<b>{x}</b></span>' for x in a["stores"])
        h+=f'<div class="card appcard">{icon(s,"ic")}<div><h2><a href="{u["pre"]}/{s}/">{n}</a></h2><p>{e(a[l]["tagline"])}</p>{sh}<div class="badges">{b}</div><p><a href="{u["pre"]}/{s}/">{u["disc"].format(n=n)}</a></p></div></div>\n'
    out(l,"index.html",h+foot(l))
for l in LANGS:
    home(l)
    for s in names: page(s,l); privacy(s,l)
