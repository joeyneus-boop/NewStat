"""One-off NFL daily post: QB efficiency chart. Writes posts/nfl-<date>.png and a pinned entry in posts/index.json.
Usage: python nfl_post.py YYYY-MM-DD"""
import json, os, sys, html
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
ds = sys.argv[1] if len(sys.argv) > 1 else "2026-12-15"
d = json.load(open("data/nfl/players.json")); cats = d["cats"]
def g(p, c, n):
    try:
        v = p["st"][c][cats[c]["names"].index(n)]
    except Exception:
        return 0
    return v or 0

qb=[]
for p in d["players"]:
    if p["pos"]!="QB": continue
    A=g(p,"passing","passingAttempts")
    if A<300: continue
    T=g(p,"passing","passingTouchdowns"); I=g(p,"passing","interceptions"); Y=g(p,"passing","passingYards")
    qb.append(dict(n=p["name"],ln=p["name"].split(" ",1)[-1],tm=p["team"],A=A,td=T/A*100,it=I/A*100,ya=Y/A,T=T,I=I,Y=Y))
print(len(qb))
W,H=960,790; L,R,Tp,B=70,20,20,70
xs=[q["td"] for q in qb]; ys=[q["it"] for q in qb]
x0,x1=min(xs)-.3,max(xs)+.3; y0,y1=0,max(ys)+.4
sx=lambda v:L+(v-x0)/(x1-x0)*(W-L-R); sy=lambda v:Tp+(v-y0)/(y1-y0)*(H-Tp-B)   # low INT% at the top
ax=sum(xs)/len(xs); ay=sum(ys)/len(ys)
o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter,Helvetica,Arial,sans-serif">']
o.append(f'<line x1="{sx(ax):.0f}" x2="{sx(ax):.0f}" y1="{Tp}" y2="{H-B}" stroke="#3a4a6b" stroke-dasharray="6 6"/><line x1="{L}" x2="{W-R}" y1="{sy(ay):.0f}" y2="{sy(ay):.0f}" stroke="#3a4a6b" stroke-dasharray="6 6"/>')
import math
for v in range(math.ceil(x0),math.floor(x1)+1): o.append(f'<text x="{sx(v):.0f}" y="{H-B+30}" fill="#8995ad" font-size="22" text-anchor="middle">{v}%</text>')
for v in range(0,math.floor(y1)+1): o.append(f'<text x="{L-12}" y="{sy(v)+7:.0f}" fill="#8995ad" font-size="22" text-anchor="end">{v}%</text>')
o.append(f'<text x="{(L+W-R)/2:.0f}" y="{H-12}" fill="#e9eef7" font-size="24" font-weight="700" text-anchor="middle">Touchdown passes per 100 attempts →</text>')
o.append(f'<text x="14" y="{(Tp+H-B)/2:.0f}" fill="#e9eef7" font-size="24" font-weight="700" text-anchor="middle" transform="rotate(-90 14 {(Tp+H-B)/2:.0f})">← Fewer INTs per 100 attempts</text>')
o.append(f'<text x="{W-R-6}" y="{Tp+28}" fill="#34d399" font-size="22" font-weight="800" text-anchor="end">LOTS OF TDs, FEW PICKS</text><text x="{L+8}" y="{H-B-12}" fill="#f87171" font-size="22" font-weight="800">FEW TDs, MANY PICKS</text>')
net=sorted(qb,key=lambda q:-(q["td"]-q["it"])); best=set(q["n"] for q in net[:4])|set(q["n"] for q in net[-3:])
for q in qb:
    c="#34d399" if q["n"] in set(x["n"] for x in net[:4]) else "#f87171" if q["n"] in set(x["n"] for x in net[-3:]) else "#3b9cff"
    r=7+(q["A"]-300)/ (max(x["A"] for x in qb)-300)*8
    dt = f' data-t="{html.escape(q["ln"])}"' if q["n"] in best else ""
    o.append(f'<circle cx="{sx(q["td"]):.0f}" cy="{sy(q["it"]):.0f}" r="{r:.0f}" fill="{c}" fill-opacity=".85" stroke="#0b1220" stroke-width="2"{dt}/>')
    if q["n"] in best:
        left = sx(q["td"]) > W-170; dy = 28 if q["ln"] == "Goff" else 7
        o.append(f'<text x="{sx(q["td"])+(-r-6 if left else r+6):.0f}" y="{sy(q["it"])+dy:.0f}" fill="#e9eef7" font-size="22" font-weight="800" stroke="#0b1220" stroke-width="5" paint-order="stroke" text-anchor="{"end" if left else "start"}">{html.escape(q["ln"])}</text>')
o.append("</svg>")
top=net[0]; bot=net[-1]
take=(f'{top["n"]} has {top["T"]:.0f} TD to {top["I"]:.0f} INT ({top["td"]:.1f}% vs {top["it"]:.1f}% per attempt). At the other end, {bot["n"]} has {bot["T"]:.0f} TD and {bot["I"]:.0f} INT. League QB average: {ax:.1f}% TD, {ay:.1f}% INT.')
css = '''@import url(https://fonts.googleapis.com/css2?family=Inter:wght@600;800;900&display=swap);*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:linear-gradient(#0b1220,#142241);font-family:Inter,"Helvetica Neue",Arial,sans-serif;color:#e9eef7;position:relative;overflow:hidden}
.bar{height:10px;background:#3b9cff}.brand{position:absolute;left:60px;top:44px;color:#3b9cff;font-weight:800;font-size:30px}
h1{position:absolute;left:60px;top:84px;font-size:64px;line-height:1.02;font-weight:900;width:960px}
.sub{position:absolute;left:60px;top:236px;color:#8995ad;font-size:27px;font-weight:600;width:960px;white-space:nowrap}
.chart{position:absolute;left:60px;top:290px}.list{position:absolute;left:60px;right:60px;top:296px}
.row{display:flex;align-items:center;height:92px;margin-bottom:8px;border-radius:20px;background:rgba(255,255,255,.06);padding:0 24px}
.row.first{background:rgba(59,156,255,.16);border:2px solid #3b9cff}
.rk{width:48px;height:48px;border-radius:50%;background:#26365a;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:24px;margin-right:20px;flex:none}
.row:nth-child(-n+3) .rk{background:#3b9cff;color:#04121f}
.nm{flex:1;min-width:0}.nm b{display:block;font-size:34px;font-weight:800;white-space:nowrap}.nm span{color:#8995ad;font-size:20px;font-weight:600;white-space:nowrap;display:block}
.tr{height:8px;border-radius:4px;background:rgba(255,255,255,.08);margin-top:6px}.fl{height:8px;border-radius:4px;background:#3b9cff}
.v{font-size:44px;font-weight:900;color:#34d399;text-align:right;flex:none;margin-left:18px}.v small{display:block;font-size:18px;color:#8995ad;font-weight:600;margin-top:-2px}
.take{position:absolute;left:60px;right:60px;top:1130px;height:130px;border-radius:20px;background:rgba(59,156,255,.14);border:2px solid #3b9cff;padding:18px 24px;font-size:27px;font-weight:700;line-height:1.28;display:flex;align-items:center}.take i{color:#3b9cff;font-style:normal;font-weight:900;margin-right:10px}
.ft{position:absolute;left:60px;right:60px;bottom:36px;display:flex;justify-content:space-between;align-items:flex-end;color:#8995ad;font-size:21px;font-weight:600}.ft b{color:#3b9cff;font-size:28px;font-weight:800}'''
calls = [dict(label=q["ln"], name=q["n"], stat=f'{q["T"]:.0f} TD, {q["I"]:.0f} INT', why=w) for q, w in
         ((net[0], "The best TD-to-INT rate of any QB with 300+ attempts."), (net[1], "Right behind: huge touchdown numbers with very few picks."), (net[-1], "The other end: more interceptions than touchdowns."))]
doc = (f'<!doctype html><meta charset=utf-8><style>{css}</style><div class=bar></div><div class=brand>NEW-STAT · NFL</div><h1>Which QBs score big<br>without turning it over?</h1>'
       f'<div class=sub>300+ attempts · green = best TD-minus-INT rate, red = worst</div><div class=chart>{"".join(o)}</div>'
       f'<div class=take><div><i>TAKEAWAY</i>{html.escape(take)}</div></div><script id="calls" type="application/json">{json.dumps(calls)}</script><div class=ft><span>Stats: ESPN · 2026 regular season · dot size = attempts</span><b>newstat.app/nfl</b></div>')
open("/tmp/_nfl.html", "w").write(doc)
from playwright.sync_api import sync_playwright
out = f"posts/nfl-{ds}.png"
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width":1080,"height":1350}); pg.goto("file:///tmp/_nfl.html")
    try: pg.wait_for_load_state("networkidle", timeout=6000)
    except Exception: pass
    pg.wait_for_timeout(500); pg.screenshot(path=out); b.close()
t = "Which QBs score big without turning it over?"
ls = "\n".join(f"{i+1}. {q['n']} ({q['tm']}) {q['T']:.0f} TD, {q['I']:.0f} INT" for i,q in enumerate(net[:5]))
long = (f"{t} \U0001F3C8\U0001F4CA\n\nEvery QB with 300+ attempts, TD rate vs interception rate. Best TD-minus-INT rate:\n{ls}\n\n{take}\n\nWho is higher or lower than you expected? Tell us in the comments.\n\nSource: ESPN, 2026 season. Every NFL stat since 2002 at newstat.app/nfl (link in bio).")
short = f"{t} \U0001F3C8\U0001F4CA\n\n{take}\n\nnewstat.app/nfl"
hist = json.load(open("posts/index.json"))
hist = [h for h in hist if h.get("key") not in ("nflfantasy","nflqb")]
meta = {"date": ds, "title": t, "key": "nflqb", "pin": True, "image": out, "long": long, "short": short}
hist.insert(1 if hist and hist[0].get("pin") else 0, meta)
json.dump(hist, open("posts/index.json", "w"), indent=1, ensure_ascii=False)
print("ok", out, [(q["n"],round(q["td"]-q["it"],1)) for q in net[:4]], [(q["n"],round(q["td"]-q["it"],1)) for q in net[-3:]])
