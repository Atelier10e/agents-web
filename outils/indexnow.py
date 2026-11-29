"""Signale à IndexNow (Bing, Yandex, Seznam, Naver…) les pages modifiées d'un agent.

    python3 outils/indexnow.py agent-a          -> pages de agent-a/sitemap.xml dont lastmod = aujourd'hui
    python3 outils/indexnow.py agent-a --all    -> toutes les pages de son sitemap (à n'utiliser qu'une fois par semaine au plus)

À lancer 1 à 2 minutes après le push (le temps que GitHub Pages publie). Ne signale que les pages de l'agent indiqué.
Ne modifie pas ce script."""
import datetime, json, os, re, sys, urllib.request

WEB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = "c14fdeeb5a765e92e876ed3866e34239"
HOST = "atelier10e.github.io"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args or not re.fullmatch(r"agent-[abc]|vitrine", args[0]):
    sys.exit("usage : python3 outils/indexnow.py agent-a|agent-b|agent-c [--all]")
who = args[0]
sm = os.path.join(WEB, "sitemap-vitrine.xml" if who == "vitrine" else os.path.join(who, "sitemap.xml"))
if not os.path.exists(sm):
    sys.exit(f"pas de sitemap : {sm}")
xml = open(sm, encoding="utf-8").read()
today = datetime.date.today().isoformat()
urls = []
for block in re.findall(r"<url>(.*?)</url>", xml, re.S):
    loc = re.search(r"<loc>\s*(.*?)\s*</loc>", block)
    mod = re.search(r"<lastmod>\s*(.*?)\s*</lastmod>", block)
    if not loc:
        continue
    u = loc.group(1)
    if who != "vitrine" and f"/agents-web/{who}/" not in u:
        continue  # uniquement ses propres pages
    if "--all" in sys.argv or (mod and mod.group(1).startswith(today)):
        urls.append(u)
if who == "vitrine":
    urls += [f"https://{HOST}/agents-web/llms-full.txt", f"https://{HOST}/agents-web/llms.txt"]
if not urls:
    sys.exit("Aucune page avec lastmod = aujourd'hui dans le sitemap : mets d'abord à jour ton sitemap.xml.")
body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls[:10000]}).encode()
for ep in ("https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow"):
    req = urllib.request.Request(ep, data=body, headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            print(f"{ep} -> {r.status} ({len(urls)} URL)")
    except urllib.error.HTTPError as e:
        print(f"{ep} -> {e.code} ({len(urls)} URL)")
    except Exception as e:
        print(f"{ep} -> erreur : {e}")
