"""Draw the "A year of building" card from live GitHub data, in both themes.

Run by .github/workflows/verify.yml every day, next to the link checker, so
the numbers on the profile are never typed by hand.

    GH_TOKEN=... python scripts/build_github_activity.py

Reads (GitHub GraphQL API, public data only):
  * contributions in the last year, day by day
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
from datetime import date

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
        weeks { contributionDays { date weekday contributionCount } }
      }
    }
  }
}
"""


@dataclass(frozen=True)
class Activity:
    contributions: int
    weeks: list[list[tuple[date, int]]]   # oldest week first, each a list of (day, count)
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
    weeks = [[(date.fromisoformat(d["date"]), d["contributionCount"]) for d in w["contributionDays"]]
             for w in calendar["weeks"]]
    languages = Counter(
        node["primaryLanguage"]["name"]
        for node in user["sourceRepos"]["nodes"]
        if node["primaryLanguage"]
    )
    return Activity(
        contributions=calendar["totalContributions"],
        weeks=weeks,
        public_repos=user["publicRepos"]["totalCount"],
        languages=languages.most_common(TOP_LANGUAGES),
        live_products=sum(1 for t in TARGETS if t.name != "Portfolio"),
    )


def _level(count: int, cuts: list[int]) -> int:
    """0 for no contributions, then 1 to 4 by quartile of the active days."""
    if count == 0:
        return 0
    return 1 + sum(count > cut for cut in cuts)


def build_card(activity: Activity, theme: str) -> str:
    c = THEMES[theme]
    W, H = 960, 330
    body = [text(32, 44, "A YEAR OF BUILDING", size=11.5, fill=c['copper'], family='mono', weight=700, spacing=2.4),
            text(W - 32, 44, "DRAWN FROM THE GITHUB API EVERY MORNING", size=10.5, fill=c['dim'], family='mono',
                 anchor='end', spacing=1.8)]

    # Left: three counters.
    counters = [
        (f"{activity.contributions:,}", "contributions in", "the last year"),
        (f"{activity.public_repos}", "public", "repositories"),
        (f"{activity.live_products}", "live products", "checked daily"),
    ]
    for i, (value, l1, l2) in enumerate(counters):
        y = 98 + i * 72
        body.append(f'<rect x="32" y="{y - 26}" width="3" height="54" rx="1.5" fill="{c["copper"] if i == 0 else c["ice"]}"/>'
                    + text(48, y + 2, value, size=30, fill=c['text'], weight=800, spacing=-0.8)
                    + text(48, y + 20, f"{l1} {l2}", size=12.5, fill=c['soft']))

    # Right: the real contribution calendar, one square per day.
    active = sorted(n for week in activity.weeks for _, n in week if n)
    cuts = [active[len(active) * q // 4] for q in (1, 2, 3)] if active else [0, 0, 0]
    shades = [c['line'], c['ice'], c['ice'], c['ice'], c['copper']]
    alphas = [0.55, 0.35, 0.6, 0.85, 1.0]
    cell, gap = 10.5, 2.6
    gx, gy = W - 32 - len(activity.weeks) * (cell + gap) + gap, 86
    last_month = None
    for wi, week in enumerate(activity.weeks):
        x = gx + wi * (cell + gap)
        first_day = week[0][0]
        if first_day.month != last_month and first_day.day <= 7:
            body.append(text(x, gy - 10, first_day.strftime("%b").upper(), size=9.5, fill=c['dim'], family='mono', spacing=1))
            last_month = first_day.month
        for day, count in week:
            lvl = _level(count, cuts)
            y = gy + (day.isoweekday() % 7) * (cell + gap)  # Sunday on top, as GitHub draws it
            body.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.2" fill="{shades[lvl]}" opacity="{alphas[lvl]}"/>')
    grid_w = len(activity.weeks) * (cell + gap) - gap
    grid_h = 7 * (cell + gap) - gap
    # A slow scan across the year. Purely additive.
    body.append(f'<g class="motion"><rect x="{gx}" y="{gy - 4}" width="{cell + 4}" height="{grid_h + 8:.1f}" rx="3" fill="{c["copper"]}" opacity="0">'
                f'<animate attributeName="x" values="{gx - 2};{gx + grid_w - cell - 2:.1f}" dur="7s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;.16;.16;0" keyTimes="0;.08;.92;1" dur="7s" repeatCount="indefinite"/></rect></g>')
    ly = gy + grid_h + 26
    body.append(text(gx, ly, "less", size=10, fill=c['dim'], family='mono'))
    for i in range(5):
        body.append(f'<rect x="{gx + 34 + i * 14:.1f}" y="{ly - 9}" width="{cell}" height="{cell}" rx="2.2" fill="{shades[i]}" opacity="{alphas[i]}"/>')
    body.append(text(gx + 34 + 5 * 14 + 4, ly, "more", size=10, fill=c['dim'], family='mono'))

    # Bottom: the languages most repositories are written in.
    by = 300
    body.append(f'<line x1="32" x2="{W - 32}" y1="{by - 26}" y2="{by - 26}" stroke="{c["line"]}"/>')
    body.append(text(32, by, "MOST OF MY REPOSITORIES ARE WRITTEN IN", size=10.5, fill=c['dim'], family='mono', spacing=1.6))
    x = 352.0
    palette = [c['copper'], c['ice'], c['green']]
    for i, (name, repos) in enumerate(activity.languages):
        name_w = len(name) * 7.8  # rough width of 13px semibold text
        count = f"{repos} repos"
        body.append(f'<circle cx="{x + 5:.1f}" cy="{by - 4}" r="4.5" fill="{palette[i % len(palette)]}"/>'
                    + text(x + 16, by, name, size=13, fill=c['text'], weight=600)
                    + text(x + 22 + name_w, by, count, size=12, fill=c['dim']))
        x += 22 + name_w + len(count) * 6.6 + 30
    if x > W - 32 + 30:
        raise ValueError("The language row is wider than the card. Lower TOP_LANGUAGES.")

    langs = ", ".join(f"{n} ({r} repos)" for n, r in activity.languages)
    desc = (f"A year of building. {activity.contributions:,} contributions in the last year, {activity.public_repos} "
            f"public repositories, {activity.live_products} live products checked daily. The contribution calendar for "
            f"the last twelve months, one square per day. Most repositories are written in {langs}.")
    return svg_document(W, H, "A year of building", desc, theme, "\n".join(body))


def main() -> int:
    activity = collect()
    for theme in THEMES:
        (ASSETS / f"github-activity-{theme}.svg").write_text(build_card(activity, theme), encoding="utf-8")
    print(f"{activity.contributions} contributions, {activity.public_repos} public repos, "
          f"languages {activity.languages}, {activity.live_products} live products")
    return 0


if __name__ == "__main__":
    sys.exit(main())
