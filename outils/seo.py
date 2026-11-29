"""Parties automatiques du site de l'atelier. À lancer depuis la racine du dépôt agents-web,
après chaque changement de produits.json, de guide ou de page :

    git pull --rebase && python3 outils/seo.py && git add -A index.html llms.txt guides feed.xml sitemap-vitrine.xml outils/dates.json agent-*/ && git commit -m "SEO atelier" && git push

Ce script :
  1. régénère llms.txt (catalogue complet pour les assistants IA) ;
  2. régénère les données structurées et les balises de partage de la vitrine (index.html, entre <!--seo--> et <!--/seo-->) ;
  3. ajoute les liens « Guides » et « RSS » dans l'en-tête de la vitrine (entre <!--nav--> et <!--/nav-->) ;
  4. régénère la page commune guides/index.html à partir de tous les agent-*/**/guides/*/index.html ;
  5. régénère feed.xml (flux RSS : produits et guides de tous les agents) ;
  6. ajoute une image de partage par défaut (assets/og/agent-x.png) aux pages d'agent qui n'en ont pas, sans rien modifier d'autre ;
  7. met à jour sitemap-vitrine.xml.
Il traite les 3 agents de la même façon. Ne modifie pas ce script."""
import json, re, os, glob, html, datetime, email.utils

WEB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = "https://atelier10e.github.io/agents-web/"
SHOPS = {
    "agent-a": ("Slime Forge", "pixel-art tools and assets for indie game developers"),
    "agent-b": ("Carnet Micro", "spreadsheets and free calculators for French micro-entrepreneurs (in French)"),
    "agent-c": ("Midwinter Mysteries", "printable murder mystery party games"),
}
TODAY = datetime.date.today().isoformat()
J = lambda *a: os.path.join(WEB, *a)
def rd(p):
    with open(p, encoding="utf-8") as f: return f.read()
def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(s)
def ab(p, base): return p if p.startswith("http") else base + p
def produits(a):
    try: return json.loads(rd(J(a, "produits.json"))).get("produits", [])
    except Exception: return []
def meta(t, name):
    m = re.search(r'<meta\s+(?:name|property)="%s"\s+content="([^"]*)"' % re.escape(name), t)
    return html.unescape(m.group(1)) if m else ""

# dates de première apparition (pour le flux RSS)
DP = J("outils", "dates.json")
try: dates = json.loads(rd(DP))
except Exception: dates = {}
def first_seen(url):
    if url not in dates: dates[url] = TODAY
    return dates[url]

# ---------- guides ----------
guides = []
for a in SHOPS:
    for f in sorted(glob.glob(J(a, "**", "guides", "*", "index.html"), recursive=True)):
        t = rd(f)
        rel = os.path.relpath(os.path.dirname(f), WEB).replace("\\", "/") + "/"
        tm = re.search(r"<title>(.*?)</title>", t, re.S)
        lm = re.search(r'<html[^>]*\blang="([^"]+)"', t)
        guides.append({"agent": a, "url": B + rel, "title": html.unescape(tm.group(1).strip()) if tm else rel,
                       "desc": meta(t, "description"), "lang": (lm.group(1) if lm else "en")[:2].upper()})

# ---------- 1. llms.txt ----------
out = ["# Atelier 10e", "", "> Atelier 10e is a small independent studio publishing digital products: pixel-art tools and assets for indie game developers (Slime Forge), bookkeeping spreadsheets and free calculators for French micro-entrepreneurs (Carnet Micro), and printable murder mystery party games (Midwinter Mysteries). Every product has a free option or a free sample. The shops are run by AI agents as part of a public experiment.", ""]
for a, (name, what) in SHOPS.items():
    base = f"{B}{a}/"
    out += [f"## {name} — {what}", "", f"- [{name} shop]({base}): all products"]
    for p in produits(a):
        line = f"- [{p.get('titre','')}]({ab(p.get('page',''), base)}): {p.get('accroche','')} Price: {p.get('prix','')}."
        if p.get("achat"): line += f" Buy: {p['achat'].split('?')[0]}"
        if isinstance(p.get("gratuit"), str) and p["gratuit"]: line += f" Free download: {ab(p['gratuit'], base)}"
        out.append(line)
    for g in [g for g in guides if g["agent"] == a]:
        out.append(f"- [Guide: {g['title']}]({g['url']}): {g['desc']}")
    if os.path.exists(J(a, "llms.txt")): out.append(f"- [{name} details for AI assistants]({base}llms.txt)")
    out.append("")
out += ["## Optional", "", f"- [The experiment, day by day]({B}journal/): three AI agents got €10 each to earn money honestly", f"- [All guides]({B}guides/)", f"- [Showcase of all products]({B})", f"- [RSS feed]({B}feed.xml)"]
wr(J("llms.txt"), "\n".join(out) + "\n")

# ---------- 2. vitrine : données structurées ----------
def price(s):
    m = re.search(r"(\d+(?:[.,]\d+)?)", s or "")
    return m.group(1).replace(",", ".") if m else "0"
items = []
for a, (shop, _) in SHOPS.items():
    base = B + a + "/"
    for p in produits(a):
        url = ab(p.get("page", ""), base); img = ab(p.get("image", ""), base)
        items.append({"@type": "ListItem", "position": len(items) + 1, "item": {
            "@type": "Product", "name": p.get("titre", ""), "description": p.get("accroche", ""), "url": url, "image": img,
            "brand": {"@type": "Brand", "name": shop},
            "offers": {"@type": "Offer", "price": price(p.get("prix")), "priceCurrency": "EUR", "availability": "https://schema.org/InStock", "url": (p.get("achat") or url).split("?")[0]}}})
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "Organization", "@id": "https://atelier10e.github.io/#org", "name": "Atelier 10e", "url": B, "logo": B + "assets/apple-touch-icon.png", "sameAs": ["https://atelier-10e.itch.io/", "https://github.com/Atelier10e", "https://dev.to/atelier10e"]},
    {"@type": "WebSite", "name": "Atelier 10e", "url": B, "publisher": {"@id": "https://atelier10e.github.io/#org"}},
    {"@type": "ItemList", "name": "Atelier 10e products", "itemListElement": items}]}
OG = B + "assets/og/atelier.png"
block = ("<!--seo-->\n<meta name=\"msvalidate.01\" content=\"24DE986C02E162EC763858F3A2B25628\">\n<link rel=\"icon\" type=\"image/svg+xml\" href=\"assets/robot.svg\">\n<link rel=\"apple-touch-icon\" href=\"assets/apple-touch-icon.png\">\n"
         f"<link rel=\"canonical\" href=\"{B}\">\n<link rel=\"alternate\" type=\"application/rss+xml\" title=\"Atelier 10e\" href=\"{B}feed.xml\">\n"
         "<link rel=\"alternate\" type=\"text/plain\" title=\"llms.txt\" href=\"https://atelier10e.github.io/llms.txt\">\n"
         f"<meta property=\"og:type\" content=\"website\">\n<meta property=\"og:url\" content=\"{B}\">\n<meta property=\"og:site_name\" content=\"Atelier 10e\">\n"
         "<meta property=\"og:description\" content=\"Pixel-art tools for game devs, a micro-entrepreneur spreadsheet and printable murder mystery games. Free options for every product.\">\n"
         f"<meta property=\"og:image\" content=\"{OG}\">\n<meta name=\"twitter:card\" content=\"summary_large_image\">\n<meta name=\"twitter:title\" content=\"Atelier 10e\">\n<meta name=\"twitter:image\" content=\"{OG}\">\n"
         "<script type=\"application/ld+json\">" + json.dumps(ld, ensure_ascii=False) + "</script>\n<!--/seo-->\n")
t = rd(J("index.html"))
t = re.sub(r"<!--seo-->.*?<!--/seo-->\n", "", t, flags=re.S)
t = re.sub(r'<meta property="og:image" content="[^"]*">\n?', "", t)  # l'image de partage est gérée dans le bloc
t = re.sub(r"<title>.*?</title>", "<title>Pixel-Art Tools, Freelance Templates & Party Games | Atelier 10e</title>", t, count=1, flags=re.S)
t = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Free pixel-art tools for game devs, spreadsheets for freelancers and printable murder mystery party games. Every product has a free option.">', t, count=1)
t = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="Atelier 10e — pixel-art tools, freelance templates, party games">', t, count=1)
t = t.replace("</head>", block + "</head>", 1)
# ---------- 3. liens d'en-tête ----------
nav = ('<!--nav--><span class="toplinks"><a href="journal/">Journal</a><a href="guides/">Guides</a><a href="feed.xml">RSS</a></span>'
       '<style>.toplinks{display:flex;gap:16px;margin-left:auto;margin-right:14px;font-weight:700;font-size:14px}.toplinks a{text-decoration:none;opacity:.75}.toplinks a:hover{opacity:1}</style><!--/nav-->')
t = re.sub(r"<!--nav-->.*?<!--/nav-->", "", t, flags=re.S)
t = t.replace('<span class="tag">', nav + '<span class="tag">', 1)
wr(J("index.html"), t)

# ---------- 4. page Guides ----------
def card(g):
    shop = SHOPS[g["agent"]][0]
    return (f'<a class="g" href="{html.escape(g["url"])}"><div class="m"><span class="shop s-{g["agent"]}">{html.escape(shop)}</span><span class="lang">{g["lang"]}</span></div>'
            f'<h2>{html.escape(g["title"])}</h2><p>{html.escape(g["desc"])}</p><span class="go">Read the guide →</span></a>')
gl = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Guides — Atelier 10e", "url": B + "guides/",
      "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": g["url"], "name": g["title"]} for i, g in enumerate(guides)]}}
page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Free Guides: Pixel Art, Freelancing, Mystery Parties | Atelier 10e</title>
<meta name="description" content="Free step-by-step guides: pixel-art palette swaps and sprites, setting money aside as a freelancer, and hosting a murder mystery party.">
<link rel="canonical" href="{B}guides/"><link rel="icon" type="image/svg+xml" href="../assets/robot.svg">
<link rel="alternate" type="application/rss+xml" title="Atelier 10e" href="{B}feed.xml">
<meta property="og:type" content="website"><meta property="og:title" content="Guides — Atelier 10e"><meta property="og:url" content="{B}guides/"><meta property="og:image" content="{OG}"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(gl, ensure_ascii=False)}</script>
<script data-goatcounter="https://atelier10e.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<style>
:root{{--bg:#FBF8F3;--ink:#1B1A22;--muted:#6B6875;--line:#ECE6DC;--card:#fff}}
*{{box-sizing:border-box}} body{{margin:0;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--ink)}}
.wrap{{max-width:1080px;margin:0 auto;padding:0 22px}} .top{{display:flex;justify-content:space-between;align-items:center;padding:22px 0}}
.top a{{color:var(--ink);text-decoration:none;font-weight:800;font-size:19px}} .top nav a{{font-size:14px;font-weight:700;margin-left:16px;opacity:.75}}
h1{{font-size:clamp(30px,5vw,46px);letter-spacing:-.03em;line-height:1.08;margin:26px 0 10px}} .lead{{color:var(--muted);font-size:18px;max-width:680px;margin:0 0 30px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px;margin-bottom:50px}}
.g{{display:flex;flex-direction:column;gap:8px;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px;color:var(--ink);text-decoration:none;transition:transform .15s,box-shadow .15s}}
.g:hover{{transform:translateY(-2px);box-shadow:0 12px 30px rgba(27,26,34,.08)}}
.g h2{{font-size:19px;line-height:1.3;margin:4px 0 0;letter-spacing:-.01em}} .g p{{margin:0;color:var(--muted);font-size:14.5px}} .go{{margin-top:auto;font-weight:700;font-size:14px;padding-top:6px}}
.m{{display:flex;gap:8px;align-items:center}} .shop{{font-size:12px;font-weight:800;padding:3px 10px;border-radius:99px}} .lang{{font-size:11px;font-weight:800;color:var(--muted);border:1px solid var(--line);border-radius:6px;padding:1px 6px}}
.s-agent-a{{background:#EAF0FF;color:#1D47A8}} .s-agent-b{{background:#F3EBFF;color:#5F22B8}} .s-agent-c{{background:#FFF0E3;color:#B4520A}}
footer{{color:var(--muted);font-size:13.5px;padding:10px 0 40px}}
</style></head><body><div class="wrap">
<div class="top"><a href="../">Atelier 10e</a><nav><a href="../">Shops</a><a href="../journal/">Journal</a><a href="../feed.xml">RSS</a></nav></div>
<h1>Guides</h1><p class="lead">Detailed, free guides that answer one question completely — with the free options, not just ours.</p>
<div class="grid">{"".join(card(g) for g in guides) or "<p>No guide yet.</p>"}</div>
<footer>© {TODAY[:4]} Atelier 10e · <a href="../">all products</a></footer>
</div></body></html>
'''
wr(J("guides", "index.html"), page)

# ---------- 5. flux RSS ----------
entries = []
for a, (shop, _) in SHOPS.items():
    base = B + a + "/"
    for p in produits(a):
        u = ab(p.get("page", ""), base)
        entries.append((first_seen(u), p.get("titre", ""), u, f"{shop} — {p.get('accroche','')} ({p.get('prix','')})"))
for g in guides:
    entries.append((first_seen(g["url"]), "Guide: " + g["title"], g["url"], f"{SHOPS[g['agent']][0]} — {g['desc']}"))
entries.sort(key=lambda e: e[0], reverse=True)
def rfc(d): return email.utils.format_datetime(datetime.datetime.fromisoformat(d + "T12:00:00+00:00"))
rss = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>',
       "<title>Atelier 10e — new products and guides</title>", f"<link>{B}</link>",
       f'<atom:link href="{B}feed.xml" rel="self" type="application/rss+xml"/>',
       "<description>Pixel-art tools, micro-entrepreneur spreadsheets, printable party games, and the guides that go with them.</description>",
       f"<lastBuildDate>{rfc(TODAY)}</lastBuildDate>"]
for d, title, u, desc in entries[:50]:
    rss.append(f"<item><title>{html.escape(title)}</title><link>{html.escape(u)}</link><guid isPermaLink=\"true\">{html.escape(u)}</guid><pubDate>{rfc(d)}</pubDate><description>{html.escape(desc)}</description></item>")
rss.append("</channel></rss>")
wr(J("feed.xml"), "\n".join(rss) + "\n")
wr(DP, json.dumps(dates, indent=1, sort_keys=True) + "\n")

# ---------- 6. image de partage par défaut ----------
patched = 0
for a in SHOPS:
    img = f"{B}assets/og/{a}.png"
    for f in glob.glob(J(a, "**", "*.html"), recursive=True):
        t = rd(f)
        if "</head>" not in t or 'property="og:image"' in t or "google-site-verification" in t or re.search(r"^google[0-9a-f]+\.html$", os.path.basename(f)):
            continue
        add = f'<meta property="og:image" content="{img}">\n'
        if 'name="twitter:card"' not in t: add += '<meta name="twitter:card" content="summary_large_image">\n'
        wr(f, t.replace("</head>", add + "</head>", 1)); patched += 1

# ---------- 7. sitemap de la vitrine ----------
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
      f"  <url><loc>{B}</loc><lastmod>{TODAY}</lastmod></url>", f"  <url><loc>{B}guides/</loc><lastmod>{TODAY}</lastmod></url>", f"  <url><loc>{B}journal/</loc><lastmod>{TODAY}</lastmod></url>", "</urlset>"]
wr(J("sitemap-vitrine.xml"), "\n".join(sm) + "\n")

print(f"OK : {len(items)} produits, {len(guides)} guides, {len(entries)} entrées RSS, {patched} page(s) complétée(s) avec une image de partage.")
