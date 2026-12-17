"""Trade coverage: a card per player (1080x1350 PNG) and a long news-style vertical video (1080x1920, silent so you can voice it).
Usage: python make_trade_post.py   -> writes posts/trade/ (cards, video, script is written by hand)"""
import base64, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
OUT = "posts/trade"; os.makedirs(OUT, exist_ok=True); TMP = "/tmp/tradevid"; os.makedirs(TMP, exist_ok=True)
stats = {p["ID"]: p for p in json.load(open("stats.json"))["players"]}
teams = {t["TEAM"]: t for t in json.load(open("data/teams/2027.json"))["teams"]}
h = open("index.html").read()
SAL = {r[0]: r for r in json.loads(re.search(r'id="salData">(.*?)</script>', h, re.S).group(1))["p"]}
M = lambda v: "$%.1fM" % (v / 1e6)
COL = {"DEN": ("#0e2240", "#fec524"), "LAC": ("#c8102e", "#1d428a")}
NAME = {"DEN": "Nuggets", "LAC": "Clippers"}
def logo(ab):
    return "data:image/svg+xml;base64," + base64.b64encode(open(f"assets/logos/{ab.lower()}.svg", "rb").read()).decode()

PL = [  # id, from, to, contract text, one-line role
    ("4066648", "LAC", "DEN", "Rui Hachimura", "$14.0M this season", "Team option next year", "A quality 3rd or 4th option who has scored efficiently this season."),
    ("3936099", "LAC", "DEN", "Derrick Jones Jr.", "$10.5M this season", "Expiring contract", "Depth for a Nuggets team that needs it. Can be moved again before the deadline."),
    ("2991139", "LAC", "DEN", "Kris Dunn", "$5.7M this season", "Expiring contract", "Depth guard. Can be moved again before the deadline."),
    ("3064290", "DEN", "LAC", "Aaron Gordon", "$33.7M this season", "Signed through 2028-29 · not guaranteed after 2027-28", "Comes with a 2031 first-round pick to Los Angeles. A candidate to be shopped before the deadline."),
    ("4431690", "DEN", "LAC", "Zeke Nnaji", "$7.5M this season", "Signed through 2027-28 · not guaranteed after 2026-27", "Going to Los Angeles as part of the package."),
]
CSS = '''*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;background:#070b14;font-family:Inter,"Helvetica Neue",Arial,sans-serif;color:#e9eef7;overflow:hidden;position:relative}
.top{position:absolute;left:0;right:0;top:0;height:120px;background:linear-gradient(#0b1220,#070b14);display:flex;align-items:center;padding:0 44px;gap:18px}
.brk{background:#e11d2e;color:#fff;font-weight:900;font-size:34px;padding:8px 22px;letter-spacing:2px;border-radius:6px}
.tg{font-weight:800;font-size:34px;letter-spacing:1px}.br{margin-left:auto;color:#ff7a2f;font-weight:800;font-size:32px}
.lt{position:absolute;left:0;right:0;top:1420px;height:430px;padding:30px 54px;background:linear-gradient(#0f1a33,#0b1220);border-top:8px solid #e11d2e}
.lt h2{font-size:62px;line-height:1.05;font-weight:900}.lt p{font-size:34px;line-height:1.3;color:#9db0d4;margin-top:18px;font-weight:600}
.card{position:absolute;left:0;top:0;width:1080px;height:1350px;overflow:hidden;transform-origin:0 0}
.mono{width:300px;height:300px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:130px;font-weight:900;position:relative}
.mono img{position:absolute;right:-26px;bottom:-14px;width:120px;height:120px;background:#fff;border-radius:50%;padding:14px}
.g{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;padding:0 60px}.g div{background:rgba(255,255,255,.07);border-radius:22px;padding:22px 10px;text-align:center}.g b{display:block;font-size:68px;font-weight:900}.g span{font-size:26px;color:#9db0d4;font-weight:700;letter-spacing:2px}
'''
def card_html(pid, fr, to, name, sal, opt, role, scale=1.0, video=False):
    p = stats[pid]; c1, c2 = COL[to]
    st = [("PTS", "%.1f" % p["PTS"]), ("REB", "%.1f" % p["REB"]), ("AST", "%.1f" % p["AST"]), ("FG%", "%.1f" % p["FG_PCT"]), ("3P%", "%.1f" % p["FG3_PCT"]), ("TS%", "%.1f" % p["TS_PCT"])]
    ini = "".join(w[0] for w in name.replace(" Jr.", "").split()[:2])
    return f'''<div class=card style="background:linear-gradient(160deg,{c1} 0%,#0b1220 60%);transform:scale({scale})"><div style="height:10px;background:{c2}"></div>
<div style="position:absolute;left:60px;top:44px;color:#ff7a2f;font-weight:800;font-size:30px">NEW-STAT · TRADE CARD</div>
<div style="position:absolute;right:60px;top:40px;font-size:26px;font-weight:700;color:#cfd8ea">{NAME[fr]} <span style="color:{c2}">&rarr;</span> {NAME[to]}</div>
<div style="display:flex;align-items:center;gap:40px;padding:140px 60px 0"><div class=mono style="background:{c2};color:{c1 if to=='DEN' else '#fff'}">{ini}<img src="{logo(to)}"></div>
<div><div style="font-size:30px;font-weight:700;color:#cfd8ea">{p['POS']} · Age {p['AGE']}</div><div style="font-size:74px;font-weight:900;line-height:1;margin-top:8px">{name.replace(' ','<br>',1)}</div></div></div>
<div style="padding:60px 60px 22px;font-size:28px;font-weight:800;color:{c2};letter-spacing:2px">THIS SEASON · {int(p['GP'])} GAMES · {p['MIN']:.1f} MIN</div>
<div class=g>{''.join(f'<div><b>{v}</b><span>{k}</span></div>' for k, v in st)}</div>
<div style="margin:36px 60px 0;padding:26px 30px;border-radius:22px;background:rgba(255,255,255,.07);border-left:10px solid {c2}"><div style="font-size:44px;font-weight:900">{sal}</div><div style="font-size:32px;font-weight:700;color:#cfd8ea;margin-top:4px">{opt}</div></div>
<div style="margin:26px 60px 0;font-size:34px;line-height:1.3;font-weight:600;color:#e9eef7">{role}</div>
<div style="position:absolute;left:60px;right:60px;bottom:30px;display:flex;justify-content:space-between;color:#8995ad;font-size:22px;font-weight:600"><span>Stats through today · Source: ESPN</span><b style="color:#ff7a2f;font-size:28px">newstat.app</b></div></div>'''
def chrome(inner, head, sub, tag="TRADE"):
    return f'<style>{CSS}</style><div class=top><span class=brk>BREAKING</span><span class=tg>{tag}</span><span class=br>NEW-STAT</span></div><div style="position:absolute;left:0;top:120px;width:1080px;height:1300px;overflow:hidden">{inner}</div><div class=lt><h2>{head}</h2><p>{sub}</p></div>'
def panel(body, bg="#0b1220", z=1.3):
    return f'<div style="width:1080px;height:1300px;background:{bg};padding:40px 54px;position:relative;display:flex;flex-direction:column;justify-content:center"><div style="zoom:{z}">{body}</div></div>'
def pill(ab, txt, big=False):
    return f'<div style="display:flex;align-items:center;gap:22px;margin:14px 0"><img src="{logo(ab)}" style="width:96px;height:96px"><div style="font-size:{44 if big else 40}px;font-weight:800;line-height:1.15">{txt}</div></div>'

den, lac = teams["DEN"], teams["LAC"]
tot = lambda n: SAL[n][3][0]
now_den = sum(r[3][0] for r in SAL.values() if r[2] == "DEN"); inn = sum(tot(n) for n in ("Rui Hachimura", "Derrick Jones Jr.", "Kris Dunn")); out = sum(tot(n) for n in ("Aaron Gordon", "Zeke Nnaji"))
before, after = now_den - inn + out, now_den
def payroll(v, label, col):
    W = 960 / 1.1; lo = 150e6; mx = 240e6; x = lambda a: (a - lo) / (mx - lo) * W
    lines = "".join(f'<div style="position:absolute;left:{x(a)+0}px;top:130px;height:370px;border-left:4px dashed {c}"></div><div style="position:absolute;left:{x(a)-90}px;top:{70 if i%2==0 else 500}px;width:180px;text-align:center;font-size:26px;font-weight:700;color:{c}">{n}<br>{M(a)}</div>' for i, (a, n, c) in enumerate([(200.4e6, "Tax line", "#e0a030"), (209.0e6, "1st apron", "#e2733a"), (221.7e6, "2nd apron", "#d94b4b")]))
    return panel(f'<div style="font-size:40px;font-weight:800;color:#9db0d4">{label}</div><div style="font-size:150px;font-weight:900;color:{col};margin:10px 0 0">{M(v)}</div><div style="position:relative;height:600px;margin-top:30px"><div style="position:absolute;left:0;top:240px;height:90px;width:{x(v)}px;background:{col};border-radius:14px"></div>{lines}</div><div style="font-size:26px;color:#8995ad;font-weight:600;line-height:1.3">Nuggets payroll, our estimate from the contract list. Cap holds and two-way deals are not counted. Scale starts at $150M.</div>', z=1.1)

def scenes():
    S = []
    S.append(("s1", 9, chrome(panel(f'<div style="font-size:56px;font-weight:900;line-height:1.1">Nuggets and Clippers<br>agree to a trade</div><div style="margin-top:50px"><div style="font-size:30px;font-weight:800;color:#fec524;letter-spacing:2px">NUGGETS GET</div>{pill("DEN","Rui Hachimura<br>Derrick Jones Jr.<br>Kris Dunn")}<div style="font-size:30px;font-weight:800;color:#ff5a6e;letter-spacing:2px;margin-top:40px">CLIPPERS GET</div>{pill("LAC","Aaron Gordon · Zeke Nnaji<br>2031 first-round pick (via Cleveland)<br>A second-round pick")}</div>'), "Nuggets land Hachimura, Jones Jr. and Dunn", "Aaron Gordon, Zeke Nnaji and a 2031 first head to the Clippers.")))
    S.append(("s2", 11, chrome(panel(f'<div style="font-size:30px;font-weight:800;color:#ff5a6e;letter-spacing:2px">THE CLIPPERS</div><div style="font-size:150px;font-weight:900;line-height:1">{lac["W"]:.0f}-{lac["L"]:.0f}</div><div style="font-size:36px;font-weight:700;color:#9db0d4">Net rating {lac["NRTG"]:+.1f}</div><div style="margin-top:60px;background:rgba(255,255,255,.07);border-radius:24px;padding:36px;font-size:44px;font-weight:800;line-height:1.25">A 2031 first-round pick<br>plus a second-rounder<br><span style="color:#9db0d4;font-weight:600;font-size:34px">Picks are what Los Angeles was after.</span></div>'), "Clippers get the pick they needed", "Gordon could be shopped again before the deadline.")))
    S.append(("s3", 10, chrome(panel(f'<div style="font-size:30px;font-weight:800;color:#fec524;letter-spacing:2px">THE NUGGETS</div><div style="font-size:150px;font-weight:900;line-height:1">{den["W"]:.0f}-{den["L"]:.0f}</div><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:50px">'+"".join(f'<div style="background:rgba(255,255,255,.07);border-radius:22px;padding:26px;text-align:center"><b style="font-size:64px;font-weight:900;display:block">{v}</b><span style="font-size:26px;color:#9db0d4;font-weight:700">{k}</span></div>' for k, v in (("OFF RTG", "%.1f" % den["ORTG"]), ("DEF RTG", "%.1f" % den["DRTG"]), ("NET RTG", "%+.1f" % den["NRTG"])))+'</div><div style="margin-top:50px;font-size:44px;font-weight:800;line-height:1.25">A team that slipped.<br><span style="color:#fec524">This trade is a jolt.</span></div>'), "Nuggets needed a jolt", "A .583 team with a net rating below zero.")))
    for i, (pid, fr, to, name, sal, opt, role) in enumerate(PL[:3]):
        S.append((f"p{i}", 12, chrome(card_html(pid, fr, to, name, sal, opt, role, .92).replace('class=card', 'class=card', 1), {0: "Hachimura: a scorer for the middle of the lineup", 1: "Jones Jr.: depth on an expiring deal", 2: "Dunn: depth guard, also expiring"}[i], {0: "Efficient scoring this season, and a team option for next year.", 1: "Can help the depth right now and be moved again before the deadline.", 2: "Can help the depth right now and be moved again before the deadline."}[i])))
    bars = "".join(f'<div style="margin:30px 0"><div style="display:flex;justify-content:space-between;font-size:40px;font-weight:800"><span>{n}</span><span>{M(s)}</span></div><div style="height:50px;border-radius:12px;background:{c};width:{int(s/14.0e6*100)}%;margin-top:10px"></div><div style="font-size:30px;font-weight:700;color:#9db0d4;margin-top:8px">{t}</div></div>' for n, s, c, t in (("Rui Hachimura", 14.0e6, "#fec524", "Team option next year"), ("Derrick Jones Jr.", 10.476e6, "#4aa3ff", "Expiring"), ("Kris Dunn", 5.685e6, "#4aa3ff", "Expiring")))
    S.append(("s7", 10, chrome(panel('<div style="font-size:30px;font-weight:800;color:#fec524;letter-spacing:2px">THE CONTRACTS</div>' + bars), "Two expiring deals and one option", "Flexibility on every one of the three.")))
    tl = lambda a, b, c: f'<div style="display:flex;gap:26px;margin:34px 0;align-items:flex-start"><div style="width:64px;height:64px;border-radius:50%;background:{c};flex:none;margin-top:6px"></div><div><div style="font-size:42px;font-weight:900">{a}</div><div style="font-size:32px;font-weight:600;color:#9db0d4;margin-top:4px">{b}</div></div></div>'
    S.append(("s8", 10, chrome(panel('<div style="font-size:30px;font-weight:800;color:#fec524;letter-spacing:2px">WHY DO IT NOW</div>' + tl("Trade done: Dec. 16", "Hachimura, Jones Jr. and Dunn join Denver.", "#e11d2e") + tl("Weeks to watch the group", "See how the new rotation performs.", "#4aa3ff") + tl("Trade deadline", "Time left to shop Jones Jr. and Dunn if it is not working.", "#fec524")), "Doing it early gives Denver options", "Watch the group now, adjust before the deadline.")))
    S.append(("s9a", 6, chrome(payroll(before, "NUGGETS PAYROLL BEFORE THE TRADE", "#d94b4b"), "Before: over the second apron", f"{M(before)} against a {M(221.7e6)} line.")))
    S.append(("s9b", 8, chrome(payroll(after, "NUGGETS PAYROLL AFTER THE TRADE", "#e2733a"), "After: out of the second apron", f"{M(before-after)} saved, now {M(221.7e6-after)} under the line.")))
    S.append(("s10", 6, chrome(panel('<div style="text-align:center;margin-top:300px"><div style="font-size:90px;font-weight:900;color:#ff7a2f">NEW-STAT</div><div style="font-size:48px;font-weight:700;margin-top:30px">Every stat, every season</div><div style="font-size:60px;font-weight:900;margin-top:50px">newstat.app</div></div>'), "Follow for more trade breakdowns", "Link in bio.")))
    return S

def main():
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        for pid, fr, to, name, sal, opt, role in PL:  # standalone cards
            pg.set_viewport_size({"width": 1080, "height": 1350})
            pg.set_content(f'<style>{CSS}body{{height:1350px}}</style>' + card_html(pid, fr, to, name, sal, opt, role)); pg.wait_for_timeout(400)
            pg.screenshot(path=f"{OUT}/card-{name.lower().replace(' ', '-').replace('.', '')}.png")
        pg.set_viewport_size({"width": 1080, "height": 1920})
        sc = scenes()
        for k, d, html in sc:
            pg.set_content(html); pg.wait_for_timeout(350); pg.screenshot(path=f"{TMP}/{k}.png")
        ticker = "BREAKING: Nuggets acquire Rui Hachimura, Derrick Jones Jr. and Kris Dunn from the Clippers for Aaron Gordon, Zeke Nnaji, a 2031 first-round pick and a second-round pick     ●     "
        pg.set_viewport_size({"width": 4000, "height": 70})
        pg.set_content(f'<body style="margin:0;background:#e11d2e;width:4000px;height:70px;overflow:hidden"><div id=t style="display:inline-block;white-space:nowrap;font:800 34px/70px Inter,Arial;color:#fff">{ticker}</div></body>')
        tw = pg.evaluate("document.getElementById('t').getBoundingClientRect().width")
        pg.set_content(f'<body style="margin:0;background:#e11d2e;width:{int(tw*3)}px;height:70px;overflow:hidden"><div style="white-space:nowrap;font:800 34px/70px Inter,Arial;color:#fff">{ticker*3}</div></body>')
        pg.set_viewport_size({"width": int(tw * 3), "height": 70}); pg.screenshot(path=f"{TMP}/ticker.png"); b.close()
    files = []
    for k, d, _ in sc:
        o = f"{TMP}/{k}.mp4"; tmp = f"{TMP}/{k}_t.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", f"{TMP}/{k}.png", "-vf", f"format=yuv420p,fade=t=in:st=0:d=0.3,fade=t=out:st={d-0.3}:d=0.3", "-t", str(d), "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], check=True)
        os.replace(tmp, o); files.append(o)
    open(f"{TMP}/list.txt", "w").write("".join(f"file '{f}'\n" for f in files))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/all.mp4"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{TMP}/all.mp4", "-loop", "1", "-i", f"{TMP}/ticker.png", "-filter_complex", f"[0][1]overlay=x='-mod(t*160\\,{tw:.0f})':y=1850:shortest=1,format=yuv420p", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", f"{OUT}/nuggets-clippers-trade.mp4.tmp.mp4"], check=True)
    os.replace(f"{OUT}/nuggets-clippers-trade.mp4.tmp.mp4", f"{OUT}/nuggets-clippers-trade.mp4")
    print("done", sum(d for _, d, _ in sc), "seconds")
if __name__ == "__main__":
    main()
