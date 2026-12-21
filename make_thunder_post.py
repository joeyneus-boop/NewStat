"""Thunder breakdown post: a set of 1080x1350 news-style slides (same look as the trade post). Usage: python make_thunder_post.py -> posts/thunder/"""
import base64, json, os, collections
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT); OUT = "posts/thunder"; os.makedirs(OUT, exist_ok=True)
S = json.load(open("stats.json")); players = S["players"]; by = {p["PLAYER"]: p for p in players}
teams = json.load(open("data/teams/2027.json"))["teams"]; T = {t["TEAM"]: t for t in teams}; okc = T["OKC"]
def rank(key, lo_better=False, team="OKC"):
    v = sorted((t[key] for t in teams), reverse=not lo_better); return v.index(T[team][key]) + 1
logo = "data:image/svg+xml;base64," + base64.b64encode(open("assets/logos/okc.svg", "rb").read()).decode()
BLUE, ORG, NAVY = "#2b9bea", "#ef5a32", "#0b2a55"
# ---- games (regular season 2026-27), built from each player's game log
G = collections.defaultdict(dict)
for p in players:
    if p["TEAM"] != "OKC": continue
    d = json.load(open(f"data/glog/{p['ID']}.json")); k = d["keys"]
    for r in d["g"]:
        r = dict(zip(k, r))
        if r["YEAR"] == 2027 and r["TYPE"] == "R": G[r["DATE"]][p["PLAYER"]] = r
G = {d: v for d, v in sorted(G.items()) if len(v) >= 8}   # drops single-player rows from before a trade
res = {d: next(iter(v.values()))["RES"] for d, v in G.items()}; opp = {d: next(iter(v.values())) for d, v in G.items()}
SGA = "Shai Gilgeous-Alexander"; CORE = {SGA, "Ajay Mitchell", "Jared McCain", "Isaiah Hartenstein"}; INJ = {"Jalen Williams", "Chet Holmgren", "Cason Wallace"}
W = sum(r == "W" for r in res.values()); L = len(res) - W
since = [d for d in G if d >= "2026-10-27"]; wS = sum(res[d] == "W" for d in since); lS = len(since) - wS
road = sum(res[d] == "W" for d in G if opp[d]["HA"] == "@"); roadg = sum(opp[d]["HA"] == "@" for d in G)
res_pts = lambda d: sum(r["PTS"] for n, r in G[d].items() if n not in CORE and n not in INJ)
avg = lambda xs: sum(xs) / len(xs)
bW = avg([res_pts(d) for d in since if res[d] == "W"]); bL = avg([res_pts(d) for d in since if res[d] == "L"]); bA = avg([res_pts(d) for d in since])
sga_g = {d: G[d][SGA] for d in G if SGA in G[d]}; g30 = [d for d, r in sga_g.items() if r["PTS"] >= 30]; w30 = sum(res[d] == "W" for d in g30)
g40 = [d for d, r in sga_g.items() if r["PTS"] >= 40]
sg = by[SGA]; ptsrank = sorted((p["PTS"] for p in players if p["GP"] >= 15), reverse=True).index(sg["PTS"]) + 1
tsrank = sorted((p["TS_PCT"] for p in players if p["GP"] >= 15 and p["PTS"] >= 20), reverse=True)
hi = []
for d in G:
    for n, r in G[d].items():
        if n not in CORE and n not in INJ and r["PTS"] >= 15: hi.append((d, n, r))
hiW = sum(res[d] == "W" for d, _, _ in hi)
print(dict(W=W, L=L, since=(wS, lS), road=(road, roadg), bench=(bA, bW, bL), g30=(len(g30), w30), g40=len(g40), ptsrank=ptsrank, hi=(len(hi), hiW)))
CSS = '''*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:#070b14;font-family:Inter,"Helvetica Neue",Arial,sans-serif;color:#e9eef7;overflow:hidden;position:relative}
.top{position:absolute;left:0;right:0;top:0;height:100px;background:linear-gradient(#0b1220,#070b14);display:flex;align-items:center;padding:0 44px;gap:18px}
.brk{background:#e11d2e;color:#fff;font-weight:900;font-size:30px;padding:7px 20px;letter-spacing:2px;border-radius:6px}.tg{font-weight:800;font-size:30px;letter-spacing:1px}.br{margin-left:auto;color:#ff7a2f;font-weight:800;font-size:30px}
.body{position:absolute;left:0;top:100px;width:1080px;height:960px;padding:30px 54px 0}
.lt{position:absolute;left:0;right:0;top:1060px;height:290px;padding:26px 54px;background:linear-gradient(#0f1a33,#0b1220);border-top:8px solid #e11d2e}
.lt h2{font-size:56px;line-height:1.05;font-weight:900}.lt p{font-size:31px;line-height:1.3;color:#9db0d4;margin-top:14px;font-weight:600}
.lab{font-size:28px;font-weight:800;letter-spacing:3px;color:%s}.tile{background:rgba(255,255,255,.08);border-radius:24px;padding:22px 8px;text-align:center}.tile b{display:block;font-size:78px;font-weight:900;line-height:1.05}.tile span{font-size:26px;color:#9db0d4;font-weight:800;letter-spacing:2px}
.row{display:flex;align-items:center;gap:20px}.card{background:rgba(255,255,255,.07);border-radius:24px;padding:24px 30px;border-left:10px solid %s}
.foot{position:absolute;right:54px;top:1022px;font-size:21px;color:#6f7c96;font-weight:600}
''' % (BLUE, BLUE)
def slide(i, tag, body, head, sub, bg=None):
    return f'<style>{CSS}</style><body style="background:{bg or "radial-gradient(1100px 700px at 80% 0%,#0f2a52 0%,#070b14 60%)"}"><div class=top><span class=brk>THUNDER REPORT</span><span class=tg>{tag}</span><span class=br>NEW-STAT</span></div><div class=body>{body}</div><div class=foot>Source: ESPN game logs · through Dec. 21 · {i}/9</div><div class=lt><h2>{head}</h2><p>{sub}</p></div></body>'
f1 = lambda v: f"{v:.1f}"
S_ = []
# 1 cover
S_.append(slide(1, "OKC", f'''<div class=row style="justify-content:space-between;margin-top:10px"><img src="{logo}" style="width:250px;height:250px"><div style="text-align:right"><div class=lab>OKLAHOMA CITY THUNDER</div><div style="font-size:250px;font-weight:900;line-height:.95">{W}-{L}</div></div></div>
<div style="font-size:54px;font-weight:900;line-height:1.1;margin-top:34px">Mitchell is out for the season.<br><span style="color:{BLUE}">The Thunder keep finding ways to win.</span></div>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:40px"><div class=tile><b>{wS}</b><span>WINS WITHOUT THEM</span></div><div class=tile><b>{road}</b><span>ROAD WINS</span></div><div class=tile><b>{okc["NRTG"]:+.1f}</b><span>NET RATING</span></div></div>''',
  "Banged up, but still winning games", "Three starters have been out since Oct. 25. Ajay Mitchell tore his ACL and MCL on Dec. 18."))
# 2 injuries + win/loss strip
def inj(n, what, back, s):
    p = by[n]; return f'<div class=card style="margin-bottom:12px;padding:16px 28px"><div class=row style="justify-content:space-between"><div style="font-size:38px;font-weight:900">{n}</div><div style="font-size:26px;font-weight:800;color:#ff8a8a">OUT</div></div><div style="font-size:27px;font-weight:700;color:#cfd8ea;margin-top:0">{what}</div><div style="font-size:25px;color:#9db0d4;font-weight:600;margin-top:2px">{back} · Before: {s}</div></div>'
strip = "".join(f'<div style="width:30px;height:44px;border-radius:6px;background:{BLUE if res[d]=="W" else "#3a4358"};{"outline:3px solid #fff;outline-offset:2px;" if d<"2026-10-27" else ""}"></div>' for d in G)
S_.append(slide(2, "INJURIES", inj("Ajay Mitchell", "Torn ACL and MCL, left knee (Dec. 18 at CHA)", "Out for the remainder of the season", "17.2 PTS · 4.0 AST") + inj("Jalen Williams", "Fractured left fibula, dislocated ankle", "Re-evaluated before end of regular season", "13.7 PTS") + inj("Chet Holmgren", "Small patellar tendon tear, right knee", "8-10 week timeline set Oct. 30", "12.0 PTS · 9.3 REB") + inj("Cason Wallace", "Left shoulder surgery (torn labrum)", "Re-evaluated before end of regular season", "6.3 PTS") +
  f'<div class=lab style="margin:22px 0 12px">EVERY GAME THIS SEASON · BLUE = WIN</div><div style="display:flex;gap:7px;flex-wrap:nowrap">{strip}</div><div style="font-size:23px;color:#9db0d4;font-weight:600;margin-top:8px">White outline: the 3 games with all three healthy (3-0). Since then: {wS}-{lS}.</div>',
  "Four key players out, and still competing", "Williams, Holmgren and Wallace went down in the Oct. 25 win over the Clippers. Mitchell is the latest."))
# 3 SGA hero + game by game
mx = 45; bars = "".join(f'<div style="flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center"><div style="font-size:15px;font-weight:800;color:#cfd8ea;margin-bottom:3px">{int(r["PTS"])}</div><div style="width:100%;height:{r["PTS"]/mx*330:.0f}px;background:{BLUE if res[d]=="W" else "#4a5470"};border-radius:4px 4px 0 0"></div></div>' for d, r in sga_g.items())
S_.append(slide(3, "SGA", f'''<div class=row style="gap:30px"><div style="width:190px;height:190px;border-radius:50%;background:{BLUE};color:{NAVY};font-size:84px;font-weight:900;display:flex;align-items:center;justify-content:center;position:relative;flex:none">SGA<img src="{logo}" style="position:absolute;right:-14px;bottom:-8px;width:74px;height:74px;background:#fff;border-radius:50%;padding:8px"></div><div><div class=lab>SHAI GILGEOUS-ALEXANDER</div><div style="font-size:150px;font-weight:900;line-height:1">{f1(sg["PTS"])}<span style="font-size:44px;color:#9db0d4"> PPG</span></div></div></div>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:26px"><div class=tile><b style="font-size:60px">{f1(sg["REB"])}</b><span>REB</span></div><div class=tile><b style="font-size:60px">{f1(sg["AST"])}</b><span>AST</span></div><div class=tile><b style="font-size:60px">{f1(sg["FG_PCT"])}</b><span>FG%</span></div><div class=tile><b style="font-size:60px">{f1(sg["TS_PCT"])}</b><span>TS%</span></div></div>
<div class=lab style="margin:26px 0 10px">POINTS IN EVERY GAME · BLUE = WIN</div><div style="display:flex;gap:4px;align-items:flex-end;height:370px;border-bottom:3px solid #2a3550;position:relative"><div style="position:absolute;left:0;right:0;bottom:{30/mx*330+0:.0f}px;border-top:3px dashed #ff7a2f"></div><div style="position:absolute;right:0;bottom:{30/mx*330+8:.0f}px;font-size:20px;font-weight:800;color:#ff7a2f;background:#070b14;padding:0 6px">30</div>{bars}</div>''',
  f"SGA: {f1(sg['PTS'])} a night and the engine of this team", f"{len(g30)} games of 30+ points and {len(g40)} of 40+. He ranks {ptsrank}rd in the NBA in scoring."))
# 4 who scores
ro = [(n, by[n]) for n in ["Shai Gilgeous-Alexander", "Ajay Mitchell", "Jared McCain", "Aday Mara", "Alex Caruso", "Kenrich Williams", "Bennett Stirtz", "Isaiah Hartenstein"]]
ro.sort(key=lambda x: -x[1]["PTS"]); b4 = "".join(f'<div style="margin:11px 0"><div class=row style="justify-content:space-between;font-size:33px;font-weight:800"><span>{n}{" (out for season)" if n=="Ajay Mitchell" else ""}</span><span>{f1(p["PTS"])}</span></div><div style="height:26px;border-radius:8px;background:{BLUE if n==SGA else ORG};width:{p["PTS"]/sg["PTS"]*100:.0f}%;margin-top:4px"></div></div>' for n, p in ro)
S_.append(slide(4, "SCORING", f'<div class=lab>POINTS PER GAME · THUNDER ROTATION</div><div style="margin-top:6px">{b4}</div>', "Depth behind the star", f"McCain ({f1(by['Jared McCain']['PTS'])}) and Mara ({f1(by['Aday Mara']['PTS'])}) now have more scoring to take on with Mitchell out."))
# 5 bench W vs L + lines
m = max(bW, bL)
S_.append(slide(5, "BENCH", f'''<div class=lab>RESERVE POINTS PER GAME SINCE OCT. 27</div><div class=row style="align-items:flex-end;gap:36px;height:380px;margin-top:20px;border-bottom:3px solid #2a3550"><div style="flex:1;text-align:center"><div style="font-size:70px;font-weight:900">{f1(bW)}</div><div style="height:{bW/m*250:.0f}px;background:{BLUE};border-radius:10px 10px 0 0"></div></div><div style="flex:1;text-align:center"><div style="font-size:70px;font-weight:900">{f1(bL)}</div><div style="height:{bL/m*250:.0f}px;background:#4a5470;border-radius:10px 10px 0 0"></div></div></div>
<div class=row style="gap:36px;margin-top:10px;font-size:32px;font-weight:800"><div style="flex:1;text-align:center;color:{BLUE}">IN {wS} WINS</div><div style="flex:1;text-align:center;color:#9db0d4">IN {lS} LOSSES</div></div>
<div style="font-size:26px;color:#8995ad;font-weight:600;margin-top:22px;line-height:1.3">Reserves = everyone outside SGA, Mitchell, McCain and Hartenstein (and the three injured starters).</div>''',
  "The bench scores more when OKC wins", f"Reserves average {f1(bW)} points in wins and {f1(bL)} in losses."))
# 6 bench highs
hi.sort(key=lambda x: x[0], reverse=True)
rows = "".join(f'<div class=row style="justify-content:space-between;padding:12px 0;border-bottom:1px solid #1d2640;font-size:29px;font-weight:700"><span style="flex:1">{n}</span><span style="width:400px;text-align:right;white-space:nowrap;font-size:26px">{int(r["PTS"])} PTS · {int(r["REB"])} REB · {int(r["AST"])} AST</span><span style="width:130px;white-space:nowrap;text-align:right;color:{BLUE if res[d]=="W" else "#9a6a6a"}">{res[d]} {"@" if r["HA"]=="@" else "v"}{r["OPP"]}</span></div>' for d, n, r in hi[:9])
S_.append(slide(6, "BENCH", f'<div class=lab>RESERVE GAMES OF 15+ POINTS THIS SEASON</div><div style="margin-top:8px">{rows}</div>', f"{len(hi)} games of 15+ points from the bench", f"OKC is {hiW}-{len(hi)-hiW} in those games. Mara, Stirtz and Caruso have each had big nights."))
# 7 rotation table
def trow(n):
    p = by[n]; return f'<tr><td style="text-align:left;font-weight:800">{n}{" <span style=\"color:#ff8a8a;font-size:20px\">OUT</span>" if n=="Ajay Mitchell" else ""}</td><td>{int(p["GP"])}</td><td>{f1(p["MIN"])}</td><td>{f1(p["PTS"])}</td><td>{f1(p["REB"])}</td><td>{f1(p["AST"])}</td><td>{f1(p["TS_PCT"])}</td></tr>'
names = ["Shai Gilgeous-Alexander", "Ajay Mitchell", "Jared McCain", "Isaiah Hartenstein", "Aday Mara", "Kenrich Williams", "Alex Caruso", "Bennett Stirtz", "Nique Clifford", "Jaylin Williams"]
S_.append(slide(7, "ROTATION", f'<div class=lab>THE ROTATION · PER GAME</div><table style="width:100%;border-collapse:collapse;font-size:30px;font-weight:700;margin-top:10px;text-align:right"><tr style="color:#8995ad;font-size:24px;letter-spacing:2px"><td style="text-align:left">PLAYER</td><td>GP</td><td>MIN</td><td>PTS</td><td>REB</td><td>AST</td><td>TS%</td></tr>{"".join(trow(n) for n in names)}</table><style>td{{padding:14px 8px;border-bottom:1px solid #1d2640}}</style>', "Who is in the rotation", "Ten players have real minutes, and Mitchell's will have to go to someone else."))
# 8 team profile
def bar(lbl, key, lo=False, fmt="%.1f", pct=None):
    r = rank(key, lo); v = okc[key]; w = (31 - r) / 30 * 100
    return f'<div style="margin:16px 0"><div class=row style="justify-content:space-between;font-size:32px;font-weight:800"><span>{lbl}</span><span>{fmt % v} <span style="color:{BLUE};font-size:26px">· #{r} in NBA</span></span></div><div style="height:24px;border-radius:8px;background:#1b2540;margin-top:6px"><div style="height:24px;border-radius:8px;background:{BLUE};width:{w:.0f}%"></div></div></div>'
S_.append(slide(8, "TEAM", f'<div class=lab>THUNDER TEAM PROFILE · RANK AMONG 30 TEAMS</div>{bar("Offensive rating","ORTG")}{bar("Defensive rating (lower is better)","DRTG",True)}{bar("Net rating","NRTG","%+.1f" and False,"%+.1f")}{bar("Turnover rate (lower is better)","TOV_PCT",True)}{bar("Opponent turnover rate","OPP_TOV_PCT")}{bar("Offensive rebound rate","OREB_PCT")}',
  "A team that protects the ball", f"The lowest turnover rate in the NBA, with a {okc['NRTG']:+.1f} net rating."))
# 9 outlook
S_.append(slide(9, "OUTLOOK", f'''<div class=lab>WHAT COMES NEXT</div>
<div class=card style="margin-top:14px"><div style="font-size:40px;font-weight:900">Holmgren window: Dec. 25 - Jan. 8</div><div style="font-size:30px;color:#9db0d4;font-weight:600;margin-top:6px">The 8-10 week timeline from Oct. 30. A return would give Hartenstein a frontcourt partner.</div></div>
<div class=card style="margin-top:14px;border-color:#e11d2e"><div style="font-size:40px;font-weight:900">Mitchell: out for the season</div><div style="font-size:28px;color:#9db0d4;font-weight:600;margin-top:4px">Nikola Topic and the other guards should see more minutes. Mitchell has a $2.8M team option next season.</div></div>
<div class=card style="margin-top:14px"><div style="font-size:40px;font-weight:900">Williams and Wallace: later</div><div style="font-size:28px;color:#9db0d4;font-weight:600;margin-top:4px">Both are to be re-evaluated before the end of the regular season.</div></div>
<div class=card style="margin-top:14px;border-color:{ORG}"><div style="font-size:40px;font-weight:900">The bench keeps its minutes</div><div style="font-size:28px;color:#9db0d4;font-weight:600;margin-top:6px">Mara, Stirtz and Caruso have shown the depth that helps once the starters return.</div></div>
<div class=row style="margin-top:20px;gap:24px"><img src="{logo}" style="width:100px"><div style="font-size:42px;font-weight:900;line-height:1.15">Follow New-Stat for daily NBA breakdowns<br><span style="font-size:30px;color:#ff7a2f">newstat.app</span></div></div>''', "The next test for the depth", "Holmgren's return is the next milestone. Injury timelines are the team's own; check for updates."))

# Mitchell
mit = by["Ajay Mitchell"]; mg = {d: G[d]["Ajay Mitchell"] for d in G if "Ajay Mitchell" in G[d]}
mbars = "".join(f'<div style="flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center"><div style="font-size:16px;font-weight:800;color:#cfd8ea;margin-bottom:3px">{int(r["PTS"])}</div><div style="width:100%;height:{r["PTS"]/36*300:.0f}px;background:{ORG if res[d]=="W" else "#4a5470"};border-radius:4px 4px 0 0"></div></div>' for d, r in mg.items())
mit_slide = slide(2, "INJURY", f'''<div class=row style="gap:30px"><div style="width:190px;height:190px;border-radius:50%;background:{ORG};color:#fff;font-size:84px;font-weight:900;display:flex;align-items:center;justify-content:center;position:relative;flex:none">AM<img src="{logo}" style="position:absolute;right:-14px;bottom:-8px;width:74px;height:74px;background:#fff;border-radius:50%;padding:8px"></div><div><div class=lab style="color:#ff8a8a">OUT FOR THE SEASON</div><div style="font-size:76px;font-weight:900;line-height:1;margin-top:6px">Ajay Mitchell</div><div style="font-size:28px;font-weight:700;color:#cfd8ea;margin-top:8px">Torn ACL and MCL, left knee</div></div></div>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:26px"><div class=tile><b style="font-size:60px">{f1(mit["PTS"])}</b><span>PTS</span></div><div class=tile><b style="font-size:60px">{f1(mit["AST"])}</b><span>AST</span></div><div class=tile><b style="font-size:60px">{f1(mit["REB"])}</b><span>REB</span></div><div class=tile><b style="font-size:60px">{f1(mit["TS_PCT"])}</b><span>TS%</span></div></div>
<div class=lab style="margin:24px 0 10px;color:{ORG}">POINTS IN EVERY GAME · ORANGE = WIN</div><div style="display:flex;gap:4px;align-items:flex-end;height:340px;border-bottom:3px solid #2a3550">{mbars}</div>''',
  "Ajay Mitchell is out for the year", f"He was injured Dec. 18 at Charlotte while averaging career highs: {f1(mit['PTS'])} points, 4.0 assists and 3.5 rebounds.")
S_.insert(1, mit_slide)
import re as _re
for _k, _h in enumerate(S_):
    S_[_k] = _re.sub(r"· \d+/9", f"· {_k+1}/{len(S_)}", _h)
if __name__ == "__main__":
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1350})
        for i, h in enumerate(S_, 1):
            pg.set_content(h); pg.wait_for_timeout(250); pg.screenshot(path=f"{OUT}/slide-{i}.png")
        br.close()
    print("ok", len(S_))
