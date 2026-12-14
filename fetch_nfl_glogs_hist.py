"""Game logs for past NFL seasons -> data/nfl/glogs/<year>.json  (one file per season).
Run: python fetch_nfl_glogs_hist.py [first_year] [last_year]"""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
import fetch_nfl, fetch_nfl_glogs as g

A = int(sys.argv[1]) if len(sys.argv) > 1 else 2010
B = int(sys.argv[2]) if len(sys.argv) > 2 else 2025
OUT = os.path.join("data", "nfl", "glogs"); os.makedirs(OUT, exist_ok=True)

for y in range(B, A - 1, -1):
    path = os.path.join(OUT, f"{y}.json")
    if os.path.exists(path) and "--force" not in sys.argv: print(y, "already built"); continue
    cats, pls = fetch_nfl.players(y)
    todo = [p for p in pls if g.wanted(p, cats)]
    print(y, "players to fetch", len(todo), flush=True)
    out, meta = {}, {}
    with ThreadPoolExecutor(12) as ex:
        for pid, d in ex.map(lambda p: g.one(p, y), todo):
            if d: out[pid] = d
    by = {p["id"]: p for p in todo}
    for pid in out: p = by[pid]; meta[pid] = [p["name"], p["pos"], p["team"], p.get("age")]
    json.dump({"year": y, "p": out, "m": meta}, open(path, "w"), separators=(",", ":"))
    print(y, "got", len(out), flush=True)
