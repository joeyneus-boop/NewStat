"""Daily NFL post + video, run by .github/workflows/post-nfl.yml (or by hand: python nfl_daily.py [topic] [YYYY-MM-DD]).
Rotates through scatter-chart topics built from data/nfl/players.json, then makes the video with make_video.py."""
import json, os, sys, html, math, subprocess, datetime
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
TOPICS = ["qb", "rb", "wr", "pass_rush"]
args = [a for a in sys.argv[1:]]
ds = next((a for a in args if a[:2] == "20"), datetime.datetime.now(datetime.timezone.utc).date().isoformat())
topic = next((a for a in args if a in TOPICS), None) or TOPICS[datetime.date.fromisoformat(ds).toordinal() % len(TOPICS)]
d = json.load(open("data/nfl/players.json")); cats = d["cats"]; YEAR = d["year"]
def g(p, c, n):
    try: v = p["st"][c][cats[c]["names"].index(n)]
    except Exception: return 0
    return v or 0

def pts_from(filt, fx, fy, fsize):
    out = []
    for p in d["players"]:
        if not filt(p): continue
        out.append(dict(n=p["name"], ln=p["name"].split(" ", 1)[-1], tm=p["team"], pos=p["pos"], x=fx(p), y=fy(p), s=fsize(p), p=p))
    return out

def thr(vals, frac, floor):
    return max(floor, frac * max(vals)) if vals else floor

def spec_qb():
    att = [g(p, "passing", "passingAttempts") for p in d["players"] if p["pos"] == "QB"]
    t = thr(att, .6, 40)
    P = pts_from(lambda p: p["pos"] == "QB" and g(p, "passing", "passingAttempts") >= t,
                 lambda p: g(p, "passing", "passingTouchdowns") / g(p, "passing", "passingAttempts") * 100,
                 lambda p: g(p, "passing", "interceptions") / g(p, "passing", "passingAttempts") * 100, lambda p: g(p, "passing", "passingAttempts"))
    for q in P: q["score"] = q["x"] - q["y"]; q["stat"] = f'{g(q["p"],"passing","passingTouchdowns"):.0f} TD, {g(q["p"],"passing","interceptions"):.0f} INT'
    return dict(title="Which QBs score big<br>without turning it over?", sub=f"{t:.0f}+ attempts · green = best TD-minus-INT rate, red = worst", P=P, invert=True,
                xl="Touchdown passes per 100 attempts →", yl="← Fewer INTs per 100 attempts", xf=lambda v: f"{v:.0f}%", yf=lambda v: f"{v:.0f}%",
                tr="LOTS OF TDs, FEW PICKS", bl="FEW TDs, MANY PICKS", nm="TD-minus-INT rate", ask="Who is higher or lower than you expected?",
                why=["The best TD-to-INT rate of any QB in the chart.", "Right behind: big touchdown numbers with very few picks.", "The other end: the worst TD-minus-INT rate."],
                take=lambda b, w, ax, ay: f'{b["n"]} has {b["stat"]} ({b["x"]:.1f}% TD vs {b["y"]:.1f}% INT per attempt). At the other end, {w["n"]} has {w["stat"]}. QB average: {ax:.1f}% TD, {ay:.1f}% INT.',
                foot="dot size = attempts", short_ex=lambda q: q["stat"])

def spec_rb():
    car = [g(p, "rushing", "rushingAttempts") for p in d["players"] if p["pos"] in ("RB", "QB", "FB")]
    t = thr(car, .35, 20)
    P = pts_from(lambda p: p["pos"] in ("RB", "FB") and g(p, "rushing", "rushingAttempts") >= t, lambda p: g(p, "rushing", "rushingAttempts"),
                 lambda p: g(p, "rushing", "rushingYards") / g(p, "rushing", "rushingAttempts"), lambda p: g(p, "rushing", "rushingYards"))
    for q in P: q["score"] = g(q["p"], "rushing", "rushingYards"); q["stat"] = f'{g(q["p"],"rushing","rushingYards"):,.0f} yds, {q["y"]:.1f} per carry'
    return dict(title="Who is the NFL's most<br>efficient workhorse?", sub=f"RBs with {t:.0f}+ carries · green = most yards, red = lowest yards per carry", P=P, invert=False,
                xl="Carries →", yl="Yards per carry →", xf=lambda v: f"{v:.0f}", yf=lambda v: f"{v:.0f}", tr="VOLUME AND EFFICIENCY", bl="LOW VOLUME, LOW GAINS", nm="rushing yards",
                ask="Who deserves more carries?", why=["The league's rushing leader.", "Next on the yardage list.", "The lowest yards per carry in the chart."],
                take=lambda b, w, ax, ay: f'{b["n"]} leads with {b["stat"]}. The league average for these backs is {ay:.1f} yards per carry. {w["n"]} is lowest at {w["y"]:.1f}.',
                foot="dot size = rushing yards", short_ex=lambda q: q["stat"], lowest_y=True)

def spec_wr():
    rec = [g(p, "receiving", "receptions") for p in d["players"] if p["pos"] in ("WR", "TE")]
    t = thr(rec, .45, 15)
    P = pts_from(lambda p: p["pos"] in ("WR", "TE") and g(p, "receiving", "receptions") >= t, lambda p: g(p, "receiving", "receptions"),
                 lambda p: g(p, "receiving", "receivingYards") / g(p, "receiving", "receptions"), lambda p: g(p, "receiving", "receivingYards"))
    for q in P: q["score"] = g(q["p"], "receiving", "receivingYards"); q["stat"] = f'{g(q["p"],"receiving","receivingYards"):,.0f} yds on {q["x"]:.0f} catches ({q["y"]:.1f} per catch)'
    return dict(title="Volume or big plays:<br>how do top receivers win?", sub=f"{t:.0f}+ catches · green = most yards, red = fewest yards per catch", P=P, invert=False,
                xl="Receptions →", yl="Yards per catch →", xf=lambda v: f"{v:.0f}", yf=lambda v: f"{v:.0f}", tr="LOTS OF CATCHES, BIG GAINS", bl="FEW CATCHES, SHORT GAINS", nm="receiving yards",
                ask="Who is your WR1?", why=["The league's receiving leader.", "Next on the receiving yards list.", "The fewest yards per catch in the chart."],
                take=lambda b, w, ax, ay: f'{b["n"]} leads with {b["stat"]}. The average for this group is {ay:.1f} yards per catch. {w["n"]} is lowest at {w["y"]:.1f}.',
                foot="dot size = receiving yards", short_ex=lambda q: q["stat"], lowest_y=True)

def spec_pr():
    sk = [g(p, "defensive", "sacks") for p in d["players"]]
    t = thr(sk, .3, 1)
    P = pts_from(lambda p: g(p, "defensive", "sacks") >= t, lambda p: g(p, "defensive", "sacks"), lambda p: g(p, "defensive", "tacklesForLoss"),
                 lambda p: g(p, "defensive", "totalTackles") or 1)
    for q in P: q["score"] = q["x"] + q["y"]; q["stat"] = f'{q["x"]:.1f} sacks, {q["y"]:.0f} tackles for loss'
    return dict(title="Who wrecks plays<br>in the backfield?", sub=f"{t:.0f}+ sacks · green = most sacks + tackles for loss", P=P, invert=False,
                xl="Sacks →", yl="Tackles for loss →", xf=lambda v: f"{v:.0f}", yf=lambda v: f"{v:.0f}", tr="SACKS AND TFLs", bl="", nm="sacks + tackles for loss",
                ask="Who is your defensive MVP?", why=["The most sacks plus tackles for loss.", "Right behind in backfield disruption.", "Gets sacks but few other tackles for loss."],
                take=lambda b, w, ax, ay: f'{b["n"]} has {b["stat"]}. The average for these pass rushers is {ax:.1f} sacks and {ay:.1f} tackles for loss.',
                foot="dot size = total tackles", short_ex=lambda q: q["stat"], lowest_y=True)

S = dict(qb=spec_qb, rb=spec_rb, wr=spec_wr, pass_rush=spec_pr)[topic]()
P = S["P"]
if len(P) < 6: sys.exit(f"not enough data for {topic}: {len(P)} players")
ranked = sorted(P, key=lambda q: -q["score"])
good = ranked[:4]
bad = [min(P, key=lambda q: q["y"])] if S.get("lowest_y") else ranked[-2:]
if S.get("lowest_y"): bad = [q for q in bad if q not in good]
lab = {q["n"] for q in good} | {q["n"] for q in bad}
badn = {q["n"] for q in bad}; goodn = {q["n"] for q in good}

def ticks(lo, hi, n=5):
    raw = (hi - lo) / n; mag = 10 ** math.floor(math.log10(raw)); st = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=raw)
    v = math.ceil(lo / st) * st; out = []
    while v <= hi + 1e-9: out.append(v); v += st
    return out
W, H, L, R, Tp, B = 960, 790, 70, 20, 20, 70
xs = [q["x"] for q in P]; ys = [q["y"] for q in P]
px = (max(xs) - min(xs)) * .06 or 1; py = (max(ys) - min(ys)) * .08 or 1
x0, x1 = min(xs) - px, max(xs) + px
y0, y1 = (max(0, min(ys) - py), max(ys) + py) if not S["invert"] else (0, max(ys) + py)
sx = lambda v: L + (v - x0) / (x1 - x0) * (W - L - R)
sy = (lambda v: Tp + (v - y0) / (y1 - y0) * (H - Tp - B)) if S["invert"] else (lambda v: Tp + (1 - (v - y0) / (y1 - y0)) * (H - Tp - B))
ax_, ay_ = sum(xs) / len(xs), sum(ys) / len(ys)
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter,Helvetica,Arial,sans-serif">']
o.append(f'<line x1="{sx(ax_):.0f}" x2="{sx(ax_):.0f}" y1="{Tp}" y2="{H-B}" stroke="#3a4a6b" stroke-dasharray="6 6"/><line x1="{L}" x2="{W-R}" y1="{sy(ay_):.0f}" y2="{sy(ay_):.0f}" stroke="#3a4a6b" stroke-dasharray="6 6"/>')
for v in ticks(x0, x1): o.append(f'<text x="{sx(v):.0f}" y="{H-B+30}" fill="#8995ad" font-size="22" text-anchor="middle">{S["xf"](v)}</text>')
for v in ticks(y0, y1): o.append(f'<text x="{L-12}" y="{sy(v)+7:.0f}" fill="#8995ad" font-size="22" text-anchor="end">{S["yf"](v)}</text>')
o.append(f'<text x="{(L+W-R)/2:.0f}" y="{H-12}" fill="#e9eef7" font-size="24" font-weight="700" text-anchor="middle">{html.escape(S["xl"])}</text>')
cy_ = (Tp + H - B) / 2
o.append(f'<text x="18" y="{cy_:.0f}" fill="#e9eef7" font-size="24" font-weight="700" text-anchor="middle" transform="rotate(-90 18 {cy_:.0f})">{html.escape(S["yl"])}</text>')
o.append(f'<text x="{W-R-6}" y="{Tp+28}" fill="#34d399" font-size="22" font-weight="800" text-anchor="end">{S["tr"]}</text>')
if S["bl"]: o.append(f'<text x="{L+8}" y="{H-B-12}" fill="#f87171" font-size="22" font-weight="800">{S["bl"]}</text>')
smax = max(q["s"] for q in P); smin = min(q["s"] for q in P)
used = []
for q in sorted(P, key=lambda q: q["n"] in lab):
    c = "#34d399" if q["n"] in goodn else "#f87171" if q["n"] in badn else "#3b9cff"
    r = 7 + (q["s"] - smin) / ((smax - smin) or 1) * 8
    dt = f' data-t="{html.escape(q["ln"])}"' if q["n"] in lab else ""
    o.append(f'<circle cx="{sx(q["x"]):.0f}" cy="{sy(q["y"]):.0f}" r="{r:.0f}" fill="{c}" fill-opacity=".85" stroke="#0b1220" stroke-width="2"{dt}/>')
for q in P:
    if q["n"] not in lab: continue
    r = 7 + (q["s"] - smin) / ((smax - smin) or 1) * 8; cx, cy = sx(q["x"]), sy(q["y"])
    left = cx > W - 170; dy = 7
    if any(abs(cy - u[1]) < 22 and abs(cx - u[0]) < 120 for u in used): dy = 28
    used.append((cx, cy))
    o.append(f'<text x="{cx+(-r-6 if left else r+6):.0f}" y="{cy+dy:.0f}" fill="#e9eef7" font-size="22" font-weight="800" stroke="#0b1220" stroke-width="5" paint-order="stroke" text-anchor="{"end" if left else "start"}">{html.escape(q["ln"])}</text>')
o.append("</svg>")
b = ranked[0]; w = bad[0]
take = S["take"](b, w, ax_, ay_)
tgt = [b, ranked[1], w]
calls = [dict(label=q["ln"], name=q["n"], stat=q["stat"], why=S["why"][i]) for i, q in enumerate(tgt)]
css = '''@import url(https://fonts.googleapis.com/css2?family=Inter:wght@600;800;900&display=swap);*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:linear-gradient(#0b1220,#142241);font-family:Inter,"Helvetica Neue",Arial,sans-serif;color:#e9eef7;position:relative;overflow:hidden}
.bar{height:10px;background:#3b9cff}.brand{position:absolute;left:60px;top:44px;color:#3b9cff;font-weight:800;font-size:30px}
h1{position:absolute;left:60px;top:84px;font-size:64px;line-height:1.02;font-weight:900;width:960px}
.sub{position:absolute;left:60px;top:236px;color:#8995ad;font-size:27px;font-weight:600;width:960px;white-space:nowrap}
.chart{position:absolute;left:60px;top:290px}.chart{position:absolute;left:60px;top:290px}.list{position:absolute;left:60px;right:60px;top:296px}
.row{display:flex;align-items:center;height:92px;margin-bottom:8px;border-radius:20px;background:rgba(255,255,255,.06);padding:0 24px}
.row.first{background:rgba(59,156,255,.16);border:2px solid #3b9cff}
.rk{width:48px;height:48px;border-radius:50%;background:#26365a;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:24px;margin-right:20px;flex:none}
.row:nth-child(-n+3) .rk{background:#3b9cff;color:#04121f}
.nm{flex:1;min-width:0}.nm b{display:block;font-size:34px;font-weight:800;white-space:nowrap}.nm span{color:#8995ad;font-size:20px;font-weight:600;white-space:nowrap;display:block}
.tr{height:8px;border-radius:4px;background:rgba(255,255,255,.08);margin-top:6px}.fl{height:8px;border-radius:4px;background:#3b9cff}
.v{font-size:44px;font-weight:900;color:#34d399;text-align:right;flex:none;margin-left:18px}.v small{display:block;font-size:18px;color:#8995ad;font-weight:600;margin-top:-2px}
.take{position:absolute;left:60px;right:60px;top:1130px;height:130px;border-radius:20px;background:rgba(59,156,255,.14);border:2px solid #3b9cff;padding:18px 24px;font-size:27px;font-weight:700;line-height:1.28;display:flex;align-items:center}.take i{color:#3b9cff;font-style:normal;font-weight:900;margin-right:10px}
.ft{position:absolute;left:60px;right:60px;bottom:36px;display:flex;justify-content:space-between;align-items:flex-end;color:#8995ad;font-size:21px;font-weight:600}.ft b{color:#3b9cff;font-size:28px;font-weight:800}'''
doc = (f'<!doctype html><meta charset=utf-8><style>{css}</style><div class=bar></div><div class=brand>NEW-STAT · NFL</div><h1>{S["title"]}</h1>'
       f'<div class=sub>{html.escape(S["sub"])}</div><div class=chart>{"".join(o)}</div>'
       f'<div class=take><div><i>TAKEAWAY</i>{html.escape(take)}</div></div><script id="calls" type="application/json">{json.dumps(calls)}</script>'
       f'<div class=ft><span>Stats: ESPN · {YEAR} regular season · {S["foot"]}</span><b>newstat.app/nfl</b></div>')
open("/tmp/_nfl_src.html", "w").write(doc)
from playwright.sync_api import sync_playwright
out = f"posts/nfl-{ds}.png"
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1350}); pg.goto("file:///tmp/_nfl_src.html")
    try: pg.wait_for_load_state("networkidle", timeout=6000)
    except Exception: pass
    pg.wait_for_timeout(500); pg.screenshot(path=out); br.close()
title = S["title"].replace("<br>", " ")
lines = "\n".join(f"{i+1}. {q['n']} ({q['tm']}) {q['stat']}" for i, q in enumerate(ranked[:5]))
long = (f"{title} \U0001F3C8\U0001F4CA\n\nTop 5 by {S['nm']}:\n{lines}\n\n{take}\n\n{S['ask']} Tell us in the comments.\n\nSource: ESPN, {YEAR} season. Every NFL stat since 2002 at newstat.app/nfl (link in bio).")
short = f"{title} \U0001F3C8\U0001F4CA\n\n{ranked[0]['ln']}: {ranked[0]['stat']}.\n\nnewstat.app/nfl"
video = f"posts/nfl-{ds}.mp4"
env = dict(os.environ, VID_SRC="/tmp/_nfl_src.html", VID_ACCENT="#3b9cff", VID_TAGLINE="Every NFL stat since 2002", VID_OUT=video)
vr = subprocess.run([sys.executable, "make_video.py"], env=env) if not os.environ.get("NO_VIDEO") else subprocess.CompletedProcess([], 1)
meta = {"date": ds, "title": title, "key": f"nfl-{topic}", "league": "NFL", "image": out, "long": long, "short": short}
if vr.returncode == 0 and os.path.exists(video): meta["video"] = video
hist = json.load(open("posts/index.json"))
isn = lambda h: h.get("league") == "NFL" or str(h.get("key", "")).startswith("nfl")
hist = [h for h in hist if not (isn(h) and h["date"] == ds and not h.get("pin"))]
nfl = sorted([h for h in hist if isn(h) and not h.get("pin")], key=lambda h: h["date"], reverse=True)
nfl = ([meta] + nfl)[:14]
rest = [h for h in hist if not isn(h)]; pins = [h for h in hist if isn(h) and h.get("pin")]
keep = {h.get("image") for h in nfl + pins} | {h.get("video") for h in nfl + pins}
for f in os.listdir("posts"):
    if f.startswith("nfl-2") and "posts/" + f not in keep:
        try: os.remove("posts/" + f)
        except OSError: pass
json.dump(rest + nfl + pins, open("posts/index.json", "w"), indent=1, ensure_ascii=False)
print("made", title, topic, "video" if "video" in meta else "no video")
