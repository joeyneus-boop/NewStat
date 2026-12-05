"""Full career game logs per player -> data/glog/<id>.json (compact), for the Stretches page.
Reuses the ESPN game-log parser from fetch_games. Resumable: skips players already saved this month.
Env: LIMIT = max players per run, ONLY = comma list of ids to do first."""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
import fetch_games as fg

OUT = os.path.join("data", "glog")
LIMIT = int(os.environ.get("LIMIT", "120"))
KEYS = ["MIN", "PTS", "REB", "AST", "STL", "BLK", "TOV", "FGM", "FGA", "FG3M", "FG3A", "FTM", "FTA", "PF"]
FIRST = ["1966"]          # LeBron first


def one(pid, years):
    games = []
    for y in years:
        ok, data = fg.http_json(fg.GAMELOG.format(id=pid, year=y))
        if not ok:
            ok, data = fg.http_json(fg.GAMELOG_ALT.format(id=pid, year=y))
        if not ok:
            return None
        for g in (fg.parse_gamelog(data) if isinstance(data, dict) else None) or []:
            games.append([g["DATE"], y, g["TYPE"], g["OPP"], g["HA"], g["RES"]] + [g.get(k) for k in KEYS])
    games.sort(key=lambda r: r[0])
    return games


def main():
    ps = json.load(open("data/player_seasons.json"))["players"]
    st = json.load(open("stats.json"))["players"]
    only = [x for x in os.environ.get("ONLY", "").split(",") if x]
    order = only + [p for p in FIRST if p not in only] + [p["ID"] for p in st]
    seen, todo = set(), []
    os.makedirs(OUT, exist_ok=True)
    for pid in order:
        if pid in seen or pid not in ps:
            continue
        seen.add(pid)
        fp = os.path.join(OUT, pid + ".json")
        if os.path.exists(fp) and time.time() - os.path.getmtime(fp) < 20 * 86400 and pid not in only:
            continue
        todo.append(pid)
    todo = todo[:LIMIT]
    print("players to do:", len(todo))

    def work(pid):
        years = sorted({r[0] for r in ps[pid][3]})
        return pid, one(pid, years)

    with ThreadPoolExecutor(max_workers=6) as pool:
        for pid, games in pool.map(work, todo):
            if games is None:
                print("skip (ESPN error)", pid)
                continue
            json.dump({"id": pid, "name": ps[pid][0], "keys": ["DATE", "YEAR", "TYPE", "OPP", "HA", "RES"] + KEYS,
                       "g": games}, open(os.path.join(OUT, pid + ".json"), "w"), separators=(",", ":"))
            print(pid, ps[pid][0], len(games))


if __name__ == "__main__":
    main()
