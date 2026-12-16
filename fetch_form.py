"""Hot and cold: compares each player's last 10 games with their season average. Writes data/form/current.json."""
import json, os, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import fetch_games as fg

KEYS = ["PTS", "REB", "AST", "STL", "BLK", "TOV", "MIN"]

def avg(games, k):
    v = [g[k] for g in games if g.get(k) is not None]
    return sum(v) / len(v) if v else None

def ts(games):
    p = sum(g["PTS"] or 0 for g in games); fga = sum(g["FGA"] or 0 for g in games); fta = sum(g["FTA"] or 0 for g in games)
    d = 2 * (fga + 0.44 * fta)
    return 100 * p / d if d else None

def summarize(games):
    games = sorted([g for g in games if g["TYPE"] == "R" and g["DATE"]], key=lambda g: g["DATE"])
    if len(games) < 8: return None
    last = games[-10:]
    out = {"n": len(games), "season": {k: avg(games, k) for k in KEYS}, "last10": {k: avg(last, k) for k in KEYS}}
    out["season"]["TS"], out["last10"]["TS"] = ts(games), ts(last)
    out["pts"] = [g["PTS"] for g in last]
    out["last"] = games[-1]["DATE"]
    out["rec"] = "".join("W" if g["RES"] == "W" else "L" for g in last).count("W")
    return out

def main():
    stats = json.load(open("stats.json"))
    year = int(stats.get("season", "2026-27")[:4]) + 1
    pl = [p for p in stats["players"] if (p.get("MIN") or 0) >= 14 and (p.get("GP") or 0) >= 8]
    pl.sort(key=lambda p: -(p.get("MIN") or 0))
    res = {}
    def one(p):
        ok, data = fg.fetch_log(p["ID"], year)
        if not ok or not isinstance(data, dict): return p, None
        g = fg.parse_gamelog(data)
        return p, summarize(g) if g else None
    with ThreadPoolExecutor(max_workers=8) as pool:
        for p, s in pool.map(one, pl):
            if s: res[p["ID"]] = dict(name=p["PLAYER"], team=p["TEAM"], **s)
    if len(res) < 50:
        print("Too few players read; keeping the old file."); return
    os.makedirs("data/form", exist_ok=True)
    json.dump({"updated": datetime.now(timezone.utc).isoformat(), "players": res}, open("data/form/current.json", "w"), separators=(",", ":"))
    print(len(res), "players saved")

if __name__ == "__main__":
    main()
