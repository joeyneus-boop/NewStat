import json, os, base64, sys
"""Wizards after the Anthony Davis trade: tiles-on-the-table video + script.
Numbers: New-Stat game logs (data/glog), lineups (data/lineups/2027.json), stats.json, Capsheets salaries; trade/contract/injury facts from ESPN (Shams), RealGM, SI, Yahoo, Hoops Rumors, CBS/NBC injury pages, Spotrac cap projection.
Usage: python make_wizards_ad.py [video]"""
import table_video as TV
RED, BLUE, GRAY = "#ff4d5f", "#5aa9ff", "#4a5470"
def lg(c): return "data:image/svg+xml;base64," + base64.b64encode(open(f"assets/logos/{c}.svg", "rb").read()).decode()
WAS, GSW = lg("was"), lg("gsw")
CSS = open("make_daily.py").read().split("CSS = '''")[1].split("'''")[0].replace("ACC", RED)
BG = "radial-gradient(1100px 700px at 80% 0%,#1d2f63 0%,#070b14 60%)"
SL = []; SAY = []
def slide(tag, body, head, sub, say, src):
    SL.append((BG, f'<div class=top><span class=brk>WIZARDS AFTER AD</span><span class=tg>{tag}</span><span class=br>NEW-STAT</span></div><div class=body>{body}</div><div class=foot>Source: {src} · @@/##</div><div class=lt><h2>{head}</h2><p>{sub}</p></div>')); SAY.append(say)
def tile(b, s, col="#fff"): return f'<div class=tile><b style="color:{col}">{b}</b><span>{s}</span></div>'
def grid(*t): return f'<div style="display:grid;grid-template-columns:repeat({len(t)},1fr);gap:16px;margin-top:30px">{"".join(t)}</div>'
def card(t, s, col=BLUE): return f'<div class=card style="margin-top:14px;border-color:{col}"><div style="font-size:42px;font-weight:900">{t}</div><div style="font-size:29px;color:#9db0d4;font-weight:600;margin-top:4px">{s}</div></div>'
TD = 'style="padding:9px 6px;border-bottom:2px solid #2a3550;font-size:34px;font-weight:800"'
def table(head, rows, widths=None):
    h = "".join(f'<th style="font-size:23px;color:#9db0d4;letter-spacing:2px;padding:6px;text-align:{"left" if i==0 else "right"}">{x}</th>' for i, x in enumerate(head))
    b = "".join("<tr>" + "".join(f'<td style="padding:9px 6px;border-bottom:2px solid #2a3550;font-size:34px;font-weight:800;text-align:{"left" if i==0 else "right"};color:{(c if c else "#e9eef7")}">{v}</td>' for i, (v, c) in enumerate(r)) + "</tr>" for r in rows)
    return f'<table style="width:100%;border-collapse:collapse;color:#e9eef7;margin-top:12px"><tr>{h}</tr>{b}</table>'
N = lambda v: (v, None)
# 1 cover
slide("THE TRADE", f'''<div class=row style="justify-content:space-between;align-items:center"><img src="{WAS}" style="width:200px"><div style="font-size:90px;font-weight:900;color:#9db0d4">⇄</div><img src="{GSW}" style="width:200px"></div>
<div style="font-size:50px;font-weight:900;line-height:1.15;margin-top:26px"><span style="color:{RED}">To Golden State:</span> Anthony Davis</div>
<div style="font-size:50px;font-weight:900;line-height:1.15;margin-top:10px"><span style="color:{BLUE}">To Washington:</span> Draymond Green, Kristaps Porzingis, Moses Moody and an unprotected 2032 first</div>
{grid(tile("12-21","WIZARDS RECORD"), tile("-6.2","NET RATING"), tile("27","GAMES AD PLAYED"))}''',
      "Anthony Davis is gone", "The Wizards traded AD to the Warriors after 27 games.",
      "The Wizards traded Anthony Davis to the Warriors for Draymond Green, Kristaps Porzingis, Moses Moody and an unprotected 2032 first-round pick. Davis played 27 games for Washington. The team is 12 and 21 with a net rating of minus 6.2.", "ESPN (Shams Charania), New-Stat team data")
# 2 AD was great
slide("AD WAS GREAT", f'''<div class=lab>ANTHONY DAVIS THIS SEASON</div>{grid(tile("24.2","POINTS"), tile("11.3","REBOUNDS"), tile("28.1%","USAGE"))}
{card("The best player on the roster", "His 119.9 offensive rating is the best of the five starters. He took 29% of the team's shots while on the floor.", RED)}
{card("But the team still lost", "Washington went 10-17 with him and 2-4 without him. Six games is a small sample, so don't read much into the second number.", BLUE)}''',
      "AD was great", "24.2 points and 11.3 rebounds, and the team was still 10-17 with him.",
      "Davis averaged 24.2 points and 11.3 rebounds, with a 28 percent usage rate and the best offensive rating among the starters. The Wizards were still only 10 and 17 in the games he played.", "New-Stat game logs, Hoops Wire")
# 3 touches
slide("TOUCHES", f'''<div class=lab>USAGE % WITH AND WITHOUT AD · 6 GAMES WITHOUT</div>{table(["PLAYER","WITH AD","WITHOUT","PTS WITH","PTS W/O"], [[N("Kyshawn George"),N("22.8"),("25.1",RED),N("17.0"),("20.8",RED)],[N("Alex Sarr"),N("15.6"),("21.2",RED),N("9.8"),("14.7",RED)],[N("Tre Johnson"),N("20.7"),("22.5",RED),N("7.4"),("11.8",RED)],[N("AJ Dybantsa"),N("24.5"),N("24.1"),N("17.0"),N("17.8")]])}
<div style="font-size:30px;font-weight:700;color:#9db0d4;margin-top:20px;line-height:1.3">Season touches per game: Trae Young 67.9, AD 58.3, Kyshawn George 53.6, AJ Dybantsa 48.8, Alex Sarr 34.8.</div>
{card("Kyshawn and Sarr gained the most", "Both took more shots when AD sat. AJ's usage barely moved, because he already has a big role.", RED)}''',
      "AD took touches from the young players", "Kyshawn went from 17.0 to 20.8 points when AD sat.",
      "When Davis sat, Kyshawn George's usage went from 22.8 to 25.1 percent and his scoring from 17 to nearly 21 points. Alex Sarr jumped from 15.6 to 21.2 percent. AJ Dybantsa's usage barely changed, 24.5 with Davis and 24.1 without, but that's only six games without him. Davis had more touches per game than either of them.", "New-Stat game logs, NBA tracking via New-Stat (6 games without AD)")
# 4 rookies
rk = [("Darius Acuff Jr.", "SAC", "25.0", "32.6"), ("Yaxel Lendeborg", "GS", "18.4", "25.8"), ("Caleb Wilson", "CHI", "17.9", "27.9"), ("AJ Dybantsa", "WSH", "17.2", "24.4"), ("Darryn Peterson", "UTAH", "15.6", "23.7"), ("Cameron Boozer", "MEM", "15.5", "25.4"), ("Mikel Brown Jr.", "BKN", "15.0", "25.7")]
slide("ROOKIE USAGE", f'''<div class=lab>TOP ROOKIE SCORERS · 20+ MPG, 10+ GAMES</div>{table(["ROOKIE","TEAM","PPG","USG%"], [[(n, RED if n.startswith("AJ") else None), (t, RED if n.startswith("AJ") else None), (p, RED if n.startswith("AJ") else None), (u, RED if n.startswith("AJ") else None)] for n, t, p, u in rk])}
{grid(tile("4th","ROOKIE PPG (17.2)"), tile("7th","ROOKIE USAGE (24.4%)", RED))}
<div style="font-size:31px;font-weight:700;color:#9db0d4;margin-top:20px;line-height:1.3">AJ scores like a top-4 rookie on the 7th-highest workload. Lendeborg, Wilson, Boozer and Brown all use more possessions for fewer points. AD used 28.1% of the possessions when he played, and AJ gets a bigger share now.</div>''',
      "AJ scores a lot on a low usage", "4th among rookies in points, 7th in usage at 24.4%.",
      "AJ Dybantsa is fourth among qualifying rookies in scoring at 17.2 points, but only seventh in usage at 24.4 percent. Players like Lendeborg, Wilson, Boozer and Brown use more of their team's possessions for fewer points. With Davis, who used 28 percent of the possessions, now gone, AJ's role gets bigger.", "New-Stat player stats")
# 5 starters vs bench
slide("STARTERS VS BENCH", f'''<div class=lab>NET RATING PER 100 POSSESSIONS · WIZARDS LINEUPS</div>{table(["STARTERS ON THE FLOOR","MIN","NET"], [[N("All 5 starters"),N("240"),("+7.9","#5be38a")],[N("4 of 5"),N("327"),("-22.5",RED)],[N("3 of 5"),N("379"),N("-2.3")],[N("2 of 5"),N("300"),N("-4.3")],[N("0 or 1 of 5"),N("156"),("-12.8",RED)]])}
{card("The five starters are good", "Young, George, Dybantsa, Davis and Sarr outscore teams by 7.9 per 100.", "#5be38a")}
{card("Every other mix loses", "With 0 to 2 starters on the floor, the Wizards are -7.2 per 100 over 456 minutes, about a third of their court time.", RED)}
{card("That starting five included AD", "Another starter has to fill his spot now, and Green isn't expected to be around long.", GRAY)}''',
      "The starters win, the bench loses", "The five starters are +7.9 per 100. Bench-heavy lineups are -7.2.",
      "The Wizards' starting five of Young, George, Dybantsa, Davis and Sarr is plus 7.9 per 100 possessions in 240 minutes. When only zero to two of them are on the floor, the team is minus 7.2 over 456 minutes. The worst mix is four starters and one reserve, minus 22.5.", "New-Stat lineup data")
# 6 the bench
slide("THE BENCH", f'''<div class=lab>WHO PLAYS WHEN THE STARTERS SIT · PER GAME</div>{table(["PLAYER","MPG","PTS","OFF RTG"], [[N("Bilal Coulibaly"),N("23.4"),N("6.3"),N("108.4")],[N("Tre Johnson"),N("18.9"),N("8.3"),("98.7",RED)],[N("Bub Carrington"),N("14.9"),N("4.6"),N("117.5")],[N("Will Riley"),N("14.5"),N("5.4"),N("117.4")],[N("Khris Middleton"),N("14.0"),N("3.3"),("90.1",RED)],[N("Deandre Ayton"),N("13.0"),N("3.9"),("127.1","#5be38a")]])}
{card("The bench isn't getting stops either", "Washington is 9th-worst in the league in defensive rating, at 118.0 points per 100 possessions.", BLUE)}''',
      "Who is on the floor when the starters sit", "Tre Johnson and Khris Middleton have the weakest offensive ratings.",
      "The reserves are Bilal Coulibaly, Tre Johnson, Bub Carrington, Will Riley, Khris Middleton and Deandre Ayton. Johnson and Middleton have offensive ratings of 99 and 90. The team defense overall is ninth-worst in the league at 118 points per 100.", "New-Stat player stats and team data")
# 7 incoming
slide("WHAT COMES BACK", f'''<div class=row style="gap:16px;margin-top:6px"><div class=card style="flex:1;border-color:{BLUE}"><div style="font-size:40px;font-weight:900">Draymond Green</div><div style="font-size:50px;font-weight:900;color:{BLUE}">$27.7M</div><div style="font-size:26px;color:#9db0d4;font-weight:600">Expiring. Expected to be traded again or bought out. 4.2 PPG in 25.8 MPG.</div></div>
<div class=card style="flex:1;border-color:{BLUE}"><div style="font-size:40px;font-weight:900">Kristaps Porzingis</div><div style="font-size:50px;font-weight:900;color:{BLUE}">$20.0M</div><div style="font-size:26px;color:#9db0d4;font-weight:600">Stepped away from basketball on Nov. 6 and hasn't played this season.</div></div></div>
<div class=card style="margin-top:14px;border-color:{RED}"><div class=row style="justify-content:space-between"><div style="font-size:40px;font-weight:900">Moses Moody</div><div style="font-size:50px;font-weight:900;color:{RED}">$12.5M</div></div><div style="font-size:26px;color:#9db0d4;font-weight:600">Cleared for contact after patellar tendon surgery. Return target: Jan. 15. $13.4M next season.</div></div>
{card("Washington is already looking to move Green", "He is widely expected to be traded again or bought out. Porzingis has a $20M player option for 2027-28 and isn't playing, so his money can come off too.", BLUE)}''',
      "Two vets who aren't helping and one who might", "Green is expected to be moved on. Moody is the useful one.",
      "Draymond Green makes 27.7 million dollars on an expiring contract and is averaging 4.2 points. He is widely expected to be traded again or bought out. Kristaps Porzingis, at 20 million, stepped away from basketball on November 6 and has a player option for next year. Moses Moody makes 12.5 million, is cleared for contact, and is expected back around January 15.", "ESPN, ClutchPoints, RealGM, CBS Sports, Capsheets, New-Stat stats")
# 8 Moody
slide("MOSES MOODY", f'''<div class=lab>MOSES MOODY · 2025-26 (BEFORE HIS KNEE INJURY)</div>{grid(tile("12.1","PPG"), tile("40.1%","3-POINT %"), tile("6.3","3-POINT ATTEMPTS"))}
{card("The kind of player the bench needs", "A 6-foot-5 wing who made 2.5 threes a game in 25.7 minutes. The Wizards' bench wings, Johnson and Middleton, are at 98.7 and 90.1 offensive rating.", BLUE)}
{card("He tore his left patellar tendon in March", "Back in contact practice, with a target of Jan. 15 at Atlanta. He hasn't played a game this season.", GRAY)}
{card("Cheap and under contract", "$12.5M this year and $13.4M guaranteed next year, which counts against next summer's cap space.", RED)}''',
      "Moody is the one piece that fits", "A 40% three-point shooter, if the knee holds.",
      "Moses Moody shot 40.1 percent from three on over six attempts a game last season, with 12 points in 26 minutes. He tore his left patellar tendon in March, he's been cleared for contact and the target is January 15. He makes 12.5 million this year and 13.4 million guaranteed next year.", "New-Stat game logs, CBS Sports, Squawka, NBC Bay Area")
# 9 cap
slide("CAP SPACE", f'''<div class=lab>2027-28 PAYROLL VS PROJECTED CAP ($173.3M)</div>{table(["","COMMITTED","ROOM"], [[N("Before the trade (with AD)"),N("$186.9M"),("-$13.7M",RED)],[N("After the trade"),N("$137.5M"),("+$35.7M","#5be38a")],[N("If Porzingis picks up his option"),N("$157.5M"),("+$15.7M",None)]])}
{card("About $49M freed", "AD's $62.8M comes off and Moody's $13.4M comes on. Green's $27.7M ends with this season.", BLUE)}
<div style="font-size:26px;font-weight:600;color:#9db0d4;margin-top:16px;line-height:1.3">Room is before draft pick cap holds and Green's rights. Cap projected up 5% from $165.0M. Capsheets salary data.</div>''',
      "$35.7M of cap space next summer", "From $13.7M over the cap to $35.7M under it, before cap holds.",
      "Before the trade, Washington had 186.9 million committed for 2027-28, 13.7 million over the projected cap. After the trade it's 137.5 million, which leaves 35.7 million of room. If Porzingis picks up his 20 million dollar option, it shrinks to 15.7 million. That's before draft pick cap holds.", "Capsheets, Spotrac cap projection")
# 10 outro
slide("NEW-STAT", f'''<div style="text-align:center;padding-top:60px"><img src="{WAS}" style="width:230px"><div style="font-size:66px;font-weight:900;line-height:1.1;margin-top:30px">The starters are good.<br><span style="color:{RED}">The bench is the fix.</span></div><div style="font-size:38px;font-weight:700;color:#cfd8ea;margin-top:30px">AD's money becomes depth.</div><div style="font-size:60px;font-weight:900;margin-top:50px">newstat.app</div></div>''',
      "Follow for more breakdowns", "Standings, payroll, trades and 40 years of stats.", "The Wizards' starters are good and their bench is the problem. Davis's money becomes room to build depth. Follow New-Stat for more breakdowns at newstat.app.", "New-Stat")
n = len(SL); SL[:] = [(bg, inner.replace("@@/##", f"{i+1}/{n}")) for i, (bg, inner) in enumerate(SL)]
if __name__ == "__main__":
    os.makedirs("posts/wizards", exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1350})
        for i, (bg, inner) in enumerate(SL, 1):
            pg.set_content(f'<style>{CSS}body{{margin:0}}</style><div class=sb style="background:{bg}">{inner}</div>'); pg.wait_for_timeout(250); pg.screenshot(path=f"posts/wizards/ad-{i}.png")
        br.close()
    open("posts/wizards/ad-script.md", "w").write("# Wizards after the AD trade: talking points (one per slide)\n\n" + "\n".join(f"{i+1}. {s}" for i, s in enumerate(SAY)) + "\n")
    if sys.argv[1:] == ["video"]:
        t = TV.make_table_video(SL, json.loads(os.environ.get("TV_DUR", "[9,12,13,12,13,12,13,13,13,9]")), os.environ.get("TV_OUT", "posts/wizards/wizards-ad-video.mp4"), CSS, RED, work="/tmp/wzad"); print("video", t)
