"""Downloads NFL data from ESPN's free public feed into data/nfl/:
players.json (season stats per player), teams.json (team stats + standings), games.json (every game, all weeks).
Run: python fetch_nfl.py [year]"""
import json, os, sys, time, urllib.request

YEAR = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else None
OUT = os.path.join("data", "nfl"); os.makedirs(OUT, exist_ok=True)
W = "https://site.web.api.espn.com/apis"
S = "https://site.api.espn.com/apis/site/v2/sports/football/nfl"


def get(url, tries=3):
    for i in range(tries):
        try:
            r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(r, timeout=30) as x:
                return json.loads(x.read())
        except Exception as e:
            err = e; time.sleep(1.5 * (i + 1))
    print("FAILED", url, err); return None


def num(v):
    return None if v is None else (round(v, 3) if isinstance(v, float) else v)


def players(year):
    base = f"{W}/common/v3/sports/football/nfl/statistics/byathlete?season={year}&seasontype=2&isqualified=false&limit=200"
    out, cats, page = {}, None, 1
    while True:
        j = get(f"{base}&page={page}")
        if not j or not j.get("athletes"): break
        if cats is None:
            cats = {c["name"]: {"names": c["names"], "labels": c["labels"]} for c in j["categories"]}
        for a in j["athletes"]:
            at = a["athlete"]; pid = at["id"]
            p = out.setdefault(pid, {"id": pid, "name": at.get("displayName"), "pos": (at.get("position") or {}).get("abbreviation"),
                                    "team": at.get("teamShortName"), "age": at.get("age"), "st": {}})
            for c in a.get("categories", []):
                vals = c.get("values") or []
                if any(v is not None for v in vals):
                    p["st"][c["name"]] = [num(v) for v in vals]
        pages = (j.get("pagination") or {}).get("pages", 1)
        print("players page", page, "/", pages, len(out)); page += 1
        if page > pages: break
    # drop players with no stats at all
    out = {k: v for k, v in out.items() if v["st"]}
    return cats, list(out.values())


def find_entries(o, acc, parent=None):
    """Collect every standings table, remembering the name of the group it belongs to."""
    if isinstance(o, dict):
        st = o.get("standings")
        if isinstance(st, dict) and isinstance(st.get("entries"), list):
            acc.append({"name": o.get("name"), "entries": st["entries"]})
        for v in o.values(): find_entries(v, acc, o)
    elif isinstance(o, list):
        for v in o: find_entries(v, acc, parent)


def teams(year):
    t = get(f"{W}/common/v3/sports/football/nfl/statistics/byteam?season={year}&seasontype=2")
    out = {}
    if t:
        cats = {}
        for c in t.get("categories", []):
            cats.setdefault(c["name"], {"names": c["names"], "labels": c["labels"]})
        for e in t["teams"]:
            tm = e["team"]; d = {"id": tm["id"], "ab": tm["abbreviation"], "name": tm["displayName"], "own": {}, "opp": {}}
            for c in e["categories"]:
                side = "opp" if str(c.get("splitId")) == "900" else "own"
                d[side][c["name"]] = [num(v) for v in c.get("values", [])]
            out[tm["abbreviation"]] = d
        out["_cats"] = cats
    st = get(f"{W}/v2/sports/football/nfl/standings?season={year}&level=3")
    stand = []
    if st:
        groups = []; find_entries(st, groups)
        for g in groups:
            rows = []
            for e in g["entries"]:
                s = {x["name"]: x.get("displayValue", x.get("value")) for x in e.get("stats", []) if "name" in x}
                rows.append({"ab": e["team"].get("abbreviation"), "name": e["team"].get("displayName"), "id": e["team"].get("id"), "s": s})
            stand.append({"group": g.get("name") or g.get("displayName"), "rows": rows})
    return out, stand


def games(year):
    out = []
    for wk in range(1, 19):
        j = get(f"{S}/scoreboard?dates={year}&seasontype=2&week={wk}")
        if not j: continue
        for ev in j.get("events", []):
            c = (ev.get("competitions") or [{}])[0]
            g = {"id": ev["id"], "wk": wk, "date": ev.get("date"), "state": (ev.get("status", {}).get("type") or {}).get("state"),
                 "detail": (ev.get("status", {}).get("type") or {}).get("shortDetail")}
            for cp in c.get("competitors", []):
                side = cp.get("homeAway", "home")
                g[side] = {"ab": cp["team"].get("abbreviation"), "score": cp.get("score"), "win": cp.get("winner"),
                           "rec": (cp.get("records") or [{}])[0].get("summary")}
            out.append(g)
    return out


def main():
    year = YEAR
    if not year:
        j = get(f"{W}/common/v3/sports/football/nfl/statistics/byathlete?limit=1")
        year = (j or {}).get("currentSeason", {}).get("year", 2026)
    cats, pl = players(year)
    json.dump({"year": year, "cats": cats, "players": pl}, open(os.path.join(OUT, "players.json"), "w"), separators=(",", ":"))
    tm, stand = teams(year)
    json.dump({"year": year, "teams": tm, "standings": stand}, open(os.path.join(OUT, "teams.json"), "w"), separators=(",", ":"))
    gm = games(year)
    json.dump({"year": year, "games": gm}, open(os.path.join(OUT, "games.json"), "w"), separators=(",", ":"))
    print("players", len(pl), "teams", len(tm), "standings groups", len(stand), "games", len(gm))


if __name__ == "__main__":
    main()
