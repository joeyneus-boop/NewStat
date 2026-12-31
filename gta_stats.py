"""Box-score aggregates for a date window: player lines and team results/margins (from data/glog + stats.json).
Traded players are re-attached to the team they played for that night (matching each row's opponent); games are paired by (team, opponent, date +/-1 day) because ESPN dates are UTC."""
import json, glob, collections, datetime
def compute(start, end, min_gp=10, min_mpg=20):
    S = {p["ID"]: p for p in json.load(open("stats.json"))["players"]}
    rows = []
    for f in glob.glob("data/glog/*.json"):
        pid = f.split("/")[-1][:-5]
        if pid not in S: continue
        for r in json.load(open(f))["g"]:
            if r[1] == 2027 and r[2] == "R" and start <= r[0] <= end: rows.append((pid, S[pid]["TEAM"], r))
    cnt = collections.Counter((r[0], tm, r[3]) for _, tm, r in rows)
    valid = {k for k, v in cnt.items() if v >= 3 and cnt.get((k[0], k[2], k[1]), 0) >= 3}
    by = collections.defaultdict(list)
    for k in valid: by[(k[0], k[2])].append(k[1])
    fixed = []
    for pid, tm, r in rows:
        if (r[0], tm, r[3]) in valid: fixed.append((pid, tm, r))
        else:
            c = by.get((r[0], r[3]), [])
            if len(c) == 1: fixed.append((pid, c[0], r))
    G = collections.defaultdict(list)
    for pid, tm, r in fixed: G[(tm, r[0], r[3])].append(r)
    dm = lambda d, k: (datetime.date.fromisoformat(d) + datetime.timedelta(days=k)).isoformat()
    teams = collections.defaultdict(list)
    for (tm, date, opp), L in G.items():
        M = next((G[(opp, dm(date, k), tm)] for k in (0, -1, 1) if (opp, dm(date, k), tm) in G), None)
        teams[tm].append((collections.Counter(x[5] for x in L).most_common(1)[0][0], L, M))
    T = {}
    for tm, gl in teams.items():
        A = collections.Counter(); B = collections.Counter(); ok = 0; pf = pa = 0
        for res, L, M in gl:
            if M is None: continue
            ok += 1; pf += sum(x[7] for x in L); pa += sum(x[7] for x in M)
            for k, i in (("FGA", 14), ("FGM", 13), ("FG3M", 15), ("FTA", 18), ("TOV", 12), ("PTS", 7)):
                A[k] += sum(x[i] for x in L); B[k] += sum(x[i] for x in M)
        g = len(gl); w = sum(x[0] == "W" for x in gl)
        T[tm] = dict(G=g, W=w, L=g - w, mar=(pf - pa) / ok, pf=pf / ok, pa=pa / ok, oefg=100 * (B["FGM"] + .5 * B["FG3M"]) / B["FGA"], otov=B["TOV"] / ok)
        T[tm]["dw"] = w - g * (.5 + T[tm]["mar"] * .033)
    P = collections.defaultdict(list)
    for pid, tm, r in fixed: P[pid].append(r)
    res = []
    for pid, rs in P.items():
        n = len(rs); s = lambda i: sum(r[i] for r in rs); mpg = s(6) / n
        if n < min_gp or mpg < min_mpg: continue
        fga, fta, fgm, ftm = s(14), s(18), s(13), s(17)
        ts = 100 * s(7) / (2 * (fga + .44 * fta))
        gs = (s(7) + .4 * fgm - .7 * fga - .4 * (fta - ftm) + .5 * s(8) + .7 * s(9) + s(10) + .7 * s(11) - .4 * s(19) - s(12)) / n
        res.append(dict(name=S[pid]["PLAYER"], team=S[pid]["TEAM"], gp=n, mpg=mpg, pts=s(7) / n, reb=s(8) / n, ast=s(9) / n, stl=s(10) / n, blk=s(11) / n, tov=s(12) / n, fga=fga / n, ts=ts, gs=gs, stocks=(s(10) + s(11)) / s(6) * 36))
    return res, T
