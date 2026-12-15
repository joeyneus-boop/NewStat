"""Makes today's Instagram/X picture + caption from the freshest data.
Writes posts/latest.png, posts/latest.json and posts/YYYY-MM-DD.png. Theme rotates daily."""
import html, json, os, re, sys
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
stats = json.load(open("stats.json"))
players = stats["players"]
upd = (stats.get("updated") or "")[:10]
_age = datetime.now(timezone.utc) - datetime.fromisoformat((stats.get("updated") or "1970-01-01T00:00:00+00:00").replace("Z", "+00:00"))
if _age > timedelta(hours=30) and not os.environ.get("ALLOW_STALE"):
    sys.exit(f"stats.json is {_age} old, not making a post from stale numbers")
maxgp = max(p["GP"] for p in players)
qual = [p for p in players if p["GP"] >= max(5, 0.6 * maxgp) and p["MIN"] >= 15]

CSS = '''@import url(https://fonts.googleapis.com/css2?family=Inter:wght@600;800;900&display=swap);*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:linear-gradient(#0b1220,#142241);font-family:Inter,"Helvetica Neue",Arial,sans-serif;color:#e9eef7;position:relative;overflow:hidden}
.bar{height:10px;background:#ff7a2f}.brand{position:absolute;left:60px;top:44px;color:#ff7a2f;font-weight:800;font-size:30px}
h1{position:absolute;left:60px;top:84px;font-size:64px;line-height:1.02;font-weight:900;width:960px}
.sub{position:absolute;left:60px;top:236px;color:#8995ad;font-size:27px;font-weight:600;width:960px;white-space:nowrap}
.list{position:absolute;left:60px;right:60px;top:296px}
.row{display:flex;align-items:center;height:84px;margin-bottom:8px;border-radius:20px;background:rgba(255,255,255,.06);padding:0 24px}
.row:nth-child(1){background:rgba(255,122,47,.16);border:2px solid #ff7a2f}
.rk{width:48px;height:48px;border-radius:50%;background:#26365a;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:24px;margin-right:20px;flex:none}
.row:nth-child(-n+3) .rk{background:#ff7a2f;color:#1a0d03}
.nm{flex:1;min-width:0}.nm b{display:block;font-size:34px;font-weight:800;white-space:nowrap}.nm span{color:#8995ad;font-size:22px;font-weight:600;white-space:nowrap}
.v{font-size:42px;font-weight:900;color:#34d399;text-align:right;flex:none;margin-left:14px}.v small{display:block;font-size:18px;color:#8995ad;font-weight:600;margin-top:-2px}
.ft{position:absolute;left:60px;right:60px;bottom:36px;display:flex;justify-content:space-between;align-items:flex-end;color:#8995ad;font-size:21px;font-weight:600}.ft b{color:#ff7a2f;font-size:28px;font-weight:800}
.lu b{font-size:27px!important;white-space:normal!important;line-height:1.15}.lu{height:98px!important}'''


def page(title, sub, rows, foot, lineup=False, take=""):
    cls = "row lu" if lineup else "row"
    body = "".join(
        f'<div class="{cls}"><div class=rk>{i+1}</div><div class=nm><b>{html.escape(r[0])}</b><span>{html.escape(r[1])}</span></div>'
        f'<div class=v>{r[2]}<small>{html.escape(r[3])}</small></div></div>' for i, r in enumerate(rows))
    tk = (f'<div class=take><div><i>TAKEAWAY</i>{html.escape(take)}</div></div>' if take else "")
    css = CSS + '.take{position:absolute;left:60px;right:60px;top:1112px;height:150px;border-radius:20px;background:rgba(255,122,47,.14);border:2px solid #ff7a2f;padding:18px 24px;font-size:28px;font-weight:700;line-height:1.28;display:flex;align-items:center}.take i{color:#ff7a2f;font-style:normal;font-weight:900;margin-right:10px}'
    return (f'<!doctype html><meta charset=utf-8><style>{css}</style><div class=bar></div><div class=brand>NEW-STAT</div>'
            f'<h1>{title}</h1><div class=sub>{sub}</div><div class=list>{body}</div>{tk}'
            f'<div class=ft><span>{foot}</span><b>newstat.app</b></div>')


def top(key, n=10, rev=True, pool=None, extra=None, fmt="{:.1f}"):
    pool = pool if pool is not None else qual
    pool = [p for p in pool if isinstance(p.get(key), (int, float))]
    pool.sort(key=lambda p: p[key], reverse=rev)
    out = []
    for p in pool[:n]:
        out.append((p["PLAYER"], f'{p["TEAM"]} · {extra(p)}' if extra else p["TEAM"], fmt.format(p[key]), ""))
    return out


FOOT = f"Stats: ESPN · 2026-27, through {upd}"


def th_stat(title, key, unit, sub, pool_fn=None, fmt="{:.1f}", extra=None, rev=True):
    def f():
        pool = pool_fn() if pool_fn else None
        rows = top(key, 10, rev, pool, extra, fmt)
        rows = [(a, b, c, unit) for a, b, c, _ in rows]
        return title, sub, rows, FOOT, False, key
    return f


gp = lambda p: f'{p["GP"]:.0f} games · {p["MIN"]:.1f} MPG'
THEMES = [
    th_stat("NBA scoring<br>leaders", "PTS", "points / game", "Points per game · min 60% of games played", extra=gp),
    th_stat("NBA assist<br>leaders", "AST", "assists / game", "Assists per game · min 60% of games played", extra=gp),
    th_stat("NBA rebounding<br>leaders", "REB", "rebounds / game", "Rebounds per game · min 60% of games played", extra=gp),
    th_stat("Most efficient<br>scorers in the NBA", "TS_PCT", "true shooting %", "True shooting % · min 15 points per game",
            pool_fn=lambda: [p for p in qual if p["PTS"] >= 15], extra=lambda p: f'{p["PTS"]:.1f} points per game'),
]


def th_lineups():
    L = json.load(open("data/lineups/2027.json"))
    best = []
    for T in L["teams"].values():
        for k, v in T["lineups"].items():
            sec, pf, pa, pp, qa = v
            avg = (pp + qa) / 2
            if sec / 60 < 60 or avg <= 0:
                continue
            best.append(((pf - pa) / avg * 100, sec / 60, T["abbr"], [T["players"][int(i)][1].split(" ", 1)[-1] for i in k.split(".")]))
    best.sort(key=lambda x: -x[0])
    rows = [(", ".join(x[3]), f"{x[2]} · {x[1]:.0f} minutes together", f"{x[0]:+.1f}", "net rating") for x in best[:8]]
    return ("Best five-man<br>lineups in the NBA", "Net rating (per 100 possessions) · min 60 minutes together", rows,
            "Stats: ESPN play-by-play · estimated possessions<br>Early-season samples are small", True, "lineups")


def th_cup():
    d = json.load(open("data/cup/2027.json"))
    pool = [p for p in d["players"] if p["GP"] >= 2 and p["MIN"] >= 15]
    rows = [(p["PLAYER"], f'{p["TEAM"]} · {p["GP"]:.0f} Cup games · {p["REB"]:.1f} reb · {p["AST"]:.1f} ast', f'{p["PTS"]:.1f}', "points / game")
            for p in sorted(pool, key=lambda p: -p["PTS"])[:10]]
    return ("NBA Cup scoring<br>leaders", "Points per game in NBA Cup games only · min 2 games", rows,
            f'Stats: ESPN · NBA Cup games, through {upd}', False, "cup")


THEMES += [
    th_stat("NBA steals<br>leaders", "STL", "steals / game", "Steals per game · min 60% of games played", extra=gp),
    th_lineups,
    th_stat("Best three-point<br>shooters", "FG3_PCT", "3-point %", "3-point % · min 5 attempts per game",
            pool_fn=lambda: [p for p in qual if p["FG3A"] >= 5], extra=lambda p: f'{p["FG3M"]:.1f} of {p["FG3A"]:.1f} per game'),
    th_stat("NBA block<br>leaders", "BLK", "blocks / game", "Blocks per game · min 60% of games played", extra=gp),
    th_cup,
    th_stat("Highest usage<br>players in the NBA", "USG_PCT", "usage %", "Share of team plays used while on the floor · min 25 MPG",
            pool_fn=lambda: [p for p in qual if p["MIN"] >= 25], extra=lambda p: f'{p["PTS"]:.1f} points per game'),
]


def th_hot():
    F = json.load(open("data/form/current.json"))["players"]
    rows = []
    for v in F.values():
        s, l = v["season"], v["last10"]
        if v["n"] >= 12 and s["PTS"] >= 12 and s["MIN"] >= 22:
            rows.append((l["PTS"] - s["PTS"], v))
    rows.sort(key=lambda x: -x[0])
    out = [(v["name"], f'{v["team"]} · last 10: {v["last10"]["PTS"]:.1f} ppg · season: {v["season"]["PTS"]:.1f}', f"{d:+.1f}", "points vs season avg") for d, v in rows[:10]]
    return ("Who is heating up?<br>Last 10 vs season", "Last 10 games vs season scoring average · min 12 games, 12 ppg", out,
            f"Stats: ESPN game logs, through {upd}", False, "hot")


def th_ast_to():
    pool = [p for p in qual if p["AST"] >= 4 and p.get("TOV")]
    for p in pool:
        p["_r"] = p["AST"] / p["TOV"]
    return th_stat("Best assist-to-<br>turnover ratio", "_r", "assists per turnover", "Assists per turnover · min 4 assists per game",
                   pool_fn=lambda: pool, extra=lambda p: f'{p["AST"]:.1f} ast · {p["TOV"]:.1f} tov', fmt="{:.1f}")()


THEMES += [
    th_hot,
    th_stat("Most threes<br>made per game", "FG3M", "threes / game", "3-pointers made per game · min 60% of games played", extra=lambda p: f'{p["FG3_PCT"]:.1f}% on {p["FG3A"]:.1f} attempts' if isinstance(p.get("FG3_PCT"), (int, float)) else gp(p)),
    th_ast_to,
]


# ---------------- story lists (a hook, not just a leaderboard) ----------------
TAKES = {}


def th_story(key, title, sub, pool, sortf, valf, unit, extra, take, n=10):
    def f():
        ps = sorted([p for p in pool() if sortf(p) is not None], key=sortf, reverse=True)[:n]
        rows = [(p["PLAYER"], f'{p["TEAM"]} · {extra(p)}', valf(p), unit) for p in ps]
        TAKES[key] = take(ps)
        return title, sub, rows, FOOT, False, key
    return f


gpool = lambda: [p for p in players if p["GP"] >= max(5, 0.5 * maxgp) and p["MIN"] >= 12]
THEMES += [
    th_story("bench", "Bench players with<br>starter numbers", "Points per 40 minutes · under 24 MPG · min 12 MPG", lambda: [p for p in gpool() if p["MIN"] < 24 and p["PTS"] >= 6],
             lambda p: p.get("PTS40"), lambda p: f'{p["PTS40"]:.1f}', "points per 40 min", lambda p: f'{p["PTS"]:.1f} pts in just {p["MIN"]:.1f} MPG',
             lambda ps: f'{ps[0]["PLAYER"]} scores at a {ps[0]["PTS40"]:.1f}-per-40 pace on only {ps[0]["MIN"]:.1f} minutes a night. Give him a starter\'s minutes and the numbers jump.'),
    th_story("vets", "Still got it:<br>players 34 and older", "Points per game · age 34+ · min 12 MPG", lambda: [p for p in gpool() if (p.get("AGE") or 0) >= 34],
             lambda p: p["PTS"], lambda p: f'{p["PTS"]:.1f}', "points / game", lambda p: f'age {p["AGE"]:.0f} · {p["REB"]:.1f} reb · {p["AST"]:.1f} ast',
             lambda ps: f'{ps[0]["PLAYER"]} is {ps[0]["AGE"]:.0f} and still averaging {ps[0]["PTS"]:.1f} points, {ps[0]["REB"]:.1f} rebounds and {ps[0]["AST"]:.1f} assists.'),
    th_story("kids", "The kids are alright:<br>top scorers 21 and under", "Points per game · age 21 and under · min 12 MPG", lambda: [p for p in gpool() if (p.get("AGE") or 99) <= 21],
             lambda p: p["PTS"], lambda p: f'{p["PTS"]:.1f}', "points / game", lambda p: f'age {p["AGE"]:.0f} · {p["REB"]:.1f} reb · {p["AST"]:.1f} ast',
             lambda ps: f'{ps[0]["PLAYER"]} is just {ps[0]["AGE"]:.0f} and already scoring {ps[0]["PTS"]:.1f} a night. The league is getting younger.'),
    th_story("allround", "The do-it-all players<br>of 2026-27", "Points + rebounds + assists per game · min 60% of games", lambda: qual,
             lambda p: p["PTS"] + p["REB"] + p["AST"], lambda p: f'{p["PTS"] + p["REB"] + p["AST"]:.1f}', "PTS + REB + AST", lambda p: f'{p["PTS"]:.1f} / {p["REB"]:.1f} / {p["AST"]:.1f}',
             lambda ps: f'{ps[0]["PLAYER"]} posts {ps[0]["PTS"]:.1f} points, {ps[0]["REB"]:.1f} rebounds and {ps[0]["AST"]:.1f} assists every night. Who is the most complete player?'),
    th_story("ftline", "Who lives at<br>the free throw line?", "Free throw attempts per game · min 60% of games", lambda: qual,
             lambda p: p["FTA"], lambda p: f'{p["FTA"]:.1f}', "attempts / game", lambda p: f'{p["FTM"]:.1f} made · {p["FT_PCT"]:.1f}%' if isinstance(p.get("FT_PCT"), (int, float)) else f'{p["FTM"]:.1f} made',
             lambda ps: f'{ps[0]["PLAYER"]} gets to the line {ps[0]["FTA"]:.1f} times a game and cashes {ps[0]["FTM"]:.1f}. Drawing fouls is a skill.'),
    th_story("rook", "Rookie watch:<br>the best first-years", "Points per game · 2026 draft class · min 12 MPG", lambda: [p for p in gpool() if p.get("DRAFT") == 2026],
             lambda p: p["PTS"], lambda p: f'{p["PTS"]:.1f}', "points / game", lambda p: f'{p["REB"]:.1f} reb · {p["AST"]:.1f} ast · {p["MIN"]:.1f} MPG',
             lambda ps: f'{ps[0]["PLAYER"]} leads the rookie class at {ps[0]["PTS"]:.1f} points a game. Who is your Rookie of the Year?'),
    th_story("dd", "Double-double<br>machines", "Double-doubles this season · min 60% of games", lambda: qual,
             lambda p: p.get("DD2"), lambda p: f'{p["DD2"]:.0f}', "double-doubles", lambda p: f'{p["PTS"]:.1f} pts · {p["REB"]:.1f} reb · {p["AST"]:.1f} ast',
             lambda ps: f'{ps[0]["PLAYER"]} has {ps[0]["DD2"]:.0f} double-doubles in {ps[0]["GP"]:.0f} games.'),
]
# the plain leaderboards go last so story lists get the rotation first
THEMES[:] = THEMES[4:] + THEMES[:4]


# ---------------- chart posts ----------------
def nice_ticks(lo, hi, n=5):
    import math
    span = hi - lo or 1
    step = 10 ** math.floor(math.log10(span / n))
    for m in (1, 2, 2.5, 5, 10):
        if span / (step * m) <= n:
            step *= m
            break
    t = math.ceil(lo / step) * step
    out = []
    while t <= hi + 1e-9:
        out.append(round(t, 6))
        t += step
    return out


import base64
_LOGO = {"SA": "sas", "NY": "nyk", "NO": "no", "GS": "gsw", "UTAH": "uta", "WSH": "was", "BKN": "bk"}
_LC = {}


def logo_uri(ab):
    f = "assets/logos/" + _LOGO.get(ab, ab.lower()) + ".svg"
    if ab not in _LC:
        try:
            _LC[ab] = "data:image/svg+xml;base64," + base64.b64encode(open(f, "rb").read()).decode()
        except OSError:
            _LC[ab] = ""
    return _LC[ab]


def scatter_svg(pts, xt, yt, W=960, H=790, inv_y=False, hl=None, xref=None, yref=None, quad=None, pad=0.06, xfmt="{:g}", yfmt="{:g}"):
    """pts: list of dict(x,y,label,hi). Draws dots, labels for pts with label, reference lines."""
    L, R, T, B = 98, 18, 14, 66
    xs = [p["x"] for p in pts]; ys = [p["y"] for p in pts]
    xl, xh = min(xs), max(xs); yl, yh = min(ys), max(ys)
    xp = (xh - xl) * pad or 1; yp = (yh - yl) * pad or 1
    xl -= xp; xh += xp; yl -= yp; yh += yp
    sx = lambda v: L + (v - xl) / (xh - xl) * (W - L - R)
    sy = (lambda v: T + (v - yl) / (yh - yl) * (H - T - B)) if inv_y else (lambda v: H - B - (v - yl) / (yh - yl) * (H - T - B))
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter,Helvetica,Arial,sans-serif">']
    for v in nice_ticks(xl, xh):
        o.append(f'<line x1="{sx(v):.1f}" y1="{T}" x2="{sx(v):.1f}" y2="{H-B}" stroke="#ffffff" stroke-opacity=".07"/><text x="{sx(v):.1f}" y="{H-B+30}" fill="#8995ad" font-size="22" font-weight="600" text-anchor="middle">{xfmt.format(v)}</text>')
    for v in nice_ticks(yl, yh):
        o.append(f'<line x1="{L}" y1="{sy(v):.1f}" x2="{W-R}" y2="{sy(v):.1f}" stroke="#ffffff" stroke-opacity=".07"/><text x="{L-10}" y="{sy(v)+8:.1f}" fill="#8995ad" font-size="22" font-weight="600" text-anchor="end">{yfmt.format(v)}</text>')
    if xref is not None:
        o.append(f'<line x1="{sx(xref):.1f}" y1="{T}" x2="{sx(xref):.1f}" y2="{H-B}" stroke="#ff7a2f" stroke-opacity=".55" stroke-dasharray="7 7" stroke-width="2"/>')
    if yref is not None:
        o.append(f'<line x1="{L}" y1="{sy(yref):.1f}" x2="{W-R}" y2="{sy(yref):.1f}" stroke="#ff7a2f" stroke-opacity=".55" stroke-dasharray="7 7" stroke-width="2"/>')
    if hl:
        (x1, y1), (x2, y2) = hl
        o.append(f'<line x1="{sx(x1):.1f}" y1="{sy(y1):.1f}" x2="{sx(x2):.1f}" y2="{sy(y2):.1f}" stroke="#8995ad" stroke-opacity=".7" stroke-width="2.5"/>')
    o.append(f'<text x="{(L+W-R)/2:.0f}" y="{H-8}" fill="#e9eef7" font-size="24" font-weight="700" text-anchor="middle">{html.escape(xt)}</text>')
    o.append(f'<text transform="translate(22 {(T+H-B)/2:.0f}) rotate(-90)" fill="#e9eef7" font-size="24" font-weight="700" text-anchor="middle">{html.escape(yt)}</text>')
    if quad:
        for (qx, qy, anchor, txt) in quad:
            o.append(f'<text x="{qx}" y="{qy}" fill="#ff7a2f" fill-opacity=".85" font-size="21" font-weight="800" text-anchor="{anchor}">{html.escape(txt)}</text>')
    # logos (team charts)
    LS = 54
    for p in pts:
        if p.get("logo"):
            o.append(f'<circle class="bk" cx="{sx(p["x"]):.1f}" cy="{sy(p["y"]):.1f}" r="{LS/2:.0f}" fill="#ffffff" fill-opacity=".13"/>')
            o.append(f'<image data-t="{html.escape(p.get("label") or "")}" href="{p["logo"]}" x="{sx(p["x"])-LS/2+4:.1f}" y="{sy(p["y"])-LS/2+4:.1f}" width="{LS-8}" height="{LS-8}" preserveAspectRatio="xMidYMid meet"/>')
    # dots first
    for p in pts:
        if not p.get("label") and not p.get("logo"):
            o.append(f'<circle cx="{sx(p["x"]):.1f}" cy="{sy(p["y"]):.1f}" r="6" fill="#8a96b5" fill-opacity=".75"/>')
    boxes = [(sx(q["x"]) - 9, sy(q["y"]) - 9, sx(q["x"]) + 9, sy(q["y"]) + 9) for q in pts]
    def area(b):
        a = 0
        for c in boxes:
            ox = min(b[2], c[2]) - max(b[0], c[0]); oy = min(b[3], c[3]) - max(b[1], c[1])
            if ox > 0 and oy > 0:
                a += ox * oy
        if b[0] < L: a += (L - b[0]) * 400
        if b[2] > W - R: a += (b[2] - (W - R)) * 400
        if b[1] < T: a += (T - b[1]) * 400
        if b[3] > H - B: a += (b[3] - (H - B)) * 400
        return a
    placed = []
    for p in sorted([q for q in pts if q.get("label")], key=lambda q: -q.get("w", 0)):
        cx, cy = sx(p["x"]), sy(p["y"])
        if not p.get("logo"):
            o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" fill="{p.get("c", "#ff7a2f")}" stroke="#0b1220" stroke-width="2.5"/>')
        fs = 22
        w = len(p["label"]) * fs * 0.6
        best = None
        cands = [(14, -10, "start"), (-14, -10, "end"), (14, 26, "start"), (-14, 26, "end"), (0, -20, "middle"), (0, 40, "middle"),
                 (14, 8, "start"), (-14, 8, "end"), (28, -26, "start"), (-28, -26, "end"), (28, 42, "start"), (-28, 42, "end"), (0, -44, "middle"), (0, 64, "middle")]
        for dx, dy, anc in cands:
            x0 = cx + dx - (0 if anc == "start" else w if anc == "end" else w / 2)
            b = (x0, cy + dy - fs, x0 + w, cy + dy + 6)
            a = area(b)
            if best is None or a < best[0]:
                best = (a, dx, dy, anc, b)
            if a == 0:
                break
        _, dx, dy, anc, b = best
        boxes.append(b)
        placed.append((cx, cy, dx, dy, anc, p["label"]))
    for cx, cy, dx, dy, anc, lab in placed:
        o.append(f'<text x="{cx+dx:.1f}" y="{cy+dy:.1f}" fill="#fff" font-size="22" font-weight="800" text-anchor="{anc}" stroke="#0b1220" stroke-width="5" paint-order="stroke">{html.escape(lab)}</text>')
    o.append("</svg>")
    return "".join(o)


def chart_page(title, sub, svg, take, foot):
    css = CSS + '.chart{position:absolute;left:60px;top:290px}.take{position:absolute;left:60px;right:60px;top:1112px;height:150px;border-radius:20px;background:rgba(255,122,47,.14);border:2px solid #ff7a2f;padding:18px 24px;font-size:28px;font-weight:700;line-height:1.28;display:flex;align-items:center}.take i{color:#ff7a2f;font-style:normal;font-weight:900;margin-right:10px}'
    return (f'<!doctype html><meta charset=utf-8><style>{css}</style><div class=bar></div><div class=brand>NEW-STAT</div>'
            f'<h1>{title}</h1><div class=sub>{sub}</div><div class=chart>{svg}</div><div class=take><div><i>TAKEAWAY</i>{html.escape(take)}</div></div>'
            f'<div class=ft><span>{foot}</span><b>newstat.app</b></div>')


from collections import Counter
_LN = Counter(p["PLAYER"].split(" ", 1)[-1] for p in players)


def last(p):
    ln = p["PLAYER"].split(" ", 1)[-1]
    return f'{p["PLAYER"][0]}. {ln}' if _LN[ln] > 1 else ln


def join_names(names):
    names = list(names)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


CALLS = []


def call(label, name, stat, why):
    CALLS.append(dict(label=label, name=name, stat=stat, why=why))


def ch_teams():
    CALLS.clear()
    T = json.load(open("data/teams/2027.json"))["teams"]
    pts = [dict(x=t["ORTG"], y=t["DRTG"], label=t["TEAM"], w=abs(t["NRTG"]), c="#34d399" if t["NRTG"] > 0 else "#f87171") for t in T]
    ao = sum(t["ORTG"] for t in T) / len(T); ad = sum(t["DRTG"] for t in T) / len(T)
    by_o = sorted(T, key=lambda t: -t["ORTG"]); by_d = sorted(T, key=lambda t: t["DRTG"])
    ro = {t["TEAM"]: i + 1 for i, t in enumerate(by_o)}; rd = {t["TEAM"]: i + 1 for i, t in enumerate(by_d)}
    gap = max(T, key=lambda t: abs(ro[t["TEAM"]] - rd[t["TEAM"]]))
    best = max(T, key=lambda t: t["NRTG"]); worst = min(T, key=lambda t: t["NRTG"])
    take = (f'{best["TEAM"]} is the only team in elite territory on both ends ({best["NRTG"]:+.1f} net)' if ro[best["TEAM"]] <= 5 and rd[best["TEAM"]] <= 5 else
            f'{best["TEAM"]} leads the league at {best["NRTG"]:+.1f} net rating') + f'. Biggest split: {gap["TEAM"]} is #{ro[gap["TEAM"]]} on offense but #{rd[gap["TEAM"]]} on defense. {worst["TEAM"]} is last at {worst["NRTG"]:+.1f}.'
    call(best["TEAM"], best["NAME"], f'{best["ORTG"]:.1f} offense · {best["DRTG"]:.1f} defense', f'Best net rating in the league: outscoring opponents by {best["NRTG"]:.1f} points per 100 possessions.')
    call(gap["TEAM"], gap["NAME"], f'#{ro[gap["TEAM"]]} offense · #{rd[gap["TEAM"]]} defense', 'The biggest gap between its offense and defense. Its results depend on which end shows up.')
    call(worst["TEAM"], worst["NAME"], f'{worst["NRTG"]:+.1f} net rating', f'The worst net rating in the NBA: getting outscored by {abs(worst["NRTG"]):.1f} points per 100 possessions.')
    svg = scatter_svg(pts, "Offense: points scored per 100 possessions (better →)", "Defense: points allowed per 100 (better ↑)", inv_y=True, xref=ao, yref=ad,
                      quad=[(930, 30, "end", "ELITE BOTH WAYS"), (95, 780 - 90, "start", "STRUGGLING")])
    return ("Every NBA team:<br>offense vs defense", "Green = positive net rating · dashed lines = league average", svg, take, f"Stats: ESPN · 2026-27, through {upd}", "team ratings")


def ch_usage():
    CALLS.clear()
    pool = [p for p in players if p["GP"] >= max(5, 0.6 * maxgp) and p["MIN"] >= 24 and isinstance(p.get("USG_PCT"), (int, float)) and isinstance(p.get("TS_PCT"), (int, float))]
    avg = sum(p["TS_PCT"] for p in pool) / len(pool)
    star = sorted(pool, key=lambda p: -p["PTS"])[:14]
    elite = [p for p in pool if p["USG_PCT"] >= 28 and p["TS_PCT"] >= avg + 4]
    pts = [dict(x=p["USG_PCT"], y=p["TS_PCT"], label=last(p) if p in star or p in elite else None, w=p["PTS"]) for p in pool]
    take = (f'{"Only " + str(len(elite)) + " players" if len(elite) > 1 else "Only 1 player"} use 28%+ of their team\'s plays and still shoot 4+ points above the group\'s average TS% ({avg:.0f}%): {join_names([last(p) for p in sorted(elite, key=lambda p: -p["TS_PCT"])[:5]])}.'
            if elite else 'High usage usually costs efficiency: the more plays a player uses, the harder the shots get.')
    for p in sorted(elite, key=lambda p: -p["TS_PCT"])[:2]:
        call(last(p), p["PLAYER"], f'{p["USG_PCT"]:.0f}% usage · {p["TS_PCT"]:.0f}% TS', f'Uses {p["USG_PCT"]:.0f}% of his team\'s plays and still shoots {p["TS_PCT"]-avg:.0f} points above the group\'s average efficiency. That combo is rare.')
    heavy = [p for p in pool if p["USG_PCT"] >= 28 and p["TS_PCT"] < avg]
    if heavy:
        h = min(heavy, key=lambda p: p["TS_PCT"]); call(last(h), h["PLAYER"], f'{h["USG_PCT"]:.0f}% usage · {h["TS_PCT"]:.0f}% TS', f'Carries a heavy load, but efficiency pays for it: {avg-h["TS_PCT"]:.0f} points below the group average.')
    svg = scatter_svg(pts, "Usage: share of team plays used while on the floor (%)", "True shooting % (efficiency)", xref=sum(p["USG_PCT"] for p in pool) / len(pool), yref=avg,
                      quad=[(930, 30, "end", "HIGH LOAD, HIGH EFFICIENCY"), (95, 780 - 90, "start", "LOW LOAD, LOW EFFICIENCY")], xfmt="{:g}%", yfmt="{:g}%")
    return ("Who carries the load<br>efficiently?", f"Players with 24+ MPG · dashed lines = average of this group", svg, take, f"Stats: ESPN · 2026-27, through {upd}", "usage vs TS")


def ch_playmakers():
    CALLS.clear()
    pool = [p for p in qual if p["AST"] >= 4 and p["TOV"] > 0]
    top = sorted(pool, key=lambda p: -p["AST"])[:12]
    ratio = sorted([p for p in pool if p["AST"] >= 6], key=lambda p: -p["AST"] / p["TOV"])
    bad = max(pool, key=lambda p: p["TOV"])
    pts = [dict(x=p["AST"], y=p["TOV"], label=last(p) if (p in top or p in ratio[:3] or p is bad) else None, w=p["AST"]) for p in pool]
    take = (f'{ratio[0]["PLAYER"]} has the best assist-to-turnover ratio among 6+ assist players ({ratio[0]["AST"]/ratio[0]["TOV"]:.1f} to 1). '
            f'{bad["PLAYER"]} coughs it up the most ({bad["TOV"]:.1f}/game) but produces {bad["AST"]:.1f} assists.') if ratio else "Playmaking comes with giveaways."
    if ratio:
        r0 = ratio[0]; call(last(r0), r0["PLAYER"], f'{r0["AST"]:.1f} assists · {r0["TOV"]:.1f} turnovers', f'Best assist-to-turnover ratio among 6+ assist players: {r0["AST"]/r0["TOV"]:.1f} assists for every turnover.')
    call(last(bad), bad["PLAYER"], f'{bad["AST"]:.1f} assists · {bad["TOV"]:.1f} turnovers', 'Turns it over the most, but creates a lot too. High-risk, high-reward playmaking.')
    tp = top[0]; call(last(tp), tp["PLAYER"], f'{tp["AST"]:.1f} assists per game', f'Leads the group in assists. His {tp["TOV"]:.1f} turnovers show what it costs to run the offense.')
    svg = scatter_svg(pts, "Assists per game", "Turnovers per game (lower is better)", inv_y=True, quad=[(930, 30, "end", "SAFE PLAYMAKERS"), (95, 780 - 90, "start", "RISKY")], pad=0.08)
    return ("Playmakers: assists<br>vs turnovers", "Players averaging 4+ assists · higher = fewer turnovers", svg, take, f"Stats: ESPN · 2026-27, through {upd}", "ast vs tov")


def ch_bench():
    CALLS.clear()
    pool = [p for p in players if p["GP"] >= max(5, 0.6 * maxgp) and 12 <= p["MIN"] <= 40 and isinstance(p.get("PER"), (int, float))]
    gems = sorted([p for p in pool if p["MIN"] < 26 and p["PER"] >= 18], key=lambda p: -p["PER"])[:11]
    pts = [dict(x=p["MIN"], y=p["PER"], label=last(p) if p in gems else None, c="#34d399" if p in gems else "#ff7a2f", w=p["PER"]) for p in pool]
    take = (f'Producing in limited minutes: {join_names([f"{last(p)} ({p["PER"]:.0f} PER in {p["MIN"]:.0f} MPG)" for p in gems[:5]])}. The league average PER is 15.' if gems else 'No low-minute players are producing at a star level right now.')
    for p in gems[:4]:
        call(last(p), p["PLAYER"], f'{p["PER"]:.0f} PER in {p["MIN"]:.0f} MPG', f'{p["PER"]-15:.0f} points above the league-average PER (15) while playing just {p["MIN"]:.0f} minutes. That scales to {p["PTS"]/p["MIN"]*36:.0f} points per 36 minutes.')
    svg = scatter_svg(pts, "Minutes per game", "PER (player efficiency rating, 15 = average)", yref=15, quad=[(115, 30, "start", "UNDERUSED?")])
    return ("Who deserves<br>more minutes?", "Green = playing under 26 MPG but producing well above average", svg, take, f"Stats: ESPN · 2026-27, through {upd}", "minutes vs per")


def ch_age():
    CALLS.clear()
    pool = [p for p in players if p["GP"] >= max(5, 0.6 * maxgp) and p["MIN"] >= 18 and isinstance(p.get("AGE"), (int, float))]
    young = sorted([p for p in pool if p["AGE"] <= 23], key=lambda p: -p["PTS"])[:6]
    old = sorted([p for p in pool if p["AGE"] >= 33], key=lambda p: -p["PTS"])[:3]
    pts = [dict(x=p["AGE"], y=p["PTS"], label=last(p) if (p in young or p in old) else None, c="#34d399" if p["AGE"] <= 23 else "#ff7a2f", w=p["PTS"]) for p in pool]
    take = (f'Best scorers 23 and under: {join_names([f"{last(p)} ({p["PTS"]:.1f})" for p in young[:4]])}. ' + (f'Best scorer 33 or older: {last(old[0])} ({old[0]["AGE"]:.0f}) at {old[0]["PTS"]:.1f}.' if old else ""))
    for p in young[:2]:
        call(last(p), p["PLAYER"], f'{p["PTS"]:.1f} PPG at age {p["AGE"]:.0f}', 'One of the best scorers 23 or younger. Young scorers like this usually keep improving.')
    if old:
        call(last(old[0]), old[0]["PLAYER"], f'{old[0]["PTS"]:.1f} PPG at age {old[0]["AGE"]:.0f}', 'Still the best scorer among players 33 and older. Proof that scoring can last.')
    svg = scatter_svg(pts, "Age", "Points per game", quad=[], xfmt="{:g}")
    return ("Scoring by age:<br>youth vs experience", "Players with 18+ MPG · green = age 23 or younger", svg, take, f"Stats: ESPN · 2026-27, through {upd}", "age vs pts")


def ch_luck():
    CALLS.clear()
    T = json.load(open("data/teams/2027.json"))["teams"]
    xs = [t["NRTG"] for t in T]; ys = [t["W"] / max(1, t["W"] + t["L"]) * 100 for t in T]
    n = len(T); mx = sum(xs) / n; my = sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs); a = my - b * mx
    res = {t["TEAM"]: (t["W"] / max(1, t["W"] + t["L"]) * 100 - (a + b * t["NRTG"])) * (t["W"] + t["L"]) / 100 for t in T}
    lucky = sorted(T, key=lambda t: -res[t["TEAM"]])[:3]; unl = sorted(T, key=lambda t: res[t["TEAM"]])[:3]
    show = {t["TEAM"] for t in lucky + unl}
    pts = [dict(x=t["NRTG"], y=t["W"] / max(1, t["W"] + t["L"]) * 100, label=t["TEAM"] if t["TEAM"] in show or abs(t["NRTG"]) > 8 else None,
                c="#34d399" if t["TEAM"] in {l["TEAM"] for l in lucky} else "#f87171" if t["TEAM"] in {l["TEAM"] for l in unl} else "#ff7a2f", w=abs(res[t["TEAM"]])) for t in T]
    x1, x2 = min(xs), max(xs)
    take = (f'Winning more than their scoring margin says: {join_names([f"{t["TEAM"]} (+{res[t["TEAM"]]:.1f} wins)" for t in lucky])}. '
            f'Unlucky: {join_names([f"{t["TEAM"]} ({res[t["TEAM"]]:.1f})" for t in unl])}.')
    l0, u0 = lucky[0], unl[0]
    call(l0["TEAM"], l0["NAME"], f'{l0["W"]}-{l0["L"]} record', f'Has about {res[l0["TEAM"]]:.1f} more wins than its scoring margin predicts. Close wins may not last.')
    call(u0["TEAM"], u0["NAME"], f'{u0["W"]}-{u0["L"]} record', f'Has about {abs(res[u0["TEAM"]]):.1f} fewer wins than its scoring margin predicts. A better record may be coming.')
    svg = scatter_svg(pts, "Net rating (points per 100 possessions)", "Win %", hl=((x1, a + b * x1), (x2, a + b * x2)), quad=[], xfmt="{:g}", yfmt="{:g}%")
    return ("Which teams are<br>lucky or unlucky?", "Green = beating their net rating · red = underperforming", svg, take, f"Stats: ESPN · 2026-27, through {upd}", "luck")


def ch_deflux():
    CALLS.clear()
    T = [dict(t) for t in json.load(open("data/teams/2027.json"))["teams"]]
    lg3 = 100 * sum(t["OPP_FG3M"] for t in T) / sum(t["OPP_FG3A"] for t in T)
    lgd = sum(t["DRTG"] for t in T) / len(T)
    for t in T:
        t["gap"] = (lg3 - t["OPP_FG3_PCT"]) / 100 * t["OPP_FG3A"] * 3          # points per game gained (+) or lost (-) vs. league-average opponent 3-point shooting
        t["adj"] = t["DRTG"] + t["gap"] * 100 / t["PACE"]                       # defensive rating if opponents shot the league average from three
    rk = {t["TEAM"]: i + 1 for i, t in enumerate(sorted(T, key=lambda t: t["DRTG"]))}
    ra = {t["TEAM"]: i + 1 for i, t in enumerate(sorted(T, key=lambda t: t["adj"]))}
    hot = max(T, key=lambda t: t["gap"] if rk[t["TEAM"]] <= 12 else -99)
    cold = min(T, key=lambda t: t["gap"] if rk[t["TEAM"]] >= 8 else 99)
    real = min(T, key=lambda t: t["adj"])
    show = {hot["TEAM"], cold["TEAM"], real["TEAM"]}
    pts = [dict(x=t["OPP_FG3_PCT"], y=t["DRTG"], label=t["TEAM"] if t["TEAM"] in show else None, logo=logo_uri(t["TEAM"]), w=abs(t["gap"]) + 1) for t in T]
    call(hot["TEAM"], hot["NAME"], f'#{rk[hot["TEAM"]]} defense · opponents shoot {hot["OPP_FG3_PCT"]:.1f}% from three',
         f'League average is {lg3:.1f}%. That gap is worth {hot["gap"]:.1f} points a game. Part is real defense, part is luck. At an average 3P%, about #{ra[hot["TEAM"]]}.')
    call(cold["TEAM"], cold["NAME"], f'#{rk[cold["TEAM"]]} defense · opponents shoot {cold["OPP_FG3_PCT"]:.1f}% from three',
         f'Opponents are hitting more than average ({lg3:.1f}%), costing {abs(cold["gap"]):.1f} points a game. At an average 3P%, about #{ra[cold["TEAM"]]}.')
    if real["TEAM"] not in (hot["TEAM"], cold["TEAM"]):
        call(real["TEAM"], real["NAME"], f'#{rk[real["TEAM"]]} defense · #{ra[real["TEAM"]]} adjusted',
             f'The sturdiest defense in the league: it still ranks #{ra[real["TEAM"]]} when opponents shoot the league-average from three.')
    take = (f'{hot["TEAM"]} ranks #{rk[hot["TEAM"]]} on defense while opponents shoot just {hot["OPP_FG3_PCT"]:.1f}% from three (league {lg3:.1f}%). '
            f'If opponents shot average they would be about #{ra[hot["TEAM"]]}. {cold["TEAM"]} is the reverse: #{rk[cold["TEAM"]]} now, about #{ra[cold["TEAM"]]}. Some of this gap is real defense, some is luck.')
    svg = scatter_svg(pts, "Opponent 3-point % (lower = tougher defense, or luck)", "Defensive rating (points allowed per 100 · better ↑)", inv_y=True, xref=lg3, yref=lgd,
                      quad=[(95, 30, "start", "OPPONENTS COLD"), (930, 780 - 90, "end", "OPPONENTS HOT")], xfmt="{:g}%", yfmt="{:g}")
    return ("Which defenses are<br>riding opponent shooting?", "Opponent 3P% vs defensive rating · dashed lines = league average", svg, take, f"Stats: ESPN · 2026-27, through {upd}", "def luck")


def ch_defstyle():
    CALLS.clear()
    T = [dict(t) for t in json.load(open("data/teams/2027.json"))["teams"]]
    avg_e = sum(t["OPP_EFG_PCT"] for t in T) / len(T); avg_t = sum(t["OPP_TOV_PCT"] for t in T) / len(T)
    re_ = {t["TEAM"]: i + 1 for i, t in enumerate(sorted(T, key=lambda t: t["OPP_EFG_PCT"]))}
    rt = {t["TEAM"]: i + 1 for i, t in enumerate(sorted(T, key=lambda t: -t["OPP_TOV_PCT"]))}
    rd = {t["TEAM"]: i + 1 for i, t in enumerate(sorted(T, key=lambda t: t["DRTG"]))}
    A = min(T, key=lambda t: t["OPP_EFG_PCT"]); B = max(T, key=lambda t: t["OPP_TOV_PCT"])
    C = min([t for t in T if t["TEAM"] not in (A["TEAM"], B["TEAM"])], key=lambda t: re_[t["TEAM"]] + rt[t["TEAM"]])
    pts = [dict(x=t["OPP_EFG_PCT"], y=t["OPP_TOV_PCT"], label=t["TEAM"] if t["TEAM"] in (A["TEAM"], B["TEAM"], C["TEAM"]) else None, logo=logo_uri(t["TEAM"]), w=10) for t in T]
    call(A["TEAM"], A["NAME"], f'#{rd[A["TEAM"]]} defense · opponents shoot {A["OPP_EFG_PCT"]:.1f}% eFG',
         f'The toughest shots in the league. Opponents shoot {avg_e-A["OPP_EFG_PCT"]:.1f} points below the {avg_e:.1f}% average. This defense wins by making every shot hard.')
    call(B["TEAM"], B["NAME"], f'#{rd[B["TEAM"]]} defense · forces a turnover on {B["OPP_TOV_PCT"]:.1f}% of plays',
         f'Most turnovers forced in the league, against a {avg_t:.1f}% average. This defense wins by taking the ball away before a shot goes up.')
    call(C["TEAM"], C["NAME"], f'#{rd[C["TEAM"]]} defense · #{re_[C["TEAM"]]} in shots, #{rt[C["TEAM"]]} in turnovers',
         'The most balanced elite defense: strong at both contesting shots and forcing mistakes, so opponents have no easy way out.')
    take = (f'{A["TEAM"]} makes shots the hardest (opponents shoot {A["OPP_EFG_PCT"]:.1f}% eFG, #1). {B["TEAM"]} takes the ball away the most ({B["OPP_TOV_PCT"]:.1f}% of plays, #1). '
            f'{C["TEAM"]} does both: #{re_[C["TEAM"]]} in shot defense and #{rt[C["TEAM"]]} in turnovers forced.')
    svg = scatter_svg(pts, "Opponent effective FG% (lower = harder shots)", "Opponent turnover % (higher = more steals and mistakes)", xref=avg_e, yref=avg_t,
                      quad=[(95, 30, "start", "ELITE BOTH WAYS"), (930, 780 - 90, "end", "STRUGGLING BOTH WAYS")], xfmt="{:g}%", yfmt="{:g}%")
    return ("Two ways to build<br>an elite defense", "Making shots hard vs forcing turnovers · dashed lines = league average", svg, take, f"Stats: ESPN · 2026-27, through {upd}", "def style")


def line_svg(series, xt, yt, W=960, H=790, ylo=None):
    """series: list of dict(name,color,pts=[(x,y)...]). Lines with a dot + label at the end of each."""
    L, R, T, B = 98, 150, 20, 66
    xs = [x for s_ in series for x, _ in s_["pts"]]; ys = [y for s_ in series for _, y in s_["pts"]]
    xl, xh = min(xs), max(xs); yl, yh = (min(ys) if ylo is None else ylo), max(ys)
    yp = (yh - yl) * 0.08; yh += yp; yl = max(0, yl - yp) if ylo is None else ylo
    sx = lambda v: L + (v - xl) / ((xh - xl) or 1) * (W - L - R); sy = lambda v: H - B - (v - yl) / ((yh - yl) or 1) * (H - T - B)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter,Helvetica,Arial,sans-serif">']
    for v in nice_ticks(yl, yh):
        o.append(f'<line x1="{L}" y1="{sy(v):.1f}" x2="{W-R}" y2="{sy(v):.1f}" stroke="#ffffff" stroke-opacity=".08"/><text x="{L-12}" y="{sy(v)+7:.1f}" fill="#8995ad" font-size="22" font-weight="600" text-anchor="end">{v:g}</text>')
    for v in nice_ticks(xl, xh):
        o.append(f'<text x="{sx(v):.1f}" y="{H-B+30}" fill="#8995ad" font-size="22" font-weight="600" text-anchor="middle">{v:g}</text>')
    o.append(f'<text x="{(L+W-R)/2:.0f}" y="{H-10}" fill="#8995ad" font-size="22" font-weight="700" text-anchor="middle">{html.escape(xt)}</text>')
    o.append(f'<text transform="translate(26 {(T+H-B)/2:.0f}) rotate(-90)" fill="#8995ad" font-size="22" font-weight="700" text-anchor="middle">{html.escape(yt)}</text>')
    ends = []
    for s_ in series:
        d = " ".join(f'{"M" if i == 0 else "L"}{sx(x):.1f},{sy(y):.1f}' for i, (x, y) in enumerate(s_["pts"]))
        o.append(f'<path d="{d}" fill="none" stroke="{s_["color"]}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round" opacity=".95"/>')
        ends.append([sx(s_["pts"][-1][0]), sy(s_["pts"][-1][1]), s_])
    ly = None
    for e in sorted(ends, key=lambda e: e[1]):               # keep end labels from overlapping
        e.append(e[1] if ly is None or e[1] - ly >= 30 else ly + 30); ly = e[3]
    for cx, cy, s_, ty in ends:
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="12" fill="{s_["color"]}" stroke="#0b1220" stroke-width="3" data-t="{html.escape(s_["name"])}"/>')
        o.append(f'<text x="{cx+22:.1f}" y="{ty+7:.1f}" fill="#fff" font-size="22" font-weight="800" text-anchor="start" stroke="#0b1220" stroke-width="5" paint-order="stroke">{html.escape(s_["name"])}</text>')
    o.append("</svg>")
    return "".join(o)


def ch_rookies():
    CALLS.clear()
    ps = json.load(open("data/player_seasons.json"))["players"]
    cur = max(int(y[0]) for v in ps.values() for y in v[3])
    rows = []
    for pid, v in ps.items():
        if v[2] != cur - 1:
            continue
        try:
            d = json.load(open(f"data/glog/{pid}.json"))
        except OSError:
            continue
        g = [x for x in d["g"] if x[2] == "R" and x[1] == cur]
        pts = [x[d["keys"].index("PTS")] or 0 for x in g]
        if len(pts) >= 12:
            rows.append((sum(pts) / len(pts), v[0], pts))
    rows.sort(reverse=True)
    top = rows[:4]
    PAL = ["#ff7a2f", "#34d399", "#60a5fa", "#f472b6"]
    series = []
    for (avg, name, pts), col in zip(top, PAL):
        roll = [(i + 1, sum(pts[i - 4:i + 1]) / 5) for i in range(4, len(pts))]
        series.append(dict(name=name.split(" ", 1)[-1], color=col, pts=roll, full=name, avg=avg, n=len(pts), last=roll[-1][1], hi=max(r[1] for r in roll)))
    lead = series[0]
    take = (f'{join_names([f"{s_["name"]} ({s_["avg"]:.1f})" for s_ in series])} lead the rookie class in points per game. '
            f'{max(series, key=lambda s_: s_["hi"])["name"]} has had the highest 5-game run at {max(s_["hi"] for s_ in series):.1f} points per game.')
    best = max(series, key=lambda s_: s_["hi"])
    call(lead["name"], lead["full"], f'{lead["avg"]:.1f} PPG', f'Leads all rookies in scoring over {lead["n"]} games. The line is his rolling 5-game average.')
    for s_ in series[1:3]:
        call(s_["name"], s_["full"], f'{s_["avg"]:.1f} PPG', f'{s_["avg"]:.1f} points per game over {s_["n"]} games, with a best 5-game run of {s_["hi"]:.1f}.')
    FUN_CAP["rookies"] = (
        f"The rookie scoring race \U0001F4C8\n\nRolling 5-game scoring average for the top rookies this season:\n\n" +
        "\n".join(f"{i + 1}. {s_['full']}: {s_['avg']:.1f} PPG (best 5-game run {s_['hi']:.1f})" for i, s_ in enumerate(series)) +
        f"\n\nWho wins Rookie of the Year? Tell us below. Stats through {upd}, ESPN. More at newstat.app (link in bio).",
        f"The rookie scoring race \U0001F4C8 {lead['full']} leads at {lead['avg']:.1f} PPG.\n\nnewstat.app", "")
    svg = line_svg(series, "Games played", "Points (5-game average)", ylo=int(min(min(y for _, y in s_["pts"]) for s_ in series) // 5 * 5))
    return ("The rookie<br>scoring race", "Rolling 5-game points per game · top four rookies", svg, take, f"Stats: ESPN · 2026-27, through {upd}", "rookies")


def ch_pies():
    import math
    CALLS.clear()
    ps = json.load(open("data/player_seasons.json"))["players"]
    cur = max(int(y[0]) for v in ps.values() for y in v[3])
    rows = []
    for pid, v in ps.items():
        try:
            d = json.load(open(f"data/glog/{pid}.json"))
        except OSError:
            continue
        k = d["keys"]; ix = {n: k.index(n) for n in ("PTS", "FGM", "FG3M", "FTM")}
        g = [x for x in d["g"] if x[2] == "R" and x[1] == cur]
        if len(g) < 12:
            continue
        sm = lambda n: sum((x[ix[n]] or 0) for x in g)
        t3 = 3 * sm("FG3M"); t2 = 2 * (sm("FGM") - sm("FG3M")); ft = sm("FTM"); tot = t3 + t2 + ft
        if tot:
            rows.append(dict(name=v[0], ppg=sm("PTS") / len(g), n=len(g), sh=[t3 / tot, t2 / tot, ft / tot]))
    avg = [sum(r["sh"][i] for r in rows) / len(rows) for i in range(3)]
    top = sorted(rows, key=lambda r: -r["ppg"])[:4]
    LAB = ["Threes", "Twos", "Free throws"]; COL = ["#ff7a2f", "#60a5fa", "#34d399"]
    W, H = 960, 790
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter,Helvetica,Arial,sans-serif">']
    for i in range(3):
        x = 120 + i * 270
        o.append(f'<rect x="{x}" y="14" width="22" height="22" rx="5" fill="{COL[i]}"/><text x="{x+32}" y="32" fill="#cbd5e1" font-size="22" font-weight="700">{LAB[i]}</text>')
    for n, r in enumerate(top):
        cx = 240 + (n % 2) * 480; cy = 50 + (n // 2) * 370 + 150; R, r0 = 125, 60
        a = -math.pi / 2
        for i, f in enumerate(r["sh"]):
            b = a + f * 2 * math.pi
            big = 1 if f > .5 else 0
            p = lambda ang, rad: (cx + rad * math.cos(ang), cy + rad * math.sin(ang))
            x1, y1 = p(a, R); x2, y2 = p(b, R); x3, y3 = p(b, r0); x4, y4 = p(a, r0)
            o.append(f'<path d="M{x1:.1f},{y1:.1f} A{R},{R} 0 {big} 1 {x2:.1f},{y2:.1f} L{x3:.1f},{y3:.1f} A{r0},{r0} 0 {big} 0 {x4:.1f},{y4:.1f} Z" fill="{COL[i]}" stroke="#0b1220" stroke-width="3"/>')
            if f >= .08:
                m = (a + b) / 2; tx, ty = p(m, (R + r0) / 2)
                o.append(f'<text x="{tx:.1f}" y="{ty+8:.1f}" fill="#0b1220" font-size="22" font-weight="800" text-anchor="middle">{f*100:.0f}%</text>')
            a = b
        nm = {"Victor Wembanyama": "Wemby", "Shai Gilgeous-Alexander": "SGA"}.get(r["name"]) or r["name"].split(" ", 1)[-1]; r["short"] = nm
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r0-3}" fill="#0b1220" data-t="{html.escape(r["name"])}"/>')
        o.append(f'<text x="{cx}" y="{cy+8}" fill="#fff" font-size="{26 if len(nm) <= 6 else 22 if len(nm) <= 9 else 16}" font-weight="800" text-anchor="middle" stroke="#0b1220" stroke-width="4" paint-order="stroke">{html.escape(nm)}</text>')
        o_ = sorted(range(3), key=lambda i: -r["sh"][i])
        r["st"] = o_[0]; r["wk"] = o_[2]; r["both"] = (r["sh"][o_[0]] - r["sh"][o_[1]]) < .04
        r["top"] = [o_[0], o_[1]] if r["both"] else [o_[0]]
        o.append(f'<text x="{cx}" y="{cy+R+34}" fill="#fff" font-size="23" font-weight="800" text-anchor="middle">{r["ppg"]:.1f} PPG</text>')
        t1 = ' <tspan fill="#cbd5e1">+</tspan> '.join(f'<tspan fill="{COL[i]}">{LAB[i].lower()}</tspan>' for i in r["top"])
        o.append(f'<text x="{cx}" y="{cy+R+62}" fill="#cbd5e1" font-size="20" font-weight="700" text-anchor="middle">{"Balanced" if r["both"] else "Mostly"}: {t1}</text>')
        o.append(f'<text x="{cx}" y="{cy+R+86}" fill="#cbd5e1" font-size="20" font-weight="700" text-anchor="middle">Smallest share: <tspan fill="{COL[r["wk"]]}">{LAB[r["wk"]].lower()}</tspan></text>')
    o.append("</svg>")
    def desc(r):
        return " and ".join(f'{LAB[i].lower()} ({r["sh"][i]*100:.0f}%)' for i in r["top"])
    for r in top[:3]:
        call(r["short"], r["name"], ("Balanced scorer" if r["both"] else "Mostly " + LAB[r["st"]].lower()), f'{desc(r)} are the biggest sources of his points. League average: {avg[0]*100:.0f}% threes, {avg[1]*100:.0f}% twos, {avg[2]*100:.0f}% free throws.')
    take = "Every scorer builds points differently: " + "; ".join(f'{r["short"]} gets most from {desc(r)}' for r in top[:3]) + "."
    FUN_CAP["pies"] = (
        "Where do the points come from? \U0001F967\n\nShare of points from threes, twos and free throws for the top scorers this season:\n\n" +
        "\n".join(f"{r['name']} ({r['ppg']:.1f} PPG): {'balanced between' if r['both'] else 'mostly'} {desc(r)}" for r in top) +
        f"\n\nLeague average: {avg[0]*100:.0f}% threes, {avg[1]*100:.0f}% twos, {avg[2]*100:.0f}% free throws.\n\nWhose scoring recipe is your favorite? \U0001F447 Stats through {upd}, ESPN. More at newstat.app (link in bio).",
        f"Where the points come from \U0001F967 Four top scorers, four different recipes.\n\nnewstat.app", "")
    return ("Where the points<br>come from", "Share of points: threes, twos, free throws · top 4 scorers", "".join(o), take, f"Stats: ESPN · 2026-27 regular season, through {upd}", "pies")


def ch_hustle():
    CALLS.clear()
    A = json.load(open("data/adv/2027.json")); ci = {c: i for i, c in enumerate(A["cols"])}
    g_ = lambda a, k: a[ci[k]] or 0
    # (label, color, weight, per-game value)   Blocks are already inside contested shots, and steals are a kind of deflection, so each is counted once.
    comps = [("Steals + deflections", "#38bdf8", 1, lambda q, a: q["STL"] + g_(a, "DEFLECTIONS")),
             ("Contested shots + blocks", "#fb7185", 1, lambda q, a: g_(a, "CONTESTED")),
             ("Loose balls", "#34d399", 1, lambda q, a: g_(a, "LOOSE_BALLS")),
             ("Box outs", "#a3e635", 1, lambda q, a: g_(a, "BOX_OUTS")),
             ("Screen assists", "#e5e7eb", 1, lambda q, a: g_(a, "SCREEN_AST")),
             ("Charges (half weight)", "#f472b6", .5, lambda q, a: g_(a, "CHARGES"))]
    def grp(q):   # three size groups: ESPN's "F" mixes wings and big men, so forwards who rebound like centers go with the bigs
        if q["POS"] == "C" or (q["POS"] == "F" and q.get("REB40", 0) >= 9): return "bigs"
        return "guards" if q["POS"] == "G" else "forwards"
    pool = []
    for q in qual:
        a = A["p"].get(str(q["ID"]))
        if not a: continue
        pool.append((q, grp(q), [f(q, a) for _, _, _, f in comps]))   # per-game averages
    import statistics as stt
    ms = {}
    for gname in {p[1] for p in pool}:
        cols = [[v[i] for _, gg, v in pool if gg == gname] for i in range(len(comps))]
        ms[gname] = [(stt.mean(c), stt.pstdev(c) or 1) for c in cols]
    W_ = sum(c[2] for c in comps)
    rows = []
    for q, gname, v in pool:
        z = [max(-2.5, min(2.5, (v[i] - ms[gname][i][0]) / ms[gname][i][1])) for i in range(len(comps))]   # how far above his group's average, in standard deviations (capped), so the size of the gap counts
        sc = [50 + 20 * zz for zz in z]
        parts = [sc[i] * comps[i][2] / W_ for i in range(len(comps))]
        rows.append((sum(parts), parts, q, gname))
    rows.sort(key=lambda r: -r[0]); top = rows[:10]
    W, H = 960, 790; lx, bw = 250, 540; mx = max(100, top[0][0])
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter,Helvetica,Arial,sans-serif">']
    xo, yo = 0, 4
    for lab, col, w_, _ in comps:
        if xo + 26 + len(lab) * 11 > W and yo == 4: xo, yo = 0, 34
        o.append(f'<rect x="{xo}" y="{yo}" width="18" height="18" rx="4" fill="{col}"/><text x="{xo+26}" y="{yo+16}" fill="#e9eef7" font-size="20" font-weight="700">{lab}</text>')
        xo += 26 + len(lab) * 11 + 22
    rh = 66
    for i, (tot, parts, q, gname) in enumerate(top):
        y = 74 + i * rh
        o.append(f'<text x="0" y="{y+40}" fill="#8995ad" font-size="30" font-weight="900">{i+1}</text>')
        o.append(f'<text x="{lx-14}" y="{y+26}" fill="#e9eef7" font-size="{26 if len(last(q)) < 11 else 22}" font-weight="800" text-anchor="end">{html.escape(last(q))}</text><text x="{lx-14}" y="{y+50}" fill="#8995ad" font-size="19" font-weight="600" text-anchor="end">{html.escape(q["TEAM"])} · {gname[:-1] if gname != "bigs" else "big"}</text>')
        x = lx
        for (lab, col, w_, _), pv in zip(comps, parts):
            w = bw * pv / mx
            if w > 0: o.append(f'<rect x="{x:.1f}" y="{y+8}" width="{w:.1f}" height="44" fill="{col}"/>')
            x += w
        o.append(f'<text x="{x+12:.0f}" y="{y+40}" fill="#34d399" font-size="34" font-weight="900">{tot:.0f}</text>')
    ax = lx + bw * 50 / mx
    o.append(f'<line x1="{ax:.0f}" x2="{ax:.0f}" y1="64" y2="{74+10*rh}" stroke="#e9eef7" stroke-width="3" stroke-dasharray="6 6"/><text x="{ax+8:.0f}" y="{74+10*rh+22}" fill="#e9eef7" font-size="20" font-weight="700">50 = average for his size group</text>')
    o.append("</svg>")
    w1 = top[0]
    pc = {}
    for r in top: pc[r[3]] = pc.get(r[3], 0) + 1
    take = (f'{last(w1[2])} scores {w1[0]:.0f}: how far above his size group he is across six hustle categories, per game. '
            f'Compared by guards, forwards and bigs, so size does not decide it. Top 10: ' + ", ".join(f'{v} {k[:-1] if v == 1 else k}' for k, v in sorted(pc.items(), key=lambda z: -z[1])) + ".")
    return ("Who is the biggest<br>hustle player?", "Hustle Index, per game, vs. his size group (50 = average)", "".join(o), take, f"Stats: NBA.com tracking, ESPN · 2026-27, through {upd}", "hustle")


CHARTS = [ch_teams, ch_usage, ch_playmakers, ch_luck, ch_bench, ch_age, ch_defstyle, ch_rookies, ch_pies, ch_hustle]


# ---------------- fun / in-depth posts ----------------
FUN_CAP = {}
prev = {}
try:
    prev = {str(p["ID"]): p for p in json.load(open("data/2026.json"))["players"]}
except Exception:
    pass


def rows_html(rows):
    out = []
    for i, r in enumerate(rows):
        hl = ' style="background:rgba(255,122,47,.22);outline:3px solid #ff7a2f"' if len(r) > 4 and r[4] else ""
        out.append(f'<div class=row{hl}><div class=rk>{r[5] if len(r) > 5 else i+1}</div><div class=nm><b>{html.escape(r[0])}</b><span>{html.escape(r[1])}</span></div>'
                   f'<div class=v>{r[2]}<small>{html.escape(r[3])}</small></div></div>')
    return '<div style="width:960px">' + "".join(out) + "</div>"


def fn_risers():
    pool = []
    for p in qual:
        q = prev.get(str(p["ID"]))
        if q and q["GP"] >= 30 and q["MIN"] >= 15:
            pool.append((p["PTS"] - q["PTS"], p, q))
    pool.sort(key=lambda x: -x[0])
    up, down = pool[:8], pool[-1]
    rows = [(p["PLAYER"], f'{p["TEAM"]} · {q["PTS"]:.1f} → {p["PTS"]:.1f} PPG', f"{d:+.1f}", "points per game vs last season") for d, p, q in up]
    take = (f'{up[0][1]["PLAYER"]} is up {up[0][0]:.1f} points per game on last season, the biggest jump in the league. '
            f'On the other side, {down[1]["PLAYER"]} is down {abs(down[0]):.1f}.')
    FUN_CAP["risers"] = (
        f"Who has jumped the most this season? \U0001F4C8\n\nBiggest scoring jumps vs last season:\n\n" + "\n".join(f"{i+1}. {r[0]} {r[2]} ({r[1].split(' · ')[1]})" for i, r in enumerate(rows[:5])) +
        f"\n\n{take}\n\nWho's your breakout player? Tell us below. Stats through {upd}, ESPN. More at newstat.app (link in bio).",
        "Biggest scoring jumps vs last season \U0001F4C8\n\n" + "\n".join(f"{i+1}. {r[0].split(' ', 1)[-1]} {r[2]}" for i, r in enumerate(rows[:3])) + "\n\nnewstat.app", "")
    return ("Biggest scoring<br>jumps this season", "Points per game, 2026-27 vs 2025-26 · min 30 games last year", rows_html(rows), take, f"Stats: ESPN · through {upd}", "risers")


def fn_twins():
    pool = [p for p in players if p["GP"] >= max(5, 0.6 * maxgp) and p["MIN"] >= 22 and all(isinstance(p.get(k), (int, float)) for k in ("PTS40", "REB40", "AST40", "TS_PCT", "USG_PCT", "FG3A", "STL", "BLK"))]
    keys = ("PTS40", "REB40", "AST40", "TS_PCT", "USG_PCT", "FG3A", "STL", "BLK")
    import math
    sd = {k: (sum((p[k] - sum(q[k] for q in pool) / len(pool)) ** 2 for p in pool) / len(pool)) ** 0.5 or 1 for k in keys}
    pairs = []
    for i, a in enumerate(pool):
        for b in pool[i + 1:]:
            if a["TEAM"] == b["TEAM"]:
                continue
            d = math.sqrt(sum(((a[k] - b[k]) / sd[k]) ** 2 for k in keys))
            pairs.append((d, a, b))
    pairs.sort(key=lambda x: x[0])
    d, a, b = pairs[datetime.now(timezone.utc).date().toordinal() % 6]
    stats = [("Points / 36", "PTS40", "{:.1f}"), ("Rebounds / 36", "REB40", "{:.1f}"), ("Assists / 36", "AST40", "{:.1f}"), ("True shooting %", "TS_PCT", "{:.1f}%"),
             ("Usage %", "USG_PCT", "{:.1f}%"), ("3PA / game", "FG3A", "{:.1f}"), ("Steals / game", "STL", "{:.1f}"), ("Blocks / game", "BLK", "{:.1f}")]
    rows = "".join(f'<div style="display:grid;grid-template-columns:1fr 300px 1fr;align-items:center;height:78px;border-bottom:1px solid rgba(255,255,255,.08)">'
                   f'<div style="text-align:right;font-size:40px;font-weight:900;color:#fff">{f.format(a[k])}</div><div style="text-align:center;color:#8995ad;font-size:23px;font-weight:700">{lab}</div>'
                   f'<div style="font-size:40px;font-weight:900;color:#fff">{f.format(b[k])}</div></div>' for lab, k, f in stats)
    head = (f'<div style="display:grid;grid-template-columns:1fr 300px 1fr;align-items:center;height:140px">'
            f'<div style="text-align:right"><div style="font-size:42px;font-weight:900;color:#ff7a2f">{html.escape(a["PLAYER"])}</div><div style="font-size:24px;color:#8995ad;font-weight:600">{a["TEAM"]} · {a["MIN"]:.0f} MPG</div></div>'
            f'<div style="text-align:center;font-size:48px;font-weight:900;color:#8995ad">≈</div>'
            f'<div><div style="font-size:42px;font-weight:900;color:#ff7a2f">{html.escape(b["PLAYER"])}</div><div style="font-size:24px;color:#8995ad;font-weight:600">{b["TEAM"]} · {b["MIN"]:.0f} MPG</div></div></div>')
    body = f'<div style="width:960px">{head}{rows}</div>'
    take = f'{a["PLAYER"]} and {b["PLAYER"]} have nearly identical production once you adjust for minutes, even though they play for different teams. Would you have guessed it?'
    FUN_CAP["twins"] = (
        f"Statistical twins \U0001F46F\n\n{a['PLAYER']} ({a['TEAM']}) and {b['PLAYER']} ({b['TEAM']}) are almost the same player on paper this season: {a['PTS40']:.1f} vs {b['PTS40']:.1f} points per 36, {a['REB40']:.1f} vs {b['REB40']:.1f} rebounds, {a['AST40']:.1f} vs {b['AST40']:.1f} assists, {a['TS_PCT']:.0f}% vs {b['TS_PCT']:.0f}% true shooting.\n\nWe matched all {len(pool)} players with 22+ MPG on 8 stats. Who is your favorite twin pair? \U0001F447\n\nStats through {upd}, ESPN. More at newstat.app (link in bio).",
        f"Statistical twins \U0001F46F\n\n{a['PLAYER']} ≈ {b['PLAYER']}\n\nSame production, different teams. newstat.app", "")
    return ("Statistical twins:<br>who is the same player?", f"Closest match in the league across 8 per-minute stats · min 22 MPG", body, take, f"Stats: ESPN · through {upd}", "twins")


def fn_mystery():
    cand = sorted([p for p in qual if p["MIN"] >= 25], key=lambda p: -p["PER"])[:25]
    p = cand[datetime.now(timezone.utc).date().toordinal() % len(cand)]
    tiles = [("PPG", f'{p["PTS"]:.1f}'), ("RPG", f'{p["REB"]:.1f}'), ("APG", f'{p["AST"]:.1f}'), ("TS%", f'{p["TS_PCT"]:.1f}'), ("3P%", f'{p["FG3_PCT"]:.1f}' if isinstance(p.get("FG3_PCT"), (int, float)) else "–"), ("MPG", f'{p["MIN"]:.1f}')]
    tiles_html = "".join(f'<div style="background:rgba(255,255,255,.07);border-radius:24px;padding:26px 10px;text-align:center"><div style="font-size:72px;font-weight:900;color:#fff;line-height:1">{v}</div><div style="color:#8995ad;font-size:26px;font-weight:700;margin-top:6px">{l}</div></div>' for l, v in tiles)
    pos = {"G": "Guard", "F": "Forward", "C": "Center"}.get(p.get("POS"), "Player")
    hints = [f'Age {p["AGE"]:.0f}' if p.get("AGE") else None, f'Position: {pos}', f'Drafted {p["DRAFT"]}' if p.get("DRAFT") else None, f'Plays in the {"East" if p["TEAM"] in EAST else "West"}']
    hints_html = "".join(f'<div style="background:rgba(255,122,47,.16);border:2px solid #ff7a2f;border-radius:999px;padding:10px 24px;font-size:28px;font-weight:800;color:#fff">{html.escape(h)}</div>' for h in hints if h)
    body = (f'<div style="width:960px"><div style="font-size:150px;font-weight:900;color:#ff7a2f;text-align:center;line-height:1;margin:6px 0 10px">?</div>'
            f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px">{tiles_html}</div>'
            f'<div style="display:flex;flex-wrap:wrap;gap:12px;justify-content:center;margin-top:30px">{hints_html}</div></div>')
    take = "Drop your guess in the comments. Post the answer as a reply tomorrow."
    FUN_CAP["mystery"] = (
        f"Guess the player \U0001F575️\n\n{p['PTS']:.1f} PPG, {p['REB']:.1f} RPG, {p['AST']:.1f} APG on {p['TS_PCT']:.0f}% true shooting this season.\n\nWho is it? Drop your guess below \U0001F447 (answer in the comments tomorrow).\n\nStats through {upd}, ESPN. More at newstat.app (link in bio).",
        f"Guess the player \U0001F575️\n\n{p['PTS']:.1f} / {p['REB']:.1f} / {p['AST']:.1f} on {p['TS_PCT']:.0f}% TS. Who is it?\n\nnewstat.app", p["PLAYER"])
    return ("Guess the player:<br>who has this line?", "2026-27 season so far · one of the top 25 by PER", body, take, f"Stats: ESPN · through {upd}", "mystery")


EAST = {"ATL", "BOS", "BKN", "CHA", "CHI", "CLE", "DET", "IND", "MIA", "MIL", "NY", "NYK", "ORL", "PHI", "TOR", "WSH", "WAS"}


def fn_five():
    pool = [p for p in players if p["GP"] >= max(5, 0.6 * maxgp) and p["MIN"] >= 25 and isinstance(p.get("PER"), (int, float))]
    pick = []
    for pos, n in (("G", 2), ("F", 2), ("C", 1)):
        pick += sorted([p for p in pool if p.get("POS") == pos], key=lambda p: -p["PER"])[:n]
    rows = [(p["PLAYER"], f'{p["TEAM"]} · {p["PTS"]:.1f} pts · {p["REB"]:.1f} reb · {p["AST"]:.1f} ast', f'{p["PER"]:.1f}', "PER") for p in pick]
    tp = sum(p["PTS"] for p in pick); tr = sum(p["REB"] for p in pick); ta = sum(p["AST"] for p in pick)
    take = f'This lineup would average {tp:.0f} points, {tr:.0f} rebounds and {ta:.0f} assists per game. How many teams are represented? {len({p["TEAM"] for p in pick})} of 5 different.'
    FUN_CAP["five"] = (
        "The All-Stat Five so far this season \U0001F3C6\n\nBest player by PER at each spot:\n\n" + "\n".join(f"{p['PLAYER']} ({p['TEAM']}) PER {p['PER']:.1f}" for p in pick) +
        f"\n\n{take}\n\nWho would you swap out? \U0001F447 Stats through {upd}, ESPN. More at newstat.app (link in bio).",
        "The All-Stat Five \U0001F3C6\n\n" + "\n".join(p["PLAYER"] for p in pick) + "\n\nBest PER at each spot. newstat.app", "")
    return ("The All-Stat Five<br>so far this season", "Best PER at each spot · min 25 MPG · 2 guards, 2 forwards, 1 center", rows_html(rows), take, f"Stats: ESPN · through {upd}", "five")


TEAM_NAMES = ["1st", "2nd", "3rd"]


def fn_team(k):
    pool = [p for p in players if p["GP"] >= max(5, 0.6 * maxgp) and p["MIN"] >= 25 and isinstance(p.get("PER"), (int, float))]
    pick = []
    for pos, n in (("G", 2), ("F", 2), ("C", 1)):
        pick += sorted([p for p in pool if p.get("POS") == pos], key=lambda p: -p["PER"])[k * n:(k + 1) * n]
    order = {"G": 0, "F": 1, "C": 2}
    pick.sort(key=lambda p: order[p["POS"]])
    posn = {"G": "GUARD", "F": "FORWARD", "C": "CENTER"}
    cards = "".join(
        f'<div style="display:grid;grid-template-columns:150px 1fr auto;align-items:center;gap:14px;height:132px;margin-bottom:12px;border-radius:24px;background:rgba(255,255,255,.07);padding:0 28px">'
        f'<div style="font-size:22px;font-weight:900;color:#ff7a2f;letter-spacing:.04em">{posn[p["POS"]]}</div>'
        f'<div><div style="font-size:42px;font-weight:900;color:#fff;white-space:nowrap">{html.escape(p["PLAYER"])}</div>'
        f'<div style="font-size:25px;color:#8995ad;font-weight:600;margin-top:4px">{p["TEAM"]} · {p["PTS"]:.1f} pts · {p["REB"]:.1f} reb · {p["AST"]:.1f} ast · {p["TS_PCT"]:.0f}% TS</div></div>'
        f'<div style="text-align:right"><div style="font-size:52px;font-weight:900;color:#34d399;line-height:1">{p["PER"]:.1f}</div><div style="font-size:18px;color:#8995ad;font-weight:700">PER</div></div></div>' for p in pick)
    tp = sum(p["PTS"] for p in pick); tr = sum(p["REB"] for p in pick); ta = sum(p["AST"] for p in pick); avg = sum(p["PER"] for p in pick) / 5
    teams = len({p["TEAM"] for p in pick})
    take = f'This five averages {tp:.0f} points, {tr:.0f} rebounds and {ta:.0f} assists a night, with an average PER of {avg:.1f} (league average is 15). They come from {teams} different teams.'
    nm = TEAM_NAMES[k]
    FUN_CAP[f"team{k}"] = (
        f"The {nm} All-Stat Team \U0001F3C0\n\nBest PER at each spot, picks #{k*2+1}-{k*2+2} at guard and forward, #{k+1} at center:\n\n" + "\n".join(f"{p['PLAYER']} ({p['TEAM']}) PER {p['PER']:.1f}" for p in pick) +
        f"\n\n{take}\n\nWho's on this team that shouldn't be? Who got snubbed? \U0001F447 Stats through {upd}, ESPN. More at newstat.app (link in bio).",
        f"{nm} All-Stat Team \U0001F3C0\n\n" + "\n".join(p["PLAYER"] for p in pick) + "\n\nRanked by PER. newstat.app", "")
    return (f"The {nm} All-Stat<br>Team so far", "Best PER at each spot · min 25 MPG · 2 guards, 2 forwards, 1 center", f'<div style="width:960px;padding-top:4px">{cards}</div>', take, f"Stats: ESPN · through {upd}", f"team{k}")


def fn_lebron():
    """LeBron's current 3-point stretch vs his career (from data/glog)."""
    import datetime as _d
    d = json.load(open("data/glog/1966.json")); K = d["keys"]; ix = {k: i for i, k in enumerate(K)}
    g = [x for x in d["g"] if x[2] == "R"]
    N = 5
    def pct(w):
        a_ = sum(x[ix["FG3A"]] for x in w)
        return sum(x[ix["FG3M"]] for x in w) / a_ * 100 if a_ else None
    ordn_ = lambda n: f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
    fd = lambda x: _d.date.fromisoformat(x).strftime("%b %-d, %Y")
    cur = pct(g[-N:]); career = pct(g); yr = g[-1][1]; season = pct([x for x in g if x[1] == yr])
    wins = sorted(((pct(g[a:a + N]), a) for a in range(len(g) - N)
                   if g[a][1] == g[a + N - 1][1] and sum(x[ix["FG3A"]] for x in g[a:a + N]) >= 2 * N), reverse=True)
    picks = []
    for v, a in wins:
        if a > len(g) - 2 * N:
            continue
        if all(abs(a - b) >= N for _, b in picks):
            picks.append((v, a))
    rank = 1 + sum(1 for v, _ in picks if v > cur)
    bv, ba = picks[0]
    m3 = sum(x[ix["FG3M"]] for x in g[-N:]); a3 = sum(x[ix["FG3A"]] for x in g[-N:]); ts_ = None
    through = fd(g[-1][0])
    take = (f"LeBron has hit {m3:.0f} of his last {a3:.0f} threes ({cur:.1f}%), against {career:.1f}% for his career. "
            f"That's the {ordn_(rank)}-best {N}-game 3-point stretch of his {len({x[1] for x in g})}-season career.") if rank > 1 else (
            f"LeBron has hit {m3:.0f} of his last {a3:.0f} threes ({cur:.1f}%), the best {N}-game 3-point stretch of his career (career: {career:.1f}%).")
    FUN_CAP["lebron"] = (
        f"Is this LeBron's greatest shooting stretch? \U0001F525\n\nLast {N} games from three: {m3:.0f}-for-{a3:.0f} ({cur:.1f}%).\n\n"
        f"Career: {career:.1f}%\nThis season: {season:.1f}%\nBest {N}-game stretch ever: {bv:.1f}% ({fd(g[ba][0])} – {fd(g[ba + N - 1][0])})\n\n"
        f"That's the {ordn_(rank)}-best {N}-game 3-point stretch of his career.\n\nIs it the best he's ever looked? Tell us below. Stats through {through}, ESPN. Build your own at newstat.app (Stretches tab, link in bio).",
        f"LeBron's last {N} games from three: {m3:.0f}-for-{a3:.0f} ({cur:.1f}%) \U0001F525 {ordn_(rank)}-best {N}-game 3-point stretch of his career.\n\nnewstat.app", "")
    def card(x):
        m, at = x[ix["FG3M"]], x[ix["FG3A"]]
        return (f'<div style="flex:1;min-width:0;border-radius:18px;background:rgba(255,255,255,.07);padding:14px 6px;text-align:center">'
                f'<div style="font-size:19px;color:#8995ad;font-weight:700">{_d.date.fromisoformat(x[0]).strftime("%b %-d")}</div>'
                f'<div style="font-size:19px;color:#8995ad;font-weight:700">{x[4]} {html.escape(str(x[3]))}</div>'
                f'<div style="font-size:48px;font-weight:900;color:#fff;margin-top:6px">{m:.0f}-{at:.0f}</div>'
                f'<div style="font-size:19px;color:#8995ad;font-weight:700">3PT</div>'
                f'<div style="height:8px;border-radius:4px;background:rgba(255,255,255,.1);margin:8px 14px 0"><div style="height:8px;border-radius:4px;background:#34d399;width:{m / at * 100 if at else 0:.0f}%"></div></div>'
                f'<div style="font-size:34px;font-weight:900;color:#ff7a2f;margin-top:8px">{x[ix["PTS"]]:.0f}</div><div style="font-size:17px;color:#8995ad;font-weight:700">PTS</div></div>')
    hero = (f'<div style="display:flex;align-items:center;height:180px;gap:36px">'
            f'<div style="font-size:140px;font-weight:900;line-height:1;color:#34d399">{cur:.1f}<span style="font-size:70px">%</span></div>'
            f'<div style="font-size:30px;line-height:1.3;font-weight:700;color:#d6deee">from three over his<br>last {N} games<div style="margin-top:10px;font-size:26px;color:#8995ad">{m3:.0f}-for-{a3:.0f}</div></div></div>')
    strip = f'<div style="display:flex;gap:10px;margin:4px 0 20px">{"".join(card(x) for x in g[-N:])}</div>'
    def stat(lab, val, sub, hot=False):
        return (f'<div style="flex:1;min-width:0;border-radius:18px;padding:22px 20px;background:{"rgba(255,122,47,.18)" if hot else "rgba(255,255,255,.07)"};{"outline:3px solid #ff7a2f;" if hot else ""}">'
                f'<div style="font-size:21px;color:#8995ad;font-weight:700">{lab}</div><div style="font-size:60px;font-weight:900;color:#fff;line-height:1.15">{val}</div>'
                f'<div style="font-size:19px;color:#8995ad;font-weight:600;line-height:1.25">{sub}</div></div>')
    cards = ('<div style="display:flex;gap:10px">' + stat(f"Last {N} games", f"{cur:.1f}%", f"{fd(g[-N][0])} – {fd(g[-1][0])}", True) +
             stat("Career average", f"{career:.1f}%", f"{cur - career:+.1f} pts vs career") + stat(f"{yr - 1}-{str(yr)[2:]} season", f"{season:.1f}%", f"{len([x for x in g if x[1] == yr])} games") +
             stat(f"Best {N}-game stretch", f"{bv:.1f}%", f"{fd(g[ba][0])} – {fd(g[ba + N - 1][0])}") + "</div>")
    def bar(lab, v, col, hot=False):
        return (f'<div style="display:flex;align-items:center;height:64px;margin-bottom:10px"><div style="width:230px;font-size:26px;font-weight:800;color:{"#fff" if hot else "#8995ad"}">{lab}</div>'
                f'<div style="flex:1;height:44px;border-radius:12px;background:rgba(255,255,255,.07);position:relative"><div style="height:44px;border-radius:12px;background:{col};width:{v / 80 * 100:.1f}%"></div></div>'
                f'<div style="width:130px;text-align:right;font-size:36px;font-weight:900;color:{"#fff" if hot else "#8995ad"}">{v:.1f}%</div></div>')
    bars = ('<div style="margin-top:34px">' + bar("Last 5 games", cur, "#34d399", True) + bar("Best ever", bv, "#8da2c0") +
            bar(f"{yr - 1}-{str(yr)[2:]} season", season, "#8da2c0") + bar("Career", career, "#8da2c0") + "</div>")
    body = '<div style="width:960px">' + hero + '<div style="height:26px"></div>' + cards + bars + "</div>"
    return ("LeBron's greatest<br>shooting stretch?", f"Is this his best {N}-game 3-point run ever? Regular season 3P%", body, take, f"Stats: ESPN · through {through}", "lebron")

def fn_drop():
    """Defensive rating ranked top to bottom (static: 8 rows + two-player panel; the video scrolls the full list)."""
    pool = sorted([p for p in qual if p.get("DRTG") and p.get("ORTG") and p["GP"] >= 12 and p["MIN"] >= 20], key=lambda p: p["DRTG"])
    n = len(pool)
    drk = {id(p): i + 1 for i, p in enumerate(pool)}
    ork = {id(p): i + 1 for i, p in enumerate(sorted(pool, key=lambda p: -p["ORTG"]))}
    A = min((p for p in pool if drk[id(p)] > n * .7), key=lambda p: ork[id(p)])          # elite offense, weaker defense
    B = min((p for p in pool if ork[id(p)] > n * .6 and p is not A), key=lambda p: drk[id(p)])   # elite defense, quieter offense
    ia, ib = drk[id(A)] - 1, drk[id(B)] - 1
    lo, hi = pool[0]["DRTG"], pool[-1]["DRTG"]
    def col(i):
        f = i / (n - 1)
        return f"#{int(52 + 196 * f):02x}{int(211 - 98 * f):02x}{int(153 - 40 * f):02x}"
    def row(i, h, fs, hot=False, full=False):
        p = pool[i]; c = col(i); w = max((hi - p["DRTG"]) / (hi - lo) * 100, 3)
        bg = "background:rgba(255,122,47,.20);outline:3px solid #ff7a2f;" if hot else "background:rgba(255,255,255,.05);"
        who = "A" if p is A else "B" if p is B else ""
        at = f' data-hot="{who}" data-name="{html.escape(last(p))}" data-c="Defense #{i + 1} · Offense #{ork[id(p)]}" data-d="{p["DRTG"]:.1f} defensive rating · {p["ORTG"]:.1f} offensive rating"' if (full and who) else ""
        return (f'<div class=dr{at} style="display:flex;align-items:center;height:{h}px;margin-bottom:{6 if h > 56 else 4}px;border-radius:14px;padding:0 14px;{bg}">'
                f'<div style="width:78px;font-size:{fs-4}px;font-weight:800;color:#8995ad">#{i + 1}</div>'
                f'<div style="width:290px;min-width:0"><div style="font-size:{fs}px;font-weight:800;color:#fff;white-space:nowrap">{html.escape(last(p))}</div>'
                f'<div style="font-size:15px;font-weight:600;color:#8995ad">{p["TEAM"]}</div></div>'
                f'<div style="flex:1;height:{h - 26}px;border-radius:10px;background:rgba(255,255,255,.06)"><div style="height:100%;border-radius:10px;width:{w:.1f}%;background:linear-gradient(90deg,{c},{c}aa);box-shadow:0 0 14px {c}66"></div></div>'
                f'<div style="width:96px;text-align:right;font-size:{fs + 2}px;font-weight:900;color:{c}">{p["DRTG"]:.1f}</div></div>')
    keep = {0, 1, n - 1, ia, ib, int(n * .25), int(n * .5), int(n * .75)}
    idx = sorted(keep)
    while len(idx) > 8:
        idx.pop(min((i for i in range(1, len(idx) - 1) if idx[i] not in (ia, ib)), key=lambda i: idx[i + 1] - idx[i - 1]))
    st = "".join(row(i, 70, 26, i in (ia, ib)) for i in idx)
    def card(p, tag):
        o_, d_ = ork[id(p)], drk[id(p)]
        def bar(lab, rk, c):
            pc = (1 - (rk - 1) / (n - 1)) * 100
            return (f'<div style="display:flex;align-items:center;margin-top:12px"><div style="width:96px;font-size:19px;font-weight:700;color:#8995ad">{lab}</div>'
                    f'<div style="flex:1;height:22px;border-radius:7px;background:rgba(255,255,255,.07)"><div style="height:22px;border-radius:7px;width:{max(pc, 3):.0f}%;background:{c}"></div></div>'
                    f'<div style="width:70px;text-align:right;font-size:21px;font-weight:900;color:{c}">#{rk}</div></div>')
        return (f'<div style="flex:1;border-radius:18px;background:rgba(255,255,255,.07);padding:16px 20px 20px"><div style="display:flex;justify-content:space-between;align-items:baseline">'
                f'<div style="font-size:30px;font-weight:900;color:#fff">{html.escape(last(p))}</div><div style="font-size:17px;font-weight:700;color:#8995ad">{p["TEAM"]} · {p["PTS"]:.1f} PPG</div></div>'
                + bar("Offense", o_, "#ff7a2f") + bar("Defense", d_, "#34d399") + "</div>")
    panel = ('<div style="margin-top:22px"><div style="font-size:21px;font-weight:800;color:#8995ad;margin-bottom:8px;letter-spacing:.04em">TWO PLAYERS, TWO WORLDS (RANK AMONG %d)</div>' % n +
             f'<div style="display:flex;gap:12px">{card(A, "A")}{card(B, "B")}</div></div>')
    full = "".join(row(i, 52, 22, i in (ia, ib), True) for i in range(n))
    body = ('<div style="width:960px"><div id=st>' + st + panel + '</div>'
            f'<div id=fullw data-top="{html.escape(last(pool[0]))}" data-bot="{html.escape(last(pool[-1]))}" data-bc="{pool[-1]["DRTG"]:.1f} defensive rating" style="display:none;width:960px;height:790px;overflow:hidden;position:relative">'
            f'<div id=fin style="position:absolute;left:0;top:0;width:960px">{full}</div></div></div>')
    take = (f'{last(A)} ranks #{ork[id(A)]} in offensive rating but #{ia + 1} in defensive rating. '
            f'{last(B)} is the flip side: #{ib + 1} on defense, #{ork[id(B)]} on offense. Same league, opposite games.')
    top1 = pool[0]
    FUN_CAP["drop"] = (
        f"Defense, from the top all the way down \U0001F4C9\n\nDefensive rating (lower is better), #1 to #{n}:\n\n#1 {top1['PLAYER']} ({top1['DRTG']:.1f})\n#{ib + 1} {B['PLAYER']} ({B['DRTG']:.1f}, #{ork[id(B)]} on offense)\n#{ia + 1} {A['PLAYER']} ({A['DRTG']:.1f}, #{ork[id(A)]} on offense)\n#{n} {pool[-1]['PLAYER']} ({pool[-1]['DRTG']:.1f})\n\n"
        f"{last(A)} is an offensive force. {last(B)} makes his mark on the other end. Which one would you rather have? \U0001F447 Stats through {upd}, ESPN ({n} players, 20+ MPG). More at newstat.app (link in bio).",
        f"Defense, from #1 all the way down \U0001F4C9 {last(A)} is #{ork[id(A)]} on offense, {last(B)} is #{ib + 1} on defense.\n\nnewstat.app", "")
    return ("Defense: from the top<br>all the way down", f"Defensive rating, lower is better · {n} players · 2026-27", body, take, f"Stats: ESPN · min 20 MPG · through {upd}", "drop")

FUN = [fn_risers, fn_twins, fn_mystery, fn_five, fn_lebron, fn_drop]
FUN_KEYS = ("risers", "twins", "mystery", "five", "lebron", "rookies", "pies", "drop", "team0", "team1", "team2")

PALETTES = [
    ("#ff7a2f", "255,122,47", "#0b1220", "#142241"),
    ("#22d3ee", "34,211,238", "#061a22", "#0e3140"),
    ("#a78bfa", "167,139,250", "#120d26", "#241a4a"),
    ("#f472b6", "244,114,182", "#1f0b19", "#3b1730"),
    ("#fbbf24", "251,191,36", "#1a1405", "#33270a"),
    ("#fb7185", "251,113,133", "#1c0a0e", "#381420"),
    ("#60a5fa", "96,165,250", "#08142a", "#10284f"),
]


def recolor(doc, ordn):
    acc, rgb, b1, b2 = PALETTES[ordn % len(PALETTES)]
    return doc.replace("#ff7a2f", acc).replace("255,122,47", rgb).replace("#0b1220", b1).replace("#142241", b2)


def list_takeaway(rows, key):
    if TAKES.get(key):
        return TAKES[key]
    num = lambda x: float(x.replace("%", "").replace("+", ""))
    try:
        a, b, z = num(rows[0][2]), num(rows[1][2]), num(rows[-1][2])
        vals = [p[key] for p in qual if isinstance(p.get(key), (int, float))] if key in qual[0] else []
        if vals:
            avg = sum(vals) / len(vals)
            return (f'{rows[0][0]} leads the league at {rows[0][2]}, with {rows[1][0]} next at {rows[1][1 + 1]}. The league average is {avg:.1f}, so {rows[0][0].split()[-1]} is in a different tier.')
        return f'{rows[0][0]} is {abs(a - b):.1f} clear of #2, and the gap to #{len(rows)} is {abs(a - z):.1f}.'
    except Exception:
        return ""


def caption(title, rows, key, sub, take="", is_chart=False):
    t = title.replace("<br>", " ")
    if is_chart:
        long = (f"{t} \U0001F4CA\n\n{take}\n\nWho surprises you? Tell us in the comments.\n\nStats through {upd}. Source: ESPN. Every stat, every season, at newstat.app (link in bio).")
        short = f"{t} \U0001F4CA\n\n{take}\n\nnewstat.app"
        return long, short
    top3 = "\n".join(f"{i+1}. {r[0]} ({r[1].split(' · ')[0]}) {r[2]}" for i, r in enumerate(rows[:5]))
    ins = f"\n\n{take}" if take else ""
    long = f"{t} \U0001F3C0\n\n{top3}{ins}\n\nWho did we miss? Tell us in the comments.\n\n{sub}. Stats through {upd}. Every stat, every season, at newstat.app (link in bio)."
    short = f"{t} \U0001F3C0\n\n" + "\n".join(f"{i+1}. {r[0].split(' ', 1)[-1]} {r[2]}" for i, r in enumerate(rows[:3])) + "\n\nMore at newstat.app"
    return long, short


def recent_posts(days=30):
    """Titles and keys of the last few weeks of posts, so the same idea is not posted again too soon."""
    t, k = set(), set()
    try:
        for p in json.load(open("posts/index.json"))[:days]:
            t.add(re.sub(r"\W+", " ", (p.get("title") or "").lower()).strip())
            if p.get("key"):
                k.add(p["key"])
    except Exception:
        pass
    return t, k


def main():
    day = datetime.now(timezone.utc).date()
    ordn = day.toordinal()
    forced = sys.argv[1] if len(sys.argv) > 1 else None
    forced = forced or {"2026-12-05": "f4", "2026-12-15": "c9"}.get(day.isoformat())      # one-off topics picked by the editor
    res = None
    if forced is not None and forced.startswith("c"):
        res = CHARTS[int(forced[1:])]()
    elif forced is not None and forced.startswith("t"):
        res = fn_team(int(forced[1:]))
    elif forced is not None and forced.startswith("f"):
        res = FUN[int(forced[1:])]()
    elif forced is not None:
        res = THEMES[int(forced)]()
    else:
        kind = ("list", "fun", "chart", "list", "fun", "chart")[ordn % 6]
        pool = {"chart": CHARTS, "fun": FUN, "list": THEMES}[kind]
        base = ordn // 3
        rt, rk = recent_posts()
        seen = lambda r: re.sub(r"\W+", " ", r[0].replace("<br>", " ").lower()).strip() in rt or r[5] in rk
        fallback = None
        for kd in (kind, "list", "fun", "chart"):
            pl = {"chart": CHARTS, "fun": FUN, "list": THEMES}[kd]
            for i in range(len(pl)):
                idx = (base + i) % len(pl)
                try:
                    r = pl[idx]()
                    if kd == "list" and not (r[2] and len(r[2]) >= 3):
                        continue
                    if seen(r):
                        fallback = fallback or r
                        continue
                    res = r
                    break
                except Exception as e:
                    print("theme", idx, "failed:", e)
            if res:
                break
        res = res or fallback
        if not res:
            res = THEMES[ordn % len(THEMES)]()
    if not res:
        sys.exit("no theme worked")
    title, sub, third, fourth, fifth, key = res
    is_chart = key in ("team ratings", "usage vs TS", "ast vs tov", "luck", "minutes vs per", "age vs pts", "def luck", "def style", "hustle")
    is_fun = key in FUN_KEYS
    answer = ""
    if is_chart or is_fun:
        doc = chart_page(title, sub, third, fourth, fifth)
        rows = []
        take = fourth
    else:
        rows, foot, lineup = third, fourth, fifth
        take = list_takeaway(rows, key)
        doc = page(title, sub, rows[:8], foot, lineup, take)
    doc = recolor(doc, {"team0": 4, "team1": 1, "team2": 0}.get(key, ordn))
    if (is_chart or key in ("rookies", "pies")) and CALLS:
        doc = doc.replace("<div class=bar>", '<script type="application/json" id=calls>' + json.dumps(CALLS).replace("</", "<\\/") + "</script><div class=bar>", 1)
    os.makedirs("posts", exist_ok=True)
    open("posts/_p.html", "w").write(doc)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto("file://" + os.path.abspath("posts/_p.html"))
        try:
            pg.wait_for_load_state("networkidle", timeout=8000)
        except Exception:
            pass
        pg.wait_for_timeout(600)
        pg.screenshot(path="posts/latest.png")
        b.close()
    shutil_ok = True
    os.replace("posts/_p.html", "_last_post.html")
    ds = day.isoformat()
    import shutil
    if key.startswith("team"):
        shutil.copy("posts/latest.png", f"/tmp/allstat_{key}.png")
        print("saved", key)
        return
    shutil.copy("posts/latest.png", f"posts/{ds}.png")
    if is_fun:
        long, short, answer = FUN_CAP[key]
    else:
        long, short = caption(title, rows, key, sub, take, is_chart)
    meta = {"date": ds, "title": title.replace("<br>", " "), "key": key, "long": long, "short": short}
    if answer:
        meta["answer"] = answer
    hist = []
    try:
        hist = json.load(open("posts/index.json"))
    except Exception:
        pass
    isn = lambda h: h.get("league") == "NFL" or str(h.get("key", "")).startswith("nfl")   # NFL posts are managed by nfl_daily.py
    nflh = [h for h in hist if isn(h)]; hist = [h for h in hist if not isn(h)]
    hist = [h for h in hist if h["date"] != ds or h.get("pin")]
    hist.insert(0, meta)
    pins = [h for h in hist if h.get("pin")]; hist = [h for h in hist if not h.get("pin")][:13] + pins[:2] + nflh
    json.dump(hist, open("posts/index.json", "w"), indent=1, ensure_ascii=False)
    keep = {h["date"] for h in hist}
    for f in os.listdir("posts"):
        if f.endswith(".png") and f != "latest.png" and not f.startswith("nfl-") and f[:-4] not in keep:
            os.remove("posts/" + f)
    print("made", meta["title"])



main()
