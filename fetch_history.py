"""Builds data/history/<espn_id>.json: how a player arrived at each team, taken from the opening
sentences of each team section of his Wikipedia article (CC BY-SA 4.0, linked in the app).
Resumable: skips players that already have a file. Env: ONLY="Name,Name" to test, LIMIT=n."""
import json, os, re, sys, time, urllib.parse, urllib.request

UA = {"User-Agent": "NewStatBot/1.0 (https://newstat.app; fan stats site)"}
API = "https://en.wikipedia.org/w/api.php"
OUT = "data/history"
MONTHS = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}


def get(params):
    for t in range(3):
        try:
            r = urllib.request.Request(API + "?" + urllib.parse.urlencode(params) + "&format=json", headers=UA)
            return json.load(urllib.request.urlopen(r, timeout=30))
        except Exception:
            time.sleep(2 + t * 3)
    return None


def find_page(name, y1):
    s = get({"action": "query", "list": "search", "srsearch": f'"{name}" NBA basketball player', "srlimit": 4})
    for hit in ((s or {}).get("query") or {}).get("search", []):
        t = hit["title"]
        e = get({"action": "query", "prop": "extracts", "explaintext": 1, "format": "json", "titles": t})
        txt = next(iter(((e or {}).get("query") or {}).get("pages", {}).values()), {}).get("extract", "")
        if "National Basketball Association" in txt[:6000] and re.search(r"basketball player", txt[:1500], re.I):
            if re.search(r"\b(19|20)\d\d\b", txt) and str(y1 - 1) in txt:
                return t, txt
    return None, ""


def kind_of(s):
    l = s.lower()
    if re.search(r"\b(traded|trade|acquired|dealt)\b", l): return "Trade"
    if re.search(r"\bclaimed\b.*waivers|waivers", l): return "Claimed off waivers"
    if re.search(r"\b(selected|drafted|draft pick)\b", l): return "Draft"
    if re.search(r"\b(waived|released|bought out|buyout)\b", l) and "signed" not in l: return "Waived"
    if re.search(r"\bfree agent|free agency|re-signed|signed|signing\b", l): return "Free agency / signing"
    return "Move"


def clean(s):
    s = re.sub(r"\[\d+\]|\[[a-z]\]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def sections(txt):
    parts = re.split(r"\n(={2,4}) (.+?) \1\n", txt)
    out = []
    for i in range(1, len(parts) - 2, 3):
        head, body = parts[i + 1], parts[i + 2]
        m = re.search(r"\((\d{4})(?:\s*[–-]\s*(\d{4}|present))?\)\s*$", head)
        if not m:
            continue
        sents = [clean(x) for x in re.split(r"(?<=[.!?])\s+(?=[A-Z])", body.strip()) if len(x.strip()) > 25]
        if not sents:
            continue
        txts = sents[:2]
        first = txts[0]
        start = int(m.group(1))
        mo = re.search(r"\b(?:On )?(" + "|".join(MONTHS) + r")\b", first)
        end_year = start + (1 if (not mo or MONTHS[mo.group(1)] >= 7) else 0)
        out.append({"y": end_year, "w": 1, "k": kind_of(" ".join(txts)), "t": " ".join(txts), "h": head})
    return out


def main():
    ps = json.load(open("data/player_seasons.json"))["players"]
    only = [x.strip() for x in os.environ.get("ONLY", "").split(",") if x.strip()]
    limit = int(os.environ.get("LIMIT", "0") or 0)
    os.makedirs(OUT, exist_ok=True)
    todo = []
    for pid, v in ps.items():
        teams = {r[1] for r in v[3]}
        if only and v[0] not in only:
            continue
        if not only and (len(teams) < 2 or os.path.exists(f"{OUT}/{pid}.json")):
            continue
        todo.append((-(v[3][-1][0]), pid, v))
    todo.sort()  # most recently active first
    done = 0
    for _, pid, v in todo:
        if limit and done >= limit:
            break
        t, txt = find_page(v[0], v[3][0][0])
        data = {"u": t, "m": sections(txt) if t else []}
        json.dump(data, open(f"{OUT}/{pid}.json", "w"), separators=(",", ":"))
        done += 1
        if only or done % 25 == 0:
            print(v[0], "->", t, len(data["m"]), flush=True)
            if only:
                for e in data["m"]: print("   ", e["y"], e["k"], "|", e["h"], "|", e["t"][:200])
        time.sleep(0.2)
    print("done", done)


if __name__ == "__main__":
    main()
