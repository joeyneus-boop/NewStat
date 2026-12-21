"""Daily in-depth post: today's theme picture + spotlight player, latest top performances, team spotlight, league leaders and power rankings,
shown as a 'tiles on the table' video (see table_video.py) plus a talking-points script. Runs after make_post.py. Writes posts/YYYY-MM-DD.mp4, posts/latest.mp4, posts/YYYY-MM-DD-script.md."""
import base64, glob, html, json, os, re, shutil, sys
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT); sys.path.insert(0, ROOT)
import table_video as TV
ACC = "#ff7a2f"; GRAY = "#4a5470"
stats = json.load(open("stats.json")); players = stats["players"]; by = {p["PLAYER"]: p for p in players}
tj = json.load(open("data/teams/2027.json")); teams = tj["teams"]; T = {t["TEAM"]: t for t in teams}
hist = json.load(open("posts/index.json")); meta = next(h for h in hist if h.get("league") != "NFL" and not str(h.get("key", "")).startswith("nfl")); ds = meta["date"]
maxgp = max(p["GP"] for p in players); qual = [p for p in players if p["GP"] >= max(5, 0.6 * maxgp) and p["MIN"] >= 15]
LOGO = {}
def logo(code):
    if code in LOGO: return LOGO[code]
    for c in (code.lower(), {"BKN": "bk", "BRK": "bk", "GSW": "gs", "NOP": "no", "NYK": "ny", "PHO": "phx", "SAS": "sa", "UTA": "utah", "WAS": "wsh", "CHO": "cha"}.get(code, code.lower())):
        f = f"assets/logos/{c}.svg"
        if os.path.exists(f): LOGO[code] = "data:image/svg+xml;base64," + base64.b64encode(open(f, "rb").read()).decode(); return LOGO[code]
    LOGO[code] = ""; return ""
f1 = lambda v: f"{v:.1f}"
rank = lambda key, lo=False, team="": sorted((t[key] for t in teams), reverse=not lo).index(T[team][key]) + 1
# ---- spotlight player: #1 of today's list when there is one, else the best of the latest games
g = json.load(open("data/games/2027.json")); gc = g["cols"]; rows = [dict(zip(gc, r)) for r in g["rows"]]
dates = sorted({r["DATE"] for r in rows if r["TYPE"] == "R"}); last = [d for d in dates if sum(r["DATE"] == d for r in rows) >= 8] or dates; ld = last[-1]
lastrows = sorted([r for r in rows if r["DATE"] == ld and r["TYPE"] == "R"], key=lambda r: -r["PTS"])[:6]
sp = None
m = re.search(r"1\. (.+?) \(([A-Z]{2,3})\)", meta.get("long", ""))
if m and m.group(1) in by: sp = by[m.group(1)]
if not sp and lastrows: sp = by.get(lastrows[0]["PLAYER"])
if not sp: sp = max(qual, key=lambda p: p["PTS"])
tc = sp["TEAM"]; tm = T.get(tc)
CSS = '''@import url(https://fonts.googleapis.com/css2?family=Inter:wght@600;800;900&display=swap);*{box-sizing:border-box;margin:0}.sb{width:1080px;height:1350px;font-family:Inter,"Helvetica Neue",Arial,sans-serif;color:#e9eef7;position:relative}
.top{position:absolute;left:0;right:0;top:0;height:100px;background:linear-gradient(#0b1220,#070b14);display:flex;align-items:center;padding:0 44px;gap:18px}
.brk{background:#e11d2e;color:#fff;font-weight:900;font-size:30px;padding:7px 20px;letter-spacing:2px;border-radius:6px}.tg{font-weight:800;font-size:30px;letter-spacing:1px}.br{margin-left:auto;color:ACC;font-weight:800;font-size:30px}
.body{position:absolute;left:0;top:100px;width:1080px;height:960px;padding:30px 54px 0}
.lt{position:absolute;left:0;right:0;top:1060px;height:290px;padding:26px 54px;background:linear-gradient(#0f1a33,#0b1220);border-top:8px solid #e11d2e}
.lt h2{font-size:56px;line-height:1.05;font-weight:900}.lt p{font-size:31px;line-height:1.3;color:#9db0d4;margin-top:14px;font-weight:600}
.lab{font-size:28px;font-weight:800;letter-spacing:3px;color:ACC}.tile{background:rgba(255,255,255,.08);border-radius:24px;padding:22px 8px;text-align:center}.tile b{display:block;font-size:78px;font-weight:900;line-height:1.05}.tile span{font-size:26px;color:#9db0d4;font-weight:800;letter-spacing:2px}
.row{display:flex;align-items:center;gap:20px}.card{background:rgba(255,255,255,.07);border-radius:24px;padding:24px 30px;border-left:10px solid ACC}
.foot{position:absolute;right:54px;top:1022px;font-size:21px;color:#6f7c96;font-weight:600}'''.replace("ACC", ACC)
BG = "radial-gradient(1100px 700px at 80% 0%,#1d2b4d 0%,#070b14 60%)"
SLIDES = []; SAY = []
def slide(tag, body, head, sub, say):
    i = len(SLIDES) + 1
    SLIDES.append((BG, f'<div class=top><span class=brk>DAILY REPORT</span><span class=tg>{html.escape(tag)}</span><span class=br>NEW-STAT</span></div><div class=body>{body}</div><div class=foot>Source: ESPN · stats through {ds} · @@/##</div><div class=lt><h2>{head}</h2><p>{sub}</p></div>')); SAY.append(say)
# 1. today's theme picture
SLIDES.append((BG, '<img src="data:image/png;base64,' + base64.b64encode(open("posts/latest.png", "rb").read()).decode() + '" style="position:absolute;left:0;top:0;width:1080px;height:1350px">')); SAY.append(f"Today's topic: {meta['title']}. " + re.sub(r"\s+", " ", meta["short"].split("More at")[0]).strip())
# 2. spotlight player
glj = None
try: glj = json.load(open(f"data/glog/{sp['ID']}.json"))
except Exception: pass
gl = []
if glj:
    k = glj["keys"]; gl = [dict(zip(k, r)) for r in glj["g"] if dict(zip(k, r))["YEAR"] == 2027 and dict(zip(k, r))["TYPE"] == "R"][-12:]
mx = max([r["PTS"] for r in gl] + [10]); bars = "".join(f'<div style="flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center"><div style="font-size:19px;font-weight:800;color:#cfd8ea;margin-bottom:3px">{int(r["PTS"])}</div><div style="width:100%;height:{r["PTS"]/mx*250:.0f}px;background:{ACC if r["RES"]=="W" else GRAY};border-radius:4px 4px 0 0"></div></div>' for r in gl)
rk = lambda key: sorted((p[key] for p in qual), reverse=True).index(sp[key]) + 1 if sp in qual else None
ini = "".join(w[0] for w in sp["PLAYER"].replace(" Jr.", "").replace(" III", "").split()[:2]); tl = logo(tc)
tiles = "".join(f'<div class=tile><b style="font-size:56px">{v}</b><span>{a}</span></div>' for a, v in [("PTS", f1(sp["PTS"])), ("REB", f1(sp["REB"])), ("AST", f1(sp["AST"])), ("FG%", f1(sp["FG_PCT"])), ("TS%", f1(sp["TS_PCT"])), ("MIN", f1(sp["MIN"]))])
rks = " · ".join(f"#{rk(k)} {n}" for k, n in (("PTS", "scoring"), ("REB", "rebounding"), ("AST", "assists")) if rk(k) and rk(k) <= 15)
wl = sum(r["RES"] == "W" for r in gl)
slide("SPOTLIGHT", f'''<div class=row style="gap:30px"><div style="width:180px;height:180px;border-radius:50%;background:{ACC};color:#1a0d03;font-size:80px;font-weight:900;display:flex;align-items:center;justify-content:center;position:relative;flex:none">{ini}<img src="{tl}" style="position:absolute;right:-14px;bottom:-8px;width:72px;height:72px;background:#fff;border-radius:50%;padding:8px"></div><div><div class=lab>{html.escape(sp["POS"])} · AGE {sp["AGE"]} · {html.escape(tm["NAME"] if tm else tc)}</div><div style="font-size:70px;font-weight:900;line-height:1.02;margin-top:6px">{html.escape(sp["PLAYER"])}</div></div></div>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:24px">{tiles}</div>
<div class=lab style="margin:22px 0 8px">POINTS IN HIS LAST {len(gl)} GAMES · ORANGE = WIN</div><div style="display:flex;gap:5px;align-items:flex-end;height:310px;border-bottom:3px solid #2a3550">{bars}</div>''',
  html.escape(f"{sp['PLAYER']}: {f1(sp['PTS'])} points a night"), html.escape((rks + ". " if rks else "") + f"His team is {wl}-{len(gl)-wl} in his last {len(gl)} games."),
  f"{sp['PLAYER']} is averaging {f1(sp['PTS'])} points, {f1(sp['REB'])} rebounds and {f1(sp['AST'])} assists in {f1(sp['MIN'])} minutes, shooting {f1(sp['FG_PCT'])} percent from the field. {rks.replace('#','No. ') + '. ' if rks else ''}His team is {wl}-{len(gl)-wl} in his last {len(gl)} games.")
# 3. latest top performances
def prow(r):
    p = by.get(r["PLAYER"]); fg = f'{int(r["FGM"])}-{int(r["FGA"])} FG'
    return f'<div class=row style="justify-content:space-between;padding:14px 22px;background:rgba(255,255,255,.07);border-radius:20px;margin-bottom:12px"><div style="font-size:36px;font-weight:900">{html.escape(r["PLAYER"])}<div style="font-size:24px;color:#9db0d4;font-weight:700">{r["TEAM"]} {"@" if r["HA"]=="@" else "vs"} {r["OPP"]} · <span style="color:{ACC if r["RES"]=="W" else "#9a6a6a"}">{r["RES"]} {html.escape(str(r["SCORE"]))}</span></div></div><div style="text-align:right;font-size:46px;font-weight:900;color:{ACC}">{int(r["PTS"])}<div style="font-size:22px;color:#cfd8ea;font-weight:700">{int(r["REB"])} REB · {int(r["AST"])} AST · {fg}</div></div></div>'
if lastrows:
    slide("LATEST GAMES", '<div class=lab>TOP SCORING PERFORMANCES · LATEST GAMES</div><div style="margin-top:14px">' + "".join(prow(r) for r in lastrows) + '</div>',
          f"{html.escape(lastrows[0]['PLAYER'])} led the night with {int(lastrows[0]['PTS'])}", f"{int(lastrows[0]['REB'])} rebounds and {int(lastrows[0]['AST'])} assists, {lastrows[0]['RES']} {html.escape(str(lastrows[0]['SCORE']))}.",
          "Top scoring games from the latest slate: " + "; ".join(f"{r['PLAYER']} with {int(r['PTS'])}" for r in lastrows[:5]) + ".")
# 4. team spotlight
if tm:
    def bar(lbl, key, lo=False, fmt="{:.1f}"):
        r = rank(key, lo, tc); v = tm[key]; w = (31 - r) / 30 * 100
        return f'<div style="margin:12px 0"><div class=row style="justify-content:space-between;font-size:30px;font-weight:800"><span>{lbl}</span><span>{fmt.format(v)} <span style="color:{ACC};font-size:24px">· #{r}</span></span></div><div style="height:24px;border-radius:8px;background:#1b2540;margin-top:5px"><div style="height:24px;border-radius:8px;background:{ACC};width:{w:.0f}%"></div></div></div>'
    ros = sorted([p for p in players if p["TEAM"] == tc and p["GP"] >= 5], key=lambda p: -p["PTS"])[:4]
    rb = "".join(f'<div class=row style="justify-content:space-between;font-size:30px;font-weight:800;padding:8px 0;border-bottom:1px solid #1d2640"><span>{html.escape(p["PLAYER"])}</span><span>{f1(p["PTS"])} PTS · {f1(p["REB"])} REB · {f1(p["AST"])} AST</span></div>' for p in ros)
    slide("TEAM", f'''<div class=row style="gap:26px"><img src="{logo(tc)}" style="width:150px;height:150px"><div><div class=lab>{html.escape(tm["NAME"].upper())}</div><div style="font-size:120px;font-weight:900;line-height:1">{tm["W"]}-{tm["L"]}</div></div></div>
<div style="margin-top:14px">{bar("Offensive rating","ORTG")}{bar("Defensive rating (lower is better)","DRTG",True)}{bar("Net rating","NRTG",False,"{:+.1f}")}</div><div class=lab style="margin:18px 0 6px">TOP SCORERS</div>{rb}''',
          f"{html.escape(tm['SHORT'])}: net rating {tm['NRTG']:+.1f}", f"#{rank('NRTG', False, tc)} in the NBA in net rating, #{rank('ORTG', False, tc)} on offense and #{rank('DRTG', True, tc)} on defense.",
          f"{tm['NAME']} are {tm['W']}-{tm['L']} with a net rating of {tm['NRTG']:+.1f}, which ranks No. {rank('NRTG', False, tc)} in the league. Offense ranks No. {rank('ORTG', False, tc)} and defense ranks No. {rank('DRTG', True, tc)}.")
# 5. league leaders at a glance
def lead(key, lbl, n=5):
    top = sorted(qual, key=lambda p: -p[key])[:n]
    return f'<div class=card style="padding:18px 22px"><div class=lab style="font-size:24px">{lbl}</div>' + "".join(f'<div class=row style="justify-content:space-between;font-size:26px;font-weight:800;padding:5px 0"><span>{i+1}. {html.escape(p["PLAYER"].split(" ",1)[-1] if len(p["PLAYER"])>17 else p["PLAYER"])}</span><span style="color:{ACC}">{f1(p[key])}</span></div>' for i, p in enumerate(top)) + '</div>'
slide("LEADERS", '<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px">' + lead("PTS", "POINTS") + lead("REB", "REBOUNDS") + lead("AST", "ASSISTS") + lead("STL", "STEALS") + lead("BLK", "BLOCKS") + lead("TS_PCT", "TRUE SHOOTING %") + '</div>',
      "The league's leaders at a glance", "Points, rebounds, assists, steals, blocks and efficiency.",
      "Leaders around the league: " + "; ".join(f"{lbl} {max(qual, key=lambda p: p[k])['PLAYER']} at {f1(max(qual, key=lambda p: p[k])[k])}" for k, lbl in (("PTS", "points"), ("REB", "rebounds"), ("AST", "assists"), ("STL", "steals"), ("BLK", "blocks"))) + ".")
# 6. power rankings by net rating
tp = sorted(teams, key=lambda t: -t["NRTG"])[:8]; mxn = max(t["NRTG"] for t in tp)
pb = "".join(f'<div style="margin:11px 0"><div class=row style="justify-content:space-between;font-size:30px;font-weight:800"><span><img src="{logo(t["TEAM"])}" style="width:38px;height:38px;vertical-align:middle;margin-right:12px">{i+1}. {html.escape(t["NAME"])} <span style="color:#8995ad;font-size:24px">{t["W"]}-{t["L"]}</span></span><span style="color:{ACC}">{t["NRTG"]:+.1f}</span></div><div style="height:24px;border-radius:8px;background:{ACC};width:{max(6,t["NRTG"]/mxn*100):.0f}%;margin-top:5px"></div></div>' for i, t in enumerate(tp))
slide("POWER", '<div class=lab>TOP 8 TEAMS BY NET RATING</div>' + pb, f"{html.escape(tp[0]['NAME'])} lead the NBA in net rating", f"{tp[0]['NRTG']:+.1f} points per 100 possessions, ahead of {html.escape(tp[1]['NAME'])} at {tp[1]['NRTG']:+.1f}.",
      "Net rating is points scored minus points allowed per 100 possessions. The top eight: " + "; ".join(f"{t['NAME']} {t['NRTG']:+.1f}" for t in tp) + ".")
# 7. outro
slide("NEW-STAT", f'''<div style="text-align:center;padding-top:150px"><div style="width:240px;height:240px;border-radius:56px;background:{ACC};margin:0 auto;display:flex;align-items:center;justify-content:center;font-size:150px;font-weight:900;color:#1a0d03">N</div><div style="font-size:120px;font-weight:900;margin-top:40px;letter-spacing:-3px">New-<span style="color:{ACC}">Stat</span></div><div style="font-size:44px;font-weight:700;color:#cfd8ea;margin-top:24px">Every stat, every season</div><div style="font-size:60px;font-weight:900;color:{ACC};margin-top:40px">newstat.app</div></div>''',
      "Follow for a new breakdown every day", "Lineups, salaries, trade machine and 40 years of stats.", "Follow New-Stat for a new breakdown every day, and find every stat at newstat.app.")
n = len(SLIDES); SLIDES[:] = [(bg, inner.replace("@@/##", f"{i+1}/{n}")) for i, (bg, inner) in enumerate(SLIDES)]
dur = [7, 8, 7, 8, 7, 7, 6][:n] if n == 7 else [7, 8, 8, 7, 7, 6][:n] if n == 6 else [7] * n
out = f"posts/{ds}.mp4"
total = TV.make_table_video(SLIDES, dur, out, CSS, ACC, work="/tmp/dailytv")
shutil.copyfile(out, "posts/latest.mp4")
open(f"posts/{ds}-script.md", "w").write(f"# Talking points for {ds}: {meta['title']}\n\n" + "\n".join(f"{i+1}. {s}" for i, s in enumerate(SAY)) + "\n")
for h in hist:
    if h is meta: h["video"] = out
    if h is meta and "In depth" not in h.get("long", ""):
        extra = "\n\nIn depth: " + SAY[1] + (" " + SAY[3] if len(SAY) > 3 and tm else "")
        h["long"] = h["long"].replace("\n\nWho did we miss?", extra + "\n\nWho did we miss?") if "\n\nWho did we miss?" in h["long"] else h["long"] + extra
json.dump(hist, open("posts/index.json", "w"), indent=1, ensure_ascii=False)
keep = {h["date"] for h in hist}
for f in glob.glob("posts/2*.mp4") + glob.glob("posts/2*-script.md"):
    if os.path.basename(f)[:10] not in keep: os.remove(f)
print("daily video", out, total, "s,", n, "slides")
