"""One-off NFL daily post: top PPR fantasy scorers. Writes posts/nfl-<date>.png and a pinned entry in posts/index.json.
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
rows = []
for p in d["players"]:
    if p["pos"] in ("K", "PK", "P"): continue
    gp = g(p, "general", "gamesPlayed")
    if not gp: continue
    base = (g(p,"passing","passingYards")*.04 + g(p,"passing","passingTouchdowns")*4 - g(p,"passing","interceptions")*2 + g(p,"rushing","rushingYards")*.1
            + g(p,"rushing","rushingTouchdowns")*6 + g(p,"receiving","receivingYards")*.1 + g(p,"receiving","receivingTouchdowns")*6
            - (g(p,"rushing","rushingFumblesLost")+g(p,"receiving","receivingFumblesLost"))*2 + g(p,"scoring","totalTwoPointConvs")*2)
    ppr = base + g(p,"receiving","receptions")
    rows.append((ppr, ppr/gp, gp, p))
rows.sort(key=lambda r: -r[0]); top = rows[:8]
maxg = max(r[2] for r in rows)
print([(r[3]["name"], round(r[0],1), r[2]) for r in top], "max GP", maxg)
mx = top[0][0]
def line(p):
    pos = p["pos"]
    if pos == "QB": return f'{g(p,"passing","passingYards"):,.0f} pass yds · {g(p,"passing","passingTouchdowns"):.0f} TD · {g(p,"rushing","rushingYards"):,.0f} rush yds'
    ry = g(p,"rushing","rushingYards"); rs = f'{ry:,.0f} rush yds · ' if ry >= 50 else ''
    return f'{rs}{g(p,"receiving","receptions"):.0f} rec · {g(p,"receiving","receivingYards"):,.0f} rec yds · {g(p,"rushing","rushingTouchdowns")+g(p,"receiving","receivingTouchdowns"):.0f} TD'
items = ""
for i, (ppr, pg, gp, p) in enumerate(top):
    w = 100 * ppr / mx
    items += (f'<div class="row{" first" if i==0 else ""}"><div class=rk>{i+1}</div><div class=nm><b>{html.escape(p["name"])}</b>'
              f'<span>{p["team"]} · {p["pos"]} · {html.escape(line(p))}</span><div class=tr><div class=fl style="width:{w:.0f}%"></div></div></div>'
              f'<div class=v>{ppr:.0f}<small>{pg:.1f} per game</small></div></div>')
take = f'{top[0][3]["name"]} leads the league with {top[0][0]:.0f} PPR points, {top[0][0]-top[1][0]:.0f} clear of {top[1][3]["name"]}. Per game, the top 8 average {sum(r[1] for r in top)/8:.1f}.'
css = '''@import url(https://fonts.googleapis.com/css2?family=Inter:wght@600;800;900&display=swap);*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:linear-gradient(#0b1220,#142241);font-family:Inter,"Helvetica Neue",Arial,sans-serif;color:#e9eef7;position:relative;overflow:hidden}
.bar{height:10px;background:#3b9cff}.brand{position:absolute;left:60px;top:44px;color:#3b9cff;font-weight:800;font-size:30px}
h1{position:absolute;left:60px;top:84px;font-size:64px;line-height:1.02;font-weight:900;width:960px}
.sub{position:absolute;left:60px;top:236px;color:#8995ad;font-size:27px;font-weight:600;width:960px;white-space:nowrap}
.list{position:absolute;left:60px;right:60px;top:296px}
.row{display:flex;align-items:center;height:92px;margin-bottom:8px;border-radius:20px;background:rgba(255,255,255,.06);padding:0 24px}
.row.first{background:rgba(59,156,255,.16);border:2px solid #3b9cff}
.rk{width:48px;height:48px;border-radius:50%;background:#26365a;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:24px;margin-right:20px;flex:none}
.row:nth-child(-n+3) .rk{background:#3b9cff;color:#04121f}
.nm{flex:1;min-width:0}.nm b{display:block;font-size:34px;font-weight:800;white-space:nowrap}.nm span{color:#8995ad;font-size:20px;font-weight:600;white-space:nowrap;display:block}
.tr{height:8px;border-radius:4px;background:rgba(255,255,255,.08);margin-top:6px}.fl{height:8px;border-radius:4px;background:#3b9cff}
.v{font-size:44px;font-weight:900;color:#34d399;text-align:right;flex:none;margin-left:18px}.v small{display:block;font-size:18px;color:#8995ad;font-weight:600;margin-top:-2px}
.take{position:absolute;left:60px;right:60px;top:1130px;height:130px;border-radius:20px;background:rgba(59,156,255,.14);border:2px solid #3b9cff;padding:18px 24px;font-size:27px;font-weight:700;line-height:1.28;display:flex;align-items:center}.take i{color:#3b9cff;font-style:normal;font-weight:900;margin-right:10px}
.ft{position:absolute;left:60px;right:60px;bottom:36px;display:flex;justify-content:space-between;align-items:flex-end;color:#8995ad;font-size:21px;font-weight:600}.ft b{color:#3b9cff;font-size:28px;font-weight:800}'''
doc = (f'<!doctype html><meta charset=utf-8><style>{css}</style><div class=bar></div><div class=brand>NEW-STAT · NFL</div><h1>Who is the NFL\'s<br>fantasy MVP?</h1>'
       f'<div class=sub>Top 8 skill players by PPR fantasy points · 2026 season</div><div class=list>{items}</div>'
       f'<div class=take><div><i>TAKEAWAY</i>{html.escape(take)}</div></div><div class=ft><span>Stats: ESPN · 2026 regular season, PPR scoring</span><b>newstat.app/nfl</b></div>')
open("/tmp/_nfl.html", "w").write(doc)
from playwright.sync_api import sync_playwright
out = f"posts/nfl-{ds}.png"
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width":1080,"height":1350}); pg.goto("file:///tmp/_nfl.html")
    try: pg.wait_for_load_state("networkidle", timeout=6000)
    except Exception: pass
    pg.wait_for_timeout(500); pg.screenshot(path=out); b.close()
t = "Who is the NFL's fantasy MVP?"
medal = "\n".join(f"{i+1}. {r[3]['name']} ({r[3]['team']}) {r[0]:.0f} pts" for i, r in enumerate(top[:5]))
long = (f"{t} \U0001F3C8\n\nTop PPR fantasy scorers this season:\n{medal}\n\n{take}\n\nWho is your fantasy MVP? Tell us in the comments.\n\nPPR scoring. Source: ESPN. Every NFL stat since 2002 at newstat.app/nfl (link in bio).")
short = f"{t} \U0001F3C8\n\n" + "\n".join(f"{i+1}. {r[3]['name'].split(' ',1)[-1]} {r[0]:.0f}" for i, r in enumerate(top[:3])) + "\n\nMore at newstat.app/nfl"
hist = json.load(open("posts/index.json"))
hist = [h for h in hist if h.get("key") != "nflfantasy"]
meta = {"date": ds, "title": t, "key": "nflfantasy", "pin": True, "image": out, "long": long, "short": short}
i = next((k for k, h in enumerate(hist) if h.get("pin")), 0)
hist.insert(i + 1 if hist and hist[0].get("pin") else 0, meta)
json.dump(hist, open("posts/index.json", "w"), indent=1, ensure_ascii=False)
print("ok", out)
