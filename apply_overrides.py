"""Applies trades ESPN's feeds haven't caught up with yet (data/overrides.json). Safe to run every night:
a player is only changed while the data still shows the old team, so once ESPN catches up this does nothing.
Patches: stats.json, data/form/current.json, data/player_seasons.json (current season), data/moves.json, index.html salaries."""
import json
import os
from datetime import datetime


def load(p):
    try:
        with open(p) as f:
            return json.load(f)
    except Exception:
        return None


def save(p, d):
    with open(p, "w") as f:
        json.dump(d, f, separators=(",", ":"), ensure_ascii=False)


def main():
    ov = (load("data/overrides.json") or {}).get("trades") or []
    if not ov:
        return
    stats = load("stats.json")
    form = load("data/form/current.json")
    ps = load("data/player_seasons.json")
    moves = load("data/moves.json") or {}
    cy = None
    try:
        import re
        cy = int(re.search(r"(\d{4})-(\d{2})", stats.get("season", "")).group(1)) + 1
    except Exception:
        pass
    html = open("index.html").read()
    changed = set()
    for tr in ov:
        d = datetime.strptime(tr["date"], "%Y-%m-%d")
        label = d.strftime("%b %-d, %Y")
        for pl in tr["players"]:
            pid = pl["id"]
            for row in (stats or {}).get("players", []):
                if row.get("ID") == pid and row.get("TEAM") == pl["from"]:
                    row["TEAM"] = pl["to"]
                    changed.add("stats.json")
            if form:
                v = (form.get("players") or {}).get(pid)
                if v and v.get("team") == pl["from"]:
                    v["team"] = pl["to"]
                    changed.add("form")
            if ps and pid in ps.get("players", {}):
                rows = ps["players"][pid][3]
                if rows and rows[-1][0] == cy and rows[-1][1] == pl["from"]:
                    rows[-1][1] = pl["to"]
                    changed.add("ps")
            lst = moves.setdefault(pid, [])
            if not any(m.get("k") == "Trade" and m.get("d") == tr["date"] for m in lst):
                lst.append({"y": cy, "d": tr["date"], "k": "Trade", "t": f"{label}: {tr['note']}"})
                lst.sort(key=lambda m: m.get("d") or "")
                changed.add("moves")
            a, b = f'["{pl["name"]}"', None
            i = html.find(a)
            if i > -1:
                j = html.find("]", i)
                seg = html[i:j]
                new = seg.replace(f'"{pl["salFrom"]}"', f'"{pl["salTo"]}"', 1)
                if new != seg:
                    html = html[:i] + new + html[j:]
                    changed.add("html")
    if "stats.json" in changed:
        save("stats.json", stats)
    if "form" in changed:
        save("data/form/current.json", form)
    if "ps" in changed:
        save("data/player_seasons.json", ps)
    if "moves" in changed:
        save("data/moves.json", moves)
    if "html" in changed:
        open("index.html", "w").write(html)
    print("overrides applied:", sorted(changed) or "nothing to do")


if __name__ == "__main__":
    main()
