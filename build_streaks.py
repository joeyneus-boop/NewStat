"""Longest streaks of consecutive games meeting a stat condition, by age group -> data/streaks.json.
Reads data/glog/*.json (regular season only; a streak is consecutive games the player played)."""
import glob, json, os, datetime as dt

K = ["DATE", "YEAR", "TYPE", "OPP", "HA", "RES", "MIN", "PTS", "REB", "AST", "STL", "BLK", "TOV", "FGM", "FGA", "FG3M", "FG3A", "FTM", "FTA", "PF"]
I = {k: i for i, k in enumerate(K)}
v = lambda g, k: g[I[k]] or 0

CONDS = []                                  # (id, group, label, test)
def add(group, label, test): CONDS.append((f"c{len(CONDS)}", group, label, test))
for n in (10, 15, 20, 25, 30, 35, 40): add("Points", f"{n}+ points", lambda g, n=n: v(g, "PTS") >= n)
for n in (5, 8, 10, 12, 15): add("Rebounds", f"{n}+ rebounds", lambda g, n=n: v(g, "REB") >= n)
for n in (4, 6, 8, 10, 12): add("Assists", f"{n}+ assists", lambda g, n=n: v(g, "AST") >= n)
for n in (2, 3, 4): add("Defense", f"{n}+ steals", lambda g, n=n: v(g, "STL") >= n)
for n in (2, 3, 4): add("Defense", f"{n}+ blocks", lambda g, n=n: v(g, "BLK") >= n)
for n in (2, 3, 4, 5, 6, 7): add("Threes", f"{n}+ threes made", lambda g, n=n: v(g, "FG3M") >= n)
for p, r in ((10, 5), (15, 5), (15, 8), (20, 5), (20, 8), (20, 10), (25, 5), (25, 8), (25, 10), (30, 10)):
    add("Points + rebounds", f"{p}+ points and {r}+ rebounds", lambda g, p=p, r=r: v(g, "PTS") >= p and v(g, "REB") >= r)
for p, a in ((15, 5), (20, 5), (20, 8), (25, 5), (25, 8), (25, 10)):
    add("Points + assists", f"{p}+ points and {a}+ assists", lambda g, p=p, a=a: v(g, "PTS") >= p and v(g, "AST") >= a)
for p, r, a in ((10, 5, 5), (15, 5, 5), (20, 5, 5), (20, 8, 5), (20, 10, 5), (25, 5, 5), (25, 8, 8)):
    add("Three stats", f"{p}+ pts, {r}+ reb, {a}+ ast", lambda g, p=p, r=r, a=a: v(g, "PTS") >= p and v(g, "REB") >= r and v(g, "AST") >= a)
add("Milestones", "Double-double", lambda g: sum(v(g, k) >= 10 for k in ("PTS", "REB", "AST", "STL", "BLK")) >= 2)
add("Milestones", "Triple-double", lambda g: sum(v(g, k) >= 10 for k in ("PTS", "REB", "AST", "STL", "BLK")) >= 3)
add("Milestones", "20+ points on 50%+ shooting", lambda g: v(g, "PTS") >= 20 and v(g, "FGA") >= 8 and v(g, "FGM") / v(g, "FGA") >= .5)
add("Milestones", "20+ points with 2 or fewer turnovers", lambda g: v(g, "PTS") >= 20 and v(g, "TOV") <= 2)
add("Milestones", "20+ points and 3+ threes", lambda g: v(g, "PTS") >= 20 and v(g, "FG3M") >= 3)
add("Milestones", "10+ assists with 2 or fewer turnovers", lambda g: v(g, "AST") >= 10 and v(g, "TOV") <= 2)
add("Milestones", "Scored in double figures", lambda g: v(g, "PTS") >= 10)
add("Milestones", "At least 1 steal and 1 block", lambda g: v(g, "STL") >= 1 and v(g, "BLK") >= 1)

FILTERS = [("all", "Any age", None), ("teen", "Teenagers (under 20)", 20), ("u21", "Under 21", 21), ("u23", "Under 23", 23), ("rookie", "Rookie season", "rookie")]


def age_ok(flt, g, dob, first_year):
    if flt == "all": return True
    if flt == "rookie": return g[I["YEAR"]] == first_year
    if not dob: return False
    y, m, d = (int(x) for x in dob.split("-"))
    gy, gm, gd = (int(x) for x in g[0].split("-"))
    age = gy - y - ((gm, gd) < (m, d))
    return age < dict((f[0], f[2]) for f in FILTERS)[flt]


def main():
    players = []
    for f in glob.glob("data/glog/*.json"):
        d = json.load(open(f))
        gm = [g for g in d["g"] if g[2] == "R" and g[I["MIN"]] is not None and (g[I["MIN"]] or 0) > 0]
        gm.sort(key=lambda g: g[0])
        if gm: players.append((d["id"], d["name"], d.get("dob", ""), gm))
    newest = max(p[3][-1][0] for p in players)
    cutoff = (dt.date.fromisoformat(newest) - dt.timedelta(days=10)).isoformat()
    out = {"updated": newest, "conds": [{"id": c[0], "group": c[1], "label": c[2]} for c in CONDS],
           "filters": [{"id": f[0], "label": f[1]} for f in FILTERS], "d": {}}
    for cid, grp, lab, test in CONDS:
        for fid, flab, _ in FILTERS:
            best, act = [], []
            for pid, name, dob, gm in players:
                first = gm[0][1]
                run = 0; bl = 0; bs = be = None; start = None
                for i, g in enumerate(gm):
                    if age_ok(fid, g, dob, first) and test(g):
                        if run == 0: start = i
                        run += 1
                        if run > bl: bl, bs, be = run, start, i
                    else:
                        run = 0
                if bl >= 2: best.append([pid, name, bl, gm[bs][0], gm[be][0], 0])
                # ongoing: streak that includes the player's latest game
                if run >= 2 and gm[-1][0] >= cutoff:
                    act.append([pid, name, run, gm[start][0], gm[-1][0], 1])
                    if run == bl: best[-1][5] = 1
            best.sort(key=lambda r: (-r[2], r[3])); act.sort(key=lambda r: (-r[2], r[3]))
            if best: out["d"][f"{cid}|{fid}"] = {"top": best[:10], "act": act[:8]}
    json.dump(out, open("data/streaks.json", "w"), separators=(",", ":"))
    print("lists:", len(out["d"]), "size KB:", os.path.getsize("data/streaks.json") // 1024)


if __name__ == "__main__":
    main()
