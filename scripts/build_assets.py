"""Generate the animated SVGs used by the profile README.

Edit the HERO_*, CASE_FILES and SHELF data below, then run:

    python scripts/build_assets.py

Output goes to assets/. The SVGs use only system fonts and inline CSS/SMIL,
because GitHub serves README images through a proxy that blocks external
fonts and scripts.
"""

from __future__ import annotations

import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

ASSETS = Path(__file__).resolve().parent.parent / "assets"

MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

# GitHub dark palette, so the panels feel native on github.com.
BG = "#0d1117"
BORDER = "#30363d"
TEXT = "#e6edf3"
SOFT = "#c9d1d9"
DIM = "#7d8590"
GREEN = "#3fb950"
RED = "#f85149"
AMBER = "#d29922"
CYAN = "#39c5cf"
VIOLET = "#a78bfa"
BLUE = "#58a6ff"
PINK = "#f778ba"
ORANGE = "#ffa657"

# --------------------------------------------------------------------------
# Hero: name, one plain line, the two reach numbers and the industries.
# Built twice, for GitHub's dark and light themes, and swapped with <picture>.
# --------------------------------------------------------------------------

HERO_NAME = "Pavankalyan Ghanta"
HERO_KICKER = "FULL STACK AI ENGINEER AT 100 MILES OF SUMMER"
HERO_LINE = "I build AI products people actually use, in any industry I get curious about."

# (number, label) shown as the two big stats.
HERO_STATS = [
    ("10,000+", "subscribers use the AI health coach I built"),
    ("270,000", "people in the community it is rolling out to"),
]

HERO_INDUSTRIES = [
    "Health", "Fitness", "Legal", "Retail", "Insurance", "Utilities",
    "Restaurants", "Events", "Security", "Manufacturing", "Marketing", "Home services",
]

# 100 Miles of Summer brand orange, used as the one accent colour.
BRAND_FROM = "#f15a24"
BRAND_TO = "#f7931e"

HERO_THEMES = {
    "dark": {
        "bg": "#0d1117", "card": "#161b22", "border": "#30363d",
        "text": "#f0f6fc", "soft": "#c9d1d9", "dim": "#9198a1",
        "kicker": "#ff8a4c", "chip": "#1c2128", "glow": 0.20,
    },
    "light": {
        "bg": "#ffffff", "card": "#f6f8fa", "border": "#d1d9e0",
        "text": "#1f2328", "soft": "#3d444d", "dim": "#59636e",
        "kicker": "#c2410c", "chip": "#f6f8fa", "glow": 0.12,
    },
}


def _fade(delay: float) -> str:
    """Attributes that fade an element in after `delay` seconds."""
    return f'class="in" style="animation-delay:{delay:.2f}s"'


def _chip_rows(labels: list[str], x0: float, max_x: float, char_w: float, pad: float, gap: float):
    """Lay chips out left to right, wrapping when a row would pass max_x."""
    rows: list[list[tuple[str, float, float]]] = [[]]
    x = x0
    for label in labels:
        w = len(label) * char_w + pad * 2
        if rows[-1] and x + w > max_x:
            rows.append([])
            x = x0
        rows[-1].append((label, x, w))
        x += w + gap
    return rows


def build_hero(theme: str) -> str:
    c = HERO_THEMES[theme]
    width, height = 960, 462
    x = 48

    stat_w = (width - 2 * x - 24) / 2
    stats = []
    for i, (number, label) in enumerate(HERO_STATS):
        sx = x + i * (stat_w + 24)
        stats.append(
            f"<g {_fade(0.55 + i * 0.2)}>"
            f'<rect x="{sx:.0f}" y="196" width="{stat_w:.0f}" height="118" rx="14" fill="{c["card"]}" stroke="{c["border"]}"/>'
            f'<text x="{sx + 28:.0f}" y="262" fill="url(#brand)" class="sans" '
            f'style="font-size:50px;font-weight:800;letter-spacing:-1px">{escape(number)}</text>'
            f'<text x="{sx + 28:.0f}" y="292" fill="{c["soft"]}" class="sans" style="font-size:16px">{escape(label)}</text>'
            f"</g>"
        )

    chips = []
    half = (len(HERO_INDUSTRIES) + 1) // 2
    rows = [
        _chip_rows(HERO_INDUSTRIES[:half], x, width - x, char_w=7.6, pad=13, gap=8)[0],
        _chip_rows(HERO_INDUSTRIES[half:], x, width - x, char_w=7.6, pad=13, gap=8)[0],
    ]
    for r, row in enumerate(rows):
        cy = 384 + r * 40
        for j, (label, cx, w) in enumerate(row):
            chips.append(
                f"<g {_fade(1.0 + (r * len(rows[0]) + j) * 0.04)}>"
                f'<rect x="{cx:.0f}" y="{cy - 20}" width="{w:.0f}" height="30" rx="15" fill="{c["chip"]}" stroke="{c["border"]}"/>'
                f'<text x="{cx + w / 2:.0f}" y="{cy}" text-anchor="middle" fill="{c["soft"]}" class="sans" '
                f'style="font-size:13px;font-weight:600">{escape(label)}</text>'
                f"</g>"
            )
    for half_list, row in zip((HERO_INDUSTRIES[:half], HERO_INDUSTRIES[half:]), rows):
        if len(row) != len(half_list):
            raise ValueError("An industry chip row is wider than the hero. Trim HERO_INDUSTRIES.")

    description = (
        f"{HERO_LINE} "
        + " ".join(f"{n} {l}." for n, l in HERO_STATS)
        + " Industries: " + ", ".join(HERO_INDUSTRIES) + "."
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t d">
<title id="t">{escape(HERO_NAME)}, Full Stack AI Engineer at 100 Miles of Summer</title>
<desc id="d">{escape(description)}</desc>
<defs>
  <linearGradient id="brand" x1="0" x2="1" y1="0" y2="0">
    <stop offset="0" stop-color="{BRAND_FROM}"/>
    <stop offset="1" stop-color="{BRAND_TO}"/>
  </linearGradient>
  <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{BRAND_TO}" stop-opacity="{c["glow"]}"/>
    <stop offset="1" stop-color="{BRAND_TO}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="frame"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="20"/></clipPath>
</defs>
<style>
  .sans {{ font-family: {SANS}; }}
  .in {{ animation: in .6s cubic-bezier(.2,.7,.2,1) both; }}
  .drift {{ animation: drift 14s ease-in-out infinite alternate; }}
  @keyframes in {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes drift {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(-120px, 40px); }} }}
  @media (prefers-reduced-motion: reduce) {{
    .in {{ animation: none; }}
    .drift {{ animation: none; }}
  }}
</style>
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="20" fill="{c["bg"]}" stroke="{c["border"]}"/>
<g clip-path="url(#frame)"><circle class="drift" cx="820" cy="40" r="300" fill="url(#glow)"/></g>

<g {_fade(0.05)}><text x="{x}" y="66" fill="{c["kicker"]}" class="sans" style="font-size:13px;font-weight:700;letter-spacing:2px">{escape(HERO_KICKER)}</text></g>
<g {_fade(0.15)}><text x="{x}" y="122" fill="{c["text"]}" class="sans" style="font-size:52px;font-weight:800;letter-spacing:-1.5px">{escape(HERO_NAME)}</text></g>
<g {_fade(0.3)}><text x="{x}" y="162" fill="{c["soft"]}" class="sans" style="font-size:21px">{escape(HERO_LINE)}</text></g>
{chr(10).join(stats)}
<g {_fade(0.95)}><text x="{x}" y="346" fill="{c["dim"]}" class="sans" style="font-size:12px;font-weight:700;letter-spacing:1.5px">PRODUCTS I HAVE SHIPPED, BY INDUSTRY</text></g>
{chr(10).join(chips)}
</svg>
"""


# --------------------------------------------------------------------------
# Case files: the four deepest builds, each with a verdict "stamp".
# --------------------------------------------------------------------------

CASE_FILES = [
    {
        "file": "card-move-relay.svg",
        "industry": "HOME SERVICES",
        "title": "Move Relay",
        "stamp": ("ONE ORDER", GREEN),
        "hook": [
            "A provider creates the order. The reply is lost.",
            "Retry blindly and the customer gets two.",
        ],
        "proof": [
            "refuses to guess when the reply goes missing",
            "checks with the provider, recovers the order",
        ],
        "stack": "TypeScript · Next.js · PostgreSQL · Ollama",
    },
    {
        "file": "card-verity.svg",
        "industry": "LEGAL",
        "title": "Verity",
        "stamp": ("VERIFIED", GREEN),
        "hook": [
            "A contract AI can quote the right passage",
            "and still reach the wrong conclusion.",
        ],
        "proof": [
            "code checks every quote against the contract",
            "a local model, so nothing leaves the laptop",
        ],
        "stack": "FastAPI · Next.js · Ollama · Python",
    },
    {
        "file": "card-shelftrace.svg",
        "industry": "RETAIL",
        "title": "ShelfTrace",
        "stamp": ("ZONE BLOCKED", RED),
        "hook": [
            "The shelf label shows the new price.",
            "The register still charges the old one.",
        ],
        "proof": [
            "rolls a price out to a few stores first",
            "stops until register, shelf and site agree",
        ],
        "stack": "FastAPI · PostgreSQL · Next.js",
    },
    {
        "file": "card-proof-layer.svg",
        "industry": "SUBSCRIPTIONS",
        "title": "Proof Layer",
        "stamp": ("CHARGED ONCE", AMBER),
        "hook": [
            "A parent paid for the plan.",
            "The camera still says subscribe.",
        ],
        "proof": [
            "finds the real reason access is missing",
            "a crash after payment never charges twice",
        ],
        "stack": "FastAPI · PostgreSQL · React",
    },
]


def build_case_file(card: dict) -> str:
    width, height = 460, 264
    stamp_text, stamp_color = card["stamp"]
    stamp_w = len(stamp_text) * 11.5 + 30

    hook = "".join(
        f'<text x="28" y="{116 + i * 23}" class="sans" fill="{SOFT}">{escape(line)}</text>'
        for i, line in enumerate(card["hook"])
    )
    proof = "".join(
        f'<g class="in" style="animation-delay:{0.9 + i * 0.35:.2f}s">'
        f'<text x="28" y="{196 + i * 24}" class="mono" fill="{GREEN}">✓</text>'
        f'<text x="48" y="{196 + i * 24}" class="mono" fill="{TEXT}">{escape(line)}</text></g>'
        for i, line in enumerate(card["proof"])
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t">
<title id="t">Case file, {escape(card['industry'].lower())}: {escape(card['title'])}. {escape(' '.join(card['hook']))} Verdict: {escape(stamp_text.lower())}.</title>
<style>
  .sans {{ font-family: {SANS}; font-size: 15px; }}
  .mono {{ font-family: {MONO}; font-size: 13px; }}
  .in {{ opacity: 0; animation: in .4s ease-out forwards; }}
  .stamp {{ transform-box: fill-box; transform-origin: center; opacity: 0;
           animation: slam .35s cubic-bezier(.2,1.6,.4,1) .45s forwards; }}
  @keyframes in {{ to {{ opacity: 1; }} }}
  @keyframes slam {{ from {{ opacity: 0; transform: scale(1.9); }} to {{ opacity: .92; transform: scale(1); }} }}
  @media (prefers-reduced-motion: reduce) {{
    .in {{ animation: none; opacity: 1; }}
    .stamp {{ animation: none; opacity: .92; }}
  }}
</style>
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="{BG}" stroke="{BORDER}"/>
<text x="28" y="40" class="mono" style="font-size:11px; letter-spacing:2.5px" fill="{DIM}">CASE FILE · {escape(card['industry'])}</text>
<text x="28" y="78" fill="{TEXT}" style="font-family:{SANS}; font-size:28px; font-weight:800; letter-spacing:-0.3px">{escape(card['title'])}</text>
<g transform="translate({width - 28 - stamp_w / 2:.0f} 66) rotate(-8)">
  <g class="stamp">
    <rect x="{-stamp_w / 2:.0f}" y="-20" width="{stamp_w:.0f}" height="40" rx="5" fill="none" stroke="{stamp_color}" stroke-width="2.5"/>
    <text x="0" y="7" text-anchor="middle" fill="{stamp_color}" style="font-family:{MONO}; font-size:18px; font-weight:800; letter-spacing:1.5px">{escape(stamp_text)}</text>
  </g>
</g>
{hook}
<line x1="28" x2="{width - 28}" y1="166" y2="166" stroke="{BORDER}" stroke-dasharray="3 5"/>
{proof}
<text x="28" y="{height - 18}" class="mono" style="font-size:11.5px" fill="{DIM}">{escape(card['stack'])}</text>
</svg>
"""


# --------------------------------------------------------------------------
# Product shelf: one tile per industry.
# --------------------------------------------------------------------------

SHELF = [
    ("shelf-future-vision.svg", "FITNESS", "Future Vision", VIOLET,
     "Where 100 Miles of Summer goes next, with live 3D and a coach that stays inside approved advice."),
    ("shelf-threshold.svg", "COMMERCE", "Threshold", RED,
     "Replays shopper sessions and blocks a checkout offer change before it quietly reaches the wrong people."),
    ("shelf-revenue-signal.svg", "MARKETING", "Revenue Signal", ORANGE,
     "Shows which ad leads became paying customers, and repairs the numbers when a tracking feed breaks."),
    ("shelf-efficast.svg", "MANUFACTURING", "EfficastVRA", CYAN,
     "Checks that a factory line truly recovered after a repair, and reopens the case if it slips back."),
    ("shelf-backstop.svg", "INSURANCE", "Backstop", BLUE,
     "When a sales rule changes, finds every script and prompt that is now wrong, and shows the evidence."),
    ("shelf-canopyops.svg", "UTILITIES", "CanopyOps", GREEN,
     "Proves tree trimming near power lines actually worked, even when the crew had no signal."),
    ("shelf-daysheet.svg", "EQUINE", "Daysheet", AMBER,
     "Runs the back office for a horse breeding business. Nothing gets billed until the rules allow it."),
    ("shelf-savy.svg", "RESTAURANTS", "Savy Live Ops", PINK,
     "One calm view of a busy night that surfaces only the decisions the owner actually needs to make."),
    ("shelf-first-scene.svg", "DATING", "First Scene", PINK,
     "Picks the right first date setting for a matched pair, and says not this week when nothing fits."),
    ("shelf-value-shift.svg", "ENGINEERING", "Value Shift", BLUE,
     "Shows a firm whether a faster AI agent really pays off once fees, reviews and training are counted."),
    ("shelf-fanflow.svg", "EVENTS", "FanFlow AI", VIOLET,
     "Turns a ticket into a personal arrival plan for the event. Rules decide and AI only explains."),
    ("shelf-censys.svg", "SECURITY", "Censys Agent", RED,
     "Turns huge internet scan files into a short brief on the riskiest exposed systems."),
]


def build_shelf_tile(industry: str, name: str, accent: str, blurb: str, index: int) -> str:
    width, height = 380, 232
    lines = textwrap.wrap(blurb, width=37)
    if len(lines) > 3:
        raise ValueError(f"{name}: blurb needs {len(lines)} lines, the tile fits 3. Shorten it.")
    body = "".join(
        f'<text x="24" y="{122 + i * 25}" class="sans" fill="{SOFT}">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )
    delay = 0.08 * (index % 3)  # a gentle left to right ripple across each row
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t">
<title id="t">{escape(name)}, {escape(industry.lower())}. {escape(blurb)}</title>
<style>
  .sans {{ font-family: {SANS}; font-size: 16.5px; }}
  .tile {{ opacity: 0; animation: rise .5s ease-out {delay:.2f}s forwards; }}
  .bar {{ transform-origin: left; transform: scaleX(0); animation: grow .6s ease-out {delay + 0.25:.2f}s forwards; }}
  @keyframes rise {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes grow {{ to {{ transform: scaleX(1); }} }}
  @media (prefers-reduced-motion: reduce) {{
    .tile {{ animation: none; opacity: 1; }}
    .bar {{ animation: none; transform: none; }}
  }}
</style>
<g class="tile">
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="{BG}" stroke="{BORDER}"/>
  <rect class="bar" x="24" y="24" width="36" height="4" rx="2" fill="{accent}"/>
  <text x="24" y="54" fill="{accent}" style="font-family:{MONO}; font-size:12px; letter-spacing:2.5px">{escape(industry)}</text>
  <text x="24" y="88" fill="{TEXT}" style="font-family:{SANS}; font-size:27px; font-weight:800; letter-spacing:-0.3px">{escape(name)}</text>
  {body}
  <text x="{width - 24}" y="{height - 20}" text-anchor="end" fill="{DIM}" style="font-family:{MONO}; font-size:12px">open ↗</text>
</g>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    for theme in HERO_THEMES:
        (ASSETS / f"hero-{theme}.svg").write_text(build_hero(theme), encoding="utf-8")
    for card in CASE_FILES:
        (ASSETS / card["file"]).write_text(build_case_file(card), encoding="utf-8")
    for i, (file, industry, name, accent, blurb) in enumerate(SHELF):
        (ASSETS / file).write_text(build_shelf_tile(industry, name, accent, blurb, i), encoding="utf-8")
    print(f"Wrote hero-dark.svg, hero-light.svg, {len(CASE_FILES)} case files and {len(SHELF)} shelf tiles to {ASSETS}")


if __name__ == "__main__":
    main()
