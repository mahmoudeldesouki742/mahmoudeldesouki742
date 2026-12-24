import json, os, urllib.request

USER = "mahmoudeldesouki742"
QUERY = """query($u:String!){user(login:$u){repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
contributionsCollection{totalCommitContributions contributionCalendar{totalContributions
weeks{contributionDays{date contributionCount}}}}}}"""

def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    return json.load(urllib.request.urlopen(req))["data"]["user"]

def render(user):
    c = user["contributionsCollection"]
    days = [d["contributionCount"] for w in c["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    longest = run = 0
    for n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    streak = 0
    for n in reversed(days if days[-1] else days[:-1]):  # today may still be empty
        if not n:
            break
        streak += 1
    font = 'font-family="Consolas,Menlo,monospace"'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 430"><rect width="1200" height="430" rx="20" fill="#0F1623"/>',
           f'<g {font} fill="#EDF0F5"><text x="40" y="46" font-size="20" fill="#6EA8FE">&gt; activity.monitor(window="12 months")</text>']
    # streak core with orbiting signal
    out.append('<circle cx="180" cy="180" r="92" fill="none" stroke="#6EA8FE" stroke-opacity=".25" stroke-width="10"/>'
        '<circle cx="180" cy="180" r="92" fill="none" stroke="#6EA8FE" stroke-width="10" stroke-linecap="round" stroke-dasharray="150 428">'
        '<animateTransform attributeName="transform" type="rotate" from="0 180 180" to="360 180 180" dur="4s" repeatCount="indefinite"/></circle>'
        f'<text x="180" y="192" text-anchor="middle" font-size="60" font-weight="700">{streak}</text>'
        '<text x="180" y="224" text-anchor="middle" font-size="16" opacity=".7">day streak</text>')
    cards = [(c["contributionCalendar"]["totalContributions"], "contributions"), (c["totalCommitContributions"], "commits"),
             (longest, "longest streak"), (user["repositories"]["totalCount"], "public repos")]
    for i, (value, label) in enumerate(cards):
        x = 330 + i * 212
        out.append(f'<rect x="{x}" y="110" width="195" height="140" rx="16" fill="#172032" stroke="#6EA8FE" stroke-opacity=".4">'
            f'<animate attributeName="stroke-opacity" values=".2;1;.2" dur="4s" begin="{i}s" repeatCount="indefinite"/></rect>'
            f'<text x="{x+97}" y="185" text-anchor="middle" font-size="46" font-weight="700">{value}</text>'
            f'<text x="{x+97}" y="222" text-anchor="middle" font-size="16" opacity=".7">{label}</text>')
    # last 60 days as a signal
    out.append('<text x="40" y="320" font-size="16" opacity=".7">signal: last 60 days</text>')
    last = days[-60:]
    top = max(last) or 1
    for i, n in enumerate(last):
        h = 4 + 70 * n / top
        x, y = 42 + i * 18.7, 405 - h
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="11" height="{h:.1f}" rx="4" fill="#6EA8FE" opacity="{1 if n else .25}">'
            f'<animate attributeName="opacity" values="{1 if n else .25};{.4 if n else .8};{1 if n else .25}" dur="3s" begin="{i*.05:.2f}s" repeatCount="indefinite"/></rect>')
    return "".join(out) + "</g></svg>"

if __name__ == "__main__":
    os.makedirs("dist", exist_ok=True)
    open("dist/stats.svg", "w").write(render(fetch()))
