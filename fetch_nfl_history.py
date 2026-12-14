"""Past NFL seasons -> data/nfl/archive.json (leaders + standings per season) and data/nfl/alltime.json
(career totals and single-season records since START). Run: python fetch_nfl_history.py"""
import json, os, sys, datetime
from concurrent.futures import ThreadPoolExecutor
import fetch_nfl as fn

START = 2000
OUT = os.path.join("data", "nfl")
# (key, label, category, field, group)  -- counting stats only, they add up across seasons
STATS = [("passYds", "Passing yards", "passing", "passingYards"), ("passTD", "Passing TDs", "passing", "passingTouchdowns"), ("passAtt", "Pass attempts", "passing", "passingAttempts"),
         ("rushYds", "Rushing yards", "rushing", "rushingYards"), ("rushTD", "Rushing TDs", "rushing", "rushingTouchdowns"),
         ("rec", "Receptions", "receiving", "receptions"), ("recYds", "Receiving yards", "receiving", "receivingYards"), ("recTD", "Receiving TDs", "receiving", "receivingTouchdowns"),
         ("tkl", "Tackles", "defensive", "totalTackles"), ("sck", "Sacks", "defensive", "sacks"), ("tfl", "Tackles for loss", "defensive", "tacklesForLoss"), ("pd", "Passes defended", "defensive", "passesDefended"),
         ("int", "Interceptions", "defensiveinterceptions", "interceptions"), ("fgm", "Field goals made", "kicking", "fieldGoalsMade"), ("pts", "Total points", "scoring", "totalPoints"), ("td", "Total touchdowns", "scoring", "totalTouchdowns")]


def season(y):
    try:
        cats, pl = fn.players(y)
    except Exception as e:
        print("skip", y, e); return y, None, None
    idx = {k: {n: i for i, n in enumerate(v["names"])} for k, v in cats.items()}
    rows = []
    for p in pl:
        d = {}
        for key, _, c, n in STATS:
            a = p["st"].get(c); i = idx.get(c, {}).get(n)
            v = a[i] if a and i is not None and i < len(a) else None
            if v: d[key] = v
        if d: rows.append((p, d))
    lead = {}
    for key, _, _, _ in STATS:
        top = sorted([(p, d[key]) for p, d in rows if key in d], key=lambda x: -x[1])[:25]
        lead[key] = [[p["id"], p["name"], p["pos"], p["team"], v] for p, v in top]
    _, stand = fn.teams(y)
    st = [{"group": g["group"], "rows": [[r["ab"], r["name"], r["s"].get("wins"), r["s"].get("losses"), r["s"].get("ties"), r["s"].get("pointsFor"), r["s"].get("pointsAgainst")] for r in g["rows"]]} for g in stand]
    return y, {"leaders": lead, "standings": st}, rows


def main():
    now = datetime.date.today(); last = now.year if now.month >= 9 else now.year - 1
    years = list(range(START, last + 1))
    arch, career, best = {}, {}, {k: [] for k, *_ in STATS}
    with ThreadPoolExecutor(3) as ex:
        for y, a, rows in ex.map(season, years):
            if not a: continue
            arch[str(y)] = a
            for p, d in rows:
                c = career.setdefault(p["id"], {"name": p["name"], "pos": p["pos"], "n": 0, "t": {}, "y0": y, "y1": y})
                c["n"] += 1; c["y1"] = max(c["y1"], y); c["name"] = p["name"]
                for k, v in d.items():
                    c["t"][k] = c["t"].get(k, 0) + v; best[k].append([p["id"], p["name"], p["pos"], p["team"], y, v])
            print("season", y, "ok")
    out = {"start": START, "stats": [[k, l] for k, l, *_ in STATS], "career": {}, "season": {}}
    for k, *_ in STATS:
        out["career"][k] = [[pid, c["name"], c["pos"], c["y0"], c["y1"], round(c["t"][k], 1)] for pid, c in sorted(((i, c) for i, c in career.items() if k in c["t"]), key=lambda x: -x[1]["t"][k])[:30]]
        out["season"][k] = sorted(best[k], key=lambda r: -r[5])[:30]
    json.dump(out, open(os.path.join(OUT, "alltime.json"), "w"), separators=(",", ":"))
    json.dump({"years": sorted(arch, reverse=True), "s": arch}, open(os.path.join(OUT, "archive.json"), "w"), separators=(",", ":"))
    print("done", len(arch), "seasons")


if __name__ == "__main__":
    main()
