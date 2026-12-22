"""Refresh data/profile.json from the GitHub API. Needs GITHUB_TOKEN."""
import json, os, pathlib, urllib.request

LOGIN = "Rohith-Subramanian-Nithyadevi"
QUERY = """query($login:String!){user(login:$login){
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
  repository(name:"Begone"){stargazerCount}}}"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
    headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": LOGIN},
)
body = json.load(urllib.request.urlopen(req, timeout=30))
if body.get("errors"):
    raise SystemExit(body["errors"])
user = body["data"]["user"]
cal = user["contributionsCollection"]["contributionCalendar"]
days = [[d["date"], d["contributionCount"]] for w in cal["weeks"] for d in w["contributionDays"]]
out = {"total": cal["totalContributions"], "stars": user["repository"]["stargazerCount"], "days": days}
path = pathlib.Path(__file__).parent.parent / "data" / "profile.json"
path.write_text(json.dumps(out, separators=(",", ":")))
print(out["total"], "contributions,", out["stars"], "stars")
