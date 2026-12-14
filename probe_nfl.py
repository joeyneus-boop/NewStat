"""One-off helper: checks ESPN NFL stat feeds and saves trimmed shapes to data/probe_nfl2/."""
import json, os, urllib.request
OUT = os.path.join("data", "probe_nfl2"); os.makedirs(OUT, exist_ok=True)
W = "https://site.web.api.espn.com/apis/common/v3/sports/football/nfl"
B = W + "/statistics/byathlete?season=2026&seasontype=2&isqualified=false&limit=3"
T = {
 "all": B,
 "pass": B + "&sort=passing.passingYards:desc",
 "rush": B + "&sort=rushing.rushingYards:desc",
 "rec": B + "&sort=receiving.receivingYards:desc",
 "def": B + "&sort=defensive.totalTackles:desc",
 "kick": B + "&sort=kicking.fieldGoalsMade:desc",
 "cat_param": B + "&category=passing",
 "page2": B + "&page=2",
 "season2025": W + "/statistics/byathlete?season=2025&seasontype=2&isqualified=false&limit=3",
 "byteam": W + "/statistics/byteam?season=2026&seasontype=2",
 "gamelog": W + "/athletes/3139477/gamelog?season=2026",
}
def get(u):
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(r, timeout=25) as x: return json.loads(x.read())
def trim(o, d=0):
    if isinstance(o, dict):
        return {k: trim(v, d+1) for k, v in o.items() if k not in ("links","logos","logo","headshot","flag","uid","guid","injuries","statistics_link") }
    if isinstance(o, list): return [trim(v, d+1) for v in o[:4]]
    return o
rep = {}
for k, u in T.items():
    try:
        j = get(u); rep[k] = {"keys": list(j.keys()), "n": len(j.get("athletes", j.get("teams", []))), "pag": j.get("pagination", {}).get("count")}
        json.dump(trim(j), open(os.path.join(OUT, k + ".json"), "w"), indent=1)
    except Exception as e: rep[k] = str(e)[:200]
json.dump(rep, open(os.path.join(OUT, "report.json"), "w"), indent=1)
print(json.dumps(rep))
