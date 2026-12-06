"""Check every live demo linked from the README and rewrite its status table.

Run by .github/workflows/verify.yml every day. The table sits between the
markers below; everything else in the README is left alone.

    python scripts/verify_links.py README.md

Status is bucketed (up / slow / down) rather than showing raw latency, so the
README only changes, and only gets a commit, when a demo's state changes.

When run inside GitHub Actions, writes `down` (count) and `down_names` to
$GITHUB_OUTPUT so the workflow can fail loudly after committing the table.
"""

from __future__ import annotations

import os
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

START = "<!-- verify:start -->"
END = "<!-- verify:end -->"

TIMEOUT_S = 25          # free-tier hosts can take a while to wake
SLOW_S = 6.0            # above this, report "slow" rather than "up"
RETRIES = 2             # one cold start shouldn't turn the badge red
USER_AGENT = "readme-verifier/1.0 (+https://github.com/ghantapavan93)"


@dataclass(frozen=True)
class Target:
    name: str
    url: str
    # Hosted somewhere that is not always on (e.g. a laptop). Reported, but
    # never fails the workflow.
    on_demand: bool = False


TARGETS = [
    Target("Move Relay", "https://utility-connect-move-relay.vercel.app/"),
    Target("Verity", "https://ivo.pavankg.dev/", on_demand=True),
    Target("ShelfTrace", "https://shelf-trace.vercel.app/"),
    Target("Proof Layer", "https://lullaby-rho.vercel.app/"),
    Target("Future Vision", "https://100-mos-future-vision.vercel.app/"),
    Target("Threshold", "https://threshold-bice.vercel.app/"),
    Target("Revenue Signal", "https://revenue-signal-os-green.vercel.app/"),
    Target("EfficastVRA", "https://efficast-vra.vercel.app/"),
    Target("CanopyOps", "https://canopyops-uvm.vercel.app/"),
    Target("Daysheet", "https://onemare.vercel.app/"),
    Target("Savy Live Ops", "https://sicily-mu.vercel.app/"),
    Target("First Scene", "https://first-scene.vercel.app/"),
    Target("Value Shift", "https://value-shift.vercel.app/"),
    Target("FanFlow AI", "https://fan-flow-ai.vercel.app/"),
    Target("Portfolio", "https://pavankalyan-eta.vercel.app/"),
]


@dataclass(frozen=True)
class Result:
    target: Target
    ok: bool
    seconds: float
    detail: str


def check(target: Target) -> Result:
    """GET the URL (following redirects); any 2xx/3xx final status counts as up."""
    last_detail = "no attempt"
    elapsed = 0.0
    for attempt in range(RETRIES):
        request = urllib.request.Request(target.url, headers={"User-Agent": USER_AGENT})
        started = time.monotonic()
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:
                elapsed = time.monotonic() - started
                return Result(target, True, elapsed, f"HTTP {response.status}")
        except urllib.error.HTTPError as error:
            elapsed = time.monotonic() - started
            last_detail = f"HTTP {error.code}"
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            elapsed = time.monotonic() - started
            reason = getattr(error, "reason", error)
            last_detail = f"unreachable ({reason})"
        if attempt + 1 < RETRIES:
            time.sleep(5)
    return Result(target, False, elapsed, last_detail)


def status_cell(result: Result) -> str:
    if result.ok:
        return "🟡 slow to wake" if result.seconds > SLOW_S else "🟢 up"
    if result.target.on_demand:
        return "⚪ on demand"
    return "🔴 down"


def summary_line(results: list[Result]) -> str:
    """One sentence for the collapsed view, so a visitor sees health at a glance."""
    down = [r for r in results if not r.ok and not r.target.on_demand]
    if down:
        names = ", ".join(r.target.name for r in down)
        return f"🔴 Down on the last check: {names}. I'm on it."
    if any(status_cell(r).startswith("🟡") for r in results):
        return "🟡 Everything answered on the last check. A free tier host or two was slow to wake."
    return "🟢 Every live product answered on the last check."


def render_table(results: list[Result]) -> str:
    lines = [
        START,
        "<details>",
        f"<summary><b>{summary_line(results)}</b> Open to see each one.</summary>",
        "",
        "| Live product | Status |",
        "|---|---|",
    ]
    for result in results:
        host = result.target.url.split("//", 1)[1].rstrip("/")
        lines.append(f"| [{result.target.name}]({result.target.url}) <sub>`{host}`</sub> | {status_cell(result)} |")
    lines += ["", "</details>", END]
    return "\n".join(lines)


def replace_block(readme: str, table: str) -> str:
    start = readme.find(START)
    end = readme.find(END)
    if start == -1 or end == -1 or end < start:
        raise SystemExit(f"README is missing the {START} / {END} markers.")
    return readme[:start] + table + readme[end + len(END):]


def write_github_output(down: list[Result]) -> None:
    path = os.environ.get("GITHUB_OUTPUT")
    if not path:
        return
    names = ", ".join(r.target.name for r in down)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(f"down={len(down)}\n")
        handle.write(f"down_names={names}\n")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(f"usage: {argv[0]} README.md", file=sys.stderr)
        return 2
    readme_path = Path(argv[1])
    # Status cells use emoji; a Windows console defaults to a legacy codepage.
    sys.stdout.reconfigure(encoding="utf-8")

    results = [check(target) for target in TARGETS]
    for r in results:
        print(f"{status_cell(r):<18} {r.seconds:5.1f}s  {r.detail:<28} {r.target.url}")

    original = readme_path.read_text(encoding="utf-8")
    updated = replace_block(original, render_table(results))
    if updated != original:
        readme_path.write_text(updated, encoding="utf-8")
        print("Status table changed.")
    else:
        print("Status table unchanged.")

    down = [r for r in results if not r.ok and not r.target.on_demand]
    write_github_output(down)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
