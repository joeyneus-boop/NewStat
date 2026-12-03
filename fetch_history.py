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


TEAMS = "Hawks Celtics Nets Hornets Bobcats Bulls Cavaliers Mavericks Nuggets Pistons Warriors Rockets Pacers Clippers Lakers Grizzlies Heat Bucks Timberwolves Pelicans Knicks Thunder SuperSonics Sonics Magic 76ers Suns Blazers Kings Spurs Raptors Jazz Wizards Bullets".split()


def intro(title):
    e = get({"action": "query", "prop": "extracts", "explaintext": 1, "redirects": 1, "titles": title})
    pg = next(iter(((e or {}).get("query") or {}).get("pages", {}).values()), {})
    return pg.get("title", title), pg.get("extract", "")


def find_page(name, y1):
    cands = [name, name + " (basketball)"]
    s = get({"action": "query", "list": "search", "srsearch": f'"{name}" NBA basketball player', "srlimit": 4})
    cands += [h["title"] for h in ((s or {}).get("query") or {}).get("search", [])]
    seen = set()
    for c in cands:
        if c in seen or c.startswith("List of"):
            continue
        seen.add(c)
        t, txt = intro(c)
        if txt and re.search(r"basketball", txt[:500], re.I) and re.search(r"NBA|National Basketball Association", txt[:4000]) and str(y1 - 1) in txt:
            return t, txt
    return None, ""


def kind_of(s):
    l = s.lower()
    if re.search(r"\b(traded|trade|acquired|dealt|sign-and-trade)\b", l): return "Trade"
    if re.search(r"waivers", l): return "Claimed off waivers"
    if re.search(r"\b(selected|drafted)\b", l): return "Draft"
    if re.search(r"\bsign(ed|ing)?\b|free agent|free agency", l): return "Signed"
    if re.search(r"\b(waived|released|bought out|buyout)\b", l): return "Released"
    return None


def parse_date(sent, start):
    m = re.search(r"\b(\d{1,2}) (" + "|".join(MONTHS) + r")(?:,? (\d{4}))?", sent) or None
    if m:
        d, mo, y = int(m.group(1)), MONTHS[m.group(2)], int(m.group(3) or start)
        return f"{y:04d}-{mo:02d}-{d:02d}"
    m = re.search(r"\b(" + "|".join(MONTHS) + r") (\d{1,2})(?:, (\d{4}))?", sent)
    if m:
        mo, d, y = MONTHS[m.group(1)], int(m.group(2)), int(m.group(3) or start)
        return f"{y:04d}-{mo:02d}-{d:02d}"
    return ""


def sections(txt):
    parts = re.split(r"\n(={2,4}) (.+?) \1\n", txt)
    out = []
    for i in range(1, len(parts) - 2, 3):
        head, body = parts[i + 1], parts[i + 2]
        m = re.search(r"\((\d{4})(?:\s*[–-]\s*(\d{4}|present))?\)\s*$", head)
        if not m or not any(t in head for t in TEAMS):
            continue
        sents = [clean(x) for x in re.split(r"(?<=[.!?])\s+(?=[A-Z])", body.strip()) if len(x.strip()) > 25][:3]
        start = int(m.group(1)); kind = None; date = ""
        for sn in sents:
            k = kind_of(sn)
            if k:
                kind, date = k, parse_date(sn, start)
                break
        if not kind:
            continue
        yr = int(date[:4]) if date else start
        mo = int(date[5:7]) if date else 7
        out.append({"y": yr + (1 if mo >= 7 else 0), "k": kind, "d": date, "h": head})
    return out


def clean(s):
    s = re.sub(r"\[\d+\]|\[[a-z]\]", "", s)
    return re.sub(r"\s+", " ", s).strip()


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
                for e in data["m"]: print("   ", e["y"], e["k"], e["d"], "|", e["h"])
        time.sleep(0.2)
    print("done", done)


if __name__ == "__main__":
    main()
