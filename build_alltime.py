"""Builds data/alltime.json: top-30 leaderboards (career total, career average, best season) for many stats,
from every season file in the repo (1985 to today). Totals are per-game average x games played."""
import json
import os
from datetime import datetime, timezone

import build_career as bc

TOP = 30
# key: (label, group, unit, kind)  kind: "count" = per-game stat that has a career total; "pct"; "season" = already a season total
STATS = {
    "PTS": ("Points", "Scoring", "points", "count"), "FGM": ("Field goals made", "Scoring", "made", "count"), "FGA": ("Field goal attempts", "Scoring", "attempts", "count"),
    "FG3M": ("Threes made", "Scoring", "threes", "count"), "FG3A": ("Three-point attempts", "Scoring", "attempts", "count"),
    "FTM": ("Free throws made", "Scoring", "made", "count"), "FTA": ("Free throw attempts", "Scoring", "attempts", "count"),
    "FG_PCT": ("Field goal %", "Scoring", "%", "pct"), "FG3_PCT": ("3-point %", "Scoring", "%", "pct"), "FT_PCT": ("Free throw %", "Scoring", "%", "pct"),
    "TS_PCT": ("True shooting %", "Scoring", "%", "pct"), "EFG_PCT": ("Effective FG %", "Scoring", "%", "pct"),
    "REB": ("Rebounds", "Rebounding", "rebounds", "count"), "OREB": ("Offensive rebounds", "Rebounding", "rebounds", "count"), "DREB": ("Defensive rebounds", "Rebounding", "rebounds", "count"),
    "AST": ("Assists", "Playmaking", "assists", "count"), "TOV": ("Turnovers", "Playmaking", "turnovers", "count"),
    "STL": ("Steals", "Defense", "steals", "count"), "BLK": ("Blocks", "Defense", "blocks", "count"), "PF": ("Personal fouls", "Defense", "fouls", "count"),
    "MIN": ("Minutes", "Games", "minutes", "count"), "GP": ("Games played", "Games", "games", "gp"), "GS": ("Games started", "Games", "starts", "season"),
    "DD2": ("Double-doubles", "Games", "double-doubles", "season"), "TD3": ("Triple-doubles", "Games", "triple-doubles", "season"),
    "PER": ("PER", "Efficiency", "PER", "pct"),
}
# career qualifiers for percentage stats (on career totals) and single-season qualifiers
Q_CAREER = {"FG_PCT": ("FGM", 2000), "FG3_PCT": ("FG3M", 300), "FT_PCT": ("FTM", 1200), "TS_PCT": ("PTS", 8000), "EFG_PCT": ("PTS", 8000), "PER": ("MIN", 15000)}
Q_SEASON = {"FG_PCT": ("FGM", 300), "FG3_PCT": ("FG3M", 82), "FT_PCT": ("FTM", 125), "TS_PCT": ("PTS", 1500), "EFG_PCT": ("PTS", 1500), "PER": ("MIN", 1000)}


def n(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else 0


def main():
    seasons = bc.load_seasons()
    people = {}
    for y, label, players in seasons:
        for p in players:
            pid, gp = p.get("ID"), n(p.get("GP"))
            if not pid or gp <= 0:
                continue
            a = people.setdefault(pid, {"name": p.get("PLAYER"), "gp": 0, "ns": 0, "tot": {}, "w": {}, "wm": 0, "seasons": [], "tm": ""})
            a["name"] = p.get("PLAYER") or a["name"]
            a["gp"] += gp
            a["ns"] += 1
            a["tm"] = p.get("TEAM") or a["tm"]
            row = {"y": y, "tm": p.get("TEAM"), "gp": gp}
            for k, (lab, grp, unit, kind) in STATS.items():
                v = n(p.get(k))
                if kind == "count":
                    t = v * gp
                    a["tot"][k] = a["tot"].get(k, 0) + t
                    row[k] = v
                    row[k + "_t"] = t
                elif kind == "season":
                    a["tot"][k] = a["tot"].get(k, 0) + v
                    row[k] = v
                elif kind == "pct":
                    row[k] = v
            m = n(p.get("MIN")) * gp
            a["wm"] += m
            for k in ("PER",):
                a["w"][k] = a["w"].get(k, 0) + n(p.get(k)) * m
            a["tot"]["GP"] = a["gp"]
            a["seasons"].append(row)
    out = {}
    for k, (lab, grp, unit, kind) in STATS.items():
        ent = {"label": lab, "group": grp, "unit": unit, "tot": [], "avg": [], "best": []}
        tot, avg, best = [], [], []
        for pid, a in people.items():
            nm = a["name"]
            if kind in ("count", "gp", "season"):
                t = a["tot"].get(k, 0)
                if t > 0:
                    tot.append((t, pid, nm, f'{int(a["gp"]):,} games · {a["ns"]} seasons'))
            if kind == "count" and k != "GP" and a["gp"] >= 400:
                avg.append((a["tot"].get(k, 0) / a["gp"], pid, nm, f'{int(a["gp"]):,} games'))
            if kind == "pct":
                if k == "PER":
                    qk, qv = Q_CAREER[k]
                    if a["wm"] >= qv:
                        avg.append((a["w"]["PER"] / a["wm"], pid, nm, f'{int(a["gp"]):,} games'))
                else:
                    T = a["tot"]
                    # career % from totals needs makes/attempts; recomputed below via seasons
                    pass
            bs = None
            for r in a["seasons"]:
                if kind == "gp" or k == "GP" or r["gp"] < 50:
                    continue
                if kind == "pct":
                    if k in Q_SEASON:
                        qk, qv = Q_SEASON[k]
                        base = r.get(qk + "_t", 0) if qk != "MIN" else r.get("MIN_t", 0)
                        if base < qv:
                            continue
                if r.get(k, 0) > 0 and (bs is None or r[k] > bs[k]):
                    bs = r
            if bs:
                best.append((bs[k], pid, nm, f'{bs["y"] - 1}-{str(bs["y"])[-2:]} · {bs["tm"]} · {int(bs["gp"])} games'))
        ent["_t"], ent["_a"], ent["_b"] = tot, avg, best
        out[k] = ent
    # career percentages from totals
    def career_pct(num_k, den_k, qual_k, qual_v, scale=100):
        res = []
        for pid, a in people.items():
            d = a["tot"].get(den_k, 0)
            if d > 0 and a["tot"].get(qual_k, 0) >= qual_v:
                res.append((a["tot"].get(num_k, 0) / d * scale, pid, a["name"], f'{int(a["gp"]):,} games'))
        return res
    out["FG_PCT"]["_a"] = career_pct("FGM", "FGA", "FGM", 2000)
    out["FG3_PCT"]["_a"] = career_pct("FG3M", "FG3A", "FG3M", 300)
    out["FT_PCT"]["_a"] = career_pct("FTM", "FTA", "FTM", 1200)
    ts, ef = [], []
    for pid, a in people.items():
        t = a["tot"]
        if t.get("PTS", 0) >= 8000 and t.get("FGA", 0) > 0:
            ts.append((t["PTS"] / (2 * (t["FGA"] + 0.44 * t.get("FTA", 0))) * 100, pid, a["name"], f'{int(a["gp"]):,} games'))
            ef.append(((t["FGM"] + 0.5 * t.get("FG3M", 0)) / t["FGA"] * 100, pid, a["name"], f'{int(a["gp"]):,} games'))
    out["TS_PCT"]["_a"], out["EFG_PCT"]["_a"] = ts, ef
    final = {}
    for k, e in out.items():
        kind = STATS[k][3]
        res = {"label": e["label"], "group": e["group"], "unit": e["unit"]}
        for mode, key, rev in (("tot", "_t", True), ("avg", "_a", True), ("best", "_b", True)):
            lst = sorted(e[key], key=lambda x: -x[0])[:TOP]
            if lst:
                dec = 0 if (mode == "tot" or kind == "season") else 1
                res[mode] = [[pid, nm, round(v, dec) if dec else int(round(v)), sub] for v, pid, nm, sub in lst]
        final[k] = res
    os.makedirs("data", exist_ok=True)
    with open("data/alltime.json", "w") as f:
        json.dump({"updated": datetime.now(timezone.utc).isoformat(timespec="minutes"), "stats": final}, f, separators=(",", ":"), ensure_ascii=False)
    print({k: [m for m in ("tot", "avg", "best") if m in v] for k, v in final.items()})


if __name__ == "__main__":
    main()
