"""Builds data/moves.json: how players changed teams (trades, signings, waiver claims...).
Source: ESPN's NBA transactions feed (about the last year). Each run merges new moves into the
existing file, so the history keeps growing. Shape: {espn_player_id: [{y, d, k, t}]}."""
import json, os, re, sys, urllib.request
from datetime import datetime

FEED = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/transactions?limit=1000"
OUT = "data/moves.json"
KINDS = [("Acquired", "Trade"), ("Traded", "Trade"), ("Re-signed", "Re-signed"), ("Signed", "Signed"),
         ("Claimed", "Claimed off waivers"), ("Waived", "Waived"), ("Placed", "Waived"), ("Converted", "Contract change")]


def norm(s):
    s = re.sub(r"[^a-z ]", "", re.sub(r"\b(jr|sr|ii|iii|iv)\b\.?", "", s.lower().replace(".", "").replace("'", "")))
    return re.sub(r"\s+", " ", s).strip()


def season_end(date):  # new league year starts in July
    d = datetime.strptime(date[:10], "%Y-%m-%d")
    return d.year + (1 if d.month >= 7 else 0)


def kind_of(sentence):
    for k, label in KINDS:
        if sentence.startswith(k):
            return label
    return None


def parse(desc, date, names):
    """names: {normalized name: [ids]}. Returns [(id, entry)]."""
    out = []
    for sent in [x.strip() for x in re.split(r"(?<=\.)\s+", desc) if x.strip()]:
        k = kind_of(sent)
        if not k:
            continue
        words = re.findall(r"[A-Za-z'.\-]+", sent)
        seen = set()
        for i in range(len(words)):
            for n in (2, 3, 4):
                cand = norm(" ".join(words[i:i + n]))
                ids = names.get(cand)
                if ids and len(ids) == 1 and ids[0] not in seen:
                    seen.add(ids[0])
                    nice = datetime.strptime(date[:10], "%Y-%m-%d").strftime("%b %-d, %Y")
                    out.append((ids[0], {"y": season_end(date), "d": date[:10], "k": k, "t": f"{nice}: {sent}"}))
    return out


def main():
    ps = json.load(open("data/player_seasons.json"))["players"]
    names = {}
    for pid, v in ps.items():
        names.setdefault(norm(v[0]), []).append(pid)
    req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0"})
    feed = json.load(urllib.request.urlopen(req, timeout=40))["transactions"]
    moves = json.load(open(OUT)) if os.path.exists(OUT) else {}
    added = 0
    for tx in feed:
        for pid, e in parse(tx["description"], tx["date"], names):
            lst = moves.setdefault(pid, [])
            if not any(x["d"] == e["d"] and x["t"] == e["t"] for x in lst):
                lst.append(e)
                added += 1
    for lst in moves.values():
        lst.sort(key=lambda x: x["d"])
    json.dump(moves, open(OUT, "w"), separators=(",", ":"))
    print("moves: added", added, "players", len(moves))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        names = {"rob dillingham": ["1"], "buddy hield": ["2"], "nique clifford": ["3"], "cam thomas": ["4"], "taj gibson": ["5"], "micah peavy": ["6"]}
        for d, t in [("Acquired G Rob Dillingham from Chicago Bulls for G Buddy Hield.", "2026-09-27T07:00Z"),
                     ("Traded G Nique Clifford to the Oklahoma City Thunder.", "2026-11-08T08:00Z"),
                     ("Signed G Cam Thomas to a rest-of-season contract. Waived C Tony Bradley.", "2026-12-02T08:00Z"),
                     ("Acquired G Micah Peavy, G Jordan Hawkins and draft considerations from New Orleans Pelicans for G AJ Johnson and F Taj Gibson.", "2026-09-08T07:00Z")]:
            for pid, e in parse(d, t, names):
                print(pid, e)
    else:
        main()
