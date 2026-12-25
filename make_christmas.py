"""Christmas Day 2026 post: today's five games, Christmas records, and fun Christmas-themed stat lists, as a tiles-on-the-table video + script.
History facts: NBA.com, ESPN, Stacker/SBD (entering Christmas 2026). Season numbers: New-Stat. Usage: python make_christmas.py [video]"""
import base64, html, json, os, sys
os.environ.setdefault("TV_XMAS", "1")
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT); sys.path.insert(0, ROOT)
import table_video as TV
RED, GRN, GOLD = "#ff4d5a", "#3ddc97", "#ffd23f"
stats = json.load(open("stats.json")); players = stats["players"]
T = {t["TEAM"]: t for t in json.load(open("data/teams/2027.json"))["teams"]}
LG = {"SA": "sas", "NY": "nyk", "GS": "gsw", "MIA": "mia", "BOS": "bos", "PHI": "phi", "LAL": "lal", "OKC": "okc", "MIN": "min", "DEN": "den"}
def logo(c):
    f = f"assets/logos/{LG[c]}.svg"; return "data:image/svg+xml;base64," + base64.b64encode(open(f, "rb").read()).decode()
CSS = open("make_daily.py").read().split("CSS = '''")[1].split("'''")[0].replace("ACC", RED)
CAN = "repeating-linear-gradient(45deg,#fff 0 14px,#d4202f 14px 28px)"
CSS = CSS.replace("#e11d2e", GRN) + (".brk{background:%s!important;color:#06210f!important}.top{background:linear-gradient(#b3202e,#86121f)!important;height:100px!important}"
    ".top::after{content:'';position:absolute;left:0;right:0;bottom:-10px;height:10px;background:%s}.top .br{color:#ffd9dc!important}"
    ".lt{background:linear-gradient(#8a1422,#560c17)!important;border-top:0!important}.lt::before{content:'';position:absolute;left:0;right:0;top:0;height:10px;background:%s}"
    ".lt p{color:#ffd9dc!important}.foot{color:#8fc9a8!important}.card{background:rgba(255,255,255,.09)!important}.tile{background:rgba(255,255,255,.11)!important;border:2px solid rgba(255,255,255,.12)}") % (GRN, CAN, CAN)
SNOW = ",".join(f"radial-gradient(circle at {x}% {y}%,rgba(255,255,255,{o}) 0 {r}px,transparent {r+1}px)" for x, y, r, o in [(8,14,3,.7),(22,30,2,.5),(35,9,4,.6),(47,24,2,.5),(61,12,3,.7),(74,28,2,.6),(88,10,4,.6),(95,36,2,.5),(14,48,2,.5),(29,58,3,.6),(52,46,2,.4),(68,56,3,.6),(83,50,2,.5),(6,72,3,.6),(40,76,2,.5),(57,82,3,.5),(78,74,2,.6),(92,84,3,.6),(18,90,2,.5),(33,38,2,.4)])
BG = SNOW + ",radial-gradient(1100px 760px at 78% 0%,#14583c 0%,#0a2e20 55%,#06170f 100%)"
SL = []; SAY = []
def slide(tag, body, head, sub, say, src):
    SL.append((BG, f'<div class=top><span class=brk>CHRISTMAS DAY</span><span class=tg>{tag}</span><span class=br>NEW-STAT</span></div><div class=body>{body}</div><div class=foot>Source: {src} · @@/##</div><div class=lt><h2>{head}</h2><p>{sub}</p></div>')); SAY.append(say)
rec = lambda c: f'{T[c]["W"]}-{T[c]["L"]}'
# games: (away, home, time ET)
G = [("SA", "NY", "12:00 PM"), ("MIA", "BOS", "2:30 PM"), ("PHI", "LAL", "5:00 PM"), ("OKC", "MIN", "8:00 PM"), ("DEN", "GS", "10:30 PM")]
for a, h, _ in G: assert a in T and h in T, (a, h)
nr = lambda c: f'{T[c]["NRTG"]:+.1f}'
# 1 cover
slide("THE SLATE", f'''<div style="text-align:center;padding-top:30px"><div style="font-size:120px;line-height:1">🎄</div><div style="font-size:112px;font-weight:900;line-height:1.02;margin-top:20px">Christmas Day<br><span style="color:{RED}">by the numbers</span></div>
<div style="font-size:42px;font-weight:700;color:#cfd8ea;margin-top:28px">Five games. Ten teams. Nearly 80 years of holiday basketball.</div></div>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:44px"><div class=tile><b>5</b><span>GAMES TODAY</span></div><div class=tile><b>1947</b><span>FIRST CHRISTMAS GAMES</span></div><div class=tile><b>19th</b><span>STRAIGHT 5-GAME SLATE</span></div></div>''',
      "Merry Christmas from New-Stat", "A look at today's games and the stats behind NBA Christmas.",
      "Merry Christmas. Five games, ten teams, and a lot of Christmas history. Here is Christmas Day by the numbers.", "NBA.com, Fox Sports")
# 2 slate
def gm(a, h, tm):
    def side(c, al): return f'<div style="display:flex;align-items:center;gap:14px;flex-direction:{"row" if al=="l" else "row-reverse"};flex:1"><img src="{logo(c)}" style="width:84px;height:84px"><div style="text-align:{"left" if al=="l" else "right"}"><div style="font-size:40px;font-weight:900">{T[c]["SHORT"]}</div><div style="font-size:25px;font-weight:700;color:#9db0d4">{rec(c)} · net {nr(c)}</div></div></div>'
    return f'<div class=card style="margin-bottom:12px;padding:14px 26px;border-left-color:{GRN}"><div style="font-size:22px;font-weight:800;letter-spacing:2px;color:{GOLD};text-align:center;margin-bottom:6px">{tm} ET</div><div class=row style="gap:8px">{side(a,"l")}<div style="font-size:30px;font-weight:900;color:#6f7c96">AT</div>{side(h,"r")}</div></div>'
slide("TODAY", '<div class=lab>FIVE GAMES · RECORD AND NET RATING</div><div style="margin-top:12px">' + "".join(gm(*g) for g in G) + '</div>',
      "Finals rematch at noon", "Spurs at Knicks tips off the day, then LeBron returns to Los Angeles.",
      "The slate starts at noon with the Spurs at the Knicks, a Finals rematch. Then Miami at Boston, LeBron and the 76ers at the Lakers, the Thunder at Minnesota, and Denver at Golden State to end the night.", "NBA.com, Fox Sports, New-Stat team data")
# 3 LeBron
bars = "".join(f'<div style="margin:16px 0"><div class=row style="justify-content:space-between;font-size:36px;font-weight:800"><span>{n}</span><span style="color:{c}">{v}</span></div><div style="height:30px;border-radius:8px;background:{c};width:{v/525*100:.1f}%"></div></div>' for n, v, c in [("LeBron James", 525, RED), ("Kobe Bryant", 395, GRN)])
slide("LEBRON", f'''<div class=lab>MOST POINTS ON CHRISTMAS DAY, ALL TIME</div>{bars}
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:30px"><div class=tile><b>20</b><span>CHRISTMAS GAMES (MOST)</span></div><div class=tile><b>11</b><span>CHRISTMAS WINS</span></div><div class=tile><b>21st</b><span>GAME TODAY</span></div></div>
<div style="font-size:33px;font-weight:800;line-height:1.3;margin-top:30px">Today he plays at the Lakers for the first time as a 76er. <span style="color:{RED}">Kobe is second with 395.</span></div>''',
      "LeBron owns Christmas", "525 points in 20 games, the most ever. Today is number 21.",
      "LeBron James has played 20 Christmas games, more than anyone, and won 11 of them. He has scored 525 points on Christmas, with Kobe Bryant second at 395. Today is game number 21, in Los Angeles against his old team.", "NBA.com, Stacker/SBD (entering 2026)")
# 4 franchises
fr = [("Knicks", "ny", 58, "26-32"), ("Lakers", "la", 52, "25-27"), ("Hornets", "ch", 0, "never played")]
fb = "".join(f'<div style="margin:16px 0"><div class=row style="justify-content:space-between;font-size:36px;font-weight:800"><span>{n}</span><span style="color:{c}">{g} games · {r}</span></div><div style="height:30px;border-radius:8px;background:{c};width:{max(g/58*100,2):.1f}%"></div></div>' for (n, _, g, r), c in zip(fr, (RED, GRN, GOLD)))
slide("TEAMS", f'''<div class=lab>CHRISTMAS GAMES PLAYED · RECORD</div>{fb}
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:30px"><div class=tile><b>26</b><span>KNICKS WINS (MOST)</span></div><div class=tile><b>32</b><span>KNICKS LOSSES (MOST)</span></div><div class=tile><b>1947</b><span>KNICKS WON THE FIRST ONE</span></div></div>
<div style="font-size:33px;font-weight:800;line-height:1.3;margin-top:30px">The Knicks have played the most Christmas games, won the most and lost the most. <span style="color:{RED}">Charlotte has never played one.</span></div>''',
      "The Knicks are Christmas regulars", "58 games, 26 wins and 32 losses. The Lakers have 25 wins in 52 games.",
      "The Knicks have played more Christmas games than any team, 58 of them, with 26 wins and 32 losses. The Lakers are next with 52 games and 25 wins. The Charlotte Hornets have never played on Christmas.", "NBA.com, ESPN, Stacker/SBD (entering 2026)")
# 5 scoring heroes
def hero(n, big, line, col): return f'<div class=card style="margin-bottom:14px;border-left-color:{col}"><div class=row style="justify-content:space-between"><div style="font-size:42px;font-weight:900">{n}</div><div style="font-size:70px;font-weight:900;color:{col};line-height:1">{big}</div></div><div style="font-size:28px;font-weight:700;color:#9db0d4;margin-top:4px">{line}</div></div>'
slide("SCORING", '<div class=lab>THE BEST CHRISTMAS SCORING PERFORMANCES</div><div style="margin-top:14px">' + hero("Bernard King", "60", "Knicks, 1984. The most points on Christmas. The Knicks lost to the Nets, 120-114.", RED) + hero("Jerry West", "44", "Lakers, 1965. One of his six Christmas games, averaging 32.2.", GRN) + hero("Tracy McGrady", "43.3", "Points per game on Christmas, the best average in 3 games.", GOLD) + '</div>',
      "Bernard King's 60 still stands", "Since 1984, nobody has scored more on Christmas Day.",
      "Bernard King scored 60 for the Knicks in 1984, the most points ever on Christmas, in a loss to the Nets. Jerry West scored 44 in 1965, and Tracy McGrady averaged 43.3 points per game over three Christmas games.", "NBA.com")
# 6 stars today
P10 = sorted([p for p in players if p["TEAM"] in LG and p["GP"] >= 10 and p["MIN"] >= 20], key=lambda p: -p["PTS"])[:8]
mx = P10[0]["PTS"]
rows = "".join(f'<div class=row style="margin:9px 0;gap:14px"><img src="{logo(p["TEAM"])}" style="width:58px;height:58px"><div style="width:430px;font-size:30px;font-weight:900;white-space:nowrap;overflow:hidden">{html.escape(p["PLAYER"])}</div><div style="flex:1;height:34px;background:rgba(255,255,255,.06);border-radius:8px"><div style="height:34px;border-radius:8px;background:{RED if i==0 else GRN};width:{p["PTS"]/mx*100:.1f}%"></div></div><div style="width:92px;text-align:right;font-size:36px;font-weight:900">{p["PTS"]:.1f}</div></div>' for i, p in enumerate(P10))
slide("TODAY'S STARS", f'<div class=lab>TOP SCORERS PLAYING TODAY · POINTS PER GAME</div><div style="margin-top:14px">{rows}</div>',
      f"{P10[0]['PLAYER']} leads the Christmas scorers", f"{P10[0]['PTS']:.1f} points a game. {P10[1]['PLAYER']} is next at {P10[1]['PTS']:.1f}.",
      f"Among the players on today's ten teams, {P10[0]['PLAYER']} leads in scoring at {P10[0]['PTS']:.1f} points per game, followed by {P10[1]['PLAYER']} at {P10[1]['PTS']:.1f} and {P10[2]['PLAYER']} at {P10[2]['PTS']:.1f}.", "New-Stat player data")
# 7 Santa vs Grinch
maxgp = max(p["GP"] for p in players); qual = [p for p in players if p["GP"] >= max(5, .6 * maxgp) and p["MIN"] >= 20]
def col(title, key, items, c, unit):
    rows = "".join(f'<div class=row style="justify-content:space-between;padding:12px 18px;background:rgba(255,255,255,.07);border-radius:16px;margin-bottom:10px"><div style="font-size:29px;font-weight:900;white-space:nowrap;overflow:hidden">{html.escape(p["PLAYER"])}</div><div style="font-size:34px;font-weight:900;color:{c}">{p[key]:.1f}</div></div>' for p in items)
    return f'<div style="flex:1"><div style="font-size:34px;font-weight:900;color:{c};margin-bottom:6px">{title}</div><div style="font-size:21px;font-weight:700;color:#9db0d4;margin-bottom:12px">{unit}</div>{rows}</div>'
ast = sorted(qual, key=lambda p: -p["AST"])[:5]; stl = sorted(qual, key=lambda p: -p["STL"])[:5]
slide("SANTA VS GRINCH", '<div class=lab>WHO GIVES AND WHO TAKES · 20+ MPG</div><div class=row style="gap:22px;align-items:flex-start;margin-top:14px">' + col("🎅 Santa", "AST", ast, GRN, "MOST ASSISTS PER GAME") + col("🟢 Grinch", "STL", stl, RED, "MOST STEALS PER GAME") + '</div>',
      f"{ast[0]['PLAYER']} gives, {stl[0]['PLAYER']} takes", f"{ast[0]['AST']:.1f} assists a game and {stl[0]['STL']:.1f} steals a game lead the league.",
      f"Santa is {ast[0]['PLAYER']}, who leads in assists at {ast[0]['AST']:.1f} per game. The Grinch is {stl[0]['PLAYER']}, who leads in steals at {stl[0]['STL']:.1f} per game.", "New-Stat player data")
# 8 naughty or nice
nau = sorted(qual, key=lambda p: -p["PF"])[:5]; nice = sorted([p for p in qual if p["MIN"] >= 25], key=lambda p: p["PF"])[:5]
slide("NAUGHTY OR NICE", '<div class=lab>PERSONAL FOULS PER GAME · NICE LIST NEEDS 25+ MPG</div><div class=row style="gap:22px;align-items:flex-start;margin-top:14px">' + col("😇 Nice list", "PF", nice, GRN, "FEWEST FOULS PER GAME") + col("😈 Naughty list", "PF", nau, RED, "MOST FOULS PER GAME") + '</div>',
      f"{nau[0]['PLAYER']} is on the naughty list", f"{nau[0]['PF']:.1f} fouls a game. {nice[0]['PLAYER']} has just {nice[0]['PF']:.1f}.",
      f"On the naughty list, {nau[0]['PLAYER']} commits {nau[0]['PF']:.1f} fouls per game, the most among regulars. On the nice list, {nice[0]['PLAYER']} commits just {nice[0]['PF']:.1f}.", "New-Stat player data")
# 9 outro
slide("NEW-STAT", f'''<div style="text-align:center;padding-top:50px"><div style="font-size:120px">🎁</div><div style="font-size:78px;font-weight:900;line-height:1.1;margin-top:20px">Happy holidays<br><span style="color:{RED}">from New-Stat</span></div><div style="font-size:40px;font-weight:700;color:#cfd8ea;margin-top:34px">Every stat, every season</div><div style="font-size:64px;font-weight:900;color:{GRN};margin-top:10px">newstat.app</div></div>''',
      "Follow for more", "Daily breakdowns, graphs and 40 years of stats.", "Happy holidays from New-Stat. Follow for daily breakdowns at newstat.app.", "New-Stat")
n = len(SL); SL[:] = [(bg, inner.replace("@@/##", f"{i+1}/{n}")) for i, (bg, inner) in enumerate(SL)]
if __name__ == "__main__":
    os.makedirs("posts/christmas", exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1350})
        for i, (bg, inner) in enumerate(SL, 1):
            pg.set_content(f'<style>{CSS}body{{margin:0}}</style><div class=sb style="background:{bg}">{inner}</div>'); pg.wait_for_timeout(300); pg.screenshot(path=f"posts/christmas/slide-{i}.png")
        br.close()
    open("posts/christmas/script.md", "w").write("# Christmas Day by the numbers: talking points (one per slide)\n\n" + "\n".join(f"{i+1}. {s}" for i, s in enumerate(SAY)) + "\n")
    if len(sys.argv) > 1 and sys.argv[1] == "video":
        t = TV.make_table_video(SL, json.loads(os.environ.get("TV_DUR", "[6,9,9,8,8,8,8,8,7]")), os.environ.get("TV_OUT", "posts/christmas/christmas-video.mp4"), CSS, RED, work="/tmp/xmtv"); print("video", t)
