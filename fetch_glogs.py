"""Full career game logs per player -> data/glog/<id>.json (compact), for the Stretches page.
Reuses the ESPN game-log parser from fetch_games. Resumable: skips players already saved this month.
Env: LIMIT = max players per run, ONLY = comma list of ids to do first."""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
import fetch_games as fg
import fetch_stats as fs

OUT = os.path.join("data", "glog")
LIMIT = int(os.environ.get("LIMIT", "120"))
KEYS = ["MIN", "PTS", "REB", "AST", "STL", "BLK", "TOV", "FGM", "FGA", "FG3M", "FG3A", "FTM", "FTA", "PF"]
FIRST = ["1966"]          # LeBron first


_dbg = [0]


def dob_of(pid):
    """Birth date YYYY-MM-DD from ESPN (tries two endpoints; tolerant of date formats)."""
    import re
    for url in (f"https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{pid}",
                f"https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/athletes/{pid}?lang=en&region=us"):
        j = fs.get_json(url, tries=2) or {}
        raw = (j.get("athlete") or j).get("dateOfBirth") or ""
        m = re.match(r"(\d{4})-(\d{1,2})-(\d{1,2})", str(raw))
        if m:
            return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
        if _dbg[0] < 3:
            _dbg[0] += 1
            print("dob miss", pid, url.split("/")[2], list(j)[:8], str(raw)[:30])
    return ""


def rows(pid, y):
    best = None
    for url in (fg.GAMELOG, fg.GAMELOG_ALT):
        ok, data = fg.http_json(url.format(id=pid, year=y))
        if ok and isinstance(data, dict):
            got = fg.parse_gamelog(data) or []
            if best is None or len(got) > len(best):
                best = got
    return best


def one(pid, years, gp=None):
    games = []
    for y in years:
        got = rows(pid, y)
        if got is None:
            return None
        if gp and gp.get(y) and sum(1 for g in got if g["TYPE"] == "R") < 0.8 * gp[y]:
            time.sleep(2)                       # ESPN sometimes returns a thin log; try once more
            again = rows(pid, y)
            if again and len(again) > len(got):
                got = again
        for g in got:
            games.append([g["DATE"], y, g["TYPE"], g["OPP"], g["HA"], g["RES"]] + [g.get(k) for k in KEYS])
    games.sort(key=lambda r: r[0])
    return games


def main():
    ps = json.load(open("data/player_seasons.json"))["players"]
    st = json.load(open("stats.json"))["players"]
    only = [x for x in os.environ.get("ONLY", "").split(",") if x]
    order = only + [p for p in FIRST if p not in only] + [p["ID"] for p in st]
    # then everyone who has retired, biggest careers first (career points), so older stars appear in Streaks and Stretches
    career = lambda pid: sum((r[2] or 0) * (r[4] or 0) for r in ps[pid][3])
    order += sorted((pid for pid in ps if pid not in set(order)), key=lambda pid: -career(pid))
    seen, todo, refresh = set(), [], []
    os.makedirs(OUT, exist_ok=True)
    for pid in order:
        if pid in seen or pid not in ps:
            continue
        seen.add(pid)
        fp = os.path.join(OUT, pid + ".json")
        if os.path.exists(fp) and pid not in only:
            refresh.append(pid)
            continue
        todo.append(pid)
    todo = todo[:LIMIT]
    print("players to do:", len(todo), "refresh current season:", len(refresh))

    def top_up(pid):
        """Existing log: re-read only the newest season and keep the older ones."""
        fp = os.path.join(OUT, pid + ".json"); d = json.load(open(fp))
        cur = max(r[0] for r in ps[pid][3]); new = one(pid, [cur])
        d["gp"] = {str(r[0]): r[2] for r in ps[pid][3]}
        if not d.get("dob"):
            d["dob"] = dob_of(pid)
        if new is None:
            return pid, None
        d["g"] = [g for g in d["g"] if g[1] != cur] + new
        d["g"].sort(key=lambda r: r[0])
        return pid, d

    def work(pid):
        years = sorted({r[0] for r in ps[pid][3]})
        return pid, one(pid, years, {r[0]: r[2] for r in ps[pid][3]})

    with ThreadPoolExecutor(max_workers=6) as pool:
        for pid, d in pool.map(top_up, refresh):
            if d is not None:
                json.dump(d, open(os.path.join(OUT, pid + ".json"), "w"), separators=(",", ":"))
        for pid, games in pool.map(work, todo):
            if games is None:
                print("skip (ESPN error)", pid)
                continue
            json.dump({"id": pid, "name": ps[pid][0], "gp": {str(r[0]): r[2] for r in ps[pid][3]}, "dob": dob_of(pid), "keys": ["DATE", "YEAR", "TYPE", "OPP", "HA", "RES"] + KEYS,
                       "g": games}, open(os.path.join(OUT, pid + ".json"), "w"), separators=(",", ":"))
            print(pid, ps[pid][0], len(games))


if __name__ == "__main__":
    main()
