"""Draw the GitHub activity card from live GitHub data, in both themes.

Run by .github/workflows/verify.yml every day, next to the link checker, so
the numbers on the profile are never typed by hand.

    GH_TOKEN=... python scripts/build_github_activity.py

Reads (GitHub GraphQL API, public data only):
  * contributions in the last year and per week
  * public repositories the profile owns
  * the primary language of each public, non-fork repository
Writes assets/github-activity-dark.svg and assets/github-activity-light.svg.

Languages are counted by repository, not by bytes: a few client WordPress
sites would otherwise make PHP look like the main language.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import urllib.request
from collections import Counter
from dataclasses import dataclass

from build_assets import ASSETS, THEMES, playhead, svg_document, text
from verify_links import TARGETS

LOGIN = "ghantapavan93"
TOP_LANGUAGES = 3

QUERY = """
query($login: String!) {
  user(login: $login) {
    publicRepos: repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    sourceRepos: repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100) {
      nodes { primaryLanguage { name } }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount } }
      }
    }
  }
}
"""


@dataclass(frozen=True)
class Activity:
    contributions: int
    weekly: list[int]
    public_repos: int
    languages: list[tuple[str, int]]
    live_products: int


def run_query() -> dict:
    """Call the GraphQL API with GH_TOKEN / GITHUB_TOKEN, or through the gh CLI locally."""
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    payload = {"query": QUERY, "variables": {"login": LOGIN}}
    if token:
        request = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps(payload).encode(),
            headers={"Authorization": f"bearer {token}", "User-Agent": "profile-activity/1.0"},
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
    elif shutil.which("gh"):
        output = subprocess.run(
            ["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"login={LOGIN}"],
            check=True, capture_output=True, text=True,
        ).stdout
        result = json.loads(output)
    else:
        raise SystemExit("Set GH_TOKEN or install the gh CLI to read GitHub activity.")
    if result.get("errors"):
        raise SystemExit(f"GitHub API error: {result['errors']}")
    return result["data"]["user"]


def collect() -> Activity:
    user = run_query()
    calendar = user["contributionsCollection"]["contributionCalendar"]
    weekly = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in calendar["weeks"]]
    languages = Counter(
        node["primaryLanguage"]["name"]
        for node in user["sourceRepos"]["nodes"]
        if node["primaryLanguage"]
    )
    return Activity(
        contributions=calendar["totalContributions"],
        weekly=weekly[-52:],
        public_repos=user["publicRepos"]["totalCount"],
        languages=languages.most_common(TOP_LANGUAGES),
        live_products=sum(1 for t in TARGETS if t.name != "Portfolio"),
    )


def build_card(activity: Activity, theme: str) -> str:
    c = THEMES[theme]
    W, H = 960, 300
    body = [text(32, 44, "GITHUB ACTIVITY", size=11.5, fill=c['copper'], family='mono', weight=700, spacing=2.4),
            text(176, 44, "REFRESHED FROM THE GITHUB API EVERY MORNING", size=11.5, fill=c['dim'], family='mono', spacing=2)]

    # Left: three counters.
    counters = [
        (f"{activity.contributions:,}", "contributions in the last year"),
        (f"{activity.public_repos}", "public repositories"),
        (f"{activity.live_products}", "live products checked daily"),
    ]
    for i, (value, label) in enumerate(counters):
        y = 92 + i * 66
        body.append(f'<rect x="32" y="{y - 24}" width="3" height="46" rx="1.5" fill="{c["copper"] if i == 0 else c["ice"]}"/>'
                    + text(50, y + 4, value, size=30, fill=c['text'], weight=800, spacing=-0.8)
                    + text(50, y + 22, label, size=12.5, fill=c['soft']))

    # Right: contributions per week as bars.
    cx, cw, base, top = 330, W - 330 - 32, 222, 84
    peak = max(activity.weekly) or 1
    bar_gap = 3
    bw = (cw - bar_gap * (len(activity.weekly) - 1)) / len(activity.weekly)
    body.append(f'<line x1="{cx}" x2="{cx + cw}" y1="{base + 0.5}" y2="{base + 0.5}" stroke="{c["line"]}"/>')
    for i, count in enumerate(activity.weekly):
        h = max(2.0, (base - top) * count / peak) if count else 2.0
        x = cx + i * (bw + bar_gap)
        last = i == len(activity.weekly) - 1
        fill = c['copper'] if last else c['ice']
        opacity = 0.25 if not count else (1 if last else 0.85)
        body.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="1.5" fill="{fill}" opacity="{opacity}"/>')
    body.append(playhead(f"M{cx},{base + 10} H{cx + cw}", 0.05, 0.7, 8.0, c['copper'], r=3))
    body.append(text(cx, base + 26, "12 months ago", size=11, fill=c['dim'], family='mono')
                + text(cx + cw, base + 26, "this week", size=11, fill=c['dim'], family='mono', anchor='end')
                + text(cx + cw / 2, base + 26, "contributions per week", size=11, fill=c['dim'], family='mono', anchor='middle'))

    # Bottom: the languages most repositories are written in.
    ly = 276
    body.append(text(32, ly, "MOST OF MY REPOSITORIES ARE WRITTEN IN", size=10.5, fill=c['dim'], family='mono', spacing=1.6))
    x = 352.0
    palette = [c['copper'], c['ice'], c['green']]
    for i, (name, repos) in enumerate(activity.languages):
        name_w = len(name) * 7.8  # rough width of 13px semibold text
        count = f"{repos} repos"
        body.append(f'<circle cx="{x + 5:.1f}" cy="{ly - 4}" r="4.5" fill="{palette[i % len(palette)]}"/>'
                    + text(x + 16, ly, name, size=13, fill=c['text'], weight=600)
                    + text(x + 22 + name_w, ly, count, size=12, fill=c['dim']))
        x += 22 + name_w + len(count) * 6.6 + 30
    if x > W - 32 + 30:
        raise ValueError("The language row is wider than the card. Lower TOP_LANGUAGES.")

    langs = ", ".join(f"{n} ({r} repos)" for n, r in activity.languages)
    desc = (f"{activity.contributions:,} contributions in the last year, {activity.public_repos} public repositories, "
            f"{activity.live_products} live products checked daily. Contributions per week for the last 12 months. "
            f"Most repositories are written in {langs}.")
    return svg_document(W, H, "GitHub activity", desc, theme, "\n".join(body))


def main() -> int:
    activity = collect()
    for theme in THEMES:
        (ASSETS / f"github-activity-{theme}.svg").write_text(build_card(activity, theme), encoding="utf-8")
    print(f"{activity.contributions} contributions, {activity.public_repos} public repos, "
          f"languages {activity.languages}, {activity.live_products} live products")
    return 0


if __name__ == "__main__":
    sys.exit(main())
