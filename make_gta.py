import json, os, sys, re
"""Biggest risers and fallers since GTA VI launched (Nov 19, 2026) vs the weeks before: tiles-on-the-table video + script.
Before = season start to Nov 18, After = Nov 19 to Dec 30. Players need 8+ GP and 20+ MPG in both windows.
Numbers: New-Stat game logs (data/glog) through gta_stats.py. Game Score = box-score impact (points, rebounds, assists, steals, blocks minus misses and turnovers; rebounds weighted half since logs don't split them).
Usage: python make_gta.py [video]"""
import table_video as TV, gta_stats
PB, PA = ("2026-10-01", "2026-11-18"), ("2026-11-19", "2026-12-30")
B, TB = gta_stats.compute(*PB, 8, 20); A, TA = gta_stats.compute(*PA, 8, 20)
bn = {p["name"]: p for p in B}
BOTH = [(bn[p["name"]], p) for p in A if p["name"] in bn]
PK, CY, GRN, RED, GRAY = "#ff4fa3", "#2fd8ff", "#5be38a", "#ff6b6b", "#4a5470"
CSS = open("make_daily.py").read().split("CSS = '''")[1].split("'''")[0].replace("ACC", PK)
BG = "radial-gradient(1100px 700px at 80% 0%,#3a1560 0%,#0a0614 60%)"
TN = {"ATL":"Atlanta","BOS":"Boston","BKN":"Brooklyn","CHA":"Charlotte","CHI":"Chicago","CLE":"Cleveland","DAL":"Dallas","DEN":"Denver","DET":"Detroit","GS":"Golden State","HOU":"Houston","IND":"Indiana","LAC":"the Clippers","LAL":"the Lakers","MEM":"Memphis","MIA":"Miami","MIL":"Milwaukee","MIN":"Minnesota","NO":"New Orleans","NY":"New York","OKC":"Oklahoma City","ORL":"Orlando","PHI":"Philadelphia","PHX":"Phoenix","POR":"Portland","SA":"San Antonio","SAC":"Sacramento","TOR":"Toronto","UTAH":"Utah","WSH":"Washington"}
tn = lambda c: TN.get(c, c)
SL = []; SAY = []
def slide(tag, body, head, sub, say, src="New-Stat game logs"):
    SL.append((BG, f'<div class=top><span class=brk style="background:#7a2bd6">BEFORE VS AFTER GTA VI</span><span class=tg>{tag}</span><span class=br>NEW-STAT</span></div><div class=body>{body}</div><div class=foot>Source: {src} · @@/##</div><div class=lt><h2>{head}</h2><p>{sub}</p></div>')); SAY.append(say)
def tile(b, s, col="#fff"): return f'<div class=tile><b style="color:{col}">{b}</b><span>{s}</span></div>'
def grid(*t, cols=None): return f'<div style="display:grid;grid-template-columns:repeat({cols or len(t)},1fr);gap:16px;margin-top:26px">{"".join(t)}</div>'
def card(t, s, col=CY): return f'<div class=card style="margin-top:14px;border-color:{col}"><div style="font-size:40px;font-weight:900">{t}</div><div style="font-size:28px;color:#b9a9d9;font-weight:600;margin-top:4px">{s}</div></div>'
def table(head, rows, fs=30):
    h = "".join(f'<th style="font-size:22px;color:#b9a9d9;letter-spacing:2px;padding:6px;text-align:{"left" if i==0 else "right"}">{x}</th>' for i, x in enumerate(head))
    b = "".join("<tr>" + "".join(f'<td style="padding:8px 6px;border-bottom:2px solid #34244f;font-size:{fs}px;font-weight:800;text-align:{"left" if i==0 else "right"};color:{(c if c else "#f1e9ff")}">{v}</td>' for i, (v, c) in enumerate(r)) + "</tr>" for r in rows)
    return f'<table style="width:100%;border-collapse:collapse;color:#f1e9ff;margin-top:8px"><tr>{h}</tr>{b}</table>'
N = lambda v, c=None: (v, c)
f1 = lambda v: f"{v:.1f}"
sg = lambda v: f"{v:+.1f}"
short = lambda n: n.replace(" Jr.", "").replace("Shai Gilgeous-Alexander", "S. Gilgeous-Alexander").replace("Giannis Antetokounmpo", "Giannis")
def delta(k): return sorted(BOTH, key=lambda x: x[1][k] - x[0][k])
def ptab(L, k, label, col):
    return table(["PLAYER", "TM", f"{label} BEFORE", "AFTER", "CHANGE"], [[N(short(y["name"])), N(y["team"]), N(f1(x[k])), N(f1(y[k])), N(sg(y[k] - x[k]), col)] for x, y in L], 29)
def updown(k, label, n=4, flt=lambda x, y: True):
    d = [t for t in delta(k) if flt(*t)]
    return d[::-1][:n], d[:n]
def nm(t): return short(t[1]["name"])
# 1 cover
slide("THE QUESTION", f'''<div style="font-size:58px;font-weight:900;line-height:1.1;margin-top:30px">Who got <span style="color:{GRN}">better</span> and who got <span style="color:{RED}">worse</span> after GTA VI came out?</div>
{grid(tile("Before","SEASON START - NOV 18"), tile("After","NOV 19 - DEC 30"), tile(str(len(BOTH)),"PLAYERS (8+ GP, 20+ MPG IN BOTH)"))}
{card("The biggest swings", "We compare every player and team before and after the game launched on Nov 19 and rank the changes.", PK)}''',
      "Who changed the most since GTA VI", "Best and worst changes from before Nov 19 to after.",
      f"Grand Theft Auto VI came out on November 19. We compared every qualifying player and every team before and after that date, and ranked the biggest changes. Here are the players and teams that got much better, and the ones that fell off.")
# 2 risers GS
up, dn = updown("gs", "GMSC")
slide("BIGGEST RISERS", f'''<div class=lab>BIGGEST JUMP IN GAME SCORE PER GAME</div>{ptab(up[:6] if False else delta("gs")[::-1][:6], "gs", "GMSC", GRN)}
<div style="font-size:25px;font-weight:600;color:#b9a9d9;margin-top:14px;line-height:1.3">Game Score combines points, rebounds, assists, steals and blocks, minus misses and turnovers.</div>''',
      f"{nm(delta('gs')[::-1][0])} improved the most", f"Game Score up {sg(delta('gs')[-1][1]['gs'] - delta('gs')[-1][0]['gs'])[1:]} per game.",
      f"The biggest riser is {nm(delta('gs')[::-1][0])}, whose Game Score went from {f1(delta('gs')[-1][0]['gs'])} to {f1(delta('gs')[-1][1]['gs'])}. {nm(delta('gs')[::-1][1])} is second, then {nm(delta('gs')[::-1][2])}, {nm(delta('gs')[::-1][3])} and {nm(delta('gs')[::-1][4])}.")
# 3 fallers GS
slide("BIGGEST FALLERS", f'''<div class=lab>BIGGEST DROP IN GAME SCORE PER GAME</div>{ptab(delta("gs")[:6], "gs", "GMSC", RED)}
{card("A drop is relative", "Luka Doncic fell from an extremely high level and still has one of the better Game Scores in the league.", GRAY)}''',
      f"{nm(delta('gs')[0])} fell the most", f"Game Score down {abs(delta('gs')[0][1]['gs'] - delta('gs')[0][0]['gs']):.1f} per game.",
      f"The biggest drop is {nm(delta('gs')[0])}, from {f1(delta('gs')[0][0]['gs'])} to {f1(delta('gs')[0][1]['gs'])}. {nm(delta('gs')[1])} is next, then {nm(delta('gs')[2])} and {nm(delta('gs')[3])}. Some of these are small samples, and some players come off hot starts.")
# 4 scoring
u, d = updown("pts", "PPG")
slide("SCORING", f'''<div class=lab>POINTS PER GAME · BIGGEST RISERS</div>{ptab(u, "pts", "PPG", GRN)}
<div class=lab style="margin-top:26px">BIGGEST FALLERS</div>{ptab(d, "pts", "PPG", RED)}''',
      "Scoring swings", f"{nm(u[0])} up {sg(u[0][1]['pts'] - u[0][0]['pts'])[1:]} points, {nm(d[0])} down {abs(d[0][1]['pts'] - d[0][0]['pts']):.1f}.",
      f"In scoring, {nm(u[0])} went from {f1(u[0][0]['pts'])} to {f1(u[0][1]['pts'])} points a game, and {nm(u[1])} from {f1(u[1][0]['pts'])} to {f1(u[1][1]['pts'])}. On the other side, {nm(d[0])} dropped from {f1(d[0][0]['pts'])} to {f1(d[0][1]['pts'])}, and {nm(d[1])} from {f1(d[1][0]['pts'])} to {f1(d[1][1]['pts'])}.")
# 5 efficiency
u, d = updown("ts", "TS%", 4, lambda x, y: x["fga"] >= 8 and y["fga"] >= 8)
slide("EFFICIENCY", f'''<div class=lab>TRUE SHOOTING % · BIGGEST RISERS (8+ SHOTS)</div>{ptab(u, "ts", "TS%", GRN)}
<div class=lab style="margin-top:26px">BIGGEST FALLERS</div>{ptab(d, "ts", "TS%", RED)}''',
      "Efficiency swings", f"{nm(u[0])} up {u[0][1]['ts'] - u[0][0]['ts']:.1f} points, {nm(d[0])} down {abs(d[0][1]['ts'] - d[0][0]['ts']):.1f}.",
      f"Efficiency moved a lot too. {nm(u[0])} improved from {u[0][0]['ts']:.0f} to {u[0][1]['ts']:.0f} percent true shooting, and {nm(u[1])} from {u[1][0]['ts']:.0f} to {u[1][1]['ts']:.0f}. {nm(d[0])} fell from {d[0][0]['ts']:.0f} to {d[0][1]['ts']:.0f} percent, and {nm(d[1])} from {d[1][0]['ts']:.0f} to {d[1][1]['ts']:.0f}.")
# 6 defense playmaking
u, d = updown("stocks", "S+B", 4, lambda x, y: True)
slide("DEFENSE", f'''<div class=lab>STEALS + BLOCKS PER 36 · BIGGEST RISERS</div>{ptab(u, "stocks", "S+B/36", GRN)}
<div class=lab style="margin-top:26px">BIGGEST FALLERS</div>{ptab(d, "stocks", "S+B/36", RED)}
<div style="font-size:24px;font-weight:600;color:#b9a9d9;margin-top:12px">Game logs only track steals and blocks, so this misses positioning and help defense.</div>''',
      "Defensive playmaking swings", f"{nm(u[0])} up {u[0][1]['stocks'] - u[0][0]['stocks']:.1f}, {nm(d[0])} down {abs(d[0][1]['stocks'] - d[0][0]['stocks']):.1f}.",
      f"On defense, {nm(u[0])} jumped from {f1(u[0][0]['stocks'])} to {f1(u[0][1]['stocks'])} steals plus blocks per 36 minutes, and {nm(u[1])} also improved. {nm(d[0])} went the other way, from {f1(d[0][0]['stocks'])} to {f1(d[0][1]['stocks'])}. Steals and blocks only capture part of defense.")
# teams
dm = lambda k: TA[k]["mar"] - TB[k]["mar"]
tk = sorted(TA, key=dm, reverse=True)
def ttab(keys, col):
    return table(["TEAM", "W-L BEFORE", "W-L AFTER", "MARGIN BEFORE", "AFTER", "CHANGE"], [[N(k), N(f'{TB[k]["W"]}-{TB[k]["L"]}'), N(f'{TA[k]["W"]}-{TA[k]["L"]}'), N(sg(TB[k]["mar"])), N(sg(TA[k]["mar"])), N(sg(dm(k)), col)] for k in keys], 25)
slide("TEAMS: RISERS", f'''<div class=lab>BIGGEST IMPROVEMENT IN POINT MARGIN PER GAME</div>{ttab(tk[:7], GRN)}
{card(f"{tn(tk[0])} and {tn(tk[1])} turned it around", f"{tk[0]} went from {TB[tk[0]]['W']}-{TB[tk[0]]['L']} to {TA[tk[0]]['W']}-{TA[tk[0]]['L']}, and {tk[1]} from {TB[tk[1]]['W']}-{TB[tk[1]]['L']} to {TA[tk[1]]['W']}-{TA[tk[1]]['L']}.", GRN)}''',
      "The teams that took off", f"{tn(tk[0])} improved by {dm(tk[0]):.1f} points a game.",
      f"The team that improved the most is {tn(tk[0])}, whose margin went from {sg(TB[tk[0]]['mar'])} to {sg(TA[tk[0]]['mar'])} a game. {tn(tk[1])} improved by {dm(tk[1]):.1f}, then {tn(tk[2])}, {tn(tk[3])} and {tn(tk[4])}.")
tf = tk[::-1]
slide("TEAMS: FALLERS", f'''<div class=lab>BIGGEST DROP IN POINT MARGIN PER GAME</div>{ttab(tf[:7], RED)}
{card(f"{tn(tf[0])} fell the furthest", f"They went from {sg(TB[tf[0]]['mar'])} to {sg(TA[tf[0]]['mar'])} a game, and from {TB[tf[0]]['W']}-{TB[tf[0]]['L']} to {TA[tf[0]]['W']}-{TA[tf[0]]['L']}.", RED)}''',
      "The teams that fell off", f"{tn(tf[0])} dropped by {abs(dm(tf[0])):.1f} points a game.",
      f"The biggest decline is {tn(tf[0])}, whose margin fell from {sg(TB[tf[0]]['mar'])} to {sg(TA[tf[0]]['mar'])}. {tn(tf[1])} dropped by {abs(dm(tf[1])):.1f}, then {tn(tf[2])}, {tn(tf[3])} and {tn(tf[4])}.")
# offense/defense change
do = sorted(TA, key=lambda k: TA[k]["pf"] - TB[k]["pf"], reverse=True); dd = sorted(TA, key=lambda k: TA[k]["pa"] - TB[k]["pa"])
fo = lambda k: f'{TB[k]["pf"]:.1f} to {TA[k]["pf"]:.1f}'; fd = lambda k: f'{TB[k]["pa"]:.1f} to {TA[k]["pa"]:.1f}'
slide("OFF. & DEF.", f'''{card("Biggest offensive jumps (points per game)", " · ".join(f"{k} {fo(k)}" for k in do[:3]), GRN)}
{card("Biggest defensive improvements (points allowed)", " · ".join(f"{k} {fd(k)}" for k in dd[:3]), CY)}
{card("Biggest offensive drops", " · ".join(f"{k} {fo(k)}" for k in do[::-1][:3]), RED)}
{card("Biggest defensive collapses", " · ".join(f"{k} {fd(k)}" for k in dd[::-1][:3]), RED)}''',
      "Is it offense or defense?", f"{tn(do[0])} added the most offense, {tn(dd[0])} fixed the most defense.",
      f"Looking at what drove the changes, {tn(do[0])} improved the most on offense, from {fo(do[0])} points a game. {tn(dd[0])} improved the most on defense, allowing {fd(dd[0])}. On the other side, {tn(dd[-1])} gave up the most extra points, going from {fd(dd[-1])}.")
# outro
slide("NEW-STAT", f'''<div style="text-align:center;padding-top:110px"><div style="font-size:66px;font-weight:900;line-height:1.1">{short(delta('gs')[::-1][0][1]['name'])} <span style="color:{GRN}">improved the most</span>.<br>{tn(tk[0])} improved the most as a team.</div>
<div style="font-size:36px;font-weight:700;color:#b9a9d9;margin-top:34px">Follow New-Stat for more breakdowns</div></div>''',
      "Follow for more breakdowns", "Player pages, game logs and 40 years of stats.", f"{short(delta('gs')[::-1][0][1]['name'])} has improved the most among players and {tn(tk[0])} among teams since the game came out. Follow New-Stat for more breakdowns at newstat.app.", "New-Stat")
n = len(SL); SL[:] = [(bg, inner.replace("@@/##", f"{i+1}/{n}")) for i, (bg, inner) in enumerate(SL)]
def durs(): return [round(max(8, len(re.findall(r"\S+", s)) / 2.7 + 2.5), 1) for s in SAY]
if __name__ == "__main__":
    os.makedirs("posts/gta", exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1350})
        for i, (bg, inner) in enumerate(SL, 1):
            pg.set_content(f'<style>{CSS}body{{margin:0}}</style><div class=sb style="background:{bg}">{inner}</div>'); pg.wait_for_timeout(250); pg.screenshot(path=f"posts/gta/gta-{i}.png")
        br.close()
    D = durs(); print("durations", D, sum(D))
    open("posts/gta/gta-script.md", "w").write("# Before vs after GTA VI (Nov 19): talking points (one per slide, with slide time)\n\n" + "\n".join(f"{i+1}. ({D[i]}s) {s}" for i, s in enumerate(SAY)) + "\n")
    if sys.argv[1:] == ["video"]:
        t = TV.make_table_video(SL, D, os.environ.get("TV_OUT", "posts/gta/gta-video.mp4"), CSS, PK, work="/tmp/gtavid"); print("video", t)
