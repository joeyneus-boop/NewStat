"""Updates the salary list inside index.html from ESPN's contract data (runs in the nightly job).
Only changes players ESPN has a current-season contract for; everyone else keeps the saved numbers.
Skips the whole update if ESPN looks broken (too few players or numbers far from what we had)."""
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from urllib.request import Request, urlopen

import unicodedata

from fetch_moves import norm as _norm


def norm(s):  # same as fetch_moves.norm but accents don't matter (Jokic = Jokić)
    return _norm("".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)))

BASE = "https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/athletes/%s/contracts/%d"
SAL = {"GS": "GSW", "NO": "NOP", "NY": "NYK", "PHX": "PHO", "SA": "SAS", "UTAH": "UTA", "WSH": "WAS", "BKN": "BRK", "CHA": "CHO"}


def get(url):
    for i in range(3):
        try:
            return json.load(urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
        except Exception as e:
            if getattr(e, "code", 0) == 404:
                return None
            time.sleep(1 + i)
    return None


def contract(pid, y0):
    out, tid = [], None
    for y in range(y0, y0 + 6):
        d = get(BASE % (pid, y))
        s = d.get("salary") if d else None
        if not s or s <= 0:
            break
        out.append(int(s))
        if tid is None:
            m = re.search(r"/teams/(\d+)", json.dumps(d.get("team") or {}))
            tid = m.group(1) if m else None
    return pid, (out, tid)


def main():
    stats = json.load(open("stats.json"))
    y0 = int(str(stats["season"])[:4]) if re.match(r"\d{4}", str(stats["season"])) else date.today().year
    html = open("index.html").read()
    m = re.search(r'(<script type="application/json" id="salData">)(.*?)(</script>)', html, re.S)
    sal = json.loads(m.group(2))
    # season key: ESPN calls the 2026-27 season "2027"
    y0 = 2027
    players = {norm(p["PLAYER"]): p for p in stats["players"]}
    ids = {k: p["ID"] for k, p in players.items()}
    with ThreadPoolExecutor(8) as ex:
        got = dict(ex.map(lambda pid: contract(pid, y0), set(ids.values())))
    # ESPN's record can belong to an old team (bought-out or traded players), so only trust a contract whose team
    # is the team the player is on now. Work out which ESPN team id goes with which code from the players themselves.
    from collections import Counter
    votes = {}
    for p in stats["players"]:
        c = got.get(p["ID"])
        if c and c[0] and c[1]:
            votes.setdefault(p["TEAM"], Counter())[c[1]] += 1
    tid_of = {t: v.most_common(1)[0][0] for t, v in votes.items()}
    team_of = {p["ID"]: p["TEAM"] for p in stats["players"]}
    got = {pid: (c[0] if c[0] and c[1] == tid_of.get(team_of.get(pid)) else []) for pid, c in got.items()}
    # the source lists a traded player once per team with his full salary each time; keep only the row for his current team
    cur = {norm(p["PLAYER"]): SAL.get(p["TEAM"], p["TEAM"]) for p in stats["players"]}
    seen, rows = {}, []
    for r in sal["p"]:
        k = norm(r[0])
        if k in seen:
            prev = rows[seen[k]]
            if prev[2] != cur.get(k) and r[2] == cur.get(k):
                rows[seen[k]] = r
            continue
        seen[k] = len(rows)
        rows.append(r)
    # a player's team is whatever the stats say now; drop tiny contracts for people who aren't on any roster (cuts)
    rows = [r for r in rows if not (norm(r[0]) not in cur and r[3] and r[3][0] < 1_000_000)]
    moved = 0
    for r in rows:
        c = cur.get(norm(r[0]))
        if c and c != r[2]:
            r[2] = c
            moved += 1
    print("team fixed from stats:", moved)
    print("duplicate rows removed:", len(sal["p"]) - len(rows))
    sal["p"] = rows
    have = [r for r in sal["p"]]
    if sal.get("src") == "Capsheets.com":
        # Capsheets (scraped by merge_capsheets.py) is the source of truth; ESPN only has year one and goes stale on re-signings
        sal["asof"] = date.today().isoformat()
        html = html[:m.start(2)] + json.dumps(sal, separators=(",", ":"), ensure_ascii=False) + html[m.end(2):]
        open("index.html", "w").write(html)
        print("Capsheets salaries kept; only team changes applied.")
        return
    n_match = n_change = 0
    diffs = []
    for r in have:
        pid = ids.get(norm(r[0]))
        c = got.get(pid) if pid else None
        if not c:
            continue
        n_match += 1
        if r[3] and r[3][0]:
            diffs.append(abs(c[0] - r[3][0]) / max(r[3][0], 1))
    print("ESPN contracts found:", sum(1 for v in got.values() if v), "of", len(got), "| matched to our list:", n_match, "of", len(have))
    if n_match < 0.5 * len(have) or not diffs:
        print("Too few matches, leaving salaries alone.")
        return
    diffs.sort()
    if diffs[len(diffs) // 2] > 0.25:
        print("ESPN numbers look very different from ours (median %.0f%%), leaving salaries alone." % (100 * diffs[len(diffs) // 2]))
        return
    known = {norm(r[0]) for r in sal["p"]}
    for r in have:
        pid = ids.get(norm(r[0]))
        c = got.get(pid) if pid else None
        if c and c[0] != (r[3][0] if r[3] else None):
            # ESPN only has the current season, so replace year one and keep the later years we already have
            r[3] = [c[0]] + list(r[3][1:])
            n_change += 1
        p = players.get(norm(r[0]))
        if p and c:
            code = SAL.get(p["TEAM"], p["TEAM"])
            if code != r[2]:
                r[2] = code
    added = 0
    for k, p in players.items():
        c = got.get(p["ID"])
        if k not in known and c and (p.get("GP") or 0) > 0:
            sal["p"].append([p["PLAYER"], "espn" + p["ID"], SAL.get(p["TEAM"], p["TEAM"]), c, sum(c)])
            added += 1
    sal["asof"] = date.today().isoformat()
    sal["src"] = "Basketball-Reference.com and ESPN"
    html = html[:m.start(2)] + json.dumps(sal, separators=(",", ":"), ensure_ascii=False) + html[m.end(2):]
    open("index.html", "w").write(html)
    print("salaries updated:", n_change, "changed,", added, "added")


if __name__ == "__main__":
    main()
