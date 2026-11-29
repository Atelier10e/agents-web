"""Audit technique des pages d'un agent (ou des 3), sans rien modifier.
Usage, depuis la racine du dépôt agents-web :  python3 outils/audit.py agent-a   (ou sans argument pour les 3)
Vérifie pour chaque page HTML : titre, meta description, langue, H1, canonical, image de partage,
données structurées JSON-LD (syntaxe), liens internes cassés, images trop lourdes, et (option --web) liens externes cassés."""
import sys, os, re, glob, json, html, urllib.request, urllib.parse

WEB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = "https://atelier10e.github.io/agents-web/"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
agents = args or ["agent-a", "agent-b", "agent-c"]
check_web = "--web" in sys.argv
seen_ext = {}

def ext_ok(u):
    if u in seen_ext: return seen_ext[u]
    ok = True
    try:
        req = urllib.request.Request(u, method="HEAD", headers={"User-Agent": "Mozilla/5.0 (atelier audit)"})
        with urllib.request.urlopen(req, timeout=8) as r: ok = r.status < 400
    except urllib.error.HTTPError as e:
        ok = e.code in (403, 405, 429)  # refus de robot : pas forcément cassé
    except Exception:
        ok = False
    seen_ext[u] = ok
    return ok

for a in agents:
    pages = sorted(glob.glob(os.path.join(WEB, a, "**", "*.html"), recursive=True))
    print(f"\n## Audit technique — {a} ({len(pages)} pages)\n")
    total = 0
    for f in pages:
        name = os.path.basename(f)
        if re.match(r"^google[0-9a-f]+\.html$", name): continue
        t = open(f, encoding="utf-8", errors="replace").read()
        rel = os.path.relpath(f, WEB).replace("\\", "/")
        pb = []
        tm = re.search(r"<title>(.*?)</title>", t, re.S)
        title = html.unescape(tm.group(1).strip()) if tm else ""
        if not title: pb.append("pas de <title>")
        elif len(title) > 65: pb.append(f"titre long ({len(title)} car., > 65 : coupé dans Google)")
        d = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', t)
        if not d: pb.append("pas de meta description")
        elif not 70 <= len(html.unescape(d.group(1))) <= 165: pb.append(f"meta description de {len(html.unescape(d.group(1)))} car. (idéal 70-160)")
        if not re.search(r'<html[^>]*\blang="', t): pb.append("attribut lang manquant sur <html>")
        h1 = len(re.findall(r"<h1[\s>]", t))
        if h1 != 1: pb.append(f"{h1} balise(s) <h1> (il en faut 1)")
        if 'rel="canonical"' not in t: pb.append("pas de lien canonical")
        if 'property="og:image"' not in t: pb.append("pas d'image de partage (og:image)")
        if 'name="viewport"' not in t: pb.append("pas de meta viewport (mobile)")
        lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
        if not lds: pb.append("pas de données structurées JSON-LD")
        for s in lds:
            try: json.loads(s)
            except Exception as e: pb.append(f"JSON-LD invalide ({str(e)[:60]})")
        base_dir = os.path.dirname(f)
        for href in set(re.findall(r'(?:href|src)="([^"#?]+)', t)):
            if href.startswith(("http:", "https:", "mailto:", "data:", "//", "javascript:", "webcal:", "tel:")):
                if check_web and href.startswith("http") and not ext_ok(href): pb.append(f"lien externe en erreur : {href}")
                continue
            p = os.path.normpath(os.path.join(base_dir, href))
            if href.endswith("/"): p = os.path.join(p, "index.html")
            if not os.path.exists(p) and not os.path.exists(os.path.join(p, "index.html")):
                pb.append(f"lien interne cassé : {href}")
            elif p.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")) and os.path.getsize(p) > 400_000:
                pb.append(f"image lourde : {href} ({os.path.getsize(p)//1024} Ko, vise < 300 Ko, WebP si possible)")
        if pb:
            total += len(pb)
            print(f"- **{rel}**")
            for x in pb: print(f"  - {x}")
    if not total: print("Aucun problème technique détecté.")
