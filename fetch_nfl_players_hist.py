"""Season player stats for past NFL seasons -> data/nfl/players/<year>.json
Run: python fetch_nfl_players_hist.py [first_year] [last_year]"""
import json, os, sys
import fetch_nfl

A = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 2002
B = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 2025
OUT = os.path.join("data", "nfl", "players"); os.makedirs(OUT, exist_ok=True)
for y in range(B, A - 1, -1):
    path = os.path.join(OUT, f"{y}.json")
    if os.path.exists(path) and "--force" not in sys.argv: print(y, "already built"); continue
    cats, pls = fetch_nfl.players(y)
    json.dump({"year": y, "cats": cats, "players": pls}, open(path, "w"), separators=(",", ":"))
    print(y, "players", len(pls), flush=True)
