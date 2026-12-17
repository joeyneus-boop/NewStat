"""Moves traded players to their new team the same day ESPN lists the trade (before its rosters catch up).
Reads data/transactions.json (built by fetch_moves.py). Safe to run every night: a player only moves while the data still shows
the team he was traded from, so once ESPN's rosters catch up it does nothing. Patches the same files as apply_overrides.py."""
import json
import re
from datetime import datetime, timedelta

from fetch_moves import norm
from apply_overrides import load, save

SAL = {"GS": "GSW", "NO": "NOP", "NY": "NYK", "PHX": "PHO", "SA": "SAS", "UTAH": "UTA", "WSH": "WAS", "BKN": "BRK", "CHA": "CHO"}


def main():
    log = load("data/transactions.json") or []
    stats = load("stats.json")
    ps = load("data/player_seasons.json")
    if not log or not stats or not ps:
        return
    names = {}
    for pid, v in ps["players"].items():
        names.setdefault(norm(v[0]), []).append(pid)
    cutoff = (datetime.utcnow() - timedelta(days=30)).strftime("%Y-%m-%d")
    rows = {p["ID"]: p for p in stats["players"]}
    form = load("data/form/current.json")
    moves = load("data/moves.json") or {}
    html = open("index.html").read()
    changed = set()
    try:
        cy = int(re.search(r"(\d{4})-(\d{2})", stats.get("season", "")).group(1)) + 1
    except Exception:
        cy = None
    for r in sorted((r for r in log if r["k"] == "Trade" and r["d"] >= cutoff and not r.get("m") and len(r["tm"]) == 2), key=lambda r: r["d"]):
        a, b = r["tm"]
        t = r["t"]
        # "Acquired X, Y from B in exchange for Z": X, Y go to the logging team (a), Z goes to b
        m = re.match(r"Acquired (.*?)(?: from [A-Z][^,]*?)? (?:in exchange for|for) (.*)$", t.rstrip("."))
        if not m:
            continue
        for part, dest, src in ((m.group(1), a, b), (m.group(2), b, a)):
            words = re.findall(r"[A-Za-z'.\-]+", part)
            seen = set()
            for i in range(len(words)):
                for n in (2, 3, 4):
                    ids = names.get(norm(" ".join(words[i:i + n])))
                    if not ids or len(ids) != 1 or ids[0] in seen:
                        continue
                    pid = ids[0]
                    seen.add(pid)
                    row = rows.get(pid)
                    if not row or row["TEAM"] != src or row["TEAM"] == dest:
                        continue
                    row["TEAM"] = dest
                    changed.add("stats.json")
                    if form and pid in form.get("players", {}) and form["players"][pid].get("team") == src:
                        form["players"][pid]["team"] = dest
                        changed.add("form")
                    prow = ps["players"][pid][3]
                    if prow and cy and prow[-1][0] == cy and prow[-1][1] == src:
                        prow[-1][1] = dest
                        changed.add("ps")
                    i0 = html.find('["' + row["PLAYER"] + '"')
                    if i0 > -1:
                        j = html.find("]", i0)
                        seg = html[i0:j]
                        new = seg.replace('"' + SAL.get(src, src) + '"', '"' + SAL.get(dest, dest) + '"', 1)
                        if new != seg:
                            html = html[:i0] + new + html[j:]
                            changed.add("html")
                    print("moved", row["PLAYER"], src, "->", dest)
    if "stats.json" in changed:
        save("stats.json", stats)
    if "form" in changed:
        save("data/form/current.json", form)
    if "ps" in changed:
        save("data/player_seasons.json", ps)
    if "html" in changed:
        open("index.html", "w").write(html)
    print("trades applied:", sorted(changed) or "nothing to do")


if __name__ == "__main__":
    main()
