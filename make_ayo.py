import json, os, base64, sys, re
"""Ayo Dosunmu season summary: tiles-on-the-table video + script.
Numbers: New-Stat game logs (data/glog/4397002), stats.json, data/teams/2027.json, data/lineups/2027.json; facts from ESPN/AP (Game 4 recap, Shams), NBA.com, SI (Game 4 record), Spotrac.
Usage: python make_ayo.py [video]"""
import table_video as TV
GRN, BLU, GRAY = "#7be34a", "#4da6ff", "#4a5470"
def lg(c): return "data:image/svg+xml;base64," + base64.b64encode(open(f"assets/logos/{c}.svg", "rb").read()).decode()
MIN = lg("min")
CSS = open("make_daily.py").read().split("CSS = '''")[1].split("'''")[0].replace("ACC", GRN)
BG = "radial-gradient(1100px 700px at 80% 0%,#12385a 0%,#070b14 60%)"
SL = []; SAY = []
def slide(tag, body, head, sub, say, src):
    SL.append((BG, f'<div class=top><span class=brk style="background:#236192">AYO DOSUNMU</span><span class=tg>{tag}</span><span class=br>NEW-STAT</span></div><div class=body>{body}</div><div class=foot>Source: {src} · @@/##</div><div class=lt><h2>{head}</h2><p>{sub}</p></div>')); SAY.append(say)
def tile(b, s, col="#fff"): return f'<div class=tile><b style="color:{col}">{b}</b><span>{s}</span></div>'
def grid(*t): return f'<div style="display:grid;grid-template-columns:repeat({len(t)},1fr);gap:16px;margin-top:30px">{"".join(t)}</div>'
def card(t, s, col=BLU): return f'<div class=card style="margin-top:14px;border-color:{col}"><div style="font-size:42px;font-weight:900">{t}</div><div style="font-size:29px;color:#9db0d4;font-weight:600;margin-top:4px">{s}</div></div>'
def table(head, rows, fs=34):
    h = "".join(f'<th style="font-size:23px;color:#9db0d4;letter-spacing:2px;padding:6px;text-align:{"left" if i==0 else "right"}">{x}</th>' for i, x in enumerate(head))
    b = "".join("<tr>" + "".join(f'<td style="padding:9px 6px;border-bottom:2px solid #2a3550;font-size:{fs}px;font-weight:800;text-align:{"left" if i==0 else "right"};color:{(c if c else "#e9eef7")}">{v}</td>' for i, (v, c) in enumerate(r)) + "</tr>" for r in rows)
    return f'<table style="width:100%;border-collapse:collapse;color:#e9eef7;margin-top:12px"><tr>{h}</tr>{b}</table>'
N = lambda v: (v, None)
G = lambda v: (v, GRN)
# 1 cover
slide("THE SEASON", f'''<div style="text-align:center"><img src="{MIN}" style="width:210px"></div>
<div style="font-size:54px;font-weight:900;line-height:1.1;margin-top:22px;text-align:center">Ayo Dosunmu is carrying<br>a <span style="color:{GRN}">22-12</span> team</div>
{grid(tile("17.6","POINTS PER GAME"), tile("40.9%","THREE-POINT %"), tile("34/34","GAMES PLAYED"))}
{card("Anthony Edwards has played 4 games", "He has been out since Oct. 26 after knee surgery, and Minnesota is still 4th in the league in net rating.", GRN)}''',
      "Ayo Dosunmu's season so far", "17.6 points a game on a team that is 22-12 without its star.",
      "Ayo Dosunmu is averaging 17.6 points a game and shooting 41 percent from three. He has played all 34 games for a Minnesota team that is 22 and 12, and that's with Anthony Edwards on the floor for only four of them. Here is how he got here, and why it's not a fluke.", "New-Stat game logs, ESPN, stats.json")
# 2 career table
slide("THE GROWTH", f'''<div class=lab>REGULAR SEASON, PER GAME</div>{table(["SEASON","TEAM","PTS","3P%","FT%","PER"], [[N("2021-22"),N("CHI"),N("8.8"),N("37.6"),N("67.9"),N("11.2")],[N("2022-23"),N("CHI"),N("8.6"),N("31.2"),N("80.5"),N("10.2")],[N("2023-24"),N("CHI"),N("12.2"),N("40.3"),N("81.0"),N("13.5")],[N("2024-25"),N("CHI"),N("12.3"),N("32.8"),N("78.5"),N("12.8")],[N("2025-26"),N("CHI/MIN"),N("14.8"),N("43.9"),N("87.6"),N("16.6")],[G("2026-27"),G("MIN"),G("17.6"),G("40.9"),G("84.3"),G("15.4")]], fs=31)}
{card("Points have doubled since his rookie year", "From 8.8 to 17.6 a game, and the free-throw line went from a weakness to a strength.", GRN)}''',
      "Twice the scoring in five years", "8.8 points as a rookie, 17.6 now, with a better free-throw line.",
      "As a rookie, Dosunmu scored 8.8 points a game and shot 68 percent at the line. The scoring has climbed almost every year since. Last season he shot 44 percent from three, and this year he's at 17.6 points, with his free throw percentage up from 68 to 84.", "New-Stat player seasons")
# 3 volume
slide("WHAT CHANGED", f'''<div class=lab>SHOTS PER GAME · 2021-22 VS 2026-27</div>{table(["","2021-22","NOW"], [[N("Field goal attempts"),N("6.9"),G("13.9")],[N("Three-point attempts"),N("2.4"),G("5.0")],[N("Free-throw attempts"),N("1.0"),G("2.1")],[N("True shooting %"),N("59.6"),G("59.3")],[N("Minutes"),N("27.4"),G("33.2")]])}
{card("Double the shots, same efficiency", "Most players lose efficiency when they take twice as many shots. He kept his true shooting at 59%.", GRN)}
{card("The one thing to watch", "Turnovers are up from 1.4 to 2.2 a game, because he has the ball more.", GRAY)}''',
      "He doubled his shots and stayed efficient", "6.9 shots a game became 13.9, at the same 59% true shooting.",
      "The biggest change is volume. He takes 13.9 shots a game, double his rookie number, and 5 threes instead of 2.4. His true shooting is still 59 percent. The one cost is turnovers, up from 1.4 to 2.2 a game, because he has the ball more.", "New-Stat game logs")
# 4 impact
slide("THE IMPACT", f'''<div class=lab>MINNESOTA THIS SEASON</div>{grid(tile("22-12","RECORD"), tile("+6.7","NET RATING (4TH)"), tile("30","STARTS IN 34 GAMES", GRN))}
{card("Minnesota is 19-11 without Edwards", "Ayo has played every one of those games, averaging 18.4 points in 34.2 minutes.", GRN)}
{card("His most used five-man unit", "Kuminga, McDaniels, Ball, Gobert and Dosunmu are +3.7 per 100 over 247 minutes.", BLU)}
<div style="font-size:27px;font-weight:600;color:#9db0d4;margin-top:16px;line-height:1.3">Edwards played 4 games, so a with/without comparison for Ayo isn't a fair test. His own net rating is +4.5.</div>''',
      "Minnesota hasn't missed Edwards as much as expected", "19-11 without Edwards, and Ayo plays every night.",
      "Minnesota is 22 and 12 and fourth in the league in net rating, even though Edwards has played only four games. In the 30 games without him the Wolves are 19 and 11, and Ayo has averaged 18.4 points in 34 minutes. His starting group with Kuminga, McDaniels, LaMelo Ball and Gobert is plus 3.7 per 100.", "New-Stat game logs, lineups, team stats")
# 5 contract/role
slide("THE ROLE", f'''<div class=lab>FROM BENCH GUARD TO STARTER</div>{table(["","2025-26 (MIN)","2026-27"], [[N("Games started"),N("9 of 24"),G("30 of 34")],[N("Points"),N("14.4"),G("17.6")],[N("Minutes"),N("28.9"),G("33.2")],[N("Usage"),N("-"),G("21.7%")]], fs=33)}
{card("$7.5M to $112M", "He was on a $7.5M deal when Minnesota traded for him on Feb. 5. In June he signed a five-year, $112M contract, with a player option in year five.", GRN)}
{card("The cost to get him", "Rob Dillingham, Leonard Miller and four second-round picks.", GRAY)}''',
      "Minnesota paid him like a starter", "From $7.5M to $112M over five years.",
      "Minnesota traded Rob Dillingham, Leonard Miller and four second-round picks to Chicago for Dosunmu at the deadline, when he was making 7.5 million dollars. In June he signed a five-year, 112 million dollar deal, and this year he has started 30 of 34 games.", "ESPN (Shams Charania), NBA.com, New-Stat")
# 6 playoffs R1
slide("2026 PLAYOFFS", f'''<div class=lab>ROUND 1 VS DENVER · MINNESOTA WON THE SERIES</div>{table(["GAME","MIN","PTS","FG","3P"], [[N("1 @ DEN (L)"),N("28"),N("14"),N("5-10"),N("3-7")],[N("2 @ DEN (W)"),N("22"),N("9"),N("4-8"),N("1-2")],[N("3 vs DEN (W)"),N("32"),N("25"),N("10-15"),N("0-3")],[N("4 vs DEN (W)"),N("42"),("43",GRN),("13-17",GRN),("5-5",GRN)],[N("5 @ DEN (L)"),N("38"),N("18"),N("7-14"),N("3-5")]], fs=31)}
{grid(tile("21.8","PPG IN ROUND 1"), tile("61%","FIELD GOAL %"), tile("19-20","FREE THROWS"))}''',
      "A first round to remember", "21.8 points a game on 61% shooting against Denver.",
      "In the first round against Denver, Dosunmu averaged 21.8 points a game and shot 61 percent from the field, 12 of 22 from three and 19 of 20 at the free-throw line. It started with 14 in Game 1, then 25 in Game 3, and then Game 4.", "New-Stat game logs, ESPN")
# 7 game 4
slide("GAME 4", f'''<div class=lab>APRIL 25 · MINNESOTA 112, DENVER 96</div>{grid(tile("43","POINTS", GRN), tile("13-17","FIELD GOALS"), tile("12-12","FREE THROWS"))}
{card("The most points by a reserve in a playoff game in 50 years", "Fred Brown scored 45 off the bench for Seattle in 1976. No one has scored 40 off the bench in the playoffs since Steph Curry in 2016.", GRN)}
{card("On the night Edwards and DiVincenzo went down", "Edwards hurt his left knee and Donte DiVincenzo tore his right Achilles. Minnesota still won by 16.", BLU)}''',
      "43 points off the bench", "The most by a reserve in a playoff game since 1976.",
      "Edwards hurt his knee and DiVincenzo tore his Achilles in Game 4, and Dosunmu came off the bench for a career-high 43 points. He shot 13 of 17, 5 of 5 from three and 12 of 12 at the line. It was the most by a reserve in a playoff game since Fred Brown scored 45 in 1976.", "ESPN/AP Game 4 recap, SI, New-Stat game logs")
# 8 aftermath
slide("PLAYING HURT", f'''<div class=lab>AFTER GAME 4 · MINNESOTA LOST TO SAN ANTONIO IN 6</div>{table(["GAME","MIN","PTS","NOTE"], [[N("R1 G5 @ DEN"),N("38"),N("18"),N("Started, in the loss")],[N("R1 G6"),N("-"),N("-"),N("Out")],[N("R2 G1 @ SA"),N("-"),N("-"),N("Out, calf")],[N("R2 G2 @ SA"),N("10"),N("0"),N("Left early")],[N("R2 G3-G6"),N("30 avg"),N("12 avg"),N("Heel injury")]], fs=29)}
{card("The roster fell apart around him", "Edwards came back from his knee injury and DiVincenzo was done for the year. He still averaged 15.6 points over the 10 games he played.", GRN)}
<div style="font-size:27px;font-weight:600;color:#9db0d4;margin-top:16px;line-height:1.3">Round 2 he shot 18-for-50 from the field. That is what playing through injury looks like.</div>''',
      "Then the injuries caught up with him", "He missed games with a calf and heel injury but still averaged 15.6.",
      "After Game 4 the injuries caught up to him too. He scored 18 in a Game 5 loss, then missed Game 6 and the first game against San Antonio. He came back with a heel injury and shot 18 for 50 that round, but still averaged 15.6 points over his 10 playoff games.", "New-Stat game logs, ESPN, SI")
# 9 what's next
slide("WHAT'S NEXT", f'''<div class=lab>LAST 10 GAMES VS FIRST 24</div>{table(["","FIRST 24","LAST 10"], [[N("Points"),N("17.9"),N("16.9")],[N("FG%"),N("50.6"),N("47.2")],[N("3P%"),N("43.8"),N("34.0")],[N("Wins"),N("18-6"),N("4-6")]], fs=33)}
{card("Edwards is coming back", "He is targeting a mid-to-late January return, and DiVincenzo is working back from his torn Achilles.", GRN)}
{card("The real test", "A 21.7% usage rate comes down when Edwards is back. His three-point shooting has to hold on fewer shots.", BLU)}''',
      "What happens when Edwards returns?", "His role gets smaller, but the team gets much better.",
      "Dosunmu has cooled a little: 16.9 points and 34 percent from three over his last ten games, with Minnesota four and six. Edwards is expected back in mid to late January, which will lower Ayo's usage. The question is whether his efficiency holds with fewer shots.", "New-Stat game logs, ESPN (Shams Charania)")
# 10 outro
slide("NEW-STAT", f'''<div style="text-align:center;padding-top:60px"><img src="{MIN}" style="width:230px"><div style="font-size:66px;font-weight:900;line-height:1.1;margin-top:30px">Twice the scoring.<br><span style="color:{GRN}">Same efficiency.</span></div>
<div style="font-size:36px;font-weight:700;color:#9db0d4;margin-top:30px">Follow New-Stat for more breakdowns</div></div>''',
      "Follow for more breakdowns", "Player pages, game logs and 40 years of stats.", "Ayo Dosunmu doubled his scoring, kept his efficiency, and had one of the best playoff games in 50 years. Follow New-Stat for more breakdowns at newstat.app.", "New-Stat")
n = len(SL); SL[:] = [(bg, inner.replace("@@/##", f"{i+1}/{n}")) for i, (bg, inner) in enumerate(SL)]
def durs(): return [round(max(8, len(re.findall(r"\S+", s)) / 2.7 + 2.5), 1) for s in SAY]
if __name__ == "__main__":
    os.makedirs("posts/ayo", exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1350})
        for i, (bg, inner) in enumerate(SL, 1):
            pg.set_content(f'<style>{CSS}body{{margin:0}}</style><div class=sb style="background:{bg}">{inner}</div>'); pg.wait_for_timeout(250); pg.screenshot(path=f"posts/ayo/ayo-{i}.png")
        br.close()
    D = durs(); print("durations", D, sum(D))
    open("posts/ayo/ayo-script.md", "w").write("# Ayo Dosunmu season: talking points (one per slide, with slide time)\n\n" + "\n".join(f"{i+1}. ({D[i]}s) {s}" for i, s in enumerate(SAY)) + "\n")
    if sys.argv[1:] == ["video"]:
        t = TV.make_table_video(SL, D, os.environ.get("TV_OUT", "posts/ayo/ayo-video.mp4"), CSS, GRN, work="/tmp/ayovid"); print("video", t)
