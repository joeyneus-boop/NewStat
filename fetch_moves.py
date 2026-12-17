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


def sentence_kind(sent):
    w = sent.split(" ")[0]
    if w in ("Acquired", "Traded", "Received"):
        return "Trade"
    if w in ("Signed", "Claimed"):
        return "Signing"
    if w in ("Re-signed", "Resigned", "Exercised", "Guaranteed", "Converted", "Extended"):
        return "Contract"
    if w in ("Waived", "Placed"):
        return "Waived"
    if w == "Assigned" or "G-League" in sent or "G League" in sent:
        return "G League"
    if w in ("Fired", "Hired", "Announced", "Named", "Promoted"):
        return "Front office"
    return "Other"


def build_log(feed):
    """data/transactions.json: every move ESPN lists, one row per sentence, newest first.
    Trades are merged into one row (tm = both teams). Rows are {d, k, tm, t}. Manual trades from data/overrides.json
    are included until ESPN lists them."""
    loc = {}
    for tx in feed:
        t = tx.get("team") or {}
        if t.get("abbreviation"):
            for key in (t.get("location"), t.get("name"), t.get("displayName"), t.get("shortDisplayName")):
                if key:
                    loc[key.lower()] = t["abbreviation"]
            loc.update({"la clippers": "LAC", "clippers": "LAC", "la lakers": "LAL", "lakers": "LAL"} if t["abbreviation"] in ("LAC", "LAL") else {})

    def partner(sent):
        m = re.search(r"\bfrom (?:the )?([A-Z][A-Za-z.\' ]+?)(?: in exchange| for|[.,]|$)", sent)
        if m:
            name = re.sub(r"^the ", "", m.group(1).strip().lower()).replace(".", "")
            for key, ab in loc.items():
                if key == name or name.endswith(key) or key.endswith(name):
                    return ab
        m = re.search(r"\bto (?:the )?([A-Z][A-Za-z.\' ]+?)(?:[.,]|$)", sent)
        if m and sent.startswith("Traded"):
            return loc.get(m.group(1).strip().lower())
        return None

    rows = {}
    for tx in feed:
        ab = (tx.get("team") or {}).get("abbreviation")
        d = tx["date"][:10]
        desc = re.sub(r"\b([A-Z])\.([A-Z])\.", lambda m: m.group(1) + "\u2024" + m.group(2) + "\u2024", tx["description"])
        for sent in [x.strip().replace("\u2024", ".") for x in re.split(r"(?<=\.)\s+(?=[A-Z])", desc) if x.strip()]:
            k = sentence_kind(sent)
            tm = [ab] if ab else []
            if k == "Trade":
                p = partner(sent)
                if p and p not in tm:
                    tm.append(p)
            key = (d, k, tuple(sorted(tm)) if k == "Trade" else tuple(tm), sent if k != "Trade" else "")
            if k == "Trade" and key in rows:
                continue
            rows[key] = {"d": d, "k": k, "tm": tm, "t": sent}
    out = list(rows.values())
    # our own record of trades ESPN hasn't listed yet
    try:
        for tr in json.load(open("data/overrides.json")).get("trades", []):
            tm = sorted({p["from"] for p in tr["players"]} | {p["to"] for p in tr["players"]})
            if not any(r["k"] == "Trade" and sorted(r["tm"]) == tm and abs((datetime.strptime(r["d"], "%Y-%m-%d") - datetime.strptime(tr["date"], "%Y-%m-%d")).days) <= 1 for r in out):
                out.append({"d": tr["date"], "k": "Trade", "tm": tm, "t": tr["note"], "m": 1})
    except Exception:
        pass
    # moves ESPN's feed leaves out (typed in data/manual_transactions.json); dropped once the feed lists the same person
    try:
        for r in json.load(open("data/manual_transactions.json")):
            names = re.findall(r"[A-Z][a-z]+ [A-Z][a-z]+", r["t"])
            if any(x["k"] == r["k"] and set(x["tm"]) & set(r["tm"]) and abs((datetime.strptime(x["d"], "%Y-%m-%d") - datetime.strptime(r["d"], "%Y-%m-%d")).days) <= 3 and any(n in x["t"] for n in names) for x in out if not x.get("m")):
                continue
            out.append(dict(r, m=1))
    except Exception:
        pass
    # keep what we saved before (ESPN's feed only goes back about a year)
    try:
        old = json.load(open("data/transactions.json"))
        seen = {(r["d"], r["k"], tuple(sorted(r["tm"])), r["t"]) for r in out}
        first = min(r["d"] for r in out if not r.get("m")) if out else "0"
        for r in old:
            if r["d"] >= first:
                continue
            key = (r["d"], r["k"], tuple(sorted(r["tm"])), r["t"])
            if key in seen or r.get("m"):
                continue
            if r["k"] == "Trade" and any(x["k"] == "Trade" and x["d"] == r["d"] and sorted(x["tm"]) == sorted(r["tm"]) for x in out):
                continue
            out.append(r)
    except Exception:
        pass
    out.sort(key=lambda r: (r["d"], r["t"]), reverse=True)
    json.dump(out, open("data/transactions.json", "w"), separators=(",", ":"), ensure_ascii=False)
    print("transactions logged:", len(out))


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
    build_log(feed)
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
