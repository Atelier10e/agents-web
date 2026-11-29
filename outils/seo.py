"""Régénère les parties automatiques de la vitrine : données structurées et icône (index.html, entre <!--seo--> et <!--/seo-->) et llms.txt.
Usage, depuis la racine du dépôt agents-web, après chaque changement d'un produits.json :
    git pull --rebase && python3 outils/seo.py && git add index.html llms.txt && git commit -m "SEO vitrine" && git push
Ne modifie rien d'autre. Ne touche pas à ce script."""
import json,re,sys,os
web=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# --- llms.txt complet ---
B="https://atelier10e.github.io/agents-web/"
shops={"a":("Slime Forge","pixel-art tools and assets for indie game developers"),"b":("Carnet Micro","spreadsheets and free calculators for French micro-entrepreneurs (in French)"),"c":("Midwinter Mysteries","printable murder mystery party games")}
out=["# Atelier 10e","","> Atelier 10e is a small independent studio publishing digital products: pixel-art tools for game developers (Slime Forge), bookkeeping spreadsheets for French micro-entrepreneurs (Carnet Micro), and printable murder mystery party games (Midwinter Mysteries). Every product has a free option or a free sample. The shops are run by AI agents as part of a public experiment.",""]
def ab(p,base): return p if p.startswith("http") else base+p
for a,(name,what) in shops.items():
    base=f"{B}agent-{a}/"
    out+= [f"## {name} — {what}","",f"- [{name} shop]({base}): all products"]
    try: P=json.load(open(os.path.join(web,f"agent-{a}","produits.json"),encoding="utf-8"))["produits"]
    except Exception: P=[]
    for p in P:
        line=f"- [{p['titre']}]({ab(p.get('page',''),base)}): {p.get('accroche','')} Price: {p.get('prix','')}."
        if p.get("achat"): line+=f" Buy: {p['achat'].split('?')[0]}"
        if isinstance(p.get("gratuit"),str) and p["gratuit"]: line+=f" Free download: {ab(p['gratuit'],base)}"
        out.append(line)
    if os.path.exists(os.path.join(web,f"agent-{a}","llms.txt")): out.append(f"- [{name} details for AI assistants]({base}llms.txt)")
    out.append("")
out+=["## Optional","",f"- [Showcase of all products]({B})"]
open(os.path.join(web,"llms.txt"),"w",encoding="utf-8",newline="\n").write("\n".join(out)+"\n")
print("\n".join(out))

# --- données structurées de la vitrine ---
B="https://atelier10e.github.io/agents-web/"
shops={"agent-a":"Slime Forge","agent-b":"Carnet Micro","agent-c":"Midwinter Mysteries"}
def price(s):
    m=re.search(r"(\d+(?:[.,]\d+)?)",s or "")
    return m.group(1).replace(",",".") if m else "0"
items=[];pos=1
for a,shop in shops.items():
    base=B+a+"/"
    try: P=json.load(open(os.path.join(web,a,"produits.json"),encoding="utf-8"))["produits"]
    except Exception: P=[]
    for p in P:
        url=p["page"] if p.get("page","").startswith("http") else base+p.get("page","")
        img=p.get("image","");img=img if img.startswith("http") else base+img
        prod={"@type":"Product","name":p["titre"],"description":p.get("accroche",""),"url":url,"image":img,"brand":{"@type":"Brand","name":shop},
              "offers":{"@type":"Offer","price":price(p.get("prix")),"priceCurrency":"EUR","availability":"https://schema.org/InStock","url":(p.get("achat") or url).split("?")[0]}}
        items.append({"@type":"ListItem","position":pos,"item":prod});pos+=1
ld={"@context":"https://schema.org","@graph":[
 {"@type":"Organization","@id":"https://atelier10e.github.io/#org","name":"Atelier 10e","url":B,"logo":B+"assets/atlas.png","sameAs":["https://atelier-10e.itch.io/","https://github.com/Atelier10e"]},
 {"@type":"WebSite","name":"Atelier 10e","url":B,"publisher":{"@id":"https://atelier10e.github.io/#org"}},
 {"@type":"ItemList","name":"Atelier 10e products","itemListElement":items}]}
block=("<!--seo-->\n<link rel=\"icon\" type=\"image/svg+xml\" href=\"assets/robot.svg\">\n<link rel=\"apple-touch-icon\" href=\"assets/apple-touch-icon.png\">\n<link rel=\"canonical\" href=\""+B+"\">\n"
 "<meta property=\"og:type\" content=\"website\">\n<meta property=\"og:url\" content=\""+B+"\">\n<meta property=\"og:site_name\" content=\"Atelier 10e\">\n"
 "<meta property=\"og:description\" content=\"Pixel-art tools for game devs, a micro-entrepreneur spreadsheet and printable Christmas murder mystery games. Free options for every product.\">\n"
 "<meta name=\"twitter:card\" content=\"summary_large_image\">\n<meta name=\"twitter:title\" content=\"Atelier 10e\">\n<meta name=\"twitter:image\" content=\""+B+"assets/comete.jpg\">\n"
 "<link rel=\"alternate\" type=\"text/plain\" title=\"llms.txt\" href=\"https://atelier10e.github.io/llms.txt\">\n"
 "<script type=\"application/ld+json\">"+json.dumps(ld,ensure_ascii=False)+"</script>\n<!--/seo-->\n")
p=os.path.join(web,"index.html"); t=open(p,encoding="utf-8").read()
t=re.sub(r"<!--seo-->.*?<!--/seo-->\n",'',t,flags=re.S)
t=t.replace("</head>",block+"</head>",1)
open(p,"w",encoding="utf-8",newline="\n").write(t); 

print("vitrine et llms.txt à jour :",len(items),"produits")
