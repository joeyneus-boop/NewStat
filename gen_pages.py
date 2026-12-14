"""Builds static, Google-friendly pages: players/<slug>.html, teams/<abbr>.html, sitemap.xml, robots.txt."""
import json, re, os, html, unicodedata, datetime
SITE = "https://newstat.app"
S = json.load(open("stats.json"))
T = json.load(open("data/teams/2027.json"))
SEASON = S.get("season", "")
UPD = (S.get("updated") or "")[:10] or datetime.date.today().isoformat()
e = html.escape

def slug(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", n).strip("-")

def f(v, d=1):
    try: return f"{float(v):.{d}f}"
    except Exception: return "–"

CSS = """body{margin:0;font:16px/1.5 Inter,system-ui,sans-serif;background:#0b1220;color:#e8eefc}
main{max-width:760px;margin:0 auto;padding:24px 16px 60px}a{color:#ff7a2f}
h1{font-size:30px;margin:.2em 0}h2{font-size:18px;margin-top:1.6em}.sub{color:#9fb0d0}
table{border-collapse:collapse;width:100%;margin:10px 0}td,th{padding:8px 10px;border-bottom:1px solid #22304f;text-align:left}
th{color:#9fb0d0;font-weight:600}.btn{display:inline-block;background:#ff7a2f;color:#0b1220;font-weight:700;padding:12px 18px;border-radius:10px;text-decoration:none;margin:14px 0}
nav a{margin-right:14px}footer{margin-top:40px;color:#7f90b3;font-size:13px}"""

def page(title, desc, path, body, ld=None):
    url = f"{SITE}/{path}"
    j = f'<script type="application/ld+json">{json.dumps(ld)}</script>' if ld else ""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/og.png"><meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}/og.png"><style>{CSS}</style>{j}</head><body><main>
<nav><a href="/">New-Stat</a><a href="/players/">Players</a><a href="/teams/">Teams</a></nav>{body}
<footer>Data: ESPN and NBA.com, updated {UPD}. New-Stat is an independent fan project, not affiliated with the NBA.</footer></main></body></html>"""

players = [p for p in S["players"] if p.get("PLAYER") and p.get("PTS") is not None and (p.get("GP") or 0) >= 3]
players.sort(key=lambda p: -(p.get("PTS") or 0))
os.makedirs("players", exist_ok=True); os.makedirs("teams", exist_ok=True)
urls = [("", "daily"), ("posts.html", "daily"), ("nfl.html", "daily"), ("players/", "daily"), ("teams/", "daily")]
used = set(); links = []
tn = {t["TEAM"]: t["NAME"] for t in T["teams"].values()} if isinstance(T["teams"], dict) else {t["TEAM"]: t["NAME"] for t in T["teams"]}
for p in players:
    s = slug(p["PLAYER"]); 
    if s in used: s += "-" + str(p["TEAM"]).lower()
    used.add(s); p['_s']=s
    team = tn.get(p.get("TEAM"), p.get("TEAM") or "")
    line = f'{f(p["PTS"])} points, {f(p.get("REB"))} rebounds and {f(p.get("AST"))} assists per game'
    title = f'{p["PLAYER"]} stats {SEASON} – {team} | New-Stat'
    desc = f'{p["PLAYER"]} ({team}) is averaging {line} in {SEASON}, shooting {f(p.get("FG_PCT"))}% from the field with a PER of {f(p.get("PER"))}.'
    rows = [("Games", f(p.get("GP"), 0)), ("Minutes", f(p.get("MIN"))), ("Points", f(p["PTS"])), ("Rebounds", f(p.get("REB"))), ("Assists", f(p.get("AST"))),
            ("Steals", f(p.get("STL"))), ("Blocks", f(p.get("BLK"))), ("Turnovers", f(p.get("TOV"))), ("FG%", f(p.get("FG_PCT"))), ("3P%", f(p.get("FG3_PCT"))),
            ("FT%", f(p.get("FT_PCT"))), ("True shooting %", f(p.get("TS_PCT"))), ("Usage %", f(p.get("USG_PCT"))), ("PER", f(p.get("PER")))]
    tb = "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in rows)
    body = f'<h1>{e(p["PLAYER"])}</h1><p class="sub">{e(team)} · {e(str(p.get("POS") or ""))} · {SEASON} per-game stats</p><p>{e(desc)}</p><table>{tb}</table>' \
           f'<a class="btn" href="/#player={html.escape(p["PLAYER"].replace(" ","%20"))}">See full profile, career and charts</a>' \
           f'<p><a href="/teams/{str(p.get("TEAM")).lower()}.html">{e(team)} team page</a></p>'
    ld = {"@context": "https://schema.org", "@type": "Person", "name": p["PLAYER"], "jobTitle": "Basketball player", "memberOf": {"@type": "SportsTeam", "name": team}}
    open(f"players/{s}.html", "w").write(page(title, desc, f"players/{s}.html", body, ld))
    links.append((p["PLAYER"], s, team)); urls.append((f"players/{s}.html", "daily"))

tl = []
tvals = T["teams"].values() if isinstance(T["teams"], dict) else T["teams"]
for t in sorted(tvals, key=lambda t: -(t.get("WIN_PCT") or 0)):
    ab = str(t["TEAM"]).lower()
    roster = sorted([p for p in players if p.get("TEAM") == t["TEAM"]], key=lambda p: -p["PTS"])
    rec = f'{int(t["W"])}-{int(t["L"])}'
    desc = f'{t["NAME"]} are {rec} in {SEASON} with an offensive rating of {f(t.get("ORTG"))}, defensive rating of {f(t.get("DRTG"))} and net rating of {f(t.get("NRTG"))}.'
    rr = "".join(f'<tr><td><a href="/players/{p["_s"]}.html">{e(p["PLAYER"])}</a></td><td>{f(p["PTS"])}</td><td>{f(p.get("REB"))}</td><td>{f(p.get("AST"))}</td></tr>' for p in roster)
    body = f'<h1>{e(t["NAME"])}</h1><p class="sub">{SEASON} · {rec}</p><p>{e(desc)}</p><table><tr><th>Offense</th><td>{f(t.get("ORTG"))}</td><th>Defense</th><td>{f(t.get("DRTG"))}</td><th>Net</th><td>{f(t.get("NRTG"))}</td></tr><tr><th>Pace</th><td>{f(t.get("PACE"))}</td><th>eFG%</th><td>{f(t.get("EFG_PCT"))}</td><th>TOV%</th><td>{f(t.get("TOV_PCT"))}</td></tr></table>' \
           f'<h2>Players (per game)</h2><table><tr><th>Player</th><th>PTS</th><th>REB</th><th>AST</th></tr>{rr}</table><a class="btn" href="/#team={t["TEAM"]}">Open in New-Stat</a>'
    open(f"teams/{ab}.html", "w").write(page(f'{t["NAME"]} stats and ratings {SEASON} | New-Stat', desc, f"teams/{ab}.html", body))
    tl.append((t["NAME"], ab, rec)); urls.append((f"teams/{ab}.html", "daily"))

open("teams/index.html", "w").write(page("NBA team stats and ratings | New-Stat", f"{SEASON} NBA team records, offensive, defensive and net ratings.", "teams/",
    "<h1>NBA teams</h1><table>" + "".join(f'<tr><td><a href="/teams/{a}.html">{e(n)}</a></td><td>{r}</td></tr>' for n, a, r in tl) + "</table>"))
open("players/index.html", "w").write(page("NBA player stats, all players | New-Stat", f"Per-game stats for every NBA player in {SEASON}.", "players/",
    "<h1>NBA players</h1><table>" + "".join(f'<tr><td><a href="/players/{s}.html">{e(n)}</a></td><td>{e(t)}</td></tr>' for n, s, t in links) + "</table>"))
open("sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
    "".join(f"<url><loc>{SITE}/{u}</loc><lastmod>{UPD}</lastmod></url>" for u, _ in urls) + "</urlset>")
open("robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(len(links), "players,", len(tl), "teams")
