"""Counts made dunks from ESPN play-by-play (only reachable from GitHub runners) -> data/dunks.json.

Incremental: remembers which game ids were done. LIMIT env = max games per run.
Per-player dunks, plus height (from team rosters) so the site can show dunks by height.
"""
import json, os, sys
from datetime import date, timedelta
import fetch_stats as fs

SITE = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
OUT = os.path.join("data", "dunks.json")
START = os.environ.get("DUNK_START", "2026-10-20")   # season opener window
LIMIT = int(os.environ.get("LIMIT", "2000"))


def load():
    try:
        return json.load(open(OUT))
    except Exception:
        return {"games": [], "players": {}, "heights": {}}


def main():
    d = load()
    if "vid" not in d:                       # first run with highlight links: start over
        d = {"games": [], "players": {}, "heights": d.get("heights", {}), "list": [], "vid": {}}
    done = set(d["games"])
    day, end = date.fromisoformat(START), date.today()
    todo = []
    while day <= end:
        sb = fs.get_json(f"{SITE}/scoreboard?dates={day:%Y%m%d}", tries=2)
        for e in (sb or {}).get("events", []):
            if e.get("status", {}).get("type", {}).get("completed") and e["id"] not in done:
                todo.append((e["id"], day.isoformat(), e.get("shortName", "")))
        day += timedelta(days=1)
    print("games to do:", len(todo))
    for gid, gdate, gname in todo[:LIMIT]:
        s = fs.get_json(f"{SITE}/summary?event={gid}", tries=2)
        if not s:
            continue
        names = {}
        for t in s.get("boxscore", {}).get("players", []):
            for st in t.get("statistics", []):
                for a in st.get("athletes", []):
                    ath = a.get("athlete", {})
                    names[ath.get("id")] = (ath.get("displayName"), t.get("team", {}).get("abbreviation"))
        for p in s.get("plays", []):
            txt = ((p.get("type") or {}).get("text", "") + " " + p.get("text", "")).lower()
            if p.get("scoringPlay") and "dunk" in txt and p.get("participants"):
                pid = p["participants"][0]["athlete"]["id"]
                r = d["players"].setdefault(pid, {"n": 0, "name": None, "team": None})
                r["n"] += 1
                per = (p.get("period") or {}).get("number", 0)
                d["list"].append({"g": gid, "d": gdate, "m": gname, "id": pid, "t": (p.get("type") or {}).get("text", ""),
                                  "x": p.get("text", ""), "q": per, "c": (p.get("clock") or {}).get("displayValue", ""),
                                  "mg": abs((p.get("homeScore") or 0) - (p.get("awayScore") or 0)),
                                  "tm": (p.get("team") or {}).get("id", "")})
                if pid in names:
                    r["name"], r["team"] = names[pid]
        for v in s.get("videos", []) or []:
            if "highlight" in (v.get("headline") or "").lower():
                d["vid"][gid] = v.get("id")
                break
        d["games"].append(gid)
    # heights (inches) from rosters, once
    teams = fs.get_json(f"{SITE}/teams", tries=2)
    for t in (((teams or {}).get("sports") or [{}])[0].get("leagues") or [{}])[0].get("teams", []):
        tid = t["team"]["id"]
        ro = fs.get_json(f"{SITE}/teams/{tid}/roster", tries=2)
        for a in (ro or {}).get("athletes", []):
            if a.get("height"):
                d["heights"][a["id"]] = round(a["height"])
    d["updated"] = date.today().isoformat()
    os.makedirs("data", exist_ok=True)
    json.dump(d, open(OUT, "w"), separators=(",", ":"))
    print("dunk players:", len(d["players"]), "games:", len(d["games"]))


if __name__ == "__main__":
    main()
