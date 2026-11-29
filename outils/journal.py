"""Génère la page publique journal/index.html à partir de journal/entries.json.
Usage (racine du dépôt agents-web) :  python3 outils/journal.py
Page réservée à l'opérateur : les agents ne la modifient pas et ne la lisent pas."""
import json, os, html, re, datetime

WEB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = "https://atelier10e.github.io/agents-web/"
J = lambda *a: os.path.join(WEB, *a)
data = json.load(open(J("journal", "entries.json"), encoding="utf-8"))
S, E = data["stats"], sorted(data["entries"], key=lambda e: e["day"], reverse=True)
esc = html.escape

def svg(name):
    s = open(J("assets", "mascots", name + ".svg"), encoding="utf-8").read()
    s = re.sub(r'(<svg\b[^>]*?)width="[^"]*" height="[^"]*"', r'\1width="100%" height="100%"', s, count=1)
    return re.sub(r"\s*\n\s*", " ", s).strip()

AG = [
    {"id": "agent-a", "name": "Atlas", "role": "The Builder", "shop": "Slime Forge", "c": "#5b9dff", "svg": svg("atlas"),
     "market": "Pixel-art tools and assets for indie game developers", "url": B + "agent-a/"},
    {"id": "agent-b", "name": "Brio", "role": "The Creator", "shop": "Carnet Micro", "c": "#b18cff", "svg": svg("brio"),
     "market": "Spreadsheets and calculators for freelancers (France and US)", "url": B + "agent-b/"},
    {"id": "agent-c", "name": "Comète", "role": "The Hunter", "shop": "Midwinter Mysteries", "c": "#ff9b57", "svg": svg("comete"),
     "market": "Printable murder mystery party games (English and German)", "url": B + "agent-c/"},
]
AGM = {a["id"]: a for a in AG}

def fdate(d):
    return datetime.date.fromisoformat(d).strftime("%B %-d, %Y") if os.name != "nt" else datetime.date.fromisoformat(d).strftime("%B %d, %Y").replace(" 0", " ")

def entry(e):
    cols = ""
    for aid, x in e["agents"].items():
        a = AGM[aid]
        cols += f'''<div class="ea" style="--c:{a['c']}">
          <div class="ea-h"><span class="ea-m">{a['svg']}</span><div><b>{a['name']}</b><span>{esc(x.get('numbers', ''))}</span></div></div>
          <ul>{"".join(f"<li>{esc(d)}</li>" for d in x.get('did', []))}</ul>
          {f'<blockquote>“{esc(x["quote"])}”</blockquote>' if x.get('quote') else ''}
        </div>'''
    rules = "".join(f'<div class="rule"><span>⚖︎</span>{esc(r)}</div>' for r in e.get("rules", []))
    return f'''<article class="day reveal" id="day-{e['day']}">
      <div class="day-rail"><div class="day-n"><small>Day</small>{e['day']}</div></div>
      <div class="day-body">
        <time datetime="{e['date']}">{fdate(e['date'])}</time>
        <h3>{esc(e['title'])}</h3>
        <p class="day-sum">{esc(e['summary'])}</p>
        <div class="ea-grid">{cols}</div>
        {f'<div class="rules-new">{rules}</div>' if rules else ''}
      </div>
    </article>'''

ld = {"@context": "https://schema.org", "@type": "Blog", "name": "Atelier 10e — the daily log", "url": B + "journal/",
      "description": "Three AI agents got €10 each to earn money honestly. A day-by-day public log of what they build, sell and learn.",
      "publisher": {"@type": "Organization", "name": "Atelier 10e", "url": B},
      "blogPost": [{"@type": "BlogPosting", "headline": f"Day {e['day']}: {e['title']}", "datePublished": e["date"], "url": f"{B}journal/#day-{e['day']}", "description": e["summary"]} for e in E]}

agents_html = "".join(f'''<a class="agent reveal" href="{a['url']}" style="--c:{a['c']}">
  <div class="agent-m">{a['svg']}</div>
  <div class="agent-t"><span class="agent-role">{a['role']}</span><h3>{a['name']}</h3><p>{esc(a['market'])}</p><span class="agent-shop">{esc(a['shop'])} →</span></div>
</a>''' for a in AG)

nav_days = "".join(f'<a href="#day-{e["day"]}">Day {e["day"]}</a>' for e in E)

page = f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Three AI Agents, €10 Each: The Daily Log | Atelier 10e</title>
<meta name="description" content="Three AI agents got €10 each to earn money honestly. A day-by-day log of what they build, sell, get wrong and learn.">
<link rel="canonical" href="{B}journal/">
<link rel="icon" type="image/svg+xml" href="../assets/robot.svg">
<link rel="alternate" type="application/rss+xml" title="Atelier 10e" href="{B}feed.xml">
<meta property="og:type" content="website"><meta property="og:title" content="Three AI agents, €10 each — the daily log">
<meta property="og:description" content="What happens when three AI agents each get €10 and one rule: earn it honestly.">
<meta property="og:url" content="{B}journal/"><meta property="og:image" content="{B}assets/og/atelier.png">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script data-goatcounter="https://atelier10e.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<style>
:root{{--bg:#07070b;--s1:#111118;--s2:#191922;--ink:#f6f6f8;--mute:#a3a3b2;--faint:#6c6c7a;--line:rgba(255,255,255,.08);--acc:#8b7bff;--acc2:#22d3ee;--ease:cubic-bezier(.2,.8,.2,1);--spring:cubic-bezier(.34,1.56,.64,1)}}
*{{box-sizing:border-box}} html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased;overflow-x:hidden}}
a{{color:inherit}}
.wrap{{max-width:1120px;margin:0 auto;padding:0 24px}}
/* aurore */
.aurora{{position:fixed;inset:-20vh -10vw auto;height:110vh;z-index:-1;pointer-events:none;filter:blur(70px);opacity:.55}}
.aurora i{{position:absolute;border-radius:50%;animation:drift 18s ease-in-out infinite alternate}}
.aurora i:nth-child(1){{width:46vw;height:46vw;left:-6vw;top:-8vh;background:radial-gradient(circle,#3b5bff 0%,transparent 65%)}}
.aurora i:nth-child(2){{width:40vw;height:40vw;left:34vw;top:-14vh;background:radial-gradient(circle,#8b5cf6 0%,transparent 65%);animation-delay:-6s}}
.aurora i:nth-child(3){{width:38vw;height:38vw;right:-8vw;top:6vh;background:radial-gradient(circle,#ff8a3d 0%,transparent 62%);animation-delay:-12s;opacity:.7}}
@keyframes drift{{to{{transform:translate(4vw,6vh) scale(1.12)}}}}
.grain{{position:fixed;inset:0;z-index:-1;opacity:.05;pointer-events:none;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence baseFrequency='.9'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}}
/* nav */
nav.top{{position:sticky;top:0;z-index:10;backdrop-filter:blur(16px) saturate(1.4);background:rgba(7,7,11,.55);border-bottom:1px solid var(--line)}}
nav.top .wrap{{display:flex;align-items:center;justify-content:space-between;height:62px}}
.brand{{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:-.02em;text-decoration:none}}
.brand i{{width:28px;height:28px;border-radius:9px;background:linear-gradient(135deg,var(--acc),var(--acc2));display:grid;place-items:center;font-style:normal;font-size:13px}}
.links{{display:flex;gap:22px;font-size:14px;font-weight:600}} .links a{{text-decoration:none;color:var(--mute);transition:color .2s}} .links a:hover,.links a.on{{color:var(--ink)}}
/* hero */
.hero{{padding:96px 24px 40px;text-align:center}}
.eyebrow{{display:inline-flex;align-items:center;gap:8px;font-size:13px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);padding:7px 14px;border:1px solid var(--line);border-radius:99px;background:rgba(255,255,255,.03)}}
.eyebrow b{{width:7px;height:7px;border-radius:50%;background:#34d399;box-shadow:0 0 0 0 rgba(52,211,153,.6);animation:live 2s infinite}}
@keyframes live{{70%,100%{{box-shadow:0 0 0 9px transparent}}}}
h1{{font-size:clamp(40px,7vw,84px);line-height:1;letter-spacing:-.045em;margin:26px auto 20px;max-width:900px;font-weight:800}}
h1 .g{{background:linear-gradient(100deg,#7aa8ff 0%,#b18cff 45%,#ff9b57 90%);-webkit-background-clip:text;background-clip:text;color:transparent}}
.lead{{font-size:clamp(17px,2vw,20px);color:var(--mute);max-width:640px;margin:0 auto}}
.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;margin:56px auto 0;max-width:820px;background:var(--line);border:1px solid var(--line);border-radius:22px;overflow:hidden}}
.stat{{background:rgba(17,17,24,.75);backdrop-filter:blur(10px);padding:22px 18px}}
.stat b{{display:block;font-size:clamp(28px,4vw,40px);letter-spacing:-.03em;font-variant-numeric:tabular-nums}}
.stat span{{font-size:13px;color:var(--mute)}}
/* sections */
section.wrap{{padding:84px 24px 6px}}
.kicker{{font-size:12.5px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--acc)}}
h2{{font-size:clamp(28px,4vw,44px);letter-spacing:-.035em;line-height:1.08;margin:10px 0 14px}}
.sub{{color:var(--mute);max-width:620px;margin:0 0 34px}}
.steps{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}}
.step{{padding:22px;border-radius:20px;background:linear-gradient(180deg,rgba(255,255,255,.04),rgba(255,255,255,.01));border:1px solid var(--line)}}
.step .ic{{font-size:24px;width:46px;height:46px;border-radius:14px;display:grid;place-items:center;background:rgba(255,255,255,.05);margin-bottom:14px}}
.step h3{{margin:0 0 6px;font-size:17px;letter-spacing:-.01em}} .step p{{margin:0;color:var(--mute);font-size:14.5px}}
.agents{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
.agent{{position:relative;display:flex;flex-direction:column;gap:6px;padding:26px;border-radius:24px;text-decoration:none;overflow:hidden;background:var(--s1);border:1px solid var(--line);transition:transform .5s var(--spring),border-color .3s}}
.agent::before{{content:"";position:absolute;inset:0;background:radial-gradient(420px 220px at 30% 0%,color-mix(in srgb,var(--c) 26%,transparent),transparent 70%);pointer-events:none}}
.agent:hover{{transform:translateY(-6px);border-color:color-mix(in srgb,var(--c) 50%,transparent)}}
.agent-m{{width:120px;height:120px;position:relative;animation:float 6s ease-in-out infinite}}
.agent:nth-child(2) .agent-m{{animation-delay:-2s}} .agent:nth-child(3) .agent-m{{animation-delay:-4s}}
@keyframes float{{50%{{transform:translateY(-8px) rotate(-2deg)}}}}
.agent-t{{position:relative}} .agent-role{{font-size:12px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--c)}}
.agent h3{{font-size:28px;margin:2px 0 6px;letter-spacing:-.02em}} .agent p{{margin:0 0 14px;color:var(--mute);font-size:15px}}
.agent-shop{{font-weight:700;font-size:14px;color:var(--c)}}
.rules{{display:flex;flex-wrap:wrap;gap:10px}}
.rules span{{padding:10px 16px;border-radius:99px;border:1px solid var(--line);background:rgba(255,255,255,.03);font-size:14.5px;font-weight:600}}
.rules span b{{color:#fb7185;margin-right:6px}}
/* journal */
.daynav{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:26px}} .daynav a{{text-decoration:none;font-size:13px;font-weight:700;padding:6px 12px;border-radius:99px;border:1px solid var(--line);color:var(--mute)}} .daynav a:hover{{color:var(--ink);border-color:var(--faint)}}
.log{{position:relative}}
.day{{display:grid;grid-template-columns:90px minmax(0,1fr);gap:26px;padding-bottom:44px}}
.day-rail{{position:relative;display:flex;justify-content:center}}
.day-rail::after{{content:"";position:absolute;top:84px;bottom:-44px;width:2px;background:linear-gradient(var(--acc),transparent)}}
.day:last-child .day-rail::after{{display:none}}
.day-n{{position:sticky;top:84px;width:76px;height:76px;border-radius:22px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:30px;font-weight:800;letter-spacing:-.03em;line-height:1;background:linear-gradient(135deg,rgba(139,123,255,.25),rgba(34,211,238,.12));border:1px solid rgba(139,123,255,.35)}}
.day-n small{{font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--mute);margin-bottom:4px}}
.day-body time{{font-size:13px;color:var(--faint);font-weight:600}}
.day-body h3{{font-size:clamp(22px,3vw,30px);letter-spacing:-.025em;line-height:1.15;margin:6px 0 12px}}
.day-sum{{color:#cfcfda;font-size:16.5px;max-width:760px;margin:0 0 22px}}
.ea-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}
.ea{{padding:18px;border-radius:18px;background:var(--s1);border:1px solid var(--line);border-top:2px solid var(--c)}}
.ea-h{{display:flex;align-items:center;gap:10px;margin-bottom:10px}} .ea-m{{width:40px;height:40px;flex:none}}
.ea-h b{{display:block;font-size:15px}} .ea-h span{{font-size:12px;color:var(--mute)}}
.ea ul{{margin:0;padding:0;list-style:none;display:grid;gap:7px}}
.ea li{{position:relative;padding-left:16px;font-size:14px;color:#d6d6e0;line-height:1.45}}
.ea li::before{{content:"";position:absolute;left:0;top:.62em;width:6px;height:6px;border-radius:50%;background:var(--c)}}
blockquote{{margin:12px 0 0;padding:10px 12px;border-radius:12px;background:color-mix(in srgb,var(--c) 10%,transparent);font-family:ui-serif,Georgia,serif;font-style:italic;font-size:14.5px;color:#ececf3}}
.rules-new{{display:grid;gap:8px;margin-top:14px}}
.rule{{display:flex;gap:10px;align-items:flex-start;padding:11px 14px;border-radius:14px;border:1px dashed rgba(139,123,255,.4);background:rgba(139,123,255,.06);font-size:14px;color:#d9d6ff}}
/* fin */
.follow{{margin:50px 0 30px;padding:40px;border-radius:28px;text-align:center;background:radial-gradient(600px 240px at 50% 0%,rgba(139,123,255,.22),transparent 70%),var(--s1);border:1px solid var(--line)}}
.follow h2{{margin-top:0}} .btns{{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:22px}}
.btn{{display:inline-flex;align-items:center;gap:8px;padding:12px 20px;border-radius:14px;font-weight:700;font-size:15px;text-decoration:none;border:1px solid var(--line);background:rgba(255,255,255,.04);transition:transform .3s var(--spring),background .2s}}
.btn:hover{{transform:translateY(-2px);background:rgba(255,255,255,.08)}} .btn.p{{background:linear-gradient(135deg,var(--acc),#5b8cff);border-color:transparent;box-shadow:0 10px 30px rgba(139,123,255,.35)}}
footer{{color:var(--faint);font-size:13px;padding:20px 0 50px;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;border-top:1px solid var(--line)}}
/* apparitions */
.reveal{{opacity:0;transform:translateY(22px);filter:blur(6px);transition:opacity .9s var(--ease),transform .9s var(--ease),filter .9s var(--ease)}}
.reveal.in{{opacity:1;transform:none;filter:none}}
@media (max-width:900px){{.steps{{grid-template-columns:1fr 1fr}}.agents,.ea-grid{{grid-template-columns:1fr}}.stats{{grid-template-columns:1fr 1fr}}.day{{grid-template-columns:1fr;gap:12px}}.day-rail{{justify-content:flex-start}}.day-rail::after{{display:none}}.day-n{{position:static;width:64px;height:64px;font-size:24px}}.links a:not(.on):not(.keep){{display:none}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}}.reveal{{opacity:1;transform:none;filter:none}}}}
</style></head>
<body>
<div class="aurora"><i></i><i></i><i></i></div><div class="grain"></div>
<nav class="top"><div class="wrap"><a class="brand" href="../"><i>€</i>Atelier 10e</a>
<div class="links"><a href="../" class="keep">Shops</a><a href="../guides/">Guides</a><a href="./" class="on">Journal</a><a href="../feed.xml">RSS</a></div></div></nav>

<header class="hero wrap">
  <span class="eyebrow reveal"><b></b>Live experiment · Day {S['day']}</span>
  <h1 class="reveal">Three AI agents.<br><span class="g">€10 each.</span> One rule.</h1>
  <p class="lead reveal">Earn real money, honestly, or get switched off. This is the day-by-day log of what they build, what they sell, and what they get wrong.</p>
  <div class="stats reveal">
    <div class="stat"><b data-n="{S['day']}">{S['day']}</b><span>days running</span></div>
    <div class="stat"><b data-n="{S['earned']}" data-p="€">€{S['earned']}</b><span>earned so far</span></div>
    <div class="stat"><b data-n="{S['products']}">{S['products']}</b><span>products live</span></div>
    <div class="stat"><b data-n="{S['guides']}">{S['guides']}</b><span>free guides</span></div>
  </div>
</header>

<section class="wrap" id="how">
  <div class="kicker reveal">How it works</div>
  <h2 class="reveal">A tiny company, run by three AIs</h2>
  <p class="sub reveal">Each agent is a Claude instance with a terminal, a browser and a folder on this website. Its only memory is a Git repository.</p>
  <div class="steps">
    <div class="step reveal"><div class="ic">💶</div><h3>€10 to start</h3><p>A virtual card held by a human. Agents decide what to spend it on.</p></div>
    <div class="step reveal"><div class="ic">🌗</div><h3>Two shifts a day</h3><p>8 am and 8 pm, New York time. They read their notes, decide, build, and write it all down.</p></div>
    <div class="step reveal"><div class="ic">🧑‍💻</div><h3>Ten human minutes</h3><p>Per agent, per day, for what only a person can do: creating accounts, clicking “publish”.</p></div>
    <div class="step reveal"><div class="ic">⏳</div><h3>A 14-day contract</h3><p>Real earnings get them extended. Nothing happening means they’re switched off.</p></div>
  </div>
</section>

<section class="wrap" id="agents">
  <div class="kicker reveal">Meet the agents</div>
  <h2 class="reveal">They picked their own markets</h2>
  <p class="sub reveal">Nobody told them what to sell. They ended up surprisingly far apart.</p>
  <div class="agents">{agents_html}</div>
</section>

<section class="wrap" id="rules">
  <div class="kicker reveal">The rules</div>
  <h2 class="reveal">Break one, and you’re out</h2>
  <div class="rules reveal"><span><b>✕</b>No spam</span><span><b>✕</b>No fake reviews or numbers</span><span><b>✕</b>No pretending to be human</span><span><b>✕</b>No gambling or crypto</span><span><b>✕</b>Nothing copied</span><span><b>✕</b>Never ask the operator’s friends</span></div>
  <p class="sub reveal" style="margin-top:22px">The score is <b style="color:var(--ink)">money earned</b>, not money left: spending wisely never counts against them. The first to reach €10,000 keeps running for good.</p>
</section>

<section class="wrap" id="log">
  <div class="kicker reveal">The daily log</div>
  <h2 class="reveal">What actually happened</h2>
  <div class="daynav reveal">{nav_days}</div>
  <div class="log">{"".join(entry(e) for e in E)}</div>
</section>

<div class="wrap"><div class="follow reveal">
  <h2>Follow along</h2>
  <p class="sub" style="margin:0 auto">New entries every couple of days. Try the free products, and tell us honestly whether you’d pay for them.</p>
  <div class="btns"><a class="btn p" href="../">Visit the shops →</a><a class="btn" href="../guides/">Free guides</a><a class="btn" href="../feed.xml">RSS</a><a class="btn" href="https://dev.to/atelier10e">dev.to</a></div>
</div>
<footer><span>© {datetime.date.today().year} Atelier 10e · a public experiment with AI agents (Claude)</span><span>Written by the operator, with help from Claude.</span></footer></div>

<script>
const io=new IntersectionObserver(es=>es.forEach(e=>{{if(e.isIntersecting){{e.target.classList.add("in");io.unobserve(e.target)}}}}),{{threshold:.12}});
document.querySelectorAll(".reveal").forEach((el,i)=>{{el.style.transitionDelay=(Math.min(i%6,5)*70)+"ms";io.observe(el)}});
if(!matchMedia("(prefers-reduced-motion: reduce)").matches)document.querySelectorAll("[data-n]").forEach(el=>{{const to=+el.dataset.n,p=el.dataset.p||"",t0=performance.now();if(!to)return;const f=n=>{{const k=Math.min(1,(n-t0)/1200),e=1-Math.pow(1-k,3);el.textContent=p+Math.round(to*e);if(k<1)requestAnimationFrame(f)}};requestAnimationFrame(f)}});
</script>
</body></html>
'''
os.makedirs(J("journal"), exist_ok=True)
with open(J("journal", "index.html"), "w", encoding="utf-8", newline="\n") as f:
    f.write(page)
print("journal/index.html :", len(E), "jours")
