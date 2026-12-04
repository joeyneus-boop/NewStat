"""Builds data/awards/<espn id>.json = {"a": [[award, [season, ...]], ...]} from NBA.com's player awards.
Resumable: skips players that already have a file. LIMIT = how many players to do in one run."""
import json
import os
import re
import time
import unicodedata

from nba_api.stats.endpoints import commonallplayers, playerawards

OUT = os.path.join("data", "awards")
LIMIT = int(os.environ.get("LIMIT", "250"))
ONLY = os.environ.get("ONLY", "")


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(jr|sr|ii|iii|iv)\b\.?", "", s)
    return re.sub(r"[^a-z0-9]", "", s)


def main():
    os.makedirs(OUT, exist_ok=True)
    ps = json.load(open("data/player_seasons.json"))["players"]
    allp = commonallplayers.CommonAllPlayers(is_only_current_season=0, league_id="00", season="2025-26", timeout=60).get_data_frames()[0]
    by = {}
    for _, r in allp.iterrows():
        by.setdefault(norm(r["DISPLAY_FIRST_LAST"]), []).append(r)
    order = sorted(ps.items(), key=lambda kv: -sum((row[2] or 0) for row in kv[1][3]))
    done = bad = fails = 0
    for eid, p in order:
        if ONLY and eid != ONLY:
            continue
        path = os.path.join(OUT, f"{eid}.json")
        if os.path.exists(path):
            continue
        if done >= LIMIT:
            break
        cands = by.get(norm(p[0])) or []
        if not cands:
            json.dump({"a": []}, open(path, "w"))
            continue
        # if several people share a name, take the one whose career overlaps the seasons we have
        y0, y1 = p[3][0][0], p[3][-1][0]
        pick = None
        for r in cands:
            try:
                if int(r["FROM_YEAR"]) <= y1 and int(r["TO_YEAR"]) + 1 >= y0:
                    pick = r
                    break
            except Exception:
                pass
        pick = pick if pick is not None else cands[0]
        try:
            df = playerawards.PlayerAwards(player_id=int(pick["PERSON_ID"]), timeout=40).get_data_frames()[0]
            fails = 0
        except Exception as e:
            fails += 1
            bad += 1
            print("fail", p[0], str(e)[:80])
            if fails >= 6:
                print("too many failures in a row, stopping")
                break
            time.sleep(3)
            continue
        agg = {}
        for _, r in df.iterrows():
            d = str(r["DESCRIPTION"])
            if r.get("ALL_NBA_TEAM_NUMBER") and str(r["ALL_NBA_TEAM_NUMBER"]) not in ("", "None", "nan"):
                d = f"{d} ({r['ALL_NBA_TEAM_NUMBER']})" if False else d
            agg.setdefault(d, []).append(str(r["SEASON"]))
        json.dump({"a": [[k, v] for k, v in agg.items()]}, open(path, "w"), separators=(",", ":"), ensure_ascii=False)
        done += 1
        time.sleep(0.7)
    print(f"done {done}, failed {bad}")


if __name__ == "__main__":
    main()
