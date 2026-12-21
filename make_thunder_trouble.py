import json, os
"""'Thunder in trouble' post: standings history, payroll, the summer cuts, depth and injuries, as a tiles-on-the-table video + script.
Money and trade facts are from Spotrac/Capsheets/ESPN/Yahoo/SI (see source lines on each slide). Usage: python make_thunder_trouble.py"""
import base64, html, json, os, shutil
import make_thunder_post as P
import table_video as TV
ORG, BLUE, GRAY = "#ef5a32", "#2b9bea", "#4a5470"
okc = P.okc; teams = P.teams; by = P.by
def tdata(y):
    t = json.load(open(f"data/teams/{y}.json"))["teams"]; o = [x for x in t if x["TEAM"] == "OKC"][0]
    rk = lambda k, lo=False: sorted((x[k] for x in t), reverse=not lo).index(o[k]) + 1
    return dict(W=o["W"], L=o["L"], wr=rk("WIN_PCT"), nr=rk("NRTG"), o=o["ORTG"], d=o["DRTG"], n=o["NRTG"], orr=rk("ORTG"), drr=rk("DRTG", True))
Y = {y: tdata(y) for y in (2024, 2025, 2026, 2027)}; c = Y[2027]; gp = c["W"] + c["L"]; pace = round(c["W"] / gp * 82)
print(Y, pace)
CSS = open("make_daily.py").read().split("CSS = '''")[1].split("'''")[0].replace("ACC", ORG)
BG = "radial-gradient(1100px 700px at 80% 0%,#2b1a1a 0%,#070b14 60%)"
logo = P.logo; SL = []; SAY = []; SRC = ""
def slide(tag, body, head, sub, say, src):
    SL.append((BG, f'<div class=top><span class=brk>THUNDER IN TROUBLE</span><span class=tg>{tag}</span><span class=br>NEW-STAT</span></div><div class=body>{body}</div><div class=foot>Source: {src} · @@/##</div><div class=lt><h2>{head}</h2><p>{sub}</p></div>')); SAY.append(say)
M = lambda v: f"${v:.1f}M"
# 1 cover
slide("OKC", f'''<div class=row style="justify-content:space-between;margin-top:10px"><img src="{logo}" style="width:230px;height:230px"><div style="text-align:right"><div class=lab>OKLAHOMA CITY THUNDER</div><div style="font-size:230px;font-weight:900;line-height:.95">{c["W"]}-{c["L"]}</div></div></div>
<div style="font-size:54px;font-weight:900;line-height:1.1;margin-top:30px">Champions in 2025.<br>Best record in the NBA in 2026.<br><span style="color:{ORG}">Now {c["wr"]}th in win percentage.</span></div>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:34px"><div class=tile><b>{pace}</b><span>WIN PACE (WAS {Y[2026]["W"]})</span></div><div class=tile><b>#{c["nr"]}</b><span>NET RATING RANK</span></div><div class=tile><b>4</b><span>KEY PLAYERS OUT</span></div></div>''',
      "The Thunder are in trouble", "Injuries, a summer of cost cutting and a roster with almost no room to add help.",
      f"The Thunder are {c['W']}-{c['L']}. Two years ago they were champions, last season they had the best record in the league, and now they are {c['wr']}th in win percentage on a {pace}-win pace.", "ESPN, Yahoo Sports, New-Stat team data")
# 2 standings history
hist = [("2023-24", Y[2024], "57"), ("2024-25", Y[2025], "68"), ("2025-26", Y[2026], "64"), ("2026-27", c, str(pace))]
mx = 72
vb = "".join(f'<div style="flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center"><div style="font-size:50px;font-weight:900;margin-bottom:6px">{w if i<3 else str(pace)}</div><div style="width:100%;height:{(int(w) if i<3 else pace)/mx*360:.0f}px;background:{ORG if i==3 else BLUE};border-radius:10px 10px 0 0"></div></div>' for i, (n, d, w) in enumerate(hist))
lbl = "".join(f'<div style="flex:1;text-align:center;font-size:25px;font-weight:800;color:#cfd8ea;line-height:1.3">{n}<br><span style="color:#9db0d4">{d["W"]}-{d["L"]}</span><br><span style="color:{ORG if i==3 else BLUE}">{("#%d record" % d["wr"]) if i<3 else "today"}</span></div>' for i, (n, d, w) in enumerate(hist))
slide("STANDINGS", f'<div class=lab>WINS PER SEASON · 2026-27 IS A PACE</div><div class=row style="align-items:flex-end;gap:24px;height:460px;margin-top:16px;border-bottom:3px solid #2a3550">{vb}</div><div class=row style="gap:24px;margin-top:12px;align-items:flex-start">{lbl}</div>',
      "From the best record to the middle of the pack", f"57, 68 and 64 wins the last three seasons. This year's pace is {pace}.",
      f"The last three seasons: 57 wins, then 68 and a championship, then 64 and the best record in the league. This year they are on a {pace}-win pace.", "ESPN, New-Stat team data")
# 3 ratings
def rr(lbl, k, rk, fmt="{:.1f}"): return f'<tr><td style="text-align:left;font-weight:800">{lbl}</td><td>{fmt.format(Y[2026][k])} <span style="color:{BLUE};font-size:22px">#{Y[2026][rk]}</span></td><td style="color:{ORG}">{fmt.format(c[k])} <span style="font-size:22px">#{c[rk]}</span></td></tr>'
slide("WHAT CHANGED", f'<div class=lab>2025-26 VS NOW · RANK AMONG 30 TEAMS</div><table style="width:100%;color:#e9eef7;border-collapse:collapse;font-size:38px;font-weight:800;margin-top:14px;text-align:right"><tr style="color:#8995ad;font-size:24px;letter-spacing:2px"><td style="text-align:left">RATING</td><td>2025-26</td><td>NOW</td></tr>{rr("Offense","o","orr")}{rr("Defense","d","drr")}{rr("Net","n","nr","{:+.1f}")}</table><style>td{{padding:22px 8px;border-bottom:1px solid #1d2640}}</style><div style="font-size:30px;color:#9db0d4;font-weight:600;margin-top:24px;line-height:1.35">Defense (points allowed per 100 possessions, lower is better) went from {Y[2026]["d"]:.1f} to {c["d"]:.1f}.</div>',
      "The defense is what fell apart", f"Defensive rating: #{Y[2026]['drr']} last season, #{c['drr']} now.",
      f"Net rating was plus {Y[2026]['n']:.1f} last season and is plus {c['n']:.1f} now. The defense dropped from number {Y[2026]['drr']} in the league to number {c['drr']}.", "New-Stat team data")
# 4 cost
rows = [("Chet Holmgren", 41.24), ("Jalen Williams", 41.24), ("Shai Gilgeous-Alexander", 40.81), ("Isaiah Hartenstein", 23.15), ("Everyone else (11 players)", 217.54 - 41.24 * 2 - 40.81 - 23.15)]
hb = "".join(f'<div style="margin:14px 0"><div class=row style="justify-content:space-between;font-size:33px;font-weight:800"><span>{n}</span><span>{M(v)}</span></div><div style="height:26px;border-radius:8px;background:{ORG if i<3 else BLUE};width:{v/75*100:.0f}%;margin-top:5px"></div></div>' for i, (n, v) in enumerate(rows))
slide("THE MONEY", f'<div class=row style="gap:24px;align-items:flex-end"><div style="font-size:120px;font-weight:900;line-height:1">$249M</div><div style="font-size:30px;font-weight:700;color:#9db0d4;padding-bottom:14px;line-height:1.25">$217.5M payroll<br>+ about $31.5M luxury tax</div></div><div class=lab style="margin:18px 0 4px">WHERE THE PAYROLL GOES</div>{hb}',
      "$249 million to field this roster", "Three players make $123.3M of a $217.5M payroll.",
      "Payroll is about 217 and a half million dollars, plus roughly 31 and a half million in luxury tax, so about 249 million to field this roster. Holmgren, Williams and Gilgeous-Alexander make 123 million of it.", "Capsheets, Spotrac (2026-27)")
# 5 money on the sidelines
sl = [("Jalen Williams", 41.24, "Out since Oct. 25"), ("Chet Holmgren", 41.24, "Out since Oct. 25 · window Dec. 25 - Jan. 8"), ("Cason Wallace", 7.4, "Out since Oct. 25"), ("Ajay Mitchell", 2.85, "Out for the season (Dec. 18)")]
tot = sum(v for _, v, _ in sl)
cd = "".join(f'<div class=card style="margin-bottom:12px;padding:16px 28px;border-color:{ORG}"><div class=row style="justify-content:space-between"><div style="font-size:38px;font-weight:900">{n}</div><div style="font-size:38px;font-weight:900;color:{ORG}">{M(v)}</div></div><div style="font-size:26px;color:#9db0d4;font-weight:600">{t}</div></div>' for n, v, t in sl)
slide("INJURIES", f'<div class=row style="gap:24px;align-items:flex-end"><div style="font-size:120px;font-weight:900;line-height:1;color:{ORG}">{M(tot)}</div><div style="font-size:30px;font-weight:700;color:#9db0d4;padding-bottom:14px;line-height:1.25">of salary not playing<br>{tot/217.54*100:.0f}% of the payroll</div></div><div style="margin-top:22px">{cd}</div>',
      "Over 40% of the payroll is hurt", "Williams and Holmgren alone are $82.5M of salary.",
      f"Jalen Williams, Chet Holmgren, Cason Wallace and Ajay Mitchell are owed about {tot:.0f} million dollars this season, {tot/217.54*100:.0f} percent of the payroll, and none of them are playing.", "Capsheets, Spotrac, ESPN, Yahoo Sports")
# 6 summer cuts
def ev(d, t, s, col): return f'<div class=card style="margin-bottom:14px;border-color:{col}"><div style="font-size:26px;font-weight:800;color:{col};letter-spacing:2px">{d}</div><div style="font-size:40px;font-weight:900;margin-top:2px">{t}</div><div style="font-size:28px;color:#9db0d4;font-weight:600;margin-top:4px;line-height:1.25">{s}</div></div>'
slide("THE SUMMER", '<div class=lab>HOW THEY GOT UNDER THE SECOND APRON ($221.7M)</div><div style="margin-top:14px">' + ev("JUNE · BEFORE THE DRAFT", "Aaron Wiggins to Atlanta", "For two future second-round picks, with no salary coming back.", BLUE) + ev("SUMMER", "Isaiah Joe traded", "Part of the same push to shed payroll and tax.", BLUE) + ev("JULY 19", "Lu Dort to Atlanta", "Three-team deal with Dallas. OKC got three second-round picks.", BLUE) + ev("THE RESULT", "$224M saved, 7 second-round picks added", "Payroll and tax savings across the trades.", ORG) + '</div>',
      "They cut depth to avoid the tax bill", "Wiggins, Joe and Dort were all gone by July 19.",
      "To get under the second apron, the Thunder traded Aaron Wiggins to Atlanta in June for two second-round picks, traded Isaiah Joe, and sent Lu Dort to the Hawks on July 19. They saved about 224 million dollars in payroll and tax and added seven second-round picks.", "Yahoo Sports, ESPN, Last Word on Sports")
# 7 what they lost
def pc(n, role, line, col): return f'<div class=card style="margin-bottom:14px;border-color:{col}"><div style="font-size:44px;font-weight:900">{n}</div><div style="font-size:29px;font-weight:700;color:#cfd8ea;margin-top:2px">{role}</div><div style="font-size:27px;color:#9db0d4;font-weight:600;margin-top:4px">{line}</div></div>'
slide("DEPTH", '<div class=lab>WHAT THE CUTS TOOK OUT OF THE ROTATION</div><div style="margin-top:14px">' + pc("Lu Dort", "Defensive starter, All-Defensive wing", "Cason Wallace was expected to replace him in the starting lineup.", BLUE) + pc("Aaron Wiggins", "One of the best utility players on the team", "9.4 points, 3.1 rebounds and 1.7 assists in 65 games last season.", BLUE) + pc("Isaiah Joe", "Deep-range shooter off the bench", "Gone with the other two to clear the books.", BLUE) + '<div style="font-size:30px;font-weight:700;color:' + ORG + ';margin-top:14px;line-height:1.3">ESPN said at the time the Thunder would be "a bit worse, with considerably less depth."</div></div>',
      "Three rotation players, traded for savings", "Then four more key players got hurt.",
      "Dort was the defensive starter, Wiggins averaged 9.4 points last season, and Joe was the shooter off the bench. ESPN said in the preview that the Thunder would be a bit worse with considerably less depth, and then the injuries came.", "ESPN, Yahoo Sports, SI")
# 8 results with injuries
strip = "".join(f'<div style="width:30px;height:44px;border-radius:6px;background:{BLUE if P.res[d]=="W" else GRAY};{"outline:3px solid #fff;outline-offset:2px;" if d<"2026-10-27" else ""}"></div>' for d in P.G)
sg = P.sg
slide("RESULTS", f'''<div class=lab>EVERY GAME THIS SEASON · BLUE = WIN</div><div style="display:flex;gap:7px;margin-top:14px">{strip}</div><div style="font-size:24px;color:#9db0d4;font-weight:600;margin-top:10px">White outline: the 3 games with Williams, Holmgren and Wallace healthy (3-0).</div>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:34px"><div class=tile><b>{P.wS}-{P.lS}</b><span>SINCE OCT. 27</span></div><div class=tile><b>{P.road}-{P.roadg-P.road}</b><span>ON THE ROAD</span></div><div class=tile><b>{sg["PTS"]:.1f}</b><span>SGA PPG (3RD)</span></div></div>
<div style="font-size:34px;font-weight:800;line-height:1.3;margin-top:34px">The Thunder are holding on because of Shai Gilgeous-Alexander. <span style="color:{ORG}">{len(P.g30)} games of 30+ points.</span></div>''',
      "SGA is keeping them in the race", f"Without the three starters the Thunder are {P.wS}-{P.lS}.",
      f"Since the injuries began, Oklahoma City is {P.wS}-{P.lS}. Shai Gilgeous-Alexander is averaging {sg['PTS']:.1f} points, third in the league, with {len(P.g30)} games of 30 or more.", "ESPN game logs")
# 9 what can they do
slide("THE FIX?", f'''<div class=lab>HOW MUCH ROOM DO THEY HAVE?</div><div class=card style="margin-top:14px;border-color:{ORG}"><div style="font-size:60px;font-weight:900">$4.1M</div><div style="font-size:30px;color:#9db0d4;font-weight:600;margin-top:2px">of room under the second apron. Any trade for help has to send out salary.</div></div>
<div class=card style="margin-top:14px"><div style="font-size:42px;font-weight:900">Picks to trade</div><div style="font-size:29px;color:#9db0d4;font-weight:600;margin-top:4px">Seven second-round picks added this summer, plus their own draft capital.</div></div>
<div class=card style="margin-top:14px"><div style="font-size:42px;font-weight:900">Holmgren is the biggest add</div><div style="font-size:29px;color:#9db0d4;font-weight:600;margin-top:4px">His original timeline points to Dec. 25 - Jan. 8.</div></div>
<div class=card style="margin-top:14px"><div style="font-size:42px;font-weight:900">Trade deadline: Feb. 11</div><div style="font-size:29px;color:#9db0d4;font-weight:600;margin-top:4px">The window to decide between buying and standing pat.</div></div>''',
      "Almost no room to add help", "A $4.1M cushion under the second apron limits what OKC can take back.",
      "The Thunder have about four million dollars of room under the second apron, so any trade for help has to send salary out. They have the extra second-round picks to trade, Holmgren's return window is late December to early January, and the deadline is February 11.", "Spotrac, Fanspo, ESPN")
# 10 outro
slide("NEW-STAT", f'''<div style="text-align:center;padding-top:60px"><img src="{logo}" style="width:240px"><div style="font-size:70px;font-weight:900;line-height:1.1;margin-top:30px">The depth was cut.<br><span style="color:{ORG}">Then the injuries hit.</span></div><div style="font-size:40px;font-weight:700;color:#cfd8ea;margin-top:34px">Every stat, every season</div><div style="font-size:64px;font-weight:900;color:{ORG};margin-top:24px">newstat.app</div></div>''',
      "Follow for more breakdowns", "Standings, payroll, trades and 40 years of stats.", "The depth was cut, then the injuries hit. Follow New-Stat for more breakdowns at newstat.app.", "New-Stat")
n = len(SL); SL[:] = [(bg, inner.replace("@@/##", f"{i+1}/{n}")) for i, (bg, inner) in enumerate(SL)]
if __name__ == "__main__":
    import sys
    os.makedirs("posts/thunder", exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1350})
        for i, (bg, inner) in enumerate(SL, 1):
            pg.set_content(f'<style>{CSS}body{{margin:0}}</style><div class=sb style="background:{bg}">{inner}</div>'); pg.wait_for_timeout(250); pg.screenshot(path=f"posts/thunder/trouble-{i}.png")
        br.close()
    open("posts/thunder/trouble-script.md", "w").write("# Thunder in trouble: talking points (one per slide)\n\n" + "\n".join(f"{i+1}. {s}" for i, s in enumerate(SAY)) + "\n")
    if len(sys.argv) > 1 and sys.argv[1] == "video":
        t = TV.make_table_video(SL, json.loads(os.environ.get("TV_DUR", "[6,8,8,8,8,8,8,8,8,7]")), os.environ.get("TV_OUT", "posts/thunder/thunder-trouble-video.mp4"), CSS, ORG, work="/tmp/trtv"); print("video", t)
