"""One-off helper: checks which ESPN NFL feeds work and saves their shape to data/probe_nfl/."""
import json, os, urllib.request
OUT = os.path.join("data", "probe_nfl"); os.makedirs(OUT, exist_ok=True)
W = "https://site.web.api.espn.com/apis"; S = "https://site.api.espn.com/apis/site/v2/sports/football/nfl"
C = "https://sports.core.api.espn.com/v2/sports/football/leagues/nfl"
T = {
 "byathlete_passing": f"{W}/common/v3/sports/football/nfl/statistics/byathlete?category=passing&season=2026&seasontype=2&limit=5&sort=passing.passingYards:desc",
 "byathlete_default": f"{W}/common/v3/sports/football/nfl/statistics/byathlete?season=2026&seasontype=2&limit=5",
 "byathlete_rushing": f"{W}/common/v3/sports/football/nfl/statistics/byathlete?category=rushing&season=2026&seasontype=2&limit=5",
 "byathlete_defense": f"{W}/common/v3/sports/football/nfl/statistics/byathlete?category=defensive&season=2026&seasontype=2&limit=5",
 "byteam": f"{W}/common/v3/sports/football/nfl/statistics/byteam?season=2026&seasontype=2",
 "standings": f"{W}/v2/sports/football/nfl/standings?season=2026&level=3",
 "teams": f"{S}/teams",
 "scoreboard": f"{S}/scoreboard",
 "scoreboard_week": f"{S}/scoreboard?dates=2026&seasontype=2&week=14",
 "roster": f"{S}/teams/12/roster",
 "gamelog_mahomes": f"{W}/common/v3/sports/football/nfl/athletes/3139477/gamelog?season=2026",
 "athlete_mahomes": f"{W}/common/v3/sports/football/nfl/athletes/3139477",
 "core_stats_mahomes": f"{C}/seasons/2026/types/2/athletes/3139477/statistics/0",
 "summary_game": None,
 "core_season": f"{C}/seasons/2026/types/2/weeks",
}
def get(u):
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(r, timeout=25) as x: return x.status, x.read()
rep = {}
for k, u in T.items():
    if not u: continue
    try:
        st, b = get(u); rep[k] = {"status": st, "bytes": len(b)}
        open(os.path.join(OUT, k + ".json"), "wb").write(b[:60000])
        if k == "scoreboard":
            ev = json.loads(b).get("events", [])
            if ev:
                try:
                    s2, b2 = get(f"{S}/summary?event={ev[0]['id']}"); rep["summary_game"] = {"status": s2, "bytes": len(b2)}
                    open(os.path.join(OUT, "summary_game.json"), "wb").write(b2[:90000])
                except Exception as e: rep["summary_game"] = str(e)
    except Exception as e: rep[k] = str(e)[:200]
json.dump(rep, open(os.path.join(OUT, "report.json"), "w"), indent=1)
print(json.dumps(rep, indent=1))
