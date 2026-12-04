"""Builds data/awards/<espn id>.json = {"a": [[award, [season, ...]], ...]} from ESPN's player overview feed.
Resumable: skips players that already have a file. LIMIT = how many players to do in one run."""
import json
import os
import time

import fetch_stats as fs

OUT = os.path.join("data", "awards")
LIMIT = int(os.environ.get("LIMIT", "250"))
URL = "https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{}/overview"


def main():
    os.makedirs(OUT, exist_ok=True)
    ps = json.load(open("data/player_seasons.json"))["players"]
    order = sorted(ps.items(), key=lambda kv: -sum((row[2] or 0) for row in kv[1][3]))
    done = fails = 0
    for eid, p in order:
        path = os.path.join(OUT, f"{eid}.json")
        if os.path.exists(path):
            continue
        if done >= LIMIT:
            break
        d = fs.get_json(URL.format(eid), tries=2, timeout=25)
        if d is None:
            fails += 1
            if fails >= 8:
                print("too many failures in a row, stopping")
                break
            continue
        fails = 0
        aw = d.get("awards") or []
        out = [[a.get("name"), [str(s) for s in (a.get("seasons") or [])]] for a in aw if a.get("name")]
        with open(path, "w") as f:
            json.dump({"a": out}, f, separators=(",", ":"), ensure_ascii=False)
        done += 1
        time.sleep(0.15)
    print(f"done {done}")


if __name__ == "__main__":
    main()
