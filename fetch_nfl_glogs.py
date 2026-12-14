"""Game-by-game logs for NFL players -> data/nfl/glogs.json (compact).
Run: python fetch_nfl_glogs.py [limit]"""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else None
OUT = os.path.join("data", "nfl")
URL = "https://site.web.api.espn.com/apis/common/v3/sports/football/nfl/athletes/{id}/gamelog?season={y}"


def get(u):
    for i in range(3):
        try:
            r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(r, timeout=30) as x: return json.loads(x.read())
        except Exception: time.sleep(1.5 * (i + 1))
    return None


def sv(p, c, n, cats):
    try: return (p["st"].get(c) or [None] * 99)[cats[c]["names"].index(n)] or 0
    except Exception: return 0


def wanted(p, cats):
    return (sv(p, "passing", "passingAttempts", cats) >= 10 or sv(p, "rushing", "rushingAttempts", cats) >= 8 or sv(p, "receiving", "receptions", cats) >= 4
            or sv(p, "defensive", "totalTackles", cats) >= 10 or sv(p, "defensive", "sacks", cats) >= 1 or sv(p, "kicking", "fieldGoalAttempts", cats) >= 1
            or sv(p, "punting", "punts", cats) >= 5 or sv(p, "defensiveinterceptions", "interceptions", cats) >= 1)


def num(s):
    try: return float(str(s).replace(",", "")) if s not in ("-", "--", "", None) else None
    except Exception: return None


def one(p, y):
    g = get(URL.format(id=p["id"], y=y))
    if not g: return p["id"], None
    st = next((s for s in g.get("seasonTypes", []) if "Regular" in s.get("displayName", "")), None)
    if not st: return p["id"], None
    cat = next((c for c in st.get("categories", []) if c.get("type") == "event" and c.get("events")), None)
    if not cat: return p["id"], None
    ev = g.get("events", {})
    rows = []
    for e in cat["events"]:
        m = ev.get(e["eventId"], {})
        vals = []
        for v in e["stats"]:
            if isinstance(v, str) and v.count("-") == 1 and v[0].isdigit():   # "3-4" (made-attempted) -> two numbers
                a, b = v.split("-"); vals += [num(a), num(b)]
            else: vals.append(num(v))
        rows.append([m.get("week"), m.get("atVs"), (m.get("opponent") or {}).get("abbreviation"), m.get("gameResult"), m.get("score"), vals])
    rows.sort(key=lambda r: r[0] or 0)
    names = []
    for n in g.get("names") or []: names += n.split("-") if "-" in n else [n]
    return p["id"], {"n": names, "g": rows}


def main():
    pl = json.load(open(os.path.join(OUT, "players.json")))
    cats, y = pl["cats"], pl["year"]
    todo = [p for p in pl["players"] if wanted(p, cats)]
    if LIMIT: todo = todo[:LIMIT]
    print("players to fetch", len(todo))
    out = {}
    with ThreadPoolExecutor(8) as ex:
        for pid, d in ex.map(lambda p: one(p, y), todo):
            if d: out[pid] = d
    json.dump({"year": y, "p": out}, open(os.path.join(OUT, "glogs.json"), "w"), separators=(",", ":"))
    print("got", len(out))


if __name__ == "__main__":
    main()
