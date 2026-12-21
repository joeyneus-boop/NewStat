"""One-off/repeatable: rebuild index.html salData from data/capsheets_2026_27.txt (Capsheets.com scrape: name|y1k|flag|y2k|flag)."""
import json, re, sys, unicodedata, difflib
from datetime import date
BB = {"BKN": "BRK", "CHA": "CHO", "PHX": "PHO"}
def n(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", "", s.lower().replace("jr.", "").replace("iii", "").replace("ii", ""))
html = open("index.html").read()
m = re.search(r'(<script type="application/json" id="salData">)(.*?)(</script>)', html, re.S)
sal = json.loads(m.group(2))
old = {}
for r in sal["p"]: old.setdefault(n(r[0]), []).append(r)
NG = set("gbr")
rows, stats = [], {"kept_old_tail": 0, "new": 0, "dropped": 0}
for line in open("data/capsheets_2026_27.txt"):
    code, body = line.strip().split("#", 1); code = BB.get(code, code)
    ps = []
    for t in body.split(";"):
        nm, y1, f1, y2, f2 = t.split("|"); ps.append([nm, int(y1) * 1000, f1, int(y2) * 1000, f2])
    merged = []
    for p in ps:  # merge spelling variants split across the two years
        for q in merged:
            if (p[1] == 0 or p[3] == 0) and (q[1] == 0 or q[3] == 0) and difflib.SequenceMatcher(None, n(p[0]), n(q[0])).ratio() > .85:
                if q[1] == 0: q[1], q[2] = p[1], p[2]
                if q[3] == 0: q[3], q[4] = p[3], p[4]
                break
        else: merged.append(p)
    for nm, y1, f1, y2, f2 in merged:
        o = [r for r in old.get(n(nm), [])]
        o = (next((r for r in o if r[2] == code), None) or (o[0] if o else None))
        if not o:  # spelling differs (Claxton/Claxton, Okongwu/Okungwu): same team, similar name
            c = [r for k, rs in old.items() for r in rs if r[2] == code and difflib.SequenceMatcher(None, k, n(nm)).ratio() > .8]
            o = c[0] if c else None
        yrs = [y1] + ([y2] if y2 else [])
        flags = [f1] + ([f2] if y2 else [])
        guar_n = 0
        for f in flags:
            if f in NG: break
            guar_n += 1
        tail = []
        if o and y2 and len(o[3]) > 2 and abs(o[3][1] - y2) / y2 <= .15:
            tail = list(o[3][2:]); stats["kept_old_tail"] += 1
        sal_l = yrs + tail
        if tail and o[4] and abs(o[4] - sum(o[3])) <= .02 * sum(o[3]) and guar_n == len(yrs): guar = sum(sal_l)
        else: guar = sum(yrs[:max(guar_n, 1)]) if guar_n or f1 in NG else sum(yrs)
        if guar_n == 0: guar = y1 if f1 not in NG else 0 or y1
        pid = o[1] if o else "cap-" + re.sub(r"[^a-z]", "", n(nm))
        if not o: stats["new"] += 1
        rows.append([nm if not o else o[0], pid, code, sal_l, guar])
stats["dropped"] = len(sal["p"]) - sum(1 for r in sal["p"] if n(r[0]) in {n(x[0]) for x in rows})
sal["p"] = rows; sal["asof"] = date.today().isoformat(); sal["src"] = "Capsheets.com"
html = html[:m.start(2)] + json.dumps(sal, separators=(",", ":"), ensure_ascii=False) + html[m.end(2):]
open("index.html", "w").write(html)
print(stats, len(rows))
for t in ("OKC", "DEN"): print(t, sum(r[3][0] for r in rows if r[2] == t) / 1e6)
