import json, urllib.request
URLS = [
 "https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/athletes/1966?lang=en&region=us",
 "https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/athletes/1966/awards?lang=en&region=us",
 "https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/1966",
 "https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/1966/overview",
 "https://site.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/1966",
 "https://stats.nba.com/stats/playerawards?PlayerID=2544",
 "https://en.wikipedia.org/api/rest_v1/page/summary/LeBron_James",
]
for u in URLS:
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.nba.com/"})
        t = urllib.request.urlopen(req, timeout=20).read().decode()
        j = None
        try: j = json.loads(t)
        except Exception: pass
        print("OK", u, len(t), "awards" in t.lower(), (list(j.keys())[:25] if isinstance(j, dict) else ""))
        if "awards" in t.lower():
            i = t.lower().index("awards"); print("   ...", t[max(0,i-100):i+400].replace("\n"," "))
    except Exception as e:
        print("FAIL", u, str(e)[:100])
