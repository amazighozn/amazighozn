"""Mini-pipeline quotidien : API GitHub -> nettoyage -> assets/stats.svg

bronze : réponse brute de l'API    silver : jours et dépôts agrégés    gold : le visuel
"""
import json
import os
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from svgkit import *

OUT = Path(__file__).resolve().parent.parent / "assets" / "stats.svg"
QUERY = """query($u:String!){user(login:$u){
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount}}}}
  repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{stargazerCount
    languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""


def bronze(user, token):
    req = urllib.request.Request("https://api.github.com/graphql",
                                 json.dumps({"query": QUERY, "variables": {"u": user}}).encode(),
                                 {"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors") or not (data.get("data") or {}).get("user"):
        raise SystemExit(f"API GitHub : {data.get('errors')}")
    return data["data"]["user"]


def silver(raw):
    cal, repos = raw["contributionsCollection"]["contributionCalendar"], raw["repositories"]
    langs = Counter()
    for r in repos["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] += e["size"]
    size = sum(langs.values()) or 1
    return {
        "total": cal["totalContributions"],
        "weeks": [[(d["weekday"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]][-53:],
        "repos": repos["totalCount"], "stars": sum(r["stargazerCount"] for r in repos["nodes"]),
        "langs": [(n, v / size) for n, v in langs.most_common(5)],
    }


def gold(d):
    W, H, P = 900, 256, 15.8
    s = Svg(W, H, f"{d['total']} contributions sur 12 mois" if d else "Activité GitHub, en attente de la première exécution")
    s.css.append("@keyframes on{from{opacity:0;transform:scale(.2)}}.w{animation:on .5s cubic-bezier(.2,.8,.3,1) both;transform-box:fill-box;transform-origin:center}")
    x0, y0 = (W - 53 * P) / 2 + 1.4, 70
    weeks = d["weeks"] if d else [[(i, 0) for i in range(7)] for _ in range(53)]
    counts = sorted(c for w in weeks for _, c in w if c)
    q = [counts[int(len(counts) * f)] for f in (.4, .7, .9)] if counts else [1, 2, 3]
    ramp = [mix(INK, BRONZE, .5), BRONZE, SILVER, GOLD]
    for i, w in enumerate(weeks):
        for day, c in w:
            col = ramp[sum(c >= t for t in q)] if c else "#1E2532"
            s.rect(round(x0 + i * P, 1), round(y0 + day * P, 1), 13, 13, col, 2.5, f'class="w" style="animation-delay:{i * .025 + day * .03:.2f}s"')
    if not d:
        s.text(x0, 44, "En attente de la première exécution du workflow", 18, 700, TEXT)
        return s.save(OUT)

    def pl(n, one, many):
        return f"{n} {one if n < 2 else many}"
    head = [pl(d["total"], "contribution", "contributions") + " sur 12 mois", pl(d["repos"], "dépôt public", "dépôts publics")]
    if d["stars"]:
        head.append(pl(d["stars"], "étoile", "étoiles"))
    s.text(x0, 44, " · ".join(head), 18, 700, TEXT)
    x, y = x0, 222
    for i, (name, share) in enumerate(d["langs"]):
        label = "".join(c for c in name if c in GLYPHS["400"] or c == " ") + f" {share * 100:.0f}%"
        if share < .01 or x + 18 + len(label) * 9 > W - 150:
            break
        s.rect(round(x, 1), y - 11, 11, 11, medal(1 - i / 4), 2)
        s.text(x + 18, y, label, 15, 400, TEXT)
        x += 18 + len(label) * 9 + 22
    s.text(x0 + 53 * P - 3, y, datetime.now(timezone.utc).strftime("%d/%m/%Y"), 15, 400, MUTED, "end")
    s.save(OUT)


if __name__ == "__main__":
    token = os.environ.get("GITHUB_TOKEN")
    gold(silver(bronze(os.environ.get("GITHUB_USER", "amazighozn"), token)) if token else None)
